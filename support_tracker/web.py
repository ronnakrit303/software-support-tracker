import logging
import os
import sqlite3
from collections.abc import Callable
from contextlib import asynccontextmanager
from datetime import datetime, timedelta
from functools import lru_cache, partial
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse, Response
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from support_tracker.catalog import CORE_PRODUCTS, PRODUCTS
from support_tracker.i18n import date_text, timestamp_text, translate
from support_tracker.lifecycle import BANGKOK, STATUS_PRIORITY, assess
from support_tracker.storage import (
    Snapshot,
    database_path,
    initialize,
    last_updater_completion,
    read_snapshots,
    utc_now,
)
from support_tracker.upgrade_plan import build_upgrade_plan
from support_tracker.usage import (
    counter_path,
    initialize_counter,
    public_hostname,
    record_comparison,
)

ROOT = Path(__file__).parent
LOG = logging.getLogger(__name__)
EMPTY_SNAPSHOT = Snapshot({}, None, False)
UPDATER_MAX_AGE = timedelta(hours=26)
STATUS_LABELS = {
    "supported": ("ยังได้รับการสนับสนุน", "Supported"),
    "near_eol": ("ใกล้หมดการสนับสนุน", "Support ends soon"),
    "expired": ("หมดการสนับสนุน", "Support ended"),
    "unknown": ("ยังยืนยันไม่ได้", "Support date unconfirmed"),
}


@lru_cache(maxsize=128)
def ordered_cycles(cycles: tuple[str, ...]) -> tuple[str, ...]:
    return tuple(sorted(cycles, key=lambda cycle: tuple(map(int, cycle.split("."))), reverse=True))


def version_picker(snapshots: dict[str, Snapshot]) -> list[dict]:
    choices = []
    for slug, product in PRODUCTS.items():
        reviewed = product.releases.keys()
        unreviewed = snapshots.get(slug, EMPTY_SNAPSHOT).releases.keys() - reviewed
        choices.append({
            "slug": slug,
            "name": product.name,
            "default": product.default_cycle,
            "reviewed": ordered_cycles(tuple(reviewed)),
            "unreviewed": ordered_cycles(tuple(unreviewed)),
        })
    return choices


def compare_release(slug: str, cycle: str, snapshot: Snapshot, now: datetime) -> dict:
    product = PRODUCTS[slug]
    official = product.releases.get(cycle) if snapshot.last_success_at else None
    cutoff = official.standard if official else None
    extended = official.extended if official else None
    as_of = now.astimezone(BANGKOK).date()
    return {
        "slug": slug,
        "cycle": cycle,
        "name": product.name,
        "official_url": cutoff.source_url if cutoff else product.source_url,
        "upgrade_url": product.upgrade_url,
        "official": official,
        "standard": assess(cutoff, as_of),
        "extended": extended,
        "freshness": snapshot.freshness(now),
        "snapshot": snapshot,
    }


