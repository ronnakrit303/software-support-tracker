# Public Monitoring Plan

แผนรออนุมัติสำหรับ [Issue #38](https://github.com/ronnakrit303/software-support-tracker/issues/38) วันที่ 28 ธันวาคม 2026 ใช้บทเรียนจาก [[Monitoring and Alerting]] ใน Staging และติดตามความเสี่ยง R1 กับ R5 ใน [[Threat Model]] รอบจัดทำแผนยังไม่มีการสร้างทรัพยากร ตั้ง Schedule หรือเปิดแจ้งเตือน

## Baseline ของ Public

ตรวจครั้งเดียวจากนอก EC2 วันที่ 28 ธันวาคม 2026 เวลา 22:46 น. ตามเวลาไทย ใช้ชื่อ Public ตาม [[Public Launch and Measurement]] และตรวจใบรับรอง HTTPS กับชื่อโฮสต์ผ่าน trust store มาตรฐาน

| Endpoint | ผลที่ตรวจได้ |
| --- | --- |
| `GET /` | HTTP `200` และพบช่องเลือก Ubuntu, Python และ PostgreSQL |
| `GET /health` | HTTP `200`, `status=ok`, `database=readable` และ Snapshot ของทั้งสามผลิตภัณฑ์เป็น `fresh` |

การตรวจทั้งสองเส้นทางเป็นแบบอ่านอย่างเดียว เจ้าของพักการเก็บยอด [Issue #8](https://github.com/ronnakrit303/software-support-tracker/issues/8) ต่อ รอบนี้ไม่ได้เรียก `/compare` หรืออ่านตัวนับผู้ใช้

## แผนที่เสนอ

```mermaid
flowchart LR
    scheduler["EventBridge Scheduler\nทุก 5 นาที"] --> probe["Python Lambda\nแยกจาก EC2"]
    probe -->|"HTTPS GET / และ /health"| public["Public DNS → Caddy → FastAPI"]
    probe -->|"3 metrics และ log เหตุผล"| alarms["CloudWatch\n3 alarms"]
    alarms -->|"ALARM และ OK"| sns["SNS Email\nผู้รับ 1 ราย"]
```

- ใช้ AWS Thailand (`ap-southeast-7`) กับ Lambda Python 128 MB นอก VPC ของ Public ตรวจจากนอก EC2 ผ่าน DNS จริง ใช้ HTTPS และ hostname verification จาก trust store มาตรฐาน จำกัดเป้าหมายให้เป็น Public hostname ที่อนุมัติและสอง path ข้างต้น ปฏิเสธ redirect, จำกัดการอ่าน response body 64 KiB ต่อเส้นทาง และใช้ Lambda timeout 10 วินาทีรวมเวลาส่ง Metrics
- ใช้ `cron(0/5 * * * ? *)` ตาม UTC และปิด Flexible Time Window กำหนดเวลาอายุ event สั้นและปิดการ retry ทั้ง Scheduler target และ Lambda asynchronous invoke เพื่อไม่ให้การรันซ้ำทำให้ผลช่วงที่ขาดดูเหมือนปกติ ใช้เวลา scheduled slot กำกับผลเมื่อสร้าง Probe ฉบับ Public และทดสอบเหตุที่ schedule หายหรือส่งช้า [EventBridge Scheduler timing](https://docs.aws.amazon.com/scheduler/latest/UserGuide/schedule-types.html)
- ใช้ `PutMetricData` ครั้งเดียวต่อรอบ ใน namespace `SoftwareSupportTracker/PublicMonitoring` ใช้ dimension เดียว `Environment=public` Lambda เขียนได้เฉพาะ namespace และ Log Group ที่กำหนด Scheduler เรียกได้เฉพาะ Probe Lambda และ SNS อนุญาตส่งจาก Alarm ARNs ของ Public เท่านั้น
- SNS ส่ง `ALARM` กับ `OK` ให้ผู้ดูแลทางอีเมลหนึ่งรายจาก Topic สำหรับ Public ต้องยืนยัน Subscription ก่อนเปิด actions ดูกราฟและประวัติใน CloudWatch หน้า Metrics/Alarms ที่มีอยู่โดยไม่สร้าง Dashboard แบบเสียค่าใช้จ่ายในรอบแรก
- เก็บ structured logs 7 วัน จำกัดให้มีเวลา HTTP status หรือรหัสเหตุ เช่น `dns`, `tls`, `timeout`, `web-content`, `snapshot-schema` และสถานะรายผลิตภัณฑ์ ใช้เป้าหมายประมาณ 2 KiB ต่อรอบรวม runtime logs เก็บ Metrics ตาม retention ของ CloudWatch ที่ความละเอียด 1 นาที 15 วัน, 5 นาที 63 วัน, 1 ชั่วโมง 455 วัน ไม่มี IP, cookie, response body หรือ query ของผู้เข้าชมในข้อมูลที่ Probe ส่งออก [CloudWatch metrics retention](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/cloudwatch_concepts.html#Metric)

### กติกา Alarm

ใช้ Standard Resolution, period 300 วินาทีและ statistic `Minimum` เมื่อเว็บล่ม Probe ที่ยังทำงานจะส่ง WebAvailable กับ ProbeCompleted โดยไม่ส่ง SnapshotsFresh รอบนั้น

| เหตุ | Metrics | เงื่อนไขเริ่มเตือน |
| --- | --- | --- |
| เว็บล่ม | `WebAvailable` | ส่ง `0` เมื่อ DNS/TLS ล้มเหลว, timeout, HTTP ต่างจาก `200`, หน้าแรกไม่ตรงกับแอป หรือ `/health` คืน schema ผิดหรืออ่าน SQLite ไม่ได้ ส่ง `1` เมื่อผ่านทั้งสอง endpoint ใช้ 2 จาก 2 จุดต่ำกว่า 1 และ `treat_missing_data=missing` |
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

แหล่งราคา [CloudWatch Thailand](https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonCloudWatch/current/ap-southeast-7/index.json) · [Lambda Thailand](https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AWSLambda/current/ap-southeast-7/index.json) · [Scheduler Thailand](https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AWSEvents/current/ap-southeast-7/index.json) · [SNS Thailand](https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonSNS/current/ap-southeast-7/index.json) · [Data Transfer Thailand](https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AWSDataTransfer/current/ap-southeast-7/index.json)

Grafana Cloud Free เป็นทางเลือกเมื่ออยากเพิ่มจุดตรวจนอก AWS ตัวอย่าง Scripted API check หนึ่งรายการ หนึ่งจุด ทุก 5 นาที ที่รันได้ภายใน 1 นาที ใช้ 8,640 executions จากโควตา 100,000 ต่อเดือน ต้องประเมินการเตือน `No Data` สำหรับ heartbeat และโควตา Metrics/Logs ก่อนเลือก ให้ใช้ CloudWatch เป็นทางหลักรอบแรกเพราะมีหลักฐานซ้อมทั้ง Metric Alarm และ SNS จาก Issue #31 [Grafana Pricing](https://grafana.com/pricing/) · [วิธีคิด Synthetic Monitoring](https://grafana.com/docs/grafana-cloud/platform/pricing-and-usage/synthetic-monitoring/)

## ลำดับงานหลังอนุมัติ

1. ตรวจ Billing Home ว่าบัญชียัง Active และมีทางให้ EC2 กับ Monitoring ทำงานต่อหลังวันหมด Free account plan หากแผนหมดโดยไม่อัปเกรด AWS ปิดบัญชีและการเข้าถึงทรัพยากรตามเงื่อนไขของแผน ให้เจ้าของเลือกว่าจะใช้บัญชีเดิมต่อหรือเตรียมย้ายก่อนสร้าง Monitoring ระยะยาว [AWS Free account plan](https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/free-tier-plans.html)
2. นำกติกาจาก [probe เดิม](../../ops/monitoring/probe.py) มาทดสอบซ้ำด้วย Fixture สำหรับ DNS/TLS ผิด, เว็บล่ม, Snapshot เก่า/ไม่มี, schema ผิด และ `PutMetricData` ล้มเหลว แล้วเตรียม Terraform Plan สำหรับ Public ด้วย State แยก ตรวจ Target, สิทธิ์, งบ และ Alarm actions กับเจ้าของก่อน Apply
3. ซ้อมบน Staging ภายในกรอบเวลาที่อนุมัติ ใช้ Container หรือ SQLite จำลองแยกสำหรับ `web-down` และ `snapshots-stale` ห้ามหยุด EC2 หรือ Caddy ร่วม ปิดและเปิด **Schedule ของรอบซ้อม** เพื่อพิสูจน์ `probe-silent` ทั้ง `ALARM` และ `OK` โดยบันทึกเวลาตั้งแต่เริ่มเหตุ → CloudWatch → SNS → กล่องเมล รวมถึงเวลาคืนสภาพ ตรวจ Public เฉพาะ `/` และ `/health` ก่อนและหลัง ผล Issue #31 เคยยืนยัน `ALARM` เมื่อ Schedule หมดเวลา ส่วนการเปิดกลับเพื่อยืนยัน `OK` ยังต้องซ้อม
4. เปิด Public แบบ pilot 48 ชั่วโมงหลังได้อนุมัติ ตั้ง SNS actions เป็น disabled ตอนเริ่ม ให้ผู้รับยืนยัน Email และรอผลปกติอย่างน้อย 3 รอบติดกัน ตรวจประกอบกับ baseline จากภายนอกแล้วจึงเปิด actions วัดเวลาแจ้งเตือนจากรอบ Staging ที่ใช้ period เดียวกันและส่งข้อความทดสอบถึงผู้รับก่อนเปิดจริง ตั้งเวลาจบ Schedule ไว้สำหรับ pilot ปิด actions ก่อนหยุดตามแผน และใช้ผลตรวจ Billing กับผล pilot เพื่อตัดสินใจก่อนต่ออายุ

## Runbook ตอบสนองและหยุดบริการ

| สัญญาณ | ขั้นตอนตรวจ |
| --- | --- |
| `web-down` | ตรวจ hostname จากอีกเครือข่าย เปิด `/` และ `/health` โดยตรวจ TLS ตามปกติ แยก DNS, ใบรับรอง, HTTP status และ database ถ้ายืนยันว่าเว็บมีปัญหาให้ตรวจ Caddy, Public Compose และ EBS mount ผ่านช่องทางผู้ดูแลตาม [[Public Launch and Measurement]] |
| `snapshots-stale` | อ่านเฉพาะ `/health` และชื่อผลิตภัณฑ์จาก Probe Logs ตรวจ Public updater timer/service และเวลาที่อัปเดตสำเร็จ ตรวจ upstream และกติกาใน [[Lifecycle Rules]] ยืนยันว่า `/health` กลับ `fresh` โดยไม่อ่านฐานข้อมูลยอดเปรียบเทียบ |
| `probe-silent` | ตรวจ Public HTTPS จากภายนอกก่อน จากนั้นเทียบ Scheduler Invocations, Lambda Logs/Errors และเวลา `ProbeCompleted` ล่าสุด ตรวจสิทธิ์ `PutMetricData` ถ้ารันเองแล้วส่ง Metrics ได้ให้ตรวจ Schedule และรับผล `OK` หลังเปิดกลับ |

หากหยุดตามแผน เกินกรอบงบ หรือย้ายโฮสต์ ให้ปิด Alarm actions ก่อนหยุด Schedule เพื่อเลี่ยงอีเมลจากการปิดที่ตั้งใจ ส่งออกหลักฐานที่จำเป็น และตรวจ Destroy Plan เฉพาะ Monitoring State ก่อนถอด Schedule, Lambda, Alarms, Log Group และ SNS ของงานนี้ ตรวจว่าไม่มี Schedule/Alarm ค้าง หากย้ายโฮสต์ให้ตรวจ DNS/TLS และ baseline ปลายทางใหม่ก่อนเปิดชุดใหม่ ใช้การทดสอบเดิมยืนยันการเตือนและกู้คืน
