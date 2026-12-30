# Incident report — Public probe misclassified the redesigned homepage

30 December 2026 · Fix verified on Staging and deployed to Public on 31 December. [Issue #38](https://github.com/ronnakrit303/software-support-tracker/issues/38)

## Detection and impact

At 16:31 ICT, CloudWatch changed the Public `web-down` alarm from `OK` to `ALARM` after two failed availability samples. Lambda logs recorded `WebAvailable=0` and `ProbeCompleted=1`. The early exit omitted freshness data, and the `snapshots-stale` alarm moved to `INSUFFICIENT_DATA`. During investigation, Public `/health` returned HTTP 200 and reported fresh snapshots for Ubuntu, Python and PostgreSQL. Comparison counting remained paused.

## Root cause and correction

The redesigned UI moved the comparison form (`id="stack"`) from `/` to `/catalog`. The probe required that marker on the homepage and classified the missing form as an outage before reaching `/health`. The corrected probe checks HTTPS GET `/`, verifies the form on `/catalog`, then validates `/health` and the three snapshot states. Failure logs include the failing path and exception type. Regression tests exercise the real redesigned routes and assert the exact request sequence.

## Staging evidence

On 31 December at 03:49–03:52 ICT, the old probe reported an outage against healthy Staging even though all three routes returned HTTP 200. The corrected probe produced these results during a controlled outage and a rehearsal using a SQLite copy with a stale Python snapshot.

| Staging scenario | WebAvailable | SnapshotsFresh | ProbeCompleted |
| --- | --- | --- | --- |
| Healthy, old probe | 0 | Omitted | 1 |
| Healthy, corrected probe | 1 | 1 | 1 |
| Web stopped | 0 | Omitted | 1 |
| Web restored | 1 | 1 | 1 |
| Python snapshot stale | 1 | 0 | 1 |
| Original database restored | 1 | 1 | 1 |

The rehearsal captured metric batches locally. Staging recovered with its original image, SQLite contents and proxy configuration. Public answered health checks during both drills, and the comparison counter file hash stayed unchanged. Evidence is in `data/issue-38-probe-evidence/`. Pytest passed 87 tests.

## Follow-up

The original pilot stopped on schedule. After deploying the corrected ZIP from `f143e2b`, three manual Lambda invocations recorded nine healthy datapoints. All three alarms were `OK` at 04:36:10 ICT, with alarm actions disabled. The schedule remains expired. See [[Public Monitoring Plan]] for shutdown and rollout evidence. Include the probe route contract in future UI release reviews.
