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
}
