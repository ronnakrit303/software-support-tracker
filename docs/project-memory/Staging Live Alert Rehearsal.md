# Staging deployment alert rehearsal

31 December 2026 · Asia Pacific (Thailand) · [Issue #70](https://github.com/ronnakrit303/software-support-tracker/issues/70)

## Objective and setup

Verify that a real denied Systems Manager `SendCommand` from the Staging Deploy Role reaches a test receiver. A temporary single-region CloudTrail trail logged write management events to private S3. An EventBridge rule matched the deploy role, service, action, and denial codes, then forwarded four fields to an encrypted SQS queue. The notification carried the signal name, CloudTrail event ID, event time, and error code. The preflight cost estimate was under US$0.01 before credits and taxes.

## Result

| Check | Observation |
| --- | --- |
| CloudTrail event | `AccessDenied` at 05:04:12 ICT. Redacted event reference `d6ffe600…`. |
| EventBridge to SQS | One correlated alert reached SQS at 05:04:41.622 ICT, **29.6 seconds** after the CloudTrail timestamp. |
| First receipt | SQS recorded the first read at 05:04:41.626 ICT. Timing uses AWS timestamps, with one-second precision on the CloudTrail timestamp. |
| Successful control | An authorized no-op command completed with SSM response code 0. Its recorded event did not match the same rule, and the receiver saw zero control alerts. |

## Triage and closeout

Correlated the SQS alert with CloudTrail using the event ID, then verified the caller session, API, and denial. CloudTrail omitted request parameters on the denied call. The first attempt required a change to the evidence collection, so the rerun used the known deploy session and CloudTrail event ID. The request came from the approved rehearsal and IAM rejected it, so the deploy role did not execute a command. The outcome was classified as an expected denial with no escalation.

Disabled the EventBridge rule, stopped CloudTrail logging, and removed the rule, target, trail, queue, SSM document, and temporary S3 bucket and objects. Follow-up AWS listings confirmed removal for both attempts. The Public comparison counter remained paused and its database fingerprint matched the preflight. Sanitized evidence is available in `data/staging-live-alert-70/receipt.json` and `cleanup-verification.json` in the workspace.
