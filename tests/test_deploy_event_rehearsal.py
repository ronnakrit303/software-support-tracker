import json
from unittest.mock import Mock

import pytest

from ci.staging.deploy_event_rehearsal import FIXTURE_ACCOUNT, pattern, rehearse


def test_rehearsal_emits_only_allowlisted_fields_for_matched_cases():
    match = Mock(side_effect=[True, True, False, False, False, False, False])
    result = rehearse(match)

    assert sum(result["results"].values()) == 2
    assert [alert["case"] for alert in result["alerts"]] == ["denied", "denied_exception"]
    assert all(set(alert) == {"case", "signal", "event_id", "owner"} for alert in result["alerts"])
    assert "omit this field" not in json.dumps(result)
    assert all(call.args[0] == pattern(FIXTURE_ACCOUNT) for call in match.call_args_list)


def test_rehearsal_rejects_missing_or_unexpected_match():
    with pytest.raises(RuntimeError, match="denied: expected match=True"):
        rehearse(Mock(return_value=None))