def create_app(path: Path | None = None, clock: Callable[[], datetime] = utc_now) -> FastAPI:
    db = (path or database_path()).resolve()
    usage_host = public_hostname(os.environ.get("SUPPORT_TRACKER_USAGE_HOST", ""))
    usage_db = counter_path(db) if usage_host else None
    public_hosts = {usage_host, f"{usage_host}:443"} if usage_host else set()

    @asynccontextmanager
    async def lifespan(_app: FastAPI):
        initialize(db)
        if usage_db is not None:
            try:
                initialize_counter(usage_db)
            except sqlite3.Error as error:
                LOG.warning("Comparison counter unavailable (%s)", type(error).__name__)
        yield

    app = FastAPI(title="Software Support Tracker", lifespan=lifespan, openapi_url=None)

    @app.middleware("http")
    async def prevent_content_type_sniffing(request: Request, call_next):
        response = await call_next(request)
        response.headers["X-Content-Type-Options"] = "nosniff"
        return response

    app.mount("/static", StaticFiles(directory=ROOT / "static"), name="static")
    templates = Jinja2Templates(directory=ROOT / "templates")

    @app.get("/", response_class=HTMLResponse)
    def index(request: Request) -> Response:
        if request.query_params.keys() & (PRODUCTS.keys() | {"selection", "add", "remove"}):
            return RedirectResponse(request.url_for("catalog").replace(query=request.url.query))
        return render_page(request, view="index")

    @app.get("/catalog", response_class=HTMLResponse)
    def catalog(request: Request) -> HTMLResponse:
        return render_page(request, view="catalog")

    @app.get("/compare", response_class=HTMLResponse)
    def compare(request: Request) -> HTMLResponse:
        return render_page(request, view="compare")

    @app.get("/upgrade-plan", response_class=HTMLResponse)
    def upgrade_plan(request: Request) -> HTMLResponse:
        return render_page(request, view="planner")

    @app.get("/health")
    def health() -> JSONResponse:
        try:
            snapshots = read_snapshots(db)
            updater_completed = last_updater_completion(db)
        except (sqlite3.Error, ValueError):
            return JSONResponse({"status": "unavailable", "database": "unavailable"}, status_code=503)
        now = clock()
        catalog_snapshots = {slug: snapshots.get(slug, EMPTY_SNAPSHOT).freshness(now) for slug in PRODUCTS}
        return JSONResponse({
            "status": "ok",
            "database": "readable",
            "snapshots": {slug: catalog_snapshots[slug] for slug in CORE_PRODUCTS},
            "catalog_snapshots": catalog_snapshots,
            "updater_on_schedule": (
                updater_completed is not None and timedelta(0) <= now - updater_completed < UPDATER_MAX_AGE
            ),
        })

    def render_page(request: Request, view: str) -> HTMLResponse:
        planner = view == "planner"
        editing = view == "catalog"
        route = "upgrade_plan" if planner else view
        template = f"{route}.html"
        lang = "en" if request.query_params.get("lang") == "en" else "th"
        t = partial(translate, lang)
        locale = {"lang": "en"} if lang == "en" else {}
        defaults = {slug: PRODUCTS[slug].default_cycle for slug in CORE_PRODUCTS}
        versions = {slug: request.query_params[slug] for slug in PRODUCTS if slug in request.query_params}
        switch_params = versions if lang == "en" else {**versions, "lang": "en"}
        catalog_url = request.url_for("catalog")
        planner_url = request.url_for("upgrade_plan")
        language_context = {
            "lang": lang,
            "t": t,
            "date_text": partial(date_text, lang),
            "timestamp_text": partial(timestamp_text, lang),
            "view": view,
            "home_url": request.url_for("index").include_query_params(**locale),
            "catalog_url": catalog_url.include_query_params(**locale),
            "planner_url": planner_url.include_query_params(**defaults, **locale),
            "switch_url": request.url_for(route).include_query_params(**switch_params),
        }
        try:
            snapshots = read_snapshots(db)
        except (sqlite3.Error, ValueError):
            if view != "index":
                return templates.TemplateResponse(
                    request=request,
                    name=template,
                    context={
                        **language_context,
                        "error": t("เปิดข้อมูลไม่ได้ในขณะนี้ ลองโหลดหน้าใหม่อีกครั้ง",
                                   "The data is temporarily unavailable. Reload this page to try again."),
                    },
                    status_code=503,
                )
            snapshots = {}

        if view == "index":
            now = clock()
            as_of = now.astimezone(BANGKOK).date()
            examples = [
                compare_release(slug, cycle, snapshots.get(slug, EMPTY_SNAPSHOT), now)
                for slug, cycle in defaults.items()
            ]
            return templates.TemplateResponse(
                request=request,
                name=template,
                context={
                    **language_context,
                    "plan": build_upgrade_plan(examples, as_of, lang, include_extended=False),
                    "as_of": as_of.isoformat(),
                },
            )

        choices = []
        selected = dict.fromkeys(PRODUCTS, "")
        if not editing:
            selected.update(versions)
        else:
            choices = version_picker(snapshots)
            if request.query_params.get("selection") != "custom":
                selected.update(defaults)
            for choice in choices:
                slug = choice["slug"]
                if slug in versions and versions[slug] in ["", *choice["reviewed"], *choice["unreviewed"]]:
                    selected[slug] = versions[slug]
            removed = request.query_params.get("remove")
            added = request.query_params.get("add")
            if removed in PRODUCTS:
                selected[removed] = ""
            elif added in PRODUCTS and not selected[added]:
                selected[added] = PRODUCTS[added].default_cycle
            language_context["switch_url"] = catalog_url.include_query_params(**{
                **{slug: cycle for slug, cycle in selected.items() if cycle},
                "selection": "custom",
                **({"lang": "en"} if lang == "th" else {}),
            })
        rows = []
        error = None
        now = clock()
        as_of = now.astimezone(BANGKOK).date()
        if not editing:
            for slug, cycle in versions.items():
                if not cycle:
                    continue
                product = PRODUCTS[slug]
                snapshot = snapshots.get(slug, EMPTY_SNAPSHOT)
                if cycle not in product.releases and cycle not in snapshot.releases:
                    error = t(f"เลือกเวอร์ชัน {product.name} จากรายการแล้วลองอีกครั้ง",
                              f"Choose a {product.name} version from the list and try again.")
                    break
                rows.append(compare_release(slug, cycle, snapshot, now))
            if not rows and not error:
                error = t("เลือกอย่างน้อยหนึ่งเวอร์ชันเพื่อเปรียบเทียบ", "Choose at least one version to compare.")
        if error:
            rows = []
        query = {**{slug: cycle for slug, cycle in selected.items() if cycle}, **locale}
        if not editing and versions:
            language_context["catalog_url"] = catalog_url.include_query_params(selection="custom", **query)
        if view == "compare":
            rows.sort(key=lambda item: STATUS_PRIORITY[item["standard"].status])

        response = templates.TemplateResponse(
            request=request,
            name=template,
            context={
                **language_context,
                "choices": choices,
                "selected": selected,
                "rows": rows,
                "compare_url": request.url_for("compare").include_query_params(**query),
                "planner_url": planner_url.include_query_params(
                    **(query if any(selected.values()) and not error else {**defaults, **locale})
                ),
                "plan": build_upgrade_plan(rows, as_of, lang) if planner and rows else None,
                "labels": {status: t(*labels) for status, labels in STATUS_LABELS.items()},
                "error": error,
                "as_of": as_of.isoformat(),
            },
            status_code=400 if error else 200,
        )
        if (
            view == "compare"
            and error is None
            and usage_db is not None
            and request.headers.get("host", "").lower() in public_hosts
        ):
            try:
                record_comparison(usage_db, as_of)
            except sqlite3.Error as metric_error:
                LOG.warning("Comparison count skipped (%s)", type(metric_error).__name__)
        return response

    return app


app = create_app()
