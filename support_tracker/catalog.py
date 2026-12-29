from dataclasses import dataclass


@dataclass(frozen=True)
class SupportWindow:
    ends_on: str
    precision: str
    source_url: str


@dataclass(frozen=True)
class OfficialRelease:
    standard: SupportWindow | None
    extended: SupportWindow | None = None
    released_on: str | None = None
    active: SupportWindow | None = None


@dataclass(frozen=True)
class Product:
    name: str
    source_url: str
    releases: dict[str, OfficialRelease]
    upgrade_url: str | None = None

    @property
    def default_cycle(self) -> str:
        return next(iter(self.releases))


UBUNTU_POLICY = "https://ubuntu.com/about/release-cycle"
UBUNTU_ESM = "https://ubuntu.com/security/esm"
PYTHON_POLICY = "https://devguide.python.org/versions/"
PYTHON_311_SCHEDULE = "https://peps.python.org/pep-0664/"
POSTGRESQL_POLICY = "https://www.postgresql.org/support/versioning/"
NODE_POLICY = "https://github.com/nodejs/Release/blob/main/schedule.json"
PHP_POLICY = "https://www.php.net/supported-versions.php"
DJANGO_POLICY = "https://www.djangoproject.com/download/#supported-versions"

# The existing monitoring probes require exactly these three snapshot keys.
CORE_PRODUCTS = ("ubuntu", "python", "postgresql")

# Keep the reviewed date precision from official policies. The feed supplies
# available cycles and recorded source dates, which can differ from these dates.
PRODUCTS = {
    "ubuntu": Product(
        "Ubuntu",
        UBUNTU_POLICY,
        {
            "22.04": OfficialRelease(
                SupportWindow("2027-05", "month", UBUNTU_POLICY),
                SupportWindow("2032-05", "month", UBUNTU_ESM),
                released_on="2022-04-21",
            ),
        },
        upgrade_url="https://ubuntu.com/server/docs/how-to/software/upgrade-your-release/",
    ),
    "python": Product(
        "Python",
        PYTHON_POLICY,
        {
            "3.11": OfficialRelease(
                SupportWindow("2027-10", "month", PYTHON_POLICY),
                released_on="2022-10-24",
                active=SupportWindow("2024-04-02", "day", PYTHON_311_SCHEDULE),
            ),
        },
        upgrade_url="https://docs.python.org/3/whatsnew/index.html",
    ),
    "postgresql": Product(
        "PostgreSQL",
        POSTGRESQL_POLICY,
        {
            "15": OfficialRelease(
                SupportWindow("2027-11-11", "day", POSTGRESQL_POLICY),
                released_on="2022-10-13",
            ),
        },
        upgrade_url="https://www.postgresql.org/docs/current/upgrading.html",
    ),
    "nodejs": Product(
        "Node.js",
        NODE_POLICY,
        {
            "22": OfficialRelease(
                SupportWindow("2027-04-30", "day", NODE_POLICY),
                released_on="2024-04-24",
                active=SupportWindow("2025-10-20", "day", NODE_POLICY),
            ),
            "24": OfficialRelease(
                SupportWindow("2028-04-30", "day", NODE_POLICY),
                released_on="2025-05-06",
                active=SupportWindow("2026-10-19", "day", NODE_POLICY),
            ),
        },
        upgrade_url="https://nodejs.org/en/about/previous-releases",
    ),
    "php": Product(
        "PHP",
        PHP_POLICY,
        {
            "8.4": OfficialRelease(
                SupportWindow("2028-12-31", "day", PHP_POLICY),
                released_on="2024-11-21",
                active=SupportWindow("2026-12-31", "day", PHP_POLICY),
            ),
            "8.5": OfficialRelease(
                SupportWindow("2029-12-31", "day", PHP_POLICY),
                released_on="2025-11-20",
                active=SupportWindow("2027-12-31", "day", PHP_POLICY),
            ),
        },
        upgrade_url="https://www.php.net/manual/en/appendices.php",
    ),
    "django": Product(
        "Django",
        DJANGO_POLICY,
        {
            "5.2": OfficialRelease(
                SupportWindow("2028-04", "month", DJANGO_POLICY),
                released_on="2025-04-02",
                active=SupportWindow("2025-12-03", "day", DJANGO_POLICY),
            ),
            "6.0": OfficialRelease(
                SupportWindow("2027-04", "month", DJANGO_POLICY),
                released_on="2025-12-03",
                active=SupportWindow("2026-08-04", "day", DJANGO_POLICY),
            ),
        },
        upgrade_url="https://docs.djangoproject.com/en/stable/howto/upgrade-version/",
    ),
}
