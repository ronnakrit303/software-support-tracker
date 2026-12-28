# Monitoring and Alerting

Status: ซ้อม Staging และตรวจรับครบทั้ง 4 เกณฑ์ / [[Task and Progress]]
Created: 2026-12-28
Approval: เจ้าของอนุมัติรอบซ้อม Staging งบ Monitoring ส่วนเพิ่มไม่เกิน US$1 ก่อนเครดิต ติดตามใน [Issue #31](https://github.com/ronnakrit303/software-support-tracker/issues/31)

## Summary

แยกการเตือนสามกรณี เว็บตอบไม่ได้ ข้อมูล Lifecycle เก่าหรือขาด และระบบตรวจหยุดส่งผล เสนอใช้ EventBridge Scheduler, Python Lambda, CloudWatch และ SNS บน AWS Thailand (`ap-southeast-7`) ในรอบซ้อม ใช้ทรัพยากรแยกจาก EC2 ที่ให้บริการและแจ้งเตือนทางอีเมล พักการเก็บผลผู้ใช้จริงของ [Issue #8](https://github.com/ronnakrit303/software-support-tracker/issues/8) ในรอบนี้

## Architecture

```mermaid
flowchart LR
    schedule[EventBridge Scheduler] --> probe[Python Lambda แยกจาก EC2]
    probe -->|HTTPS GET หน้าแรกและ health| staging[Caddy และเว็บ Staging]
    probe -->|Metrics และ Logs| cw[CloudWatch]
    cw -->|ALARM และ OK| sns[SNS Email]
```

- ประมาณการใช้งานต่อเนื่องที่รอบตรวจทุก 5 นาที รอบซ้อมใช้ทุก 1 นาที โดยเรียก `GET /` และ `GET /health` หน้าแรกต้องตอบ `200` และมีฟอร์มเลือกเวอร์ชัน ส่วน `/health` ต้องตอบ `200` พร้อม `database=readable` และ schema ของ Snapshot ทั้งสาม Probe เก็บข้อมูลสถานะกับเหตุผลที่ล้มเหลวใน Logs
- Lambda ใช้เครือข่ายที่ AWS จัดให้โดยไม่ผูกเข้ากับ VPC ของเว็บ ชี้ไปที่ Elastic IP เดิมพร้อม SNI `staging.sst.test` และตรวจใบรับรองด้วย Caddy Internal CA ตาม [[Staging Rehearsal]] เก็บเฉพาะ CA certificate ที่เป็นข้อมูลสาธารณะสำหรับยืนยันความเชื่อถือ แนวทางนี้ใช้ DNS และ Security Group เดิม
- ใช้ 3 Metrics แบบ Standard Resolution และมิติ `Environment` ค่าเดียวสำหรับรอบนี้ ส่งรวมใน `PutMetricData` ครั้งเดียว เก็บเหตุผล เช่น TLS error, HTTP status และชื่อผลิตภัณฑ์ที่เก่าใน CloudWatch Logs 7 วัน Logs อยู่ในขอบเขตของ probe และเว้นรายละเอียดคำขอจากผู้ใช้
- ดูค่าในหน้า Metrics และ Alarms ของ CloudWatch ก่อน Grafana Cloud Free เหมาะเมื่อต้องการ Dashboard เพิ่ม หรือ Scripted Synthetic Check จากภายนอก AWS สำหรับ Public ส่วน Staging ใช้ CA ภายใน หากเลือก Grafana ตั้งแต่รอบแรกจะต้องเตรียม Private Probe แยกและตรวจการตั้งค่า Trust Store เพิ่ม ตรวจ quota ของ Metrics และ Logs ร่วมกับจำนวน test executions ก่อนใช้จริง [Grafana Cloud Pricing](https://grafana.com/pricing/) · [Grafana Synthetic Pricing](https://grafana.com/docs/grafana-cloud/platform/pricing-and-usage/synthetic-monitoring/) · [Grafana Private Probes](https://grafana.com/docs/grafana-cloud/observe-and-act/testing/synthetic-monitoring/set-up/set-up-private-probes/)

| สัญญาณ | กติกาและการแจ้งเตือน |
| --- | --- |
| `WebAvailable` | ส่ง `0` เมื่อเชื่อมต่อไม่ได้ ตรวจ TLS ไม่ผ่าน ตอบช้า ได้สถานะผิด หรือผลตอบไม่ตรงกับแอปที่คาด แจ้งเมื่อพบ `0` สองช่วงตรวจติดกัน |
| `SnapshotsFresh` | ประเมินเฉพาะเมื่อเว็บตอบตามเงื่อนไข ส่ง `0` เมื่อ Ubuntu, Python หรือ PostgreSQL ตัวใด `stale` หรือ `unavailable` สองช่วงตรวจติดกัน กฎแอปกำหนด stale เมื่อครบ 48 ชั่วโมงจากการอัปเดตสำเร็จล่าสุด ชื่อผลิตภัณฑ์ดูได้ใน Logs |
| `ProbeCompleted` | ส่ง `1` ทุกครั้งที่ Probe ประเมินและส่งผลได้ รวมครั้งที่ตรวจพบเว็บล่ม เตือนแยกเมื่อผลตรวจหายสามช่วง ใช้ `missing` สำหรับสอง Alarm แรกและ `breaching` สำหรับ Alarm นี้เพื่อแยกประเภทเหตุ |

## ค่าใช้จ่ายโดยประมาณ

ใช้เรต AWS Thailand สำหรับบริการส่วนเพิ่ม คิดเดือนละ 30 วันต่อหนึ่ง Environment ตรวจทุก 5 นาทีได้ 8,640 ครั้ง ใช้ Lambda x86 ที่ 128 MB ตีกรอบเวลาสูงสุด 10 วินาทีต่อรอบ คิดก่อนหักโควตาฟรีของ Lambda และ CloudWatch หรือเครดิต และก่อนภาษี แยกค่า EC2, EBS และ S3 เดิมออกจากงบ Monitoring

| รายการ | ประมาณต่อเดือน |
| --- | --- |
| 3 CloudWatch custom metrics ที่ $0.30 และ 3 standard alarms ที่ $0.10 | **US$1.20** |
| CloudWatch API 8,640 ครั้งที่ $0.01 ต่อ 1,000 และ Logs ประมาณไม่เกิน 2 KB ต่อรอบ | **ประมาณ US$0.10** |
| Lambda x86 สูงสุด 10,800 GB-วินาทีที่ $0.000015 และ 8,640 คำขอที่ $0.18 ต่อหนึ่งล้าน | **ประมาณ US$0.16** |
| EventBridge Scheduler และ SNS Email | **US$0 ในโควตา** สมมติว่า Scheduler ยังอยู่ในโควตาฟรีรวม 14 ล้านครั้งต่อเดือน และ SNS อยู่ในโควตาคำขอกับอีเมล 1,000 ฉบับต่อเดือน |

- **รวมประมาณ US$1.50 ต่อเดือนต่อ Environment** หากเปิด Staging และ Public แยกกันทั้งเดือน ประมาณ US$3 ต่อเดือนก่อนโควตาฟรีและเครดิต
- **รอบซ้อม Staging สูงสุด 48 ชั่วโมง ประมาณ US$0.10–0.15** ตามการคิดค่าบริการตามชั่วโมงและรอบตรวจจริง รวมเผื่อการย่นช่วงตรวจเป็น 1 นาทีสูงสุด 2 ชั่วโมงแล้ว เสนอกรอบอนุมัติ **US$1 สำหรับค่า Monitoring ส่วนเพิ่มรอบซ้อม** กรอบนี้ใช้ตัดสินใจก่อนสร้างและตรวจหลังรื้อถอน
- **Grafana Cloud Free สำหรับ Public ประมาณ US$0 ในโควตา** Scripted API check หนึ่งรายการจากหนึ่งจุดทุก 5 นาที ใช้ 8,640 executions ต่อเดือนเมื่อแต่ละครั้งใช้ไม่เกิน 1 นาที เทียบกับโควตา 100,000 API executions และตรวจโควตา Metrics กับ Logs ของบัญชี ก่อนเลือกใช้ Private Probe ให้คิดโฮสต์ที่ต้องรัน Probe แยกต่างหาก

เรตภูมิภาคตรวจวันที่ 28 ธันวาคม 2026 จาก [CloudWatch Thailand Price List](https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonCloudWatch/current/ap-southeast-7/index.json), [Lambda Thailand Price List](https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AWSLambda/current/ap-southeast-7/index.json), [CloudWatch Pricing](https://aws.amazon.com/cloudwatch/pricing/), [EventBridge Scheduler](https://aws.amazon.com/eventbridge/scheduler/) และ [SNS Thailand Price List](https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonSNS/current/ap-southeast-7/index.json)

## ขอบเขตที่เจ้าของอนุมัติ

- ขอบเขตที่เจ้าของกำหนดคือดูแผนและราคาก่อน จากนั้นค่อยซ้อม Staging และพักการเก็บยอดผู้ใช้
- ใช้ SNS Email ผู้รับหนึ่งราย เจ้าของยืนยัน Subscription แล้ว ตรวจ AWS Free account plan ว่ายัง Active ก่อนเริ่มซ้อม

## File And Code References

- [support_tracker/web.py](../../support_tracker/web.py) มี `/health` แบบอ่านอย่างเดียวและคืน Snapshot รายผลิตภัณฑ์ ส่วน `/compare` เป็นเส้นทางที่นับยอดในเงื่อนไขของ Public
- [support_tracker/lifecycle.py](../../support_tracker/lifecycle.py) และ [support_tracker/storage.py](../../support_tracker/storage.py) กำหนดและประเมิน `STALE_AFTER` ที่ 48 ชั่วโมง
- [ops/staging/bootstrap.sh](../../ops/staging/bootstrap.sh) กำหนด Caddy Internal CA และ systemd timer ของ Updater ดูการตรวจ TLS ที่ [ci/staging/rehearse.py](../../ci/staging/rehearse.py)
- [infra/monitoring/main.tf](../../infra/monitoring/main.tf) กำหนด Schedule, Probe, Alarms และ policy ของ SNS Topic ใช้ Terraform State แยก จำกัด Lambda IAM ให้เขียนได้เฉพาะ Log Group และ Metrics namespace ของงานนี้ และจำกัด Scheduler ให้เรียกได้เฉพาะ Lambda ของ Staging
- [ops/monitoring/probe.py](../../ops/monitoring/probe.py) ตรวจ HTTPS กับ CA จริงและเผยแพร่ Metrics ทดสอบด้วย [tests/test_monitoring_probe.py](../../tests/test_monitoring_probe.py)
- [ci/staging/monitoring_rehearse.py](../../ci/staging/monitoring_rehearse.py) รันเหตุ `outage` และ `stale` ด้วย SSM Script [ops/monitoring/staging_drill.sh](../../ops/monitoring/staging_drill.sh) และบันทึกเวลาแต่ละขั้น

## Plan Todos

- [x] ยืนยันแผนและกรอบงบรอบซ้อม เปิด Issue พร้อมเกณฑ์ตรวจรับและอ้างแผนนี้
- [x] ทำ Python Probe และ Regression Tests พร้อม Terraform แยกชุดสำหรับ Staging
- [x] ตรวจ Terraform Plan เพื่อยืนยันว่ามีเฉพาะทรัพยากร Monitoring แล้วเปิด Schedule และยืนยัน SNS Email ตามรอบที่อนุมัติ
- [x] เก็บเวลาที่อีเมลของเหตุเว็บล่มและ Snapshot เก่าถึงกล่องผู้รับ เทียบกับเวลาที่ CloudWatch บันทึกว่าส่งให้ SNS สำเร็จ
- [x] คืน Staging ตามเดิม เก็บหลักฐาน และถอดทรัพยากร Monitoring รอบซ้อม

## Grill-Me Outcome

- Transcript: รอบนี้ใช้เงื่อนไขที่เจ้าของระบุและหลักฐานใน Repo เพื่อปิดคำถามออกแบบที่ตัดสินได้
- Outcome: เลือก AWS สำหรับรอบซ้อมและประเมิน Grafana เป็นส่วนแสดงผลหรือจุดตรวจภายนอก AWS ในระยะ Public
- Summary: แยก Probe จาก Host ที่ตรวจ แยกเว็บล่มออกจากข้อมูลเก่าและ Probe หยุด ตรวจ TLS กับ CA จริง และใช้ฐานข้อมูลทดสอบในกรณีจำลองข้อมูลเก่า

## Build From Plan

- Ready to build: อนุมัติการซ้อม Staging และงบส่วนเพิ่มแล้ว
- Selected todos: Probe, Alarm, Email และการตรวจรับบน Staging สำหรับรอบแรก
- Execution notes: ใช้ Resource และ Log Group ของ Monitoring แยก Terraform State ของเว็บ ส่งเฉพาะ `GET /` และ `GET /health` งดการเก็บและสรุปยอดผู้ใช้ รออนุมัติแยกก่อนเปลี่ยนการเฝ้าระวังของ Public

## Validation

| กรณีซ้อม | เกณฑ์ผ่าน |
| --- | --- |
| ปกติ | `/` และ `/health` ผ่าน TLS, Snapshot ทั้งสาม fresh, Probe ส่งผลได้ และ Alarm อยู่ `OK` หลังรอบตั้งต้น |
| เว็บล่ม | หยุดเฉพาะ Staging web ชั่วคราวในช่วงซ้อมที่กำหนด ให้ Probe ได้ข้อผิดพลาดต่อเนื่องจน Alarm เว็บขึ้นและส่งอีเมล แล้วคืน Staging web และเห็น Recovery |
| Snapshot เก่าหรือไม่มี | สลับเฉพาะ Staging ไปใช้ SQLite Fixture แยกที่มี Snapshot อายุ 48 ชั่วโมงหรือ `unavailable` ขณะ `/health` ยังตอบ `200` เตือนสถานะข้อมูลพร้อมระบุผลิตภัณฑ์จาก Logs, Web Alarm คง `OK` คืนค่าที่ตรวจไว้หลังทดสอบ |
| Probe หยุด | ปิดเฉพาะ Schedule ของงานซ้อมชั่วคราวแล้วเปิดกลับ ตรวจว่ามี Alarm ขาดผลตรวจโดยไม่สรุปว่าเว็บล่ม |
| เวลาและการปิดงาน | วัดเวลาจากเริ่มเหตุถึง Alarm และอีเมล แล้ววัดเวลาจากกู้คืนถึง `OK` ตั้งเป้าทดสอบ 4 นาทีสำหรับเหตุที่ต้องรอ 2 รอบเมื่อใช้ช่วงตรวจ 1 นาที บันทึกเวลาจริงรวมความหน่วง ตรวจว่า Staging กลับไปใช้ DB เดิม แล้วปิด Schedule และถอดทรัพยากร Monitoring ของรอบซ้อมหลังเก็บหลักฐาน |

ใช้ `pytest` สำหรับ Probe และ `terraform fmt -check`, `terraform validate`, Terraform Plan สำหรับชุด Monitoring ก่อนเริ่มซ้อม [CloudWatch missing data](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/alarms-and-missing-data.html) · [Lambda with EventBridge Scheduler](https://docs.aws.amazon.com/lambda/latest/dg/with-eventbridge-scheduler.html)

## ผลซ้อม 28 ธันวาคม 2026 เวลาไทย

ตรวจ HTTPS จาก Lambda ด้วย Caddy Internal CA ของ Staging และเห็นผลจาก EventBridge Scheduler รอบจริง Alarm ทั้งสามขึ้น `OK` ก่อนจำลองเหตุ แต่ละเหตุทำให้เฉพาะ Alarm ที่เกี่ยวข้องขึ้น `ALARM` ส่วนการตรวจ Public `/health` ก่อนและหลังแต่ละเหตุผ่านด้วย HTTP `200`

| เหตุ | เริ่มเหตุ | CloudWatch ส่งต่อให้ SNS | เริ่มเหตุ → Healthy | สั่งกู้ → Healthy | Healthy → Alarm `OK` |
| --- | --- | --- | --- | --- | --- |
| หยุด Staging web และพบ HTTP `502` | 03:41:16 | 03:44:18.926 (+3 นาที 2.926 วินาที) | 3 นาที 11 วินาที | 8.850 วินาที | 1 นาที 51.892 วินาที |
| ตั้ง Snapshot ของ Python ให้เก่า 49 ชั่วโมงใน SQLite สำเนา ขณะที่ `/health` ตอบ `200` และอีกสองตัวยัง `fresh` | 03:46:35 | 03:49:19.985 (+2 นาที 44.985 วินาที) | 2 นาที 55 วินาที | 9.062 วินาที | 1 นาที 49.950 วินาที |

- เวลาเริ่มเหตุคือเวลาที่ SSM ยืนยันว่าหยุดเว็บหรือสลับไปใช้ SQLite จำลองได้แล้ว วัด Healthy จากการกลับมาใช้ SQLite เดิมและผ่าน Health Check ของ Staging
- เวลา SNS มาจาก `Successfully executed action` ใน CloudWatch Alarm History กรณีเว็บล่มเปลี่ยนเป็น `ALARM` เวลา 03:44:18.892 และกลับ `OK` เวลา 03:46:18.892 ส่วน Snapshot เก่าเป็น `ALARM` เวลา 03:49:19.950 และกลับ `OK` เวลา 03:51:19.950
- เมื่อ Schedule สิ้นสุดตามเวลา `05:11:29` CloudWatch บันทึกการส่ง `probe-silent` ให้ SNS เวลา `05:20:33.578` รอบนี้เก็บหลักฐานช่วงที่ Probe หยุดหลังหมดเวลา Schedule ส่วนการเปิด Schedule กลับเพื่อดู Watchdog คืน `OK` ยังไม่ได้ซ้อม
- Terraform Plan เพิ่มเฉพาะทรัพยากร Monitoring 13 รายการ Destroy Apply ถอดครบ 13 รายการ ตรวจแล้วว่า State ว่างและ SNS Topic แยกถูกลบ ตรวจ AWS API แล้วไม่พบ Alarm, Log Group, Scheduler, IAM Roles และ Lambda ของรอบซ้อม ตรวจ SQLite เดิมของ Staging แล้ว และยืนยันว่าไฟล์ทดสอบกับ Restore Timer ถูกเก็บออก ไม่มีคำขอ `/compare` หรือการอ่านยอดผู้ใช้ในรอบนี้
- รอบตรวจหยุดตามเวลาที่ตั้งไว้และถอดชุดทดลองเช้าวันเดียวกัน การประเมินค่า Monitoring อยู่ในกรอบ US$1 จากระยะเวลาที่ใช้งานจริง ตัวเลขนี้เป็นประมาณการก่อนเครดิต ยังไม่ได้ตรวจยอดค่าบริการสรุปจาก AWS
- Ruff และ pytest ผ่าน 56 กรณี `terraform fmt -check` และ `terraform validate` ใน `infra/monitoring/` ผ่าน ตรวจผลสดของแต่ละเหตุจาก JSON ใน `data/monitoring-rehearsal/` และ CloudWatch Alarm History ระหว่างซ้อม

### เวลาที่ Gmail แสดง

ผู้รับยืนยันเวลาไทยห้ารายการระดับนาที เทียบลำดับและนาทีที่ตรงกันกับ CloudWatch Alarm History เพื่อระบุเหตุและสถานะของแต่ละฉบับ

| Alarm | สถานะ | Gmail |
| --- | --- | --- |
| `web-down` | `ALARM` | 03:44 |
| `web-down` | `OK` | 03:46 |
| `snapshots-stale` | `ALARM` | 03:49 |
| `snapshots-stale` | `OK` | 03:51 |
| `probe-silent` | `ALARM` | 05:20 |

อีเมล `ALARM` ทั้งสองเหตุหลักแสดงเวลาในนาทีเดียวกับที่ CloudWatch ส่งให้ SNS และมาถึงภายใน 4 นาทีจากเวลาเริ่มเหตุ เมื่อใช้เวลาต้นนาทีถัดไปเป็นขอบบน เว็บล่มใช้เวลาน้อยกว่า 3 นาที 44 วินาที และ Snapshot เก่าใช้เวลาน้อยกว่า 3 นาที 25 วินาที เวลาใน Gmail ที่ผู้รับแจ้งมีความละเอียดระดับนาที จึงระบุความหน่วงการส่งถึงกล่องเป็นจำนวนวินาทีแน่นอนไม่ได้

### ตรวจรับ Issue #31

- ตรวจการแยกสัญญาณเว็บล่ม Snapshot เก่า และ Probe หยุดจาก Terraform, Probe Tests และผลซ้อม HTTPS นอก EC2
- เทียบ `outage.json` และ `stale.json` กับเวลาจาก CloudWatch และ Gmail ตรวจว่าใช้ฐานข้อมูลแยกในกรณี Snapshot เก่า และผล Staging กลับมา Healthy ครบทั้งสองกรณี
- ตรวจเส้นทางที่ Probe เรียกมีเพียง `/` กับ `/health` และหลักฐาน Public `/health` ผ่านก่อนและหลังทั้งสองเหตุ พักเก็บยอดและให้ [Issue #8](https://github.com/ronnakrit303/software-support-tracker/issues/8) เปิดไว้
- ตรวจ `cleanup.txt` ว่าถอด 13 รายการ, Terraform State ว่าง, และมีผลตรวจ SNS Topic กับ SQLite เดิมในหลักฐานรอบซ้อม ใช้ [PR #32](https://github.com/ronnakrit303/software-support-tracker/pull/32) ตรวจผล Jenkins บน commit ที่ใช้ Merge

## Risks

- Staging และ Public อยู่บน EC2 เดียวกัน การทดสอบจึงจำกัดที่ Container หรือ Compose project ของ Staging และอ่าน Health ของ Public ก่อนกับหลัง งดการหยุด EC2 และ Caddy ร่วม
- การเฝ้าระวังบน AWS Thailand แยกจาก Host แต่ยังอยู่ Region เดียวกัน การตรวจจากผู้ให้บริการอื่นช่วยเพิ่มมุมมองเมื่อซ้อมผ่านและจะเฝ้า Public ต่อ
- Alarm อาจมีความหน่วงจาก Schedule การประมวลผลและอีเมล เก็บ timestamp ของแต่ละขั้นด้วย UTC ในหลักฐาน
- ตรวจวันหมด Free account plan และสิทธิ์ใช้งานจาก Billing ก่อนใช้จริง หากแผนหมดอายุให้เจ้าของตัดสินใจเรื่องบัญชีก่อนการสร้างทรัพยากร [AWS Free account plans](https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/free-tier-plans.html)

## ขั้นตอนซ้อมซ้ำ

1. ตรวจ AWS CLI Profile กับใบรับผล Terraform ของ Staging ตาม [[Staging Rehearsal]] ตรวจ `/health` ที่ Staging และ Public ก่อนสร้างชุด Monitoring
2. สร้าง SNS Topic `sst-staging-monitoring-drill` ใน AWS Thailand และยืนยัน Subscription ในกล่องทดสอบ นำเฉพาะ Caddy CA certificate ของ Staging มาตั้งชื่อ `staging-ca.pem` แล้ว Zip ที่ Root คู่กับ `probe.py`
3. ใช้ `terraform -chdir=infra/monitoring` พร้อม State แยก ใส่ `account_id`, `target_address` ของ Staging, พาธเต็มของ `probe_archive`, `topic_arn` และ `schedule_end` ภายใน 2 ชั่วโมง ตรวจแผนก่อน Apply เก็บไฟล์ State และค่าเฉพาะบัญชีใน `data/monitoring-rehearsal/`
4. รอทั้งสาม Alarm เป็น `OK` จาก Schedule จริง แล้วรัน `python -m ci.staging.monitoring_rehearse outage` และ `python -m ci.staging.monitoring_rehearse stale` ทีละคำสั่ง Script เปิด Alarm Actions หลังตรวจ Subscription และบันทึกหลักฐาน JSON ใน `data/monitoring-rehearsal/` ใช้เวลาในกล่องจดหมายเพิ่มเพื่อวัดการส่งถึงผู้รับ
5. ตรวจว่า Staging กลับไปใช้ SQLite เดิม และ Public `/health` ตอบ `200` ตรวจ Destroy Plan ของ State นี้ก่อน Apply แล้วลบ SNS Topic ที่สร้างแยก ตรวจ State และรายการทรัพยากรตามชื่อชุดซ้อมอีกครั้ง
