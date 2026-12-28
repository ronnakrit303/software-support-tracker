"""Scan checked-out Python source and archive finding metadata only."""

import json
import shutil
import subprocess
import sys
import tempfile
from importlib.metadata import version
from pathlib import Path

SCOPE = ("support_tracker", "ci", "ops")
REPORT = Path("bandit-report.json")


def scan(paths):
    completed = subprocess.run(
        [sys.executable, "-I", "-m", "bandit", "--quiet", "--format", "json",
         "--ignore-nosec", "--exit-zero", *paths],
        capture_output=True, encoding="utf-8", check=True, timeout=90,
    )
    raw = json.loads(completed.stdout)
    if raw["errors"] or not raw["metrics"]["_totals"]["loc"]:
        raise ValueError("Bandit did not complete a scan of the selected Python source")
    return [
        {
            "rule": result["test_id"],
            "title": result["test_name"],
            "file": Path(result["filename"]).as_posix(),
            "line": result["line_number"],
            "severity": result["issue_severity"],
            "confidence": result["issue_confidence"],
            "remediation_guide": result["more_info"],
        }
        for result in raw["results"]
    ]


def verify_fixture():
    with tempfile.TemporaryDirectory() as folder:
        fixture = Path(folder) / "fixture.py"
        shutil.copyfile(Path(__file__).with_name("bandit-fixture.py.txt"), fixture)
        rules = [finding["rule"] for finding in scan([str(fixture)])]
    if rules != ["B101"]:
        raise ValueError("Bandit did not report exactly the expected B101 fixture finding")
    return rules


def main():
    try:
        sources = []
        for name in SCOPE:
            directory = Path(name)
            if directory.is_symlink() or not directory.is_dir():
                raise ValueError("A configured Bandit target is missing or is a symlink")
            sources.extend(path.as_posix() for path in directory.rglob("*.py")
                           if not path.is_symlink() and path.is_file())
        if not sources:
            raise ValueError("No Python source was selected")
        fixture_rules = verify_fixture()
        findings = scan(sorted(sources))
        report = {
            "scanner": "Bandit",
            "version": version("bandit"),
            "mode": "report-only",
            "scope": SCOPE,
            "scanned_files": len(sources),
            "fixture_rules": fixture_rules,
            "findings": findings,
        }
        with REPORT.open("x", encoding="utf-8") as stream:
            json.dump(report, stream, indent=2)
            stream.write("\n")
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError):
        # Scanner output and error details may include source or secret literals.
        print("Bandit could not complete the scan and fixture verification.", file=sys.stderr)
        return 1
    print(f"Bandit report only: {len(findings)} source findings; fixture B101 verified.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
