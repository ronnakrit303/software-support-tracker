# Current State

อัปเดต 2026-12-26 เขตเวลา Asia/Bangkok

## ยืนยันแล้ว

- Clone [GitHub Repository](https://github.com/ronnakrit303/software-support-tracker) ลง Workspace ของโปรเจกต์แล้ว และยืนยันว่า `origin` ตรงกัน ตอนตั้งต้น `main` ยังไม่มี Commit แรก
- เอกสาร Project Memory ผ่านการตรวจตาม [Issue #1](https://github.com/ronnakrit303/software-support-tracker/issues/1) และ Merge เข้า `main` ผ่าน [PR #9](https://github.com/ronnakrit303/software-support-tracker/pull/9)
- ผู้ใช้อนุมัติ [[Architecture]] ฉบับละเอียด และเลือกเก็บ Project Memory เป็น Obsidian Vault ใน Repo
- [GitHub Project](https://github.com/users/ronnakrit303/projects/3) เชื่อมกับ Repo แล้ว ใช้บอร์ดตรวจสถานะของ Issue ล่าสุด และค้นลิงก์ของแต่ละงานใน [[Task and Progress]]
- Issues #1–#8 และ PR #9 ใช้หัวข้อภาษาอังกฤษและเนื้อหาภาษาไทยตามแนวทางใน [[Knowledge Base]]
- [[Lifecycle Rules]] และ Test Fixtures ผ่านเกณฑ์รับ [Issue #2](https://github.com/ronnakrit303/software-support-tracker/issues/2) ดูผลตรวจและ Merge ที่ [PR #10](https://github.com/ronnakrit303/software-support-tracker/pull/10)
- เจ้าของโปรเจกต์อนุมัติให้เตือนเมื่อเหลือไม่เกิน 90 วัน และแสดงว่าข้อมูลล้าสมัยเมื่อ Snapshot อายุครบ 48 ชั่วโมง ดู [[Decision Log]]
- Local MVP ของ [Issue #3](https://github.com/ronnakrit303/software-support-tracker/issues/3) พร้อมตรวจใน Branch `feat/local-comparison-mvp` มีหน้าเปรียบเทียบ FastAPI/Jinja2, updater แยกตามผลิตภัณฑ์, SQLite และ `/health` รัน pytest ผ่าน 34 กรณีและเปิดเว็บด้วยข้อมูลจาก API จริงในเครื่องแล้ว
- บันทึก [[Measurement Baseline]] สำหรับการเปิดเอกสารทางการสามแหล่ง ค่ามัธยฐานจากการวัดแบบสคริปต์ 2.787 วินาที

## รอตัดสินใจ

- ตำแหน่ง Jenkins Controller, CI Agent และ Deploy Agent สำหรับ Pipeline ที่จะใช้จริง
- งบและ DNS สำหรับการเปิดเว็บบน AWS ให้ดำเนินการตอนเจ้าของโปรเจกต์อนุมัติการเปิดใช้ Cloud

## ขั้นถัดไป

ตรวจและ Merge งาน [Issue #3](https://github.com/ronnakrit303/software-support-tracker/issues/3) หลังเจ้าของโปรเจกต์อนุมัติ แล้วใช้คำสั่งรันเว็บและ updater จาก README สำหรับงาน Docker ใน [Issue #4](https://github.com/ronnakrit303/software-support-tracker/issues/4) ตาม [[Architecture]]
