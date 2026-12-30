from calendar import monthrange
from dataclasses import dataclass
from datetime import date, timedelta

from support_tracker.catalog import OfficialRelease, SupportWindow
from support_tracker.i18n import translate
from support_tracker.lifecycle import WARNING_DAYS, Assessment

DAY = timedelta(days=1)
PRIORITIES = ("expired", "near_eol", "supported", "review")
ACTIONS = {
    "expired": (
        ("เร่งตรวจแผนอัปเกรด", "Review the upgrade now"),
        ("ซัพพอร์ตความปลอดภัยมาตรฐานสิ้นสุดแล้ว", "Standard security support has ended."),
    ),
    "near_eol": (
        ("วางแผนในรอบนี้", "Plan the upgrade this cycle"),
        (f"กำหนดสิ้นสุดซัพพอร์ตอยู่ในช่วงเตือน {WARNING_DAYS} วัน",
         f"Support ends within the {WARNING_DAYS}-day warning window."),
    ),
    "supported": (
        ("ติดตามตามกำหนด", "Track the deadline"),
        (f"กำหนดสิ้นสุดซัพพอร์ตยังอยู่นอกช่วงเตือน {WARNING_DAYS} วัน",
         f"The support deadline is beyond the {WARNING_DAYS}-day warning window."),
    ),
}
VERIFY_REASONS = {
    "unavailable": ("ยังไม่มี Snapshot ที่อัปเดตสำเร็จ", "No successful snapshot is available yet."),
    "stale": ("Snapshot มีอายุอย่างน้อย 48 ชั่วโมง ใช้กำหนดที่แสดงเป็นข้อมูลอ้างอิงระหว่างตรวจสอบ",
              "This snapshot is at least 48 hours old. Verify the displayed deadline with the vendor."),
}


def next_action(assessment: Assessment, freshness: str, lang: str = "th") -> tuple[str, str, str]:
    review = translate(lang, "ยืนยันข้อมูล", "Verify the support date")
    if freshness in VERIFY_REASONS:
        return "review", review, translate(lang, *VERIFY_REASONS[freshness])
    if assessment.status == "unknown":
        if assessment.ends_on:
            reason = translate(lang, "อยู่ในเดือนสิ้นสุดซัพพอร์ตที่ผู้ดูแลระบุเฉพาะเดือน",
                               "The vendor publishes only a month, and that month is underway.")
        else:
            reason = translate(lang, "ยังไม่มีวันสิ้นสุดซัพพอร์ตที่ยืนยันจากเอกสารทางการสำหรับรุ่นนี้",
                               "This version has no confirmed support end date in the official sources.")
        return "review", review, reason
    label, reason = ACTIONS[assessment.status]
    if assessment.days_to_cutoff == 0:
        reason = ("วันนี้เป็นวันสุดท้ายของซัพพอร์ตความปลอดภัยมาตรฐาน",
                  "Today is the final day of standard security support.")
    return assessment.status, translate(lang, *label), translate(lang, *reason)


@dataclass(frozen=True)
class Timeline:
    start: date
    end: date

    def position(self, at: date) -> float:
        fraction = (at - self.start).days / (self.end - self.start).days
        return round(100 * min(1, max(fraction, 0)), 4)


def cutoff_interval(window: SupportWindow) -> tuple[date, date]:
    """Return the first and last possible support days in the published precision."""
    if window.precision == "day":
        day = date.fromisoformat(window.ends_on)
        return day, day
    first = date.fromisoformat(window.ends_on + "-01")
    return first, first.replace(day=monthrange(first.year, first.month)[1])


