# Deployment Security Events

[Issue #39](https://github.com/ronnakrit303/software-support-tracker/issues/39) ใช้ Deploy จริงที่ซ้อมไว้ใน [[Staging Deploy Role]] เป็นหลักฐานตรวจย้อนหลัง และใช้ Event จำลองสำหรับซ้อมแจ้งเตือน

## ตามรอย Staging Deploy

Deploy วันที่ 28 ธันวาคม 2026 ใน AWS Thailand เวลาในตารางเป็น UTC

| จุดตรวจ | หลักฐาน |
| --- | --- |
| Jenkins | `staging-release` Build #7 จบ `SUCCESS` สำหรับ commit `5651ca2` อ่าน manifest ของ `good` Image จาก Jenkins แล้วตรงกับ Image ID และ SHA-256 ของ Archive ในบันทึก Deploy |
| STS | CloudTrail พบ `AssumeRole` ของ `sst-staging-deploy` เวลา `07:59:45` เทียบ assumed-role ARN และ temporary access key ID ในหน่วยความจำแล้วตรงกับผู้เรียก SSM โดยไม่ส่งออกค่าจริง |
| S3 | อ่าน Metadata ของ Archive ภายใต้ `releases/staging/` พบ checksum ตรงกับ Jenkins manifest และ Version ID ตรงกับค่าที่ SSM รับ |
| SSM | CloudTrail พบ `SendCommand` เวลา `07:59:46` และ Command ID ตรงกับผล SSM ตรวจค่าที่ส่งทั้ง Commit SHA, Archive SHA-256, Image ID และ Object Version แล้วตรงกัน คำสั่ง `SST-Staging-DeployRelease` รุ่น 1 จบ `Success` ด้วย Response Code 0 ใช้ประมาณ 10 วินาที |
| บริการบน Staging | Smoke Test ของการ Deploy ครั้งนั้นยืนยัน HTTPS, SQLite อ่านได้ และ Snapshot สดครบสามผลิตภัณฑ์ |

หลักฐานที่ตัดข้อมูลอ่อนไหวแล้วอยู่ใน `data/deployment-security-events/build-7-trace.json` ตรวจซ้ำโดยอ่าน Jenkins manifest ของ Build #7 ใช้ CloudTrail `AssumeRole` กับ `SendCommand` ในช่วงเวลาข้างต้น อ่าน S3 `HeadObject` ด้วย Version ID จากบันทึก Deploy และเทียบกับ `ListCommands` และ `GetCommandInvocation` สำหรับ Command ID เดียวกัน

CloudTrail Event History ให้หลักฐาน Management Events 90 วัน การอ่าน Metadata ของ S3 ยืนยันตัว Archive ที่ SSM ใช้ หากต้องยืนยันผู้เขียนหรือผู้อ่าน Object จาก CloudTrail ต้องมี S3 Data Events ของ Prefix นั้น ชุดหลักฐานนี้อ่าน Event History และพบว่า `ListTrails` คืน 0 รายการตอนตรวจ [CloudTrail Event History](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/view-cloudtrail-events-console.html) · [S3 Data Events](https://docs.aws.amazon.com/AmazonS3/latest/userguide/cloudtrail-logging-s3-info.html)

## สัญญาณที่เลือกและวิธีรับมือ

เลือก `SendCommand` ที่ถูกปฏิเสธด้วย `AccessDenied` หรือ `AccessDeniedException` จาก STS Session ของ `sst-staging-deploy` ในบัญชีและ Region ของ Staging แหล่งข้อมูลคือ CloudTrail Management Event ในรูป EventBridge ผู้รับผิดชอบคือผู้ดูแล Staging Deploy

1. ค้น CloudTrail ตาม Event ID และเวลา ตรวจ STS Session, IAM Role, SSM Document กับเป้าหมาย โดยใช้ Jenkins Build ที่เกี่ยวข้องช่วยยืนยันเจตนาของงาน
2. เทียบสิทธิ์กับ [[Staging Deploy Role]] หากเกิดจากการซ้อมหรือ Policy test ที่อนุมัติ ให้บันทึกเป็นผลที่คาดไว้ หากผิด Document หรือเป้าหมาย ให้แก้ขั้นตอน Deploy และคงขอบเขตสิทธิ์ไว้ หากอธิบายไม่ได้ ให้เก็บหลักฐานและแจ้งเจ้าของ AWS เพื่อตรวจ Session กับกิจกรรมใกล้เคียง
3. เหตุอย่าง throttling หรือผล SSM ล้มเหลวหลังรับคำสั่งต้องตรวจจากผลการรันของ Jenkins และ SSM ตามประเภทเหตุ ส่วน Role อื่นหรือ Region อื่นอยู่นอกขอบเขตของสัญญาณนี้

สิทธิ์อ่านหลักฐานให้ผู้ทบทวนที่เจ้าของอนุญาตใช้ Jenkins Job/Artifact Read, CloudTrail `LookupEvents`, S3 `GetObjectVersion` สำหรับ Archive ที่ตรวจ และ SSM สิทธิ์อ่าน `ListCommands` กับ `GetCommandInvocation` เท่าที่งานต้องใช้ รอบนี้ใช้สิทธิ์อ่านที่มีอยู่ เก็บเฉพาะสรุปที่ตัดข้อมูลอ่อนไหวใน workspace ไม่ส่งออก raw CloudTrail, request parameters หรือข้อมูลผู้เข้าชม หากเปิดใช้งานต่อ ให้เจ้าของกำหนดผู้มีสิทธิ์เข้าถึงและทบทวนการเก็บหลักฐานในเครื่องหลัง 30 วัน

CloudTrail Event History อ่านได้โดยไม่มีค่าบริการเพิ่ม รอบนี้ใช้ Jenkins เดิมและมีค่า S3 Metadata ตามราคา Request ปกติ ไม่มีทรัพยากรถาวรเพิ่มจากการซ้อม หากเพิ่ม S3 Data Events ในรอบถัดไป อัตราที่ AWS ประกาศคือ US$0.10 ต่อ 100,000 events ที่ส่งไป S3 บวกค่าจัดเก็บและวิเคราะห์ [ราคา CloudTrail](https://aws.amazon.com/cloudtrail/pricing/)

## ผลซ้อมด้วย Event จำลอง

รัน `python -m ci.staging.deploy_event_rehearsal` จากราก Repo ด้วย AWS Profile สำหรับ Staging สคริปต์ใช้ `TestEventPattern` เทียบ Event จำลองกับ pattern และออกแจ้งเตือน JSON แบบย่อที่ stdout โดยไม่ส่ง Event เข้า Event Bus

| กรณี | ผลจริง |
| --- | --- |
| Role ที่กำหนดเรียก `SendCommand` และได้ `AccessDenied` หรือ `AccessDeniedException` | Match และออกแจ้งเตือน 2 กรณี |
| Deploy สำเร็จ, Role อื่น, Region อื่น, API อ่านอย่างเดียว และ throttling | ไม่ Match ทั้ง 5 กรณี |

ผลซ้อมอยู่ที่ `data/deployment-security-events/alert-rehearsal.json` และ pytest ผ่าน 77 กรณี รวมทดสอบว่า local alert มีเฉพาะชื่อสัญญาณ, case, Event ID จำลอง และผู้รับผิดชอบ [AWS TestEventPattern](https://docs.aws.amazon.com/cli/latest/reference/events/test-event-pattern.html)

หลักฐานรอบนี้ตอบได้ว่า Build ใดสร้าง Image, STS Session ใดสั่ง Deploy, Release ใดถูกส่งเข้า SSM, คำสั่งจบอย่างไร และ event แบบไหนจะถูกจัดเป็นเหตุสิทธิ์ผิดปกติ การทำ SIEM ต่อเนื่องต้องมี Event Forwarding ที่เปิดใช้งานจริง การทดสอบส่งถึงผู้รับ และหลักฐาน S3 Data Events หากต้องการตามรอยผู้เข้าถึง Object ดูผลจบ #38 ใน [[Public Monitoring Plan]] และคง #8 เปิดพร้อมพักเก็บยอด

## ตรวจค่าใช้จ่ายก่อนซ้อม CloudTrail จริง

[Issue #70](https://github.com/ronnakrit303/software-support-tracker/issues/70) ใช้ CloudTrail แบบ single-region ที่บันทึกเฉพาะ Write Management Events ชั่วคราวใน AWS Thailand และใช้กฎ EventBridge คัดเฉพาะการปฏิเสธ `SendCommand` ของ Staging Deploy Role ส่งเฉพาะชื่อสัญญาณ รหัสเหตุ เวลา และประเภทข้อผิดพลาดเข้าคิว SQS ที่จำกัดผู้ส่งไว้ที่กฎนี้ ตัวรับใช้ `SentTimestamp` และเวลาอ่านครั้งแรกของ SQS เทียบกับเวลา CloudTrail เพื่อแยกเวลาส่งจากเวลาที่ผู้รับอ่าน

ตรวจวันที่ 31 ธันวาคม 2026 พบ Free plan Active และไม่มี Trail เดิม การส่ง Management Events สำเนาแรกไป S3 ไม่มีค่า CloudTrail และ AWS Management Events บน default bus ไม่มีค่ารับเข้า ประมาณการต่ำกว่า **US$0.01** ก่อนเครดิตและภาษีสำหรับการซ้อมหนึ่งรอบ โดยเผื่อ S3 1,000 PUT/LIST ที่ US$0.0045 และข้อมูล 100 MB หนึ่งชั่วโมง กับ SQS Standard 1,000 requests ที่ US$0.00034 ตาม AWS Price List ของ Region Trail เก็บ Write Management Events ระดับบัญชีใน Region นี้ชั่วคราว ส่วนกฎแจ้งเตือนเจาะจงบทบาท Staging เก็บเฉพาะสรุปที่ตัดข้อมูลอ่อนไหวก่อนถอดทรัพยากร

ผลซ้อมจริงวันที่ 31 ธันวาคม 2026 ยืนยันว่า `AccessDenied` ถึง SQS ใน 29.6 วินาที กรณีควบคุมผ่านโดยไม่แจ้งเตือน ปิดกฎ หยุด Trail และถอดทรัพยากรชั่วคราวแล้ว ดู [[Staging Live Alert Rehearsal]] หลักฐานการประเมินอยู่ที่ `data/staging-live-alert-70/cost.md` ใน workspace

[CloudTrail](https://aws.amazon.com/cloudtrail/pricing/) · [EventBridge](https://aws.amazon.com/eventbridge/pricing/) · [S3](https://aws.amazon.com/s3/pricing/) · [SQS](https://aws.amazon.com/sqs/pricing/)
