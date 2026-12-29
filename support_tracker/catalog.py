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
DEBIAN_POLICY = "https://www.debian.org/releases/"
DOTNET_POLICY = "https://dotnet.microsoft.com/en-us/platform/support/policy/dotnet-core"
RUBY_POLICY = "https://www.ruby-lang.org/en/downloads/branches/"
KUBERNETES_POLICY = "https://kubernetes.io/releases/"
DEBIAN_LTS = "https://wiki.debian.org/LTS"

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
            "26.04": OfficialRelease(
                SupportWindow("2031-05", "month", UBUNTU_POLICY),
                SupportWindow("2036-05", "month", UBUNTU_ESM),
                released_on="2026-04-23",
            ),
            "24.04": OfficialRelease(
                SupportWindow("2029-05", "month", UBUNTU_POLICY),
                SupportWindow("2034-05", "month", UBUNTU_ESM),
                released_on="2024-04-25",
            ),
            "20.04": OfficialRelease(
                SupportWindow("2025-05", "month", UBUNTU_POLICY),
                SupportWindow("2030-05", "month", UBUNTU_ESM),
                released_on="2020-04-23",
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
            "3.15": OfficialRelease(
                SupportWindow("2031-10", "month", PYTHON_POLICY),
                released_on="2026-10-09",
            ),
            "3.14": OfficialRelease(
                SupportWindow("2030-10", "month", PYTHON_POLICY),
                released_on="2025-10-07",
            ),
            "3.13": OfficialRelease(
                SupportWindow("2029-10", "month", PYTHON_POLICY),
                released_on="2024-10-07",
            ),
            "3.12": OfficialRelease(
                SupportWindow("2028-10", "month", PYTHON_POLICY),
                released_on="2023-10-02",
            ),
            "3.10": OfficialRelease(
                SupportWindow("2026-10-01", "day", PYTHON_POLICY),
                released_on="2021-10-04",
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
            "14": OfficialRelease(
                SupportWindow("2026-11-12", "day", POSTGRESQL_POLICY),
                released_on="2021-09-30",
            ),
            "16": OfficialRelease(
                SupportWindow("2028-11-09", "day", POSTGRESQL_POLICY),
                released_on="2023-09-14",
            ),
            "17": OfficialRelease(
                SupportWindow("2029-11-08", "day", POSTGRESQL_POLICY),
                released_on="2024-09-26",
            ),
            "18": OfficialRelease(
                SupportWindow("2030-11-14", "day", POSTGRESQL_POLICY),
                released_on="2025-09-25",
            ),
            "19": OfficialRelease(
                SupportWindow("2031-11-19", "day", POSTGRESQL_POLICY),
                released_on="2026-11-19",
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
            "20": OfficialRelease(
                SupportWindow("2026-04-30", "day", NODE_POLICY),
                released_on="2023-04-18",
                active=SupportWindow("2024-10-21", "day", NODE_POLICY),
            ),
            "26": OfficialRelease(
                SupportWindow("2029-04-30", "day", NODE_POLICY),
                released_on="2026-05-05",
                active=SupportWindow("2027-10-19", "day", NODE_POLICY),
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
            "8.6": OfficialRelease(
                SupportWindow("2030-12-31", "day", PHP_POLICY),
                released_on="2026-11-19",
                active=SupportWindow("2028-12-31", "day", PHP_POLICY),
            ),
            "8.3": OfficialRelease(
                SupportWindow("2027-12-31", "day", PHP_POLICY),
                released_on="2023-11-23",
                active=SupportWindow("2025-12-31", "day", PHP_POLICY),
            ),
            "8.2": OfficialRelease(
                SupportWindow("2026-12-31", "day", PHP_POLICY),
                released_on="2022-12-08",
                active=SupportWindow("2024-12-31", "day", PHP_POLICY),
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
            "6.1": OfficialRelease(
                SupportWindow("2027-12", "month", DJANGO_POLICY),
                released_on="2026-08-05",
            ),
            "4.2": OfficialRelease(
                SupportWindow("2026-04-07", "day", DJANGO_POLICY),
                released_on="2023-04-03",
                active=SupportWindow("2023-12-04", "day", DJANGO_POLICY),
            ),
        },
        upgrade_url="https://docs.djangoproject.com/en/stable/howto/upgrade-version/",
    ),
    "debian": Product(
        "Debian",
        DEBIAN_POLICY,
        {
            "13": OfficialRelease(
                SupportWindow("2028-08-09", "day", DEBIAN_POLICY),
                SupportWindow("2030-06-30", "day", DEBIAN_LTS),
                released_on="2025-08-09",
            ),
            "12": OfficialRelease(
                SupportWindow("2026-07-11", "day", DEBIAN_POLICY),
                SupportWindow("2028-06-30", "day", DEBIAN_LTS),
                released_on="2023-06-10",
            ),
            "11": OfficialRelease(
                SupportWindow("2024-08-14", "day", DEBIAN_POLICY),
                SupportWindow("2026-08-31", "day", DEBIAN_LTS),
                released_on="2021-08-14",
            ),
        },
        upgrade_url="https://www.debian.org/releases/stable/releasenotes",
    ),
    "dotnet": Product(
        ".NET",
        DOTNET_POLICY,
        {
            "10": OfficialRelease(
                SupportWindow("2028-11-14", "day", DOTNET_POLICY),
                released_on="2025-11-11",
            ),
            "11": OfficialRelease(
                SupportWindow("2028-11-14", "day", DOTNET_POLICY),
                released_on="2026-11-10",
            ),
            "9": OfficialRelease(
                SupportWindow("2026-11-10", "day", DOTNET_POLICY),
                released_on="2024-11-12",
            ),
            "8": OfficialRelease(
                SupportWindow("2026-11-10", "day", DOTNET_POLICY),
                released_on="2023-11-14",
            ),
        },
        upgrade_url="https://learn.microsoft.com/en-us/dotnet/core/porting/",
    ),
    "ruby": Product(
        "Ruby",
        RUBY_POLICY,
        {
            "4.1": OfficialRelease(
                None,
                released_on="2026-12-25",
            ),
            "4.0": OfficialRelease(
                None,
                released_on="2025-12-25",
            ),
            "3.4": OfficialRelease(
                None,
                released_on="2024-12-25",
            ),
            "3.3": OfficialRelease(
                None,
                released_on="2023-12-25",
            ),
            "3.2": OfficialRelease(
                SupportWindow("2026-04-01", "day", RUBY_POLICY),
                released_on="2022-12-25",
            ),
        },
        upgrade_url="https://www.ruby-lang.org/en/downloads/releases/",
    ),
    "kubernetes": Product(
        "Kubernetes",
        KUBERNETES_POLICY,
        {
            "1.38": OfficialRelease(
                SupportWindow("2028-02-28", "day", KUBERNETES_POLICY),
                released_on="2026-12-16",
            ),
            "1.37": OfficialRelease(
                SupportWindow("2027-10-28", "day", KUBERNETES_POLICY),
                released_on="2026-08-26",
            ),
            "1.36": OfficialRelease(
                SupportWindow("2027-06-28", "day", KUBERNETES_POLICY),
                released_on="2026-04-22",
            ),
            "1.35": OfficialRelease(
                SupportWindow("2027-02-28", "day", KUBERNETES_POLICY),
                released_on="2025-12-17",
            ),
            "1.34": OfficialRelease(
                SupportWindow("2026-10-27", "day", KUBERNETES_POLICY),
                released_on="2025-08-27",
            ),
        },
        upgrade_url="https://kubernetes.io/releases/version-skew-policy/",
    ),
}
