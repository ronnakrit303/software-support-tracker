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
- Local MVP ผ่านเกณฑ์รับทั้ง 5 ข้อของ [Issue #3](https://github.com/ronnakrit303/software-support-tracker/issues/3) ดูผลตรวจและ Merge ใน [PR #11](https://github.com/ronnakrit303/software-support-tracker/pull/11) รัน pytest ผ่าน 34 กรณี ตรวจ `/health` และหน้าเปรียบเทียบกับ SQLite ใหม่ตั้งแต่ยังไม่มี Snapshot จนดึงข้อมูลจริงครบสามผลิตภัณฑ์
- บันทึก [[Measurement Baseline]] สำหรับการเปิดเอกสารทางการสามแหล่ง ค่ามัธยฐานจากการวัดแบบสคริปต์ 2.787 วินาที
- Docker Compose ผ่านเกณฑ์ทั้ง 4 ข้อของ [Issue #4](https://github.com/ronnakrit303/software-support-tracker/issues/4) ดูผลตรวจและ Merge ที่ [PR #12](https://github.com/ronnakrit303/software-support-tracker/pull/12) ใช้ Image ขนาด 50.74 MB ร่วมกัน และตรวจซ้ำว่า SQLite คงอยู่เมื่อสร้าง Web Container ใหม่ ดูหลักฐานใน [[Container Verification]]
- Jenkins PR CI ผ่านเกณฑ์ทั้ง 4 ข้อของ [Issue #5](https://github.com/ronnakrit303/software-support-tracker/issues/5) ดูสถานะ Checks และ Merge ที่ [PR #14](https://github.com/ronnakrit303/software-support-tracker/pull/14) ยืนยันว่า Required Checks บน `main` ใช้กับผู้ดูแล Repo และ GitHub บล็อก PR เมื่อ pip-audit หรือ Gitleaks ล้มเหลวแยกกัน ดูผลและวิธีรันใน [[Jenkins PR CI]]

- จัดทำ [[AWS Staging Plan]] สำหรับ [Issue #6](https://github.com/ronnakrit303/software-support-tracker/issues/6) เสนอใช้ Jenkins ในเครื่องและ AWS Thailand สำหรับ Staging ประมาณการก่อนเครดิตคือ US$1.50 สำหรับ 48 ชั่วโมงเมื่อคืนทรัพยากรหลังซ้อม หรือ US$22.78 ต่อ 730 ชั่วโมง

## รอตัดสินใจ

- เจ้าของโปรเจกต์ยืนยัน Region, ตำแหน่ง Jenkins และ Deploy Agent, รอบซ้อม, งบ และ Subdomain ที่จะใช้ตาม [[AWS Staging Plan]]
- ยืนยันสถานะ AWS Account Plan และเครดิตที่บัญชีจริงผ่านเจ้าของโปรเจกต์ก่อนเริ่ม Issue #7

## ขั้นถัดไป

ตรวจและยืนยัน [[AWS Staging Plan]] ใน [Issue #6](https://github.com/ronnakrit303/software-support-tracker/issues/6) แล้วเริ่ม [Issue #7](https://github.com/ronnakrit303/software-support-tracker/issues/7) โดยส่ง Terraform Plan ให้เจ้าของตรวจก่อน Apply
