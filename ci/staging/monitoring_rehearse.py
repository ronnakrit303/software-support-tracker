import argparse
import base64
import json
from datetime import UTC, datetime
from pathlib import Path
from urllib.request import urlopen

from ci.staging.rehearse import Staging, deadline_poll

ROOT = Path('data/monitoring-rehearsal')
NAME = 'sst-staging-monitoring-drill'
ALARMS = {kind: f'{NAME}-{suffix}' for kind, suffix in (
    ('outage', 'web-down'), ('stale', 'snapshots-stale'), ('silent', 'probe-silent'),
)}
PUBLIC = 'https://software-support-tracker.duckdns.org/health'
SCRIPT = '/run/sst-monitoring-drill/drill.sh'


def now():
    return datetime.now(UTC)


def timestamp(value):
    return datetime.fromisoformat(value).astimezone(UTC)


def public_healthy():
    with urlopen(PUBLIC, timeout=10) as reply:
        return reply.status == 200 and json.load(reply).get('database') == 'readable'


def alarms(stage):
    result = stage.aws('cloudwatch', 'describe-alarms', '--alarm-names', *ALARMS.values())
    return {name: next((a for a in result['MetricAlarms'] if a['AlarmName'] == alarm), {})
            for name, alarm in ALARMS.items()}


def alarm_state(stage, kind, state, since):
    result = alarms(stage)[kind]
    if result.get('StateValue') != state:
        return None
    changed = timestamp(result.get('StateTransitionedTimestamp') or result['StateUpdatedTimestamp'])
    return changed if changed >= since else None


def sns_sent(stage, kind, since, until):
    history = stage.aws('cloudwatch', 'describe-alarm-history', '--alarm-name', ALARMS[kind],
                        '--history-item-type', 'Action', '--start-date', since.isoformat(),
                        '--end-date', until.isoformat())['AlarmHistoryItems']
    return next((timestamp(item['Timestamp']) for item in history
                 if 'Successfully executed action' in item.get('HistorySummary', '')), None)


def remote(stage, action):
    out, _ = stage.command([f'bash {SCRIPT} {action}'], timeout=85)
    return timestamp(out.strip().splitlines()[-1])


def healthy(stage, ca):
    try:
        health = json.loads(stage.https(ca, '/health'))
        return health.get('database') == 'readable' and set(health['snapshots'].values()) == {'fresh'}
    except (RuntimeError, OSError, KeyError):
        return False


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('kind', choices=['outage', 'stale'])
    args = parser.parse_args()
    stage = Staging()
    vars = json.loads((ROOT / 'drill.tfvars.json').read_text())
    ca = ROOT / 'staging-ca.pem'
    if not ca.exists():
        import re

        from ci.staging.rehearse import CA
        certificate, _ = stage.command([f"cat '{CA}'"])
        ca.write_text(re.search(r'-----BEGIN CERTIFICATE-----.*?-----END CERTIFICATE-----', certificate, re.DOTALL)[0], encoding='ascii')
    assert public_healthy() and healthy(stage, ca), 'Expected both sites healthy before drilling'
    subscriptions = stage.aws('sns', 'list-subscriptions-by-topic', '--topic-arn', vars['topic_arn'])['Subscriptions']
    assert any(item['Protocol'] == 'email' and item['SubscriptionArn'].startswith('arn:') for item in subscriptions), 'SNS email remains unconfirmed'
    deadline_poll(lambda: all(m.get('StateValue') == 'OK' for m in alarms(stage).values()), 185, 'healthy monitoring baseline')
    stage.aws('cloudwatch', 'enable-alarm-actions', '--alarm-names', *ALARMS.values())
    script = base64.b64encode(Path('ops/monitoring/staging_drill.sh').read_bytes().replace(b'\r\n', b'\n')).decode()
    stage.command([f"install -d -m 0700 /run/sst-monitoring-drill; printf %s '{script}' | base64 -d > '{SCRIPT}'; chmod 0700 '{SCRIPT}'"])
    kind = args.kind
    values = {'scenario': kind}
    try:
        started = remote(stage, kind)
        values['incident_at_utc'] = started.isoformat()
        print(f'{kind} started {started.isoformat()}', flush=True)
        if kind == 'stale':
            stale = json.loads(stage.https(ca, '/health'))
            assert stale['database'] == 'readable' and stale['snapshots'] == {'ubuntu': 'fresh', 'python': 'stale', 'postgresql': 'fresh'}
            values['observed_snapshots'] = stale['snapshots']
        else:
            try:
                stage.https(ca, '/health')
            except RuntimeError as error:
                if 'HTTP 502' not in str(error) and 'HTTP 503' not in str(error):
                    raise
                values['observed_http'] = str(error).split()[-1]
            else:
                raise RuntimeError('Staging still returned HTTP 200 during outage')
        alert = deadline_poll(lambda: alarm_state(stage, kind, 'ALARM', started), 230, kind + ' alarm')
        values['alarm_at_utc'] = alert.isoformat()
        values['seconds_to_alarm'] = (alert - started).total_seconds()
        unaffected = {'outage': ('stale', 'silent'), 'stale': ('outage', 'silent')}[kind]
        states = alarms(stage)
        assert all(states[name]['StateValue'] != 'ALARM' for name in unaffected)
        print(f'{kind} ALARM {alert.isoformat()}', flush=True)
    finally:
        recovery_started = now()
        restored = remote(stage, 'cleanup')
        assert healthy(stage, ca) and public_healthy(), 'Health did not recover after cleanup'
        values['healthy_again_at_utc'] = restored.isoformat()
        (ROOT / f'{kind}.json').write_text(json.dumps(values, indent=2), encoding='utf-8')
    recovered = deadline_poll(lambda: alarm_state(stage, kind, 'OK', alert), 230, kind + ' recovery')
    sent = deadline_poll(lambda: sns_sent(stage, kind, alert, recovered), 75, 'SNS alarm action')
    values.update({'sns_action_at_utc': sent.isoformat(), 'alarm_ok_at_utc': recovered.isoformat(),
                   'seconds_to_sns_action': (sent - started).total_seconds(),
                   'seconds_to_healthy': (restored - started).total_seconds(),
                   'seconds_restore_action_to_healthy': (restored - recovery_started).total_seconds(),
                   'seconds_recovery_to_ok': (recovered - restored).total_seconds(),
                   'public_health_verified': True})
    (ROOT / f'{kind}.json').write_text(json.dumps(values, indent=2), encoding='utf-8')
    print(json.dumps(values, indent=2))


if __name__ == '__main__':
    main()
