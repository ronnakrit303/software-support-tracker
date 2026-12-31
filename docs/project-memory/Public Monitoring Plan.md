# Public Monitoring Plan

เจ้าของอนุมัติกรอบค่า Monitoring ส่วนเพิ่ม US$2 ต่อเดือนสำหรับ [Issue #38](https://github.com/ronnakrit303/software-support-tracker/issues/38) วันที่ 28 ธันวาคม 2026 ใช้บทเรียนจาก [[Monitoring and Alerting]] และติดตามความเสี่ยง R1 กับ R5 ใน [[Threat Model]] ผลจากบัญชีจริงอยู่ด้านล่าง รอตรวจ Plan และซ้อม Staging ก่อนเปิดแจ้งเตือน

## Baseline ของ Public

ตรวจครั้งเดียวจากนอก EC2 วันที่ 28 ธันวาคม 2026 เวลา 22:46 น. ตามเวลาไทย ใช้ชื่อ Public ตาม [[Public Launch and Measurement]] และตรวจใบรับรอง HTTPS กับชื่อโฮสต์ผ่าน trust store มาตรฐาน

| Endpoint | ผลที่ตรวจได้ |
| --- | --- |
| `GET /` | HTTP `200` ผ่าน HTTPS |
| `GET /catalog` | HTTP `200` และพบฟอร์มเปรียบเทียบ `id="stack"` |
| `GET /health` | HTTP `200`, `status=ok`, `database=readable` และ Snapshot ของทั้งสามผลิตภัณฑ์เป็น `fresh` |

การตรวจทั้งสองเส้นทางเป็นแบบอ่านอย่างเดียว เจ้าของพักการเก็บยอด [Issue #8](https://github.com/ronnakrit303/software-support-tracker/issues/8) ต่อ รอบนี้ไม่ได้เรียก `/compare` หรืออ่านตัวนับผู้ใช้

## แผนที่เสนอ

```mermaid
flowchart LR
    scheduler["EventBridge Scheduler\nทุก 5 นาที"] --> probe["Python Lambda\nแยกจาก EC2"]
    probe -->|"HTTPS GET /, /catalog, /health"| public["Public DNS → Caddy → FastAPI"]
    probe -->|"3 metrics และ log เหตุผล"| alarms["CloudWatch\n3 alarms"]
    alarms -->|"ALARM และ OK"| sns["SNS Email\nผู้รับ 1 ราย"]
```

- ใช้ AWS Thailand (`ap-southeast-7`) กับ Lambda Python 128 MB นอก VPC ของ Public ตรวจจากนอก EC2 ผ่าน DNS จริง ใช้ HTTPS และ hostname verification จาก trust store มาตรฐาน จำกัดเป้าหมายให้เป็น Public hostname ที่อนุมัติและสาม path ข้างต้น ปฏิเสธ redirect, จำกัดการอ่าน response body 64 KiB ต่อเส้นทาง และใช้ Lambda timeout 10 วินาทีรวมเวลาส่ง Metrics
- ใช้ `cron(0/5 * * * ? *)` ตาม UTC และปิด Flexible Time Window กำหนดเวลาอายุ event สั้นและปิดการ retry ทั้ง Scheduler target และ Lambda asynchronous invoke เพื่อไม่ให้การรันซ้ำทำให้ผลช่วงที่ขาดดูเหมือนปกติ ใช้เวลา scheduled slot กำกับผลเมื่อสร้าง Probe ฉบับ Public และทดสอบเหตุที่ schedule หายหรือส่งช้า [EventBridge Scheduler timing](https://docs.aws.amazon.com/scheduler/latest/UserGuide/schedule-types.html)
- ใช้ `PutMetricData` ครั้งเดียวต่อรอบ ใน namespace `SoftwareSupportTracker/PublicMonitoring` ใช้ dimension เดียว `Environment=public` Lambda เขียนได้เฉพาะ namespace และ Log Group ที่กำหนด Scheduler เรียกได้เฉพาะ Probe Lambda และ SNS อนุญาตส่งจาก Alarm ARNs ของ Public เท่านั้น
- SNS ส่ง `ALARM` กับ `OK` ให้ผู้ดูแลทางอีเมลหนึ่งรายจาก Topic สำหรับ Public ต้องยืนยัน Subscription ก่อนเปิด actions ดูกราฟและประวัติใน CloudWatch หน้า Metrics/Alarms ที่มีอยู่โดยไม่สร้าง Dashboard แบบเสียค่าใช้จ่ายในรอบแรก
- เก็บ structured logs 7 วัน จำกัดให้มีเวลา HTTP status หรือรหัสเหตุ เช่น `dns`, `tls`, `timeout`, `web-content`, `snapshot-schema` และสถานะรายผลิตภัณฑ์ ใช้เป้าหมายประมาณ 2 KiB ต่อรอบรวม runtime logs เก็บ Metrics ตาม retention ของ CloudWatch ที่ความละเอียด 1 นาที 15 วัน, 5 นาที 63 วัน, 1 ชั่วโมง 455 วัน ไม่มี IP, cookie, response body หรือ query ของผู้เข้าชมในข้อมูลที่ Probe ส่งออก [CloudWatch metrics retention](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/cloudwatch_concepts.html#Metric)

### กติกา Alarm

ใช้ Standard Resolution, period 300 วินาทีและ statistic `Minimum` เมื่อเว็บล่ม Probe ที่ยังทำงานจะส่ง WebAvailable กับ ProbeCompleted โดยไม่ส่ง SnapshotsFresh รอบนั้น

| เหตุ | Metrics | เงื่อนไขเริ่มเตือน |
| --- | --- | --- |
| เว็บล่ม | `WebAvailable` | ส่ง `0` เมื่อ DNS/TLS ล้มเหลว, timeout, HTTP ต่างจาก `200`, `/catalog` ไม่มีฟอร์ม หรือ `/health` คืน schema ผิดหรืออ่าน SQLite ไม่ได้ ส่ง `1` เมื่อผ่านทั้งสามเส้นทาง ใช้ 2 จาก 2 จุดต่ำกว่า 1 และ `treat_missing_data=missing` |
| Snapshot เก่าหรือไม่มี | `SnapshotsFresh` | เมื่อเว็บตอบครบ ส่ง `0` หากผลิตภัณฑ์ใดเป็น `stale` หรือ `unavailable` ส่ง `1` เมื่อสดครบทั้งสาม เกณฑ์แอปเริ่ม `stale` เมื่ออัปเดตสำเร็จครั้งล่าสุดผ่านไปอย่างน้อย 48 ชั่วโมง ใช้ 2 จาก 2 จุดต่ำกว่า 1 และ `treat_missing_data=missing` |
| Probe หยุดส่งผล | `ProbeCompleted` | ส่ง `1` พร้อมผลของรอบที่ประเมินและส่ง Metrics ได้ แม้รอบนั้นพบเว็บล่ม หากขาดสัญญาณใช้ 3 จาก 3 จุดต่ำกว่า 1 โดย `treat_missing_data=breaching` แยกตรวจ Scheduler, Lambda และสิทธิ์ `PutMetricData` |

ช่วงประเมินตามแผนคือ 10 นาทีสำหรับเว็บกับ Snapshot และ 15 นาทีสำหรับ Probe Silence ใช้เป็นค่าตั้งต้นสำหรับวัดในรอบทดลอง Scheduler และ CloudWatch มีช่วงประเมินและอาจอ่านจุดก่อนหน้าเพิ่ม เวลาส่ง SNS และถึงกล่องเมลให้วัดแยก ผลซ้อมหนึ่งนาทีใน Issue #31 ใช้ยืนยันเส้นทางแจ้งเตือนของ Staging เท่านั้น สำหรับเหตุที่กระทบ Region เดียวกันหรือบัญชี AWS ทั้งชุด ต้องใช้การตรวจจากผู้ให้บริการภายนอกจึงจะครอบคลุมความเสี่ยงส่วนนี้ [CloudWatch missing data](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/alarms-and-missing-data.html)

## ค่าใช้จ่ายส่วนเพิ่มต่อ 30 วัน

คำนวณ **8,640 รอบ** สำหรับหนึ่ง Environment ทุก 5 นาที ด้วยราคา AWS Thailand ที่ตรวจ 28 ธันวาคม 2026 คิดก่อนใช้โควตา CloudWatch/Lambda และเครดิต ก่อนภาษี **ค่า EC2, EBS, Elastic IP และ Storage ที่ใช้อยู่แยกจากตารางนี้**

| รายการ | วิธีคิด | US$/เดือน |
| --- | --- | ---: |
| CloudWatch Metrics | 3 × $0.30 ต่อ metric-month | 0.9000 |
| CloudWatch Alarms | 3 × $0.10 ต่อ standard alarm metric-month | 0.3000 |
| CloudWatch API | 8,640 × $0.01 ต่อ 1,000 calls | 0.0864 |
| CloudWatch Logs | 8,640 × 2 KiB ≈ 0.018 GB ที่ $0.50/GB และเผื่อเก็บ 7 วัน | ≈0.0090 |
| Lambda x86 | 8,640 × 0.125 GB × 10 s × $0.000015/GB-s และ $0.18 ต่อ 1M requests | 0.1636 |
| Scheduler | 8,640 จากโควตา 14 ล้าน invocations ถ้าโควตาเต็มคิดเพิ่มราว $0.01 | 0 ในโควตา |
| SNS Email | ผู้รับหนึ่งราย สมมติ Publish และอีเมลอย่างละไม่เกิน 100 ต่อเดือน เทียบโควตาคำขอ 1 ล้านและอีเมล 1,000 ฉบับ ราคา email หลังโควตา $0.02 ต่อ 1,000 ฉบับ | 0 ในโควตา |
| **รวมก่อนเผื่อ Data Transfer** | รวม CloudWatch และ Lambda ตามราคาข้างต้น | **≈1.46** |

เผื่อ **US$0.15/เดือน** ให้ traffic จาก Probe หากคิดเป็น outbound ที่ $0.108/GB และไม่มีโควตาคงเหลือ คิดจาก body สูงสุด 128 KiB ต่อรอบหรือประมาณ 1.13 GB/เดือน พร้อมเผื่อ overhead เล็กน้อย รวมแผนประมาณ **US$1.61/เดือน** เสนอกรอบทบทวนค่า Monitoring **US$2/เดือน** ถ้าโควตารวม CloudWatch, Lambda, Scheduler และ SNS ยังเหลือ ค่าใช้จ่ายอาจต่ำกว่านี้ กรอบใช้งบเป็นจุดให้ผู้ดูแลตรวจและตัดสินใจหยุด งานแจ้งงบมีความหน่วงจากข้อมูล Billing [AWS Budgets](https://docs.aws.amazon.com/cost-management/latest/userguide/budgets-managing-costs.html)

ตัวเลข traffic ข้างต้นอ้างอิง Probe สองเส้นทางของ pilot เดิม ฉบับแก้เพิ่ม `/catalog` จึงมีเพดาน 192 KiB ต่อรอบ ให้ทบทวนประมาณการจากขนาด response และเวลารันจริงก่อนเปิด Public รอบถัดไป

แหล่งราคา [CloudWatch Thailand](https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonCloudWatch/current/ap-southeast-7/index.json) · [Lambda Thailand](https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AWSLambda/current/ap-southeast-7/index.json) · [Scheduler Thailand](https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AWSEvents/current/ap-southeast-7/index.json) · [SNS Thailand](https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonSNS/current/ap-southeast-7/index.json) · [Data Transfer Thailand](https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AWSDataTransfer/current/ap-southeast-7/index.json)

Grafana Cloud Free เป็นทางเลือกเมื่ออยากเพิ่มจุดตรวจนอก AWS ตัวอย่าง Scripted API check หนึ่งรายการ หนึ่งจุด ทุก 5 นาที ที่รันได้ภายใน 1 นาที ใช้ 8,640 executions จากโควตา 100,000 ต่อเดือน ต้องประเมินการเตือน `No Data` สำหรับ heartbeat และโควตา Metrics/Logs ก่อนเลือก ให้ใช้ CloudWatch เป็นทางหลักรอบแรกเพราะมีหลักฐานซ้อมทั้ง Metric Alarm และ SNS จาก Issue #31 [Grafana Pricing](https://grafana.com/pricing/) · [วิธีคิด Synthetic Monitoring](https://grafana.com/docs/grafana-cloud/platform/pricing-and-usage/synthetic-monitoring/)

## Terraform Plan จากบัญชีจริง

- ตรวจบัญชีด้วย `aws freetier get-account-plan-state --region us-east-1` พบ Free account plan ยัง Active และมีวันสิ้นสุดที่ระบุในผลตรวจ ก่อนเปิดระยะยาวให้เจ้าของยืนยันว่าจะใช้บัญชีเดิมต่อหรือย้ายโฮสต์ เมื่อ Free plan หมดอายุหรือเครดิตหมด AWS จะปิดบัญชีตามเงื่อนไขของแผน [AWS Free account plan](https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/free-tier-plans.html)
- รัน [Terraform ของ Public Monitoring](../../infra/monitoring-public/main.tf) ใน AWS Thailand ด้วย key `software-support-tracker/public/monitoring.tfstate` บน S3 Backend เดิม ยืนยันว่า key และ lock ของชุดนี้ยังไม่มี Plan แบบอ่านอย่างเดียวได้ **เพิ่ม 14, เปลี่ยน 0, ลบ 0** ใช้ Scheduler และ group, Lambda และ async invoke config, IAM roles และ inline policies, Log Group 7 วัน, CloudWatch Alarms 3 ตัว และ SNS topic กับ publish policy
- ค่าเริ่มต้นตั้ง Schedule เป็น `DISABLED` และปิด Actions ของ Alarm ทั้งสาม จึงเลื่อนการสมัคร SNS Email ไปเป็นขั้นตอนยืนยันผู้รับภายหลัง Plan มีเฉพาะทรัพยากร Monitoring และใช้คนละ State กับ EC2, EBS และระบบ Deploy ค่า Alarm อาจเริ่มคิดหลังสร้างแม้ Actions ยังปิดอยู่
- สร้าง Lambda ZIP ด้วย `python -m ops.monitoring.public_probe` ให้ตรงกับ `source_code_hash` ตรวจ `ruff check .` และ pytest ผ่าน 75 กรณี `terraform validate` และ Terraform Mock Tests ผ่าน 4 กรณี ไฟล์ Plan จริงและสำเนาผลตรวจที่ตัดข้อมูลบัญชีอยู่ใต้ `data/public-monitoring/` ใน workspace ผลจาก Plan ยังไม่ยืนยันว่าทรัพยากรสร้างหรือใช้งานได้จริง

## ลำดับการเปิดใช้

ผล [[Staging Monitoring Rehearsal]] ยืนยันการแยก Alarm และกลับ `OK` ครบสามเหตุ การตรวจ `probe-silent` ที่คาบ 5 นาทีใช้ 24 นาที 42 วินาทีในการซ้อมจริง ใช้เวลานี้สำหรับประเมินสมมติฐานของ pilot

1. ซ้อมแยก Alarm ทั้งสามกรณีและการคืนสภาพบน Staging แล้ว เจ้าของตรวจผลและอนุมัติ Public Plan ฉบับเริ่มต้น
2. Apply Public Monitoring แบบปิด Schedule และ Actions ก่อน แล้วตรวจ Lambda, Alarm และ SNS topic
3. เมื่อเจ้าของอนุมัติ pilot ให้ยืนยันผู้รับ SNS และทดสอบอีเมล แล้วแยก Plan เปิด Schedule แบบยังปิด Actions รอ Probe จาก Schedule ปกติ 3 รอบและ Alarm ทั้งสามเป็น `OK` จึงเปิด Actions ตั้ง AWS ให้ปิด Actions ก่อน `pilot_end` แล้วใช้ผล Billing และผล pilot ตัดสินใจต่ออายุ ทบทวนความต่อเนื่องของบัญชีก่อนเปิดระยะยาว

## ผล Apply และตรวจ Public

- วันที่ 29 ธันวาคม 2026 Apply จากไฟล์ Plan ที่อนุมัติ SHA-256 `00b365b35cf4f38b7bdb320d23b9eefe28439278d61af55d3daf0da4b368ac54` ผล **เพิ่ม 14, เปลี่ยน 0, ลบ 0** ตรวจ State ใน key `software-support-tracker/public/monitoring.tfstate` พบ 14 รายการและ lock ถูกปล่อยหลัง Apply จากนั้นรัน Terraform Plan แบบอ่านอย่างเดียวได้ `No changes`
- Scheduler ถูกสร้างในสถานะ `DISABLED` และ Alarm actions ทั้งสามเป็นปิด ตรวจ Lambda ZIP ตรงกับ Plan และ Log Group เก็บข้อมูล 7 วัน
- SNS topic รับ Publish จาก CloudWatch โดยผูกกับบัญชีเดียวกันและจำกัด Source ARN เป็น Alarm ทั้งสามตัวจากชุดนี้ ตรวจว่า Alarm actions และ OK actions ชี้มาที่ topic นี้ครบ ทดสอบ Publish เข้า topic แล้ว SNS รับข้อความ โดยพบ 0 subscriptions จึงยังไม่มีการยืนยันส่งถึงกล่องเมลบน Public
- เรียก Lambda ด้วยตนเองในคาบ 03:55, 04:00 และ 04:05 น. ตามเวลาไทย Probe ตรวจ HTTPS หน้าแรกและ `/health` สำเร็จทุกครั้ง SQLite อ่านได้และ Snapshot สดครบสามผลิตภัณฑ์ CloudWatch รับ `WebAvailable=1`, `SnapshotsFresh=1` และ `ProbeCompleted=1` ครบ 9 จุด ตรวจเมื่อ 04:06:08 น. พบ `web-down`, `snapshots-stale` และ `probe-silent` เป็น `OK` ทั้งสาม และ Actions กับ Schedule ยังปิดอยู่
- หลังข้อมูลทดสอบพ้นช่วงประเมิน Alarm อาจเปลี่ยนสถานะตามกติกา Missing Data ได้ เช่น `probe-silent` เข้า `ALARM` เพราะ Schedule ยังปิด ไม่มีการแจ้งเตือนจนกว่าจะเปิด Actions ภายหลัง ขั้นทดสอบ Scheduler เรียก Lambda ตามรอบและทดสอบส่งถึงอีเมลของ Public อยู่ในช่วง pilot
- หลักฐานอยู่ที่ `data/public-monitoring/public-apply-receipt.json`, `public-post-apply-plan.txt` และ `public-verification.json` ใน workspace ตรวจ Public เฉพาะ `/` และ `/health` คง [Issue #8](https://github.com/ronnakrit303/software-support-tracker/issues/8) เปิดพร้อมพักเก็บยอด

## Runbook ตอบสนองและหยุดบริการ

| สัญญาณ | ขั้นตอนตรวจ |
| --- | --- |
| `web-down` | ตรวจ hostname จากอีกเครือข่าย เปิด `/` และ `/health` โดยตรวจ TLS ตามปกติ แยก DNS, ใบรับรอง, HTTP status และ database ถ้ายืนยันว่าเว็บมีปัญหาให้ตรวจ Caddy, Public Compose และ EBS mount ผ่านช่องทางผู้ดูแลตาม [[Public Launch and Measurement]] |
| `snapshots-stale` | อ่านเฉพาะ `/health` และชื่อผลิตภัณฑ์จาก Probe Logs ตรวจ Public updater timer/service และเวลาที่อัปเดตสำเร็จ ตรวจ upstream และกติกาใน [[Lifecycle Rules]] ยืนยันว่า `/health` กลับ `fresh` โดยไม่อ่านฐานข้อมูลยอดเปรียบเทียบ |
| `probe-silent` | ตรวจ Public HTTPS จากภายนอกก่อน จากนั้นเทียบ Scheduler Invocations, Lambda Logs/Errors และเวลา `ProbeCompleted` ล่าสุด ตรวจสิทธิ์ `PutMetricData` ถ้ารันเองแล้วส่ง Metrics ได้ให้ตรวจ Schedule และรับผล `OK` หลังเปิดกลับ |

หากหยุดตามแผน เกินกรอบงบ หรือย้ายโฮสต์ ให้ปิด Alarm actions ก่อนหยุด Schedule เพื่อเลี่ยงอีเมลจากการปิดที่ตั้งใจ ส่งออกหลักฐานที่จำเป็น และตรวจ Destroy Plan เฉพาะ Monitoring State ก่อนถอด Schedule, Lambda, Alarms, Log Group และ SNS ของงานนี้ ตรวจว่าไม่มี Schedule/Alarm ค้าง หากย้ายโฮสต์ให้ตรวจ DNS/TLS และ baseline ปลายทางใหม่ก่อนเปิดชุดใหม่ ใช้การทดสอบเดิมยืนยันการเตือนและกู้คืน

## Public pilot 48 ชั่วโมง

- วันที่ 29 ธันวาคม 2026 เจ้าของอนุมัติเปิด pilot ยืนยัน SNS Email หนึ่งรายและยืนยันว่าได้รับข้อความ `Public Monitoring pilot email test` ก่อนเปิด Schedule รายละเอียดผู้รับอยู่ใน AWS
- Apply รอบเปิด Schedule เพิ่ม 3 รายการ เปลี่ยน 2 ลบ 0 ใน State ของ Public Monitoring เปิด Probe ทุก 5 นาทีโดยยังปิด Actions ทั้งสาม เก็บผลจาก Schedule จริงแยกจากการเรียก Lambda ด้วยตนเองในรอบก่อนหน้า
- Scheduler เรียก Probe จริงในคาบ 04:20, 04:25 และ 04:30 น. ตามเวลาไทย CloudWatch รับค่า `1` ครบทั้ง WebAvailable, SnapshotsFresh และ ProbeCompleted รวม 9 จุด ทั้งสาม Alarm เป็น `OK` ตอนตรวจ 04:31:28 น.
- Apply รอบเปิดแจ้งเตือนเปลี่ยนเฉพาะ Alarm actions ทั้งสาม ผล 0 เพิ่ม 3 เปลี่ยน 0 ลบ ยืนยันเวลา 04:34:24 น. ว่า `web-down`, `snapshots-stale` และ `probe-silent` อยู่ที่ `OK` พร้อม Actions เป็นเปิด และมี SNS Email ยืนยันแล้วหนึ่งราย
- ตั้ง Schedule ให้สิ้นสุดวันที่ 31 ธันวาคม 2026 เวลา 04:15:23 น. ตามเวลาไทย ตั้งคำสั่ง `DisableAlarmActions` หนึ่งครั้งเวลา 04:13:23 น. ในวันเดียวกัน ตรวจแล้วว่า IAM role เรียกได้เฉพาะ Alarm ของ Public ทั้งสาม และปฏิเสธ Alarm นอกชุด SNS จำกัดเวลารับ Publish จาก CloudWatch ถึงจุดสิ้นสุด pilot ด้วย `aws:CurrentTime` [Schedule แบบครั้งเดียว](https://docs.aws.amazon.com/scheduler/latest/UserGuide/schedule-types.html) · [เงื่อนไขเวลา SNS](https://docs.aws.amazon.com/sns/latest/dg/sns-access-policy-language-key-concepts.html)
- หลังวันที่ 31 ธันวาคม 2026 เวลา 04:15:23 น. ตามเวลาไทย ให้เทียบ Alarm History กับเวลาปิดที่ตั้งไว้ ยืนยัน `ActionsEnabled=false` ทั้งสามตัว ตรวจ `EndDate` ของ Schedule และตรวจว่า `ProbeCompleted` ไม่มีจุดจากคาบหลังเวลาสิ้นสุด โดยเผื่อเวลาที่ CloudWatch ใช้แสดงข้อมูล
- เก็บผลการหยุดใน [Issue #38](https://github.com/ronnakrit303/software-support-tracker/issues/38) ก่อนปิด Issue ตรวจ Snapshot และ Billing เพื่อประกอบการตัดสินใจรอบถัดไป หลังครบเวลา Terraform ยังเก็บ State และทรัพยากรของ Public Monitoring เพื่อทบทวนและจัดการต่อ
- ผลตรวจเก็บไว้ใน `data/public-monitoring/pilot-schedule-receipt.json`, `pilot-warmup-receipt.json` และ `pilot-activation-receipt.json` ใน workspace ตรวจเฉพาะหน้าแรกกับ `/health` ส่วน [Issue #8](https://github.com/ronnakrit303/software-support-tracker/issues/8) ยังเปิดและพักเก็บยอด

## Probe ที่แก้ให้รองรับ UI ปัจจุบัน

Public pilot ใช้ Probe ที่หา `id="stack"` บนหน้าแรก หลัง UI ย้ายฟอร์มไป `/catalog` Alarm `web-down` จึงแจ้งผิดพลาด ดู [[Public Probe Incident 2026-12-30]] โค้ดฉบับแก้ตรวจสามเส้นทางตามแผนด้านบนและบันทึก path ที่ตรวจไม่ผ่าน ผลบน Staging แยกเว็บล่มจาก Snapshot เก่าได้และตรวจผ่านหลังคืนข้อมูลเดิม ทั้งสองเหตุทดสอบด้วย HTTPS จริงและเก็บ Metric Batch ในเครื่อง

## ผลจบ pilot และ Deploy ฉบับแก้

- วันที่ 31 ธันวาคม 2026 ตามเวลาไทย CloudTrail บันทึก `DisableAlarmActions` จาก role ของ Schedule ปิดแจ้งเตือนเวลา 04:14:07 น. CloudWatch Alarm History ยืนยันว่า Actions ปิดครบสามตัว ก่อน `EndDate` เวลา 04:15:23 น. พบ Heartbeat สุดท้ายจาก Schedule ในคาบ 04:15 น. และคาบ 04:20 น. ไม่มี Heartbeat ตามกำหนด เงื่อนไข SNS สำหรับ CloudWatch หมดอายุ ณ `EndDate` เดียวกัน
- Deploy Probe จาก [PR #68](https://github.com/ronnakrit303/software-support-tracker/pull/68) ที่ Merge Commit `f143e2b` เสร็จเวลา 04:24:46 น. ด้วย Terraform Plan แบบเจาะจง `aws_lambda_function.probe` เพิ่ม 0 เปลี่ยน 1 ลบ 0 ตรวจ SHA-256 ของ ZIP ที่ Lambda ตรงกับไฟล์จาก commit ดังกล่าว และยืนยันว่า Alarm actions ปิดตลอดช่วงตรวจ
- ตรวจ HTTPS `/`, `/catalog` และ `/health` ได้ 200 ครบ พบฟอร์มที่ `/catalog` และ Snapshot สดทั้งสามตัว เรียก Lambda ด้วยตนเองคาบ 04:25, 04:30 และ 04:35 น. CloudWatch รับ 9 จุด ค่าทั้งสามเป็น 1 ทุกคาบ และ `web-down`, `snapshots-stale`, `probe-silent` เป็น `OK` ณ 04:36:10 น. Alarm History ไม่มี Action หลังช่วงปิด pilot
- Schedule เดิมพ้น `EndDate` แล้ว เมื่อค่าจากการทดสอบพ้นช่วงประเมิน CloudWatch จะประเมินตามกติกา Missing Data และ `probe-silent` อาจเป็น `ALARM` ตามที่ตั้งไว้ โดย Actions ยังปิดอยู่ ยืนยันผ่าน SSM ว่าตัวนับ #8 ยังพักและ hash ฐานนับยอดก่อน–หลังตรงกัน หลักฐานใน workspace อยู่ที่ `data/public-monitoring/pr68-verification.json`, `pr68-pilot-stop-cloudtrail.json` และ `pr68-alarm-actions.json`

## ติดตาม Updater และ Snapshot ทั้งแค็ตตาล็อก

[Issue #74](https://github.com/ronnakrit303/software-support-tracker/issues/74) เพิ่มตาราง `updater_runs` ใน SQLite เดิม บันทึกเวลาเริ่มและเวลาจบ UTC พร้อมผลสำเร็จหรือผิดพลาดรายผลิตภัณฑ์ หากโปรเซสหยุดกลางรอบ จะเห็นเวลาเริ่มและค่าว่างในฟิลด์เวลาจบกับผลรายผลิตภัณฑ์ เมื่อดึง Feed ไม่สำเร็จ ระบบยังใช้ Snapshot ล่าสุดที่ผ่านการตรวจ และ Updater คืน exit status 1 เมื่อมีผลิตภัณฑ์ใดล้มเหลว

ผู้ดูแลใช้คำสั่งด้านล่างจาก Compose project และ env-file ของสภาพแวดล้อมที่ต้องการตรวจ คำสั่งอ่าน 30 รอบล่าสุดจาก SQLite โดยไม่เรียก Feed หรือเขียนข้อมูล

```sh
docker compose exec -T web python -m support_tracker.updater --history
```

Public Probe ใช้ `/health` เดิมและส่ง Metrics ในคำขอเดียว เว็บไซต์ยังส่ง `snapshots` สำหรับ Probe รุ่นเดิมและเพิ่ม `catalog_snapshots` สำหรับทุกผลิตภัณฑ์ หากเว็บยังเป็นรุ่นก่อน ระบบจะตรวจ Snapshot หลักสามตัวตามเดิม ส่วนเวลารายรอบดูได้ผ่านคำสั่งผู้ดูแล

| Alarm | เงื่อนไข | วิธีตรวจและยืนยันการฟื้นตัว |
| --- | --- | --- |
| `snapshots-stale` | ผลิตภัณฑ์ใดไม่มี Snapshot หรืออัปเดตสำเร็จล่าสุดผ่านมา 48 ชั่วโมงขึ้นไป 2 คาบติดกัน | ดูชื่อผลิตภัณฑ์ใน Probe Logs เทียบกับประวัติ Updater ตรวจ Feed ของผลิตภัณฑ์นั้นและยืนยันว่ากลับเป็น `fresh` |
| `updater-overdue` | `UpdaterOnSchedule=0` เมื่อยังไม่มีรอบที่จบ หรือรอบล่าสุดจบผ่านมา 26 ชั่วโมงขึ้นไป 2 คาบติดกัน รอบที่จบแต่มีบาง Feed ล้มเหลวยังนับว่า Updater ทำงาน | ตรวจ timer และ service ของสภาพแวดล้อมนั้น ดูประวัติรอบที่เริ่มแล้วไม่จบ เมื่อแก้แล้วให้ยืนยันว่ามีรอบที่จบใหม่และ Alarm กลับ `OK` |

ทั้งสอง Alarm ประเมินผลคาบละ 5 นาที ข้ามสัญญาณของ Updater เมื่อเว็บไซต์ตอบไม่ได้หรือยังไม่ส่งฟิลด์ใหม่ เพื่อคงการแยกเหตุจาก `web-down` และ `probe-silent`

1. ปล่อย Image ที่เพิ่มประวัติ Updater บน Staging ก่อน ใช้ SQLite เดิมและรัน Updater รอบหนึ่ง ตรวจ `--history` และ `/health` จาก Image เดียวกัน ทดสอบกรณีข้อมูลเก่าหรือขาดรอบด้วย SQLite จำลอง
2. หลังปล่อย Public ให้รัน Updater หนึ่งรอบและตรวจผลจริงก่อนเปิด Actions สร้าง Probe ZIP ด้วย `python -m ops.monitoring.public_probe` จากรุ่นเดียวกับ Terraform เปิด Schedule โดยยังปิด Actions และตรวจให้ทั้งสี่ Alarm เป็น `OK` ก่อนเปิดแจ้งเตือนผ่าน SNS topic เดิม
3. เปิดรูปแบบมีวันสิ้นสุดด้วย `schedule_enabled=true` และ `pilot_end` ภายใน 48 ชั่วโมง เปิดรูปแบบต่อเนื่องด้วย `schedule_enabled=true`, `continuous_monitoring=true` และเว้น `pilot_end` ตรวจแผนบัญชี AWS และประมาณการรวมก่อนเลือกเปิดต่อเนื่อง ค่าเริ่มต้นของ Terraform ปิด Schedule และ Actions
4. หากต้องย้อน Public ไปยัง Image ที่ยังไม่ส่งสัญญาณ Updater ให้ปิด Actions ก่อนย้อน ตรวจว่า HTTPS และข้อมูลยังกลับมาปกติ และเปิด Actions หลังตรวจครบสี่ Alarm อีกครั้ง

เพิ่ม CloudWatch custom metric และ standard alarm อย่างละหนึ่งรายการ ประมาณการส่วนเพิ่มตามอัตราที่ใช้ในแผนเดิมคือ US$0.40 ต่อเดือนก่อนโควตาและเครดิต จึงต้องทบทวนเมื่อเทียบกรอบ US$2 ต่อเดือนของ pilot เดิม วันที่ 31 ธันวาคมตรวจบัญชีแบบอ่านอย่างเดียวพบ Free plan ยัง Active และกำหนดหมดอายุวันที่ 7 มกราคม 2027 เวลา 16:17 น. ตามเวลาไทย จัดการแผนบัญชีหรือโฮสต์ก่อนใช้ Monitoring ต่อเนื่องข้ามวันนั้น [CloudWatch Pricing](https://aws.amazon.com/cloudwatch/pricing/) · [AWS Free account plan](https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/free-tier-plans.html)

### ผลปล่อยและเริ่มทดลอง · 31 ธันวาคม 2026

- [PR #75](https://github.com/ronnakrit303/software-support-tracker/pull/75) ผ่าน Jenkins PR Build #94 ทั้ง 6 Checks และ Merge ที่ `e05a9dc` Jenkins Release Build #9 จบ `SUCCESS` ตรวจ Trivy Gate, SBOM, checksum และ Image ID ตรงกันระหว่าง Jenkins, Staging และ Public
- Staging Healthy ภายใน 10 วินาที รัน Updater และตรวจว่า `--history` แสดงผลสำเร็จและ HTTPS `/health` รายงาน Snapshot สดครบ 10 ผลิตภัณฑ์ Public ใช้ Image เดียวกัน Healthy ภายใน 6 วินาที รัน Updater และยืนยัน Timer ยัง Active และข้อมูลตัวนับ [Issue #8](https://github.com/ronnakrit303/software-support-tracker/issues/8) ตรงเดิม
- เปิด Schedule ทดลองโดยปิด Alarm Actions ระหว่างอุ่นเครื่อง ตั้งจบวันที่ **2 มกราคม 2027 เวลา 11:35:32 น. ตามเวลาไทย** และตรวจว่าคำสั่งหยุดจะปิด Actions ของ Alarm ทั้งสี่เวลา **11:33:32 น.** SHA-256 ของ Lambda ZIP ตรงกับไฟล์ที่ทดสอบ SNS topic เดิมมีอีเมลยืนยันแล้วหนึ่งราย
- อ่านประวัติจาก Container Public พบ Updater รอบ 1 จบเมื่อ 12:37:59 น. ตามเวลาไทย ผลสำเร็จครบ 10 ผลิตภัณฑ์ ทดสอบผลล้มเหลว ขาดรอบ และฟื้นตัวด้วยข้อมูลจำลองในชุดทดสอบ
- CloudWatch รับ `WebAvailable`, `SnapshotsFresh`, `UpdaterOnSchedule` และ `ProbeCompleted` เป็น `1` ครบสามคาบต่อเนื่องที่ 15:05, 15:10 และ 15:15 น. ตามเวลาไทย เทียบ Terraform Plan เฟสเปิดอีเมล พบเฉพาะการเปิด Actions ของ Alarm สี่ตัว หลัง Apply ตรวจว่าอยู่ในสถานะ `OK` และ `ActionsEnabled=true` ครบทั้งสี่ ยืนยันเวลา EndDate และ Schedule ปิดแจ้งเตือนยังตรงเดิม
