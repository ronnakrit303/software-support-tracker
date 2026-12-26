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


@dataclass(frozen=True)
class Product:
    name: str
    source_url: str
    releases: dict[str, OfficialRelease]

    @property
    def default_cycle(self) -> str:
        return next(iter(self.releases))


UBUNTU_POLICY = "https://ubuntu.com/about/release-cycle"
UBUNTU_ESM = "https://ubuntu.com/security/esm"
PYTHON_POLICY = "https://devguide.python.org/versions/"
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
            ),
        },
    ),
    "python": Product(
        "Python",
        PYTHON_POLICY,
        {"3.11": OfficialRelease(SupportWindow("2027-10", "month", PYTHON_POLICY))},
    ),
    "postgresql": Product(
        "PostgreSQL",
        POSTGRESQL_POLICY,
        {"15": OfficialRelease(SupportWindow("2027-11-11", "day", POSTGRESQL_POLICY))},
    ),
}
