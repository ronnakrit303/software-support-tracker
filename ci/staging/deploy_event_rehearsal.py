"""Test a Staging deploy alert with EventBridge's matcher and a local alert sink."""

import json
import os
from uuid import UUID

from ci.staging.rehearse import PROFILE, run

FIXTURE_ACCOUNT = "111111111111"
REGION = "ap-southeast-7"
DEPLOY_ROLE = "sst-staging-deploy"
DENIALS = ("AccessDenied", "AccessDeniedException")


def pattern(account):
    return {
        "source": ["aws.ssm"],
        "detail-type": ["AWS API Call via CloudTrail"],
        "account": [account],
        "region": [REGION],
        "detail": {
            "eventSource": ["ssm.amazonaws.com"],
            "eventName": ["SendCommand"],
            "errorCode": list(DENIALS),
            "userIdentity": {
                "type": ["AssumedRole"],
                "sessionContext": {
                    "sessionIssuer": {"arn": [f"arn:aws:iam::{account}:role/{DEPLOY_ROLE}"]},
                },
            },
        },
    }


def fixture(index, *, error="AccessDenied", role=DEPLOY_ROLE, region=REGION, action="SendCommand"):
    detail = {
        "eventSource": "ssm.amazonaws.com",
        "eventName": action,
        "eventID": str(UUID(int=index)),
        "userIdentity": {
            "type": "AssumedRole",
            "sessionContext": {
                "sessionIssuer": {"arn": f"arn:aws:iam::{FIXTURE_ACCOUNT}:role/{role}"},
            },
        },
        "requestParameters": {"fixtureOnly": "omit this field from the alert"},
    }
    if error is not None:
        detail["errorCode"] = error
    return {
        "version": "0",
        "id": str(UUID(int=index + 100)),
        "source": "aws.ssm",
        "detail-type": "AWS API Call via CloudTrail",
        "account": FIXTURE_ACCOUNT,
        "region": region,
        "time": "2026-12-28T07:59:46Z",
        "resources": [],
        "detail": detail,
    }


def rehearse(match):
    cases = {
        "denied": (fixture(1), True),
        "denied_exception": (fixture(2, error="AccessDeniedException"), True),
        "successful_deploy": (fixture(3, error=None), False),
        "operator_denied": (fixture(4, role="sst-staging-operator"), False),
        "other_region": (fixture(5, region="ap-southeast-2"), False),
        "read_only_call": (fixture(6, action="GetCommandInvocation"), False),
        "throttled": (fixture(7, error="ThrottlingException"), False),
    }
    results = {}
    alerts = []
    rule = pattern(FIXTURE_ACCOUNT)
    for case, (event, expected) in cases.items():
        observed = match(rule, event)
        if observed is not expected:
            raise RuntimeError(f"{case}: expected match={expected}, observed {observed}")
        results[case] = observed
        if observed:
            alerts.append({
                "case": case,
                "signal": "staging-deploy-send-command-denied",
                "event_id": event["detail"]["eventID"],
                "owner": "staging-deploy-operator",
            })
    return {"delivery": "local-simulation", "results": results, "alerts": alerts}


def main():
    env = {key: value for key, value in os.environ.items() if not key.upper().startswith("AWS_")}

    def match(rule, event):
        result = run("aws", "--profile", PROFILE, "--region", REGION, "--no-cli-pager", "--output", "json",
                     "events", "test-event-pattern", "--event-pattern", json.dumps(rule),
                     "--event", json.dumps(event), env=env)
        return json.loads(result)["Result"]

    print(json.dumps(rehearse(match), indent=2))


if __name__ == "__main__":
    main()
