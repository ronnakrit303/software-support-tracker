# Staging Monitoring Rehearsal

รอบซ้อมที่เสนอสำหรับ [Issue #38](https://github.com/ronnakrit303/software-support-tracker/issues/38) ก่อนเปิด [[Public Monitoring Plan]] ใช้กรอบเวลา 3 ชั่วโมงและกติกา Alarm ทุก 5 นาทีเหมือน Public ประมาณการค่า Monitoring ส่วนเพิ่มราว US$0.01 ตามสัดส่วนเวลา เผื่อไว้ US$0.10 สำหรับ Logs, SNS และความคลาดเคลื่อนของการใช้งาน ตัวเลขนี้เป็นประมาณการก่อนซ้อม กรอบ US$2 ต่อเดือนเป็นงบของ Public Monitoring

## เตรียมรอบซ้อม

- เตรียม Terraform Plan ของรอบซ้อมใน State, Schedule group, Lambda, Metric namespace และ SNS topic แยกจาก Public ใช้ `Environment=staging` เท่านั้น Probe ตรวจ Staging hostname ด้วย Caddy Internal CA ใช้ interval, Alarm, missing-data policy และ async retry ตาม [[Public Monitoring Plan]] ตั้งเวลาสิ้นสุดรอบซ้อมไว้ล่วงหน้า
- ใช้ [Staging drill เดิม](../../infra/monitoring/main.tf) และ [สคริปต์กู้คืน](../../ops/monitoring/staging_drill.sh) เป็นแม่แบบ งานเดิมตรวจทุก 1 นาที มีเพดาน 2 ชั่วโมงและตั้งกู้เว็บอัตโนมัติใน 5 นาที ก่อนซ้อมรอบนี้ให้เตรียมชุดแยกที่ใช้คาบ 5 นาที จำกัดรอบที่ 3 ชั่วโมง และตั้งกู้ Staging อัตโนมัติภายใน 30 นาทีหลังเริ่มแต่ละเหตุ ตรวจเส้นทางกู้คืนก่อนจำลองเหตุ
- ตรวจ EC2 และ SSM ว่าเข้าถึงได้ ยืนยัน Compose project, พอร์ตและ mount ของ Staging แยกจาก Public เก็บชื่อ Image และ mount ของ Staging ก่อนซ้อม ตรวจ Public HTTPS เฉพาะ `/` กับ `/health` และตรวจ Staging ว่า SQLite อ่านได้ Snapshot สดครบ
- ให้ผู้รับยืนยัน SNS ของรอบซ้อม ส่งข้อความทดสอบผ่านช่องทางที่อนุมัติ และเทียบนาฬิกา AWS/กล่องเมลก่อนเริ่ม เปิด Schedule รอ Probe ปกติอย่างน้อย 3 รอบและ Alarm ครบ 3 ตัวเป็น `OK` ก่อนเปิด Actions ของรอบซ้อม

## ลำดับการซ้อม

| เหตุ | วิธีจำลองบน Staging | หลักฐานที่ต้องได้ |
| --- | --- | --- |
| เว็บล่ม | หยุดเฉพาะ `web` ของ Staging Compose ให้ Caddy และ Public ยังตอบตามเดิม เมื่อได้หลักฐานให้เปิด Container จาก Image และ mount เดิม | `WebAvailable=0` สองรอบและ `web-down` เข้า `ALARM` ตัว Probe ยังรายงาน Heartbeat และไม่มีจุด `SnapshotsFresh` ใหม่ระหว่างเว็บล่ม เมื่อเว็บกลับมาให้ยืนยัน HTTPS และ `web-down` กลับ `OK` |
| Snapshot เก่า | สำรอง SQLite ของ Staging แบบอ่านอย่างเดียวไปยังไฟล์ทดสอบ ตั้งเวลา Python snapshot ในไฟล์สำเนาให้เก่า 49 ชั่วโมง แล้วสลับ mount เฉพาะ Staging web คืน mount เดิมหลังได้หลักฐาน | `/health` ยังตอบ 200 และอ่าน SQLite ได้ `SnapshotsFresh=0` สองรอบและ `snapshots-stale` เข้า `ALARM` ส่วนเว็บและ Heartbeat ยังปกติ เมื่อคืน mount ให้ยืนยัน Snapshot กลับสดและ Alarm กลับ `OK` |
| Probe หยุดส่ง | หลัง baseline ปกติ ปิดเฉพาะ Schedule ของรอบซ้อม คง Lambda, เว็บ, Actions, และข้อมูลไว้ เปิด Schedule เดิมกลับเมื่อได้หลักฐาน | `/health` ของ Staging ยังตอบ 200 ขณะที่ Heartbeat หาย และ `probe-silent` เข้า `ALARM` สอง Alarm ที่เหลืออาจเป็น `INSUFFICIENT_DATA` และไม่ควรแจ้งล่ม เมื่อเปิด Schedule กลับให้ยืนยันเกิด Heartbeat ใหม่และ `probe-silent` กลับ `OK` |

เว้นแต่ละเหตุจน HTTPS และ Alarm ทั้งสามกลับสู่ baseline ใช้ 2 และ 3 คาบเป็นเกณฑ์ตรวจข้อมูล ส่วนเวลาที่ CloudWatch ประเมินและส่งถึงกล่องเมลต้องวัดจากรอบจริง เพราะ Alarm อาจอ่านจุดก่อนช่วงขาดข้อมูลด้วย ตั้งจุดตรวจที่ประมาณนาที 15 สำหรับเว็บล่มหรือ Snapshot เก่า และนาที 25 สำหรับ Probe หาย หากยังไม่ตรงเกณฑ์ให้บันทึกผลและกู้คืนภายใน 30 นาที ตรวจสถานะ Public ก่อนและหลังแต่ละเหตุโดยใช้เฉพาะ `/` และ `/health`

## บันทึกและปิดรอบ

- เก็บเวลา UTC ของการเริ่มเหตุ, CloudWatch `ALARM`, SNS notification ใน Alarm History, เวลาที่ถึงกล่องเมล, เริ่มกู้, เว็บหรือ Probe กลับมาปกติ และ CloudWatch `OK` บันทึกเวลาถึงกล่องเมลแยกจากเวลาส่งของ SNS หากอ่านได้ระดับนาทีให้ระบุความละเอียดและชื่อ Alarm ของแต่ละฉบับ
- เก็บชื่อ Metric/Alarm, ผล `/health`, Image ID และผลตรวจ mount แบบตัดข้อมูลบัญชีและผู้รับออก คำนวณเวลาเริ่มเหตุถึง ALARM, ถึง inbox และเริ่มกู้ถึง OK แยกกัน ใช้ผลการซ้อมเก่าจาก [[Monitoring and Alerting]] เป็นข้อมูลอ้างอิงเมื่อเทียบคาบเวลา
- หาก Public เปลี่ยนสภาพหรือหลักฐานออกนอกขอบเขต ให้ยุติเหตุ กู้ Staging และตรวจ HTTPS ทั้งสองฝั่ง ปิด Actions ของรอบซ้อมก่อนหยุด Schedule แล้วตรวจ Destroy Plan ของ State รอบซ้อมเพื่อถอดเฉพาะทรัพยากรที่สร้าง ยืนยัน mount เดิมและลบไฟล์ SQLite จำลองหลังตรวจ
- พักการเก็บยอดและคง [Issue #8](https://github.com/ronnakrit303/software-support-tracker/issues/8) เปิดไว้ตลอดรอบ

## ผลซ้อมวันที่ 29 ธันวาคม 2026

ซ้อมด้วย Probe ทุก 5 นาทีและ Alarm Policy ตามแผน Public โดยแยก Schedule, Lambda, Namespace, SNS และ State ของ Staging ยืนยัน SNS Subscription ก่อนเริ่ม และพบ Probe ปกติสามรอบก่อนจำลองเหตุ เวลาในตารางเป็นเวลาไทย ปัดระยะเวลาเป็นวินาทีตามหลักฐาน AWS และบันทึกตัวซ้อม

| เหตุ | เริ่มเหตุ | เข้า ALARM | CloudWatch ส่ง SNS | เริ่มกู้ | กลับ OK | เริ่มกู้ถึง OK |
| --- | --- | --- | --- | --- | --- | --- |
| เว็บล่ม | 00:01:12 | 00:11:51.688 (10 นาที 40 วินาที) | 00:11:51.725 | 00:11:51.206 | 00:16:51.687 | 5 นาที 0 วินาที |
| Snapshot เก่า | 00:17:27 | 00:26:39.508 (9 นาที 13 วินาที) | 00:26:39.542 | 00:26:42.099 | 00:31:39.509 | 4 นาที 57 วินาที |
| Probe หยุดส่งผล | 00:32:04.600 | 00:56:46.955 (24 นาที 42 วินาที) | 00:56:46.996 | 00:56:53.806 | 01:01:46.954 | 4 นาที 53 วินาที |

- เว็บล่มทำให้ Staging ตอบ HTTP 502 และส่ง `WebAvailable=0` สองรอบ Heartbeat ยังส่งอยู่ สอง Alarm อื่นคง `OK` เว็บกลับมา Healthy ในประมาณ 12 วินาทีหลังเริ่มกู้ ส่วน Alarm คืนสถานะหลังประเมินรอบถัดไป
- Snapshot เก่าทำให้ Python เป็น `stale` และออกจุด `SnapshotsFresh=0` สองรอบ ขณะที่ Ubuntu และ PostgreSQL ยังสดและ `/health` ตอบ 200 สอง Alarm อื่นคง `OK` หลังคืน SQLite เดิม Staging กลับมา Healthy ในประมาณ 11 วินาที
- เมื่อหยุด Schedule เว็บ Staging ยังตอบ 200 และ Snapshot สดครบ `probe-silent` เข้า `ALARM` เพียงตัวเดียว ส่วนอีกสองตัวเป็น `INSUFFICIENT_DATA` ตรวจ Metric แบบจัดแนวคาบพบ Heartbeat ล่าสุดที่ 00:30 ขาดห้าคาบตั้งแต่ 00:35 ถึง 00:55 และกลับมาในคาบ 01:00 หลังเปิด Schedule เวลา 00:56:57.237 การตรวจ Heartbeat หายจึงควรเผื่อใกล้ 25 นาทีสำหรับกติกาชุดนี้ CloudWatch อาจพิจารณาจุดเก่าในช่วงประเมิน [การประเมินเมื่อ Metric หาย](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/alarms-and-missing-data.html)
- Alarm History บันทึกการส่ง SNS ทั้ง `ALARM` และ `OK` ครบสามเหตุ เวลาถึงกล่อง Gmail ด้านล่างมาจากผู้รับแยกจากเวลาที่ CloudWatch ส่ง SNS
- ตรวจ Public HTTPS เฉพาะ `/` และ `/health` ก่อน ระหว่าง และหลังการซ้อม และยืนยัน Staging กลับมาใช้ Image กับ SQLite mount เดิม
- ปิด Schedule และ Alarm actions ของ Staging หลังจบรอบ ตรวจ Destroy Plan และถอดทรัพยากรใน State รอบซ้อมครบ 13 รายการ พร้อมลบ SNS Topic ที่สร้างแยก ตรวจซ้ำว่า State ว่าง, Alarms, Schedule group, Log Group และ SNS Topic ถูกถอด ไฟล์ SQLite จำลองถูกลบ และ Restore Timer หยุดแล้ว ตรวจ HTTPS หน้าแรกกับ `/health` หลังถอดผ่านทั้ง Staging และ Public โดยมี Snapshot สดครบ Public Terraform Plan ยังอยู่ระหว่างรอตรวจ

เก็บหลักฐานรายเหตุและคาบ Metric ที่จัดแนวแล้วใน `data/staging-monitoring-5m/rehearsal-results.json` พร้อม `postflight.json` และ `alarm-history.json` ใน workspace เวลาเปลี่ยนสถานะอ้างอิง Alarm History ส่วนเวลาที่ Probe กลับมาอ้างอิงคาบ Metric ที่จัดแนว 5 นาที

### เวลาอีเมลที่ผู้รับยืนยัน

| อีเมลสถานะ ALARM | เวลา Gmail (ไทย) | จากเริ่มเหตุถึงกล่องเมล |
| --- | --- | --- |
| `web-down` | 00:11 | น้อยกว่า 10 นาที 48 วินาที |
| `snapshots-stale` | 00:26 | น้อยกว่า 9 นาที 33 วินาที |
| `probe-silent` | 00:56 | น้อยกว่า 24 นาที 56 วินาที |

เวลา Gmail ที่ผู้รับเห็นมีความละเอียดระดับนาที ทั้งสามฉบับมาถึงในนาทีเดียวกับการส่ง SNS ใช้ต้นนาทีถัดไปเป็นขอบบนของเวลาถึงกล่องเมล จึงยังระบุความหน่วงการส่งอีเมลเป็นวินาทีแน่นอนไม่ได้ ผู้รับแจ้งอีกฉบับเวลา 01:01 ซึ่งสอดคล้องกับนาทีที่ SNS ส่งสถานะ `OK` ของ `probe-silent`