def build_deadline_axis(items: list[dict], as_of: date) -> dict | None:
    intervals = {
        item["slug"]: tuple((day - as_of).days for day in cutoff_interval(item["official"].standard))
        for item in items if item["official"] and item["official"].standard
    }
    if not intervals:
        return None

    earliest = min(0, *(first for first, _ in intervals.values()))
    latest = max(0, *(last for _, last in intervals.values()))
    target_step = max(1, (latest - earliest + 3) // 4)
    magnitude = 10 ** (len(str(target_step)) - 1)
    step = next(multiple * magnitude for multiple in (1, 2, 5, 10) if multiple * magnitude >= target_step)
    start = earliest // step * step
    end = max(start + step, (latest + step - 1) // step * step)

    def position(days: int) -> float:
        return round(100 * (days - start) / (end - start), 4)

    def span(left: int, right: int) -> dict:
        return {"left": position(left), "width": round(position(right) - position(left), 4)}

    for item in items:
        if item["slug"] in intervals:
            first, last = intervals[item["slug"]]
            # Draw a solid bar only over the days shared by every possible deadline.
            nearest = first if first > 0 else min(0, last)
            item["deadline_days"] = {
                "first": first,
                "last": last,
                "solid": span(min(0, nearest), max(0, nearest)),
                "range": span(first, last) if first != last else None,
            }
    return {
        "today": position(0),
        "ticks": [{"days": days, "left": position(days)} for days in range(start, end + 1, step)],
    }


def timeline_segments(
    official: OfficialRelease | None, timeline: Timeline, *, include_extended: bool = True,
) -> list[dict]:
    if not official or not official.standard or not official.released_on:
        return []

    def add(kind: str, start: date, end: date) -> None:
        left, right = timeline.position(start), timeline.position(end)
        if right > left:
            segments.append({"kind": kind, "left": left, "width": round(right - left, 4)})

    segments = []
    start = date.fromisoformat(official.released_on)
    first, last = cutoff_interval(official.standard)
    support_end = first if official.standard.precision == "month" else last + DAY
    if official.active:
        _, active_last = cutoff_interval(official.active)
        transition = active_last + DAY
        add("active", start, transition)
        add("security", transition, support_end)
    else:
        add("standard", start, support_end)

    if official.standard.precision == "month":
        add("month", first, last + DAY)
    elif timeline.start <= last <= timeline.end:
        segments.append({"kind": "cutoff", "left": timeline.position(last), "width": 0})

    if include_extended and official.extended:
        ext_first, ext_last = cutoff_interval(official.extended)
        ext_end = ext_first if official.extended.precision == "month" else ext_last + DAY
        add("extended", last + DAY, ext_end)
        if official.extended.precision == "month":
            add("month", ext_first, ext_last + DAY)
    return segments


def build_upgrade_plan(
    rows: list[dict], as_of: date, lang: str = "th", *, include_extended: bool = True,
) -> dict:
    releases = [row["official"] for row in rows if row["official"]]
    starts = [date.fromisoformat(release.released_on).year for release in releases if release.released_on]
    end_years = [cutoff_interval(release.standard)[1].year + 1 for release in releases if release.standard]
    start_year = min([as_of.year - 1, *starts])
    warning_end = as_of + timedelta(days=WARNING_DAYS)
    end_year = max([as_of.year + 2, warning_end.year + 1, *end_years])
    timeline = Timeline(date(start_year, 1, 1), date(end_year, 1, 1))

    items = []
    for row in rows:
        action, label, reason = next_action(row["standard"], row["freshness"], lang)
        extended = row["extended"]
        items.append({
            **row,
            "action": action,
            "action_label": label,
            "reason": reason,
            "segments": timeline_segments(row["official"], timeline, include_extended=include_extended),
            "extended_beyond_timeline": extended is not None and cutoff_interval(extended)[1] > timeline.end,
        })

    month_groups = {
        (item["action"], ends_on)
        for item in items
        if (ends_on := item["standard"].ends_on) and len(ends_on) == 7
    }

    def sort_key(item: dict) -> tuple[int, str]:
        action = item["action"]
        ends_on = item["standard"].ends_on or ""
        if (action, ends_on[:7]) in month_groups:
            ends_on = ends_on[:7]
        return PRIORITIES.index(action), "" if action == "review" else ends_on

    items.sort(key=sort_key)
    tick_step = max(1, (end_year - start_year + 3) // 4)
    years = [*range(start_year, end_year, tick_step), end_year]
    return {
        "items": items,
        "deadline_axis": build_deadline_axis(items, as_of),
        "ticks": [{"year": year, "left": timeline.position(date(year, 1, 1))} for year in years],
        "today": timeline.position(as_of),
        "warning_width": round(timeline.position(warning_end) - timeline.position(as_of), 4),
        "warning_days": WARNING_DAYS,
    }
