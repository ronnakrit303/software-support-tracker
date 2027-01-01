# Known Issues

## ปัญหาที่พบและตรวจสอบแล้ว

ช่วงย้ายแชตไปยัง Workspace ใหม่ โฟลเดอร์เขียนได้แต่ยังไม่มี `.git` แก้โดย Clone Repo ลงโฟลเดอร์เดียวกัน ตรวจด้วย `git rev-parse --show-toplevel` และ `git remote get-url origin` แล้วผ่าน ดู [[Session Log]]

Local MVP ผ่านการทดสอบการเก็บ Snapshot เดิมเมื่อ Timeout, HTTP error หรือข้อมูลวันที่ผิดรูป และแสดง **รอข้อมูล** เมื่อยังไม่มี Snapshot ดูผลตรวจใน [[Session Log]]

รอบ [Issue #79](https://github.com/ronnakrit303/software-support-tracker/issues/79) พบว่าตัวช่วย Backup บน Staging ใช้เงื่อนไข Snapshot สามผลิตภัณฑ์จากรุ่นเดิม ซิงก์ `sqlite_tools.py` ให้ตรง `main` แล้วตรวจ Online Backup และกู้คืนครบสิบผลิตภัณฑ์ ดู [[Staging Rehearsal]]

Build #2 หมดเวลาที่ Stage รอผล Staging หลัง Jenkins หยุดกลางงาน เปิด Controller และ Release Agent กลับแล้วซ้อมใหม่ใน Build #3 ฝั่ง Windows พบ Schannel ตรวจสถานะการเพิกถอนใบรับรอง Internal CA ไม่ได้ จึงใช้ Python TLS ที่ระบุ CA และตรวจชื่อโฮสต์ ตัวรับผล Jenkins อ่าน Input ID ที่ API รายงานก่อนเรียกยืนยัน เพราะ Jenkins ใช้ตัวพิมพ์ใหญ่ใน ID ที่สร้างขึ้น ดู [[Staging Rehearsal]]

เมื่อหน้าแรกนิ่งบนเครื่องพัฒนา ตรวจพบว่า Windows ปิด Animation effects เปิดกลับและตรวจค่าได้แล้ว Chrome ใน Preview วาด SVG และ WebGL ต่อเนื่องเมื่อเบราว์เซอร์ให้เล่น และหยุดในโหมดลดการเคลื่อนไหว ดู [[Session Log]]

## ประเด็นที่ยังต้องแก้หรือยืนยัน

| ประเด็น | วิธีตรวจหรือเกณฑ์ปิดประเด็น |
| --- | --- |
| Public Probe ของ pilot เดิมรายงานเว็บล่มเมื่อแบบฟอร์มย้ายไป `/catalog` | แก้และ Deploy บน Public แล้ว ตรวจ HTTPS และยืนยันว่า `web-down` กลับ `OK` ขณะทดสอบหลังจบ pilot ดู [[Public Probe Incident 2026-12-30]] และ [[Public Monitoring Plan]] |
| Feed ระบุวันละเอียดกว่าข้อมูลทางการ หรือระบุคนละช่วง | มีตัวอย่าง Ubuntu 22.04 และ Python 3.11 ใน [[Lifecycle Rules]] ใช้ Fixtures ตรวจว่า classifier ใช้ความละเอียดจากผู้ดูแล |
| แหล่งข้อมูลภายนอกอาจล่มหรือเปลี่ยน schema | ซ้อม Read Timeout บน Staging แล้ว ยืนยันว่า HTTPS ยังแสดง Snapshot เดิมทั้งสามผลิตภัณฑ์ ดู [[Staging Rehearsal]] |
| EC2 เครื่องเดียวมีช่วงหยุดเมื่อโฮสต์ล้ม | ซ้อมสร้างเครื่องทดแทนและ Restore จาก S3 ใน Staging แล้ววัดเวลา |
| การเปิดเว็บด้วย DNS และ Deploy Role ระยะยาว | รอบซ้อมใช้ Internal CA กับ Host Publisher ที่เจ้าของอนุมัติ การเปิดเว็บสาธารณะต้องระบุ Subdomain และ DNS Zone ส่วน Deploy Role อยู่ใน [[AWS Staging Plan]] |
