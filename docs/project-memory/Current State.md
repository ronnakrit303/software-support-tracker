# Current State

อัปเดต 2026-12-26 เขตเวลา Asia/Bangkok

## ยืนยันแล้ว

- Clone [GitHub Repository](https://github.com/ronnakrit303/software-support-tracker) ลง Workspace ของโปรเจกต์แล้ว และยืนยันว่า `origin` ตรงกัน ตอนตั้งต้น `main` ยังไม่มี Commit แรก
- เอกสาร Project Memory ผ่านการตรวจตาม [Issue #1](https://github.com/ronnakrit303/software-support-tracker/issues/1) ดูสถานะการนำเข้า `main` ได้ที่ [PR #9](https://github.com/ronnakrit303/software-support-tracker/pull/9)
- ผู้ใช้อนุมัติ [[Architecture]] ฉบับละเอียด และเลือกเก็บ Project Memory เป็น Obsidian Vault ใน Repo
- [GitHub Project](https://github.com/users/ronnakrit303/projects/3) เชื่อมกับ Repo แล้ว ใช้บอร์ดตรวจสถานะของ Issue ล่าสุด และค้นลิงก์ของแต่ละงานใน [[Task and Progress]]
- Issues #1–#8 และ PR #9 ใช้หัวข้อภาษาอังกฤษและเนื้อหาภาษาไทยตามแนวทางใน [[Knowledge Base]]
- ระยะปัจจุบันคือเตรียมเอกสารและ Workflow สำหรับรับช่วงงาน รายการส่งมอบและหลักฐานอยู่ใน [[Task and Progress]] และ [[Session Log]]
- การพัฒนาแอป, Jenkins Pipeline และ Terraform อยู่ในแผน ยังไม่มีการรัน Test ของแอปหรือยืนยันการ Deploy สำหรับโปรเจกต์นี้

## รอตัดสินใจ

- เวลาที่จะเริ่ม Local MVP และเกณฑ์การให้สถานะใกล้หมดการสนับสนุน รวมกรณีข้อมูลล้าสมัย
- ตำแหน่ง Jenkins Controller, CI Agent และ Deploy Agent สำหรับ Pipeline ที่จะใช้จริง
- งบและ DNS สำหรับการเปิดเว็บบน AWS ให้ดำเนินการตอนเจ้าของโปรเจกต์อนุมัติการเปิดใช้ Cloud

## ขั้นถัดไป

หลังผู้ใช้ให้เริ่ม Local MVP ให้กำหนดวิธีแปลงข้อมูล support ของทั้งสามผลิตภัณฑ์และเตรียม Fixtures ก่อนเริ่มหน้าเปรียบเทียบ ดู [[Requirements]] และงาน **T03** ใน [[Task and Progress]] ส่วน [[Known Issues]] ระบุประเด็นที่ต้องตรวจระหว่างทำ
