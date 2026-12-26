# Known Issues

## ปัญหาที่พบและตรวจสอบแล้ว

ช่วงย้ายแชตไปยัง Workspace ใหม่ โฟลเดอร์เขียนได้แต่ยังไม่มี `.git` แก้โดย Clone Repo ลงโฟลเดอร์เดียวกัน ตรวจด้วย `git rev-parse --show-toplevel` และ `git remote get-url origin` แล้วผ่าน ดู [[Session Log]]

Local MVP ผ่านการทดสอบการเก็บ Snapshot เดิมเมื่อ Timeout, HTTP error หรือข้อมูลวันที่ผิดรูป และแสดง **รอข้อมูล** เมื่อยังไม่มี Snapshot ดูผลตรวจใน [[Session Log]]

## ประเด็นที่ยังต้องแก้หรือยืนยัน

| ประเด็น | วิธีตรวจหรือเกณฑ์ปิดประเด็น |
| --- | --- |
| Feed ระบุวันละเอียดกว่าข้อมูลทางการ หรือระบุคนละช่วง | มีตัวอย่าง Ubuntu 22.04 และ Python 3.11 ใน [[Lifecycle Rules]] ใช้ Fixtures ตรวจว่า classifier ใช้ความละเอียดจากผู้ดูแล |
| แหล่งข้อมูลภายนอกอาจล่มหรือเปลี่ยน schema | ทดสอบการคง Snapshot และข้อความบนเว็บในเครื่องแล้ว ซ้อม Timeout บน Staging ใน Issue #7 |
| EC2 เครื่องเดียวมีช่วงหยุดเมื่อโฮสต์ล้ม | ซ้อมสร้างเครื่องทดแทนและ Restore จาก S3 ใน Staging แล้ววัดเวลา |
| ค่าตั้งจริงของ Staging ที่ต้องตรวจใน Issue #7 | ระบุ Subdomain และผู้ดูแล DNS Zone ตรวจสิทธิ์ของบัญชี AWS และทดสอบการเชื่อม Deploy VM กับ Controller ที่ปัจจุบันฟังบน Loopback ตาม [[AWS Staging Plan]] |
| Saved Plan รอบตรวจจากบัญชีจริงใช้ Local Backend | ใช้ State Backend ที่จะใช้จริงในการสร้างแผนให้เจ้าของอนุมัติ Apply ดู [[Terraform Plan Review]] |
