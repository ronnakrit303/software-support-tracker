import subprocess
import sys
from pathlib import Path

from ops.dast.zap_baseline import ROUTES, TARGET, passive_plan


def test_zap_plan_sends_only_fixed_get_requests_with_passive_jobs():
    plan = passive_plan()
    assert TARGET == "http://127.0.0.1:8000"
    assert plan["env"]["contexts"][0]["urls"] == [TARGET]
    assert [job["type"] for job in plan["jobs"]] == [
        "passiveScan-config", "requestor", "passiveScan-wait", "report",
    ]
    assert plan["jobs"][0]["parameters"]["scanOnlyInScope"]
    requests = plan["jobs"][1]["requests"]
    assert len(requests) == len(ROUTES)
    assert all(request["method"] == "GET" and request["responseCode"] == 200 for request in requests)
    assert {request["url"] for request in requests} == {TARGET + route for route in ROUTES}


def test_zap_runner_rejects_target_override_before_using_docker():
    runner = Path(__file__).resolve().parents[1] / "ops" / "dast" / "zap_baseline.py"
    result = subprocess.run(
        [sys.executable, str(runner), "--image", "sha256:" + "a" * 64,
         "--target", "https://example.invalid/"], capture_output=True, text=True, check=False,
    )
    assert result.returncode == 2
    assert "unrecognized arguments: --target" in result.stderr
