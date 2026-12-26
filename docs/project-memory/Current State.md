# Current State

อัปเดต 2026-12-26 เขตเวลา Asia/Bangkok

## ยืนยันแล้ว

- Clone [GitHub Repository](https://github.com/ronnakrit303/software-support-tracker) ลง Workspace ของโปรเจกต์แล้ว และยืนยันว่า `origin` ตรงกัน ตอนตั้งต้น `main` ยังไม่มี Commit แรก
- `main` มี Commit ตั้งต้น `06a1299` สำหรับ README แล้ว ส่วนเอกสาร Memory เตรียมไว้บน branch `docs/project-memory` เพื่อให้เจ้าของโปรเจกต์ตรวจ
- ผู้ใช้อนุมัติ [[Architecture]] ฉบับละเอียด และเลือกเก็บ Project Memory เป็น Obsidian Vault ใน Repo
- เปิด [GitHub Issues](https://github.com/ronnakrit303/software-support-tracker/issues) สำหรับเอกสารและงาน MVP แล้ว ดูลิงก์รายงานใน [[Task and Progress]]
- ระยะปัจจุบันคือเตรียมเอกสารและ Workflow สำหรับรับช่วงงาน รายการส่งมอบและหลักฐานอยู่ใน [[Task and Progress]] และ [[Session Log]]
- การพัฒนาแอป, Jenkins Pipeline และ Terraform อยู่ในแผน ยังไม่มีการรัน Test ของแอปหรือยืนยันการ Deploy สำหรับโปรเจกต์นี้

## รอตัดสินใจ

- เวลาที่จะเริ่ม Local MVP และเกณฑ์การให้สถานะใกล้หมดการสนับสนุน รวมกรณีข้อมูลล้าสมัย
- ตำแหน่ง Jenkins Controller, CI Agent และ Deploy Agent สำหรับ Pipeline ที่จะใช้จริง
- งบและ DNS สำหรับการเปิดเว็บบน AWS ให้ดำเนินการตอนเจ้าของโปรเจกต์อนุมัติการเปิดใช้ Cloud

## ขั้นถัดไป

หลังผู้ใช้ให้เริ่ม Local MVP ให้กำหนดวิธีแปลงข้อมูล support ของทั้งสามผลิตภัณฑ์และเตรียม Fixtures ก่อนเริ่มหน้าเปรียบเทียบ ดู [[Requirements]] และงาน **T03** ใน [[Task and Progress]] ส่วน [[Known Issues]] ระบุประเด็นที่ต้องตรวจระหว่างทำ
