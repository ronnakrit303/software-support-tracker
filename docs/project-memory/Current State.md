# Current State

อัปเดต 2026-12-27 เขตเวลา Asia/Bangkok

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

- เจ้าของอนุมัติ [[AWS Staging Plan]] สำหรับ [Issue #6](https://github.com/ronnakrit303/software-support-tracker/issues/6) ในขอบเขตแผนของ [PR #15](https://github.com/ronnakrit303/software-support-tracker/pull/15) ใช้ AWS Thailand 48 ชั่วโมง งบ US$5 ก่อนเครดิต ใช้ Jenkins ในเครื่องและ Deploy Agent บน Linux VM รวมถึง A record ใน DNS ของโดเมนที่เจ้าของควบคุม ประมาณการรอบซ้อมคือ US$1.50 เมื่อเลิกใช้ทรัพยากรหลังซ้อม

- เตรียม Terraform root ที่ `infra/staging/` สำหรับ [Issue #7](https://github.com/ronnakrit303/software-support-tracker/issues/7) แล้ว ดูรายการทรัพยากร ผล Mock Plan และขั้นตรวจซ้ำใน [[Terraform Plan Review]]
- เจ้าของอนุมัติ Mock Plan แล้ว สร้าง AWS CLI Profile เฉพาะ Staging โดยตั้ง Region เป็น AWS Thailand และตรวจ Terraform บน Windows ผ่าน
- ยืนยันตัวตนและอ่านข้อมูลจากบัญชี Staging ได้แล้ว Saved Plan บน AWS Thailand แสดงเพิ่ม 31 เปลี่ยน 0 ลบ 0 ตรงกับ Mock Plan ดู [[Terraform Plan Review]] สำหรับการตรวจใน [PR #16](https://github.com/ronnakrit303/software-support-tracker/pull/16)

## รอตัดสินใจ

- รอเจ้าของตรวจรายการใน Saved Plan จากบัญชีจริง ยืนยัน State Backend สำหรับขั้น Apply อีกครั้ง ส่วน Subdomain จริงและ DNS Zone ใช้ก่อนซ้อม HTTPS

## ขั้นถัดไป

ตาม [[Terraform Plan Review]] ใน [Issue #7](https://github.com/ronnakrit303/software-support-tracker/issues/7) สร้างแผนจาก State Backend ที่จะใช้จริงเพื่อให้เจ้าของอนุมัติ Apply จากนั้นทดสอบเส้นทางจาก Deploy VM ถึง Jenkins Controller และซ้อม Deploy กับ Recovery ตามเกณฑ์ Issue
