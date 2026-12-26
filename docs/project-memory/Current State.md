# Current State

อัปเดต 2026-12-26 เขตเวลา Asia/Bangkok

## ยืนยันแล้ว

- Clone [GitHub Repository](https://github.com/ronnakrit303/software-support-tracker) ลง Workspace ของโปรเจกต์แล้ว และยืนยันว่า `origin` ตรงกัน ตอนตั้งต้น `main` ยังไม่มี Commit แรก
- เอกสาร Project Memory ผ่านการตรวจตาม [Issue #1](https://github.com/ronnakrit303/software-support-tracker/issues/1) และ Merge เข้า `main` ผ่าน [PR #9](https://github.com/ronnakrit303/software-support-tracker/pull/9)
- ผู้ใช้อนุมัติ [[Architecture]] ฉบับละเอียด และเลือกเก็บ Project Memory เป็น Obsidian Vault ใน Repo
- [GitHub Project](https://github.com/users/ronnakrit303/projects/3) เชื่อมกับ Repo แล้ว ใช้บอร์ดตรวจสถานะของ Issue ล่าสุด และค้นลิงก์ของแต่ละงานใน [[Task and Progress]]
- Issues #1–#8 และ PR #9 ใช้หัวข้อภาษาอังกฤษและเนื้อหาภาษาไทยตามแนวทางใน [[Knowledge Base]]
- ผู้ใช้ให้เริ่ม [Issue #2](https://github.com/ronnakrit303/software-support-tracker/issues/2) แล้ว ตรวจเอกสารทางการและตัวอย่าง API ของสามผลิตภัณฑ์ จัดทำ [[Lifecycle Rules]] และ Fixtures ใน Branch `test/lifecycle-fixtures` สำหรับตรวจใน PR
- การพัฒนาแอป, Jenkins Pipeline และ Terraform อยู่ในแผน ยังไม่มีการรัน Test ของแอปหรือยืนยันการ Deploy สำหรับโปรเจกต์นี้

## รอตัดสินใจ

- ทบทวนข้อเสนอเตือนล่วงหน้า 90 วัน ข้อมูลล้าสมัยตั้งแต่ 48 ชั่วโมง และการแสดงผลเมื่อแหล่งทางการระบุแค่เดือน ดู [[Lifecycle Rules]]
- ตำแหน่ง Jenkins Controller, CI Agent และ Deploy Agent สำหรับ Pipeline ที่จะใช้จริง
- งบและ DNS สำหรับการเปิดเว็บบน AWS ให้ดำเนินการตอนเจ้าของโปรเจกต์อนุมัติการเปิดใช้ Cloud

## ขั้นถัดไป

ตรวจเกณฑ์รับ [Issue #2](https://github.com/ronnakrit303/software-support-tracker/issues/2) และ Merge เมื่อเจ้าของโปรเจกต์อนุมัติ จากนั้นเริ่ม [Issue #3](https://github.com/ronnakrit303/software-support-tracker/issues/3) โดยใช้ [[Lifecycle Rules]] และ Test Fixtures ทำ classifier, updater และหน้าเปรียบเทียบตาม [[Requirements]]
