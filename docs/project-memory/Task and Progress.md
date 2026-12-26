# Task and Progress

ใช้หน้านี้อ้างอิงงานรายข้อและดูสถานะร่วมกันบน [GitHub Project](https://github.com/users/ronnakrit303/projects/3) ดู [[Current State]] สำหรับลำดับรับช่วงงาน และ [[Session Log]] สำหรับหลักฐานของแต่ละ Session

## เสร็จแล้ว

- [x] **T01** อนุมัติ Architecture และ Clone Repo ตรวจ `git remote get-url origin` และ `git status --short --branch`

- [x] **T02** จัดทำ Obsidian Project Memory และ `AGENTS.md` และตรวจครบตาม [GitHub Issue #1](https://github.com/ronnakrit303/software-support-tracker/issues/1) ติดตามการ Merge ได้จาก [PR #9](https://github.com/ronnakrit303/software-support-tracker/pull/9)

- [x] **T03 · เตรียมข้อมูลสำหรับ Local MVP** ตรวจ [[Lifecycle Rules]] และ Fixtures ครบตาม [GitHub Issue #2](https://github.com/ronnakrit303/software-support-tracker/issues/2) บันทึกการอนุมัติเกณฑ์ 90 วันและ 48 ชั่วโมงใน [PR #10](https://github.com/ronnakrit303/software-support-tracker/pull/10)

- [x] **T04 · พัฒนาและตรวจ Local MVP** ผ่านเกณฑ์ทั้ง 5 ข้อของ [Issue #3](https://github.com/ronnakrit303/software-support-tracker/issues/3) ทดสอบหน้าเปรียบเทียบและ updater ผ่าน 34 กรณี ตรวจ `/health` ด้วยข้อมูลจริงและบันทึก [[Measurement Baseline]] ดูผลตรวจใน [PR #11](https://github.com/ronnakrit303/software-support-tracker/pull/11)

## คิวงาน
- [ ] **T05 · ทดสอบ Docker · รอตรวจ PR** Build Image เดียวสำหรับเว็บและ updater ยืนยัน Bind Mount และข้อมูล SQLite ข้ามการสร้าง Container ใหม่ บันทึก Image ID และขนาด 50.74 MB ใน [[Container Verification]] [GitHub Issue #4](https://github.com/ronnakrit303/software-support-tracker/issues/4)
- [ ] **T06 · ทดสอบ Jenkins PR CI** ต่อ Ruff, pytest, pip-audit, Gitleaks และ Terraform Mock Tests ให้ส่งผลกลับ GitHub และยืนยัน Merge Gate กับ PR ทดสอบ [GitHub Issue #5](https://github.com/ronnakrit303/software-support-tracker/issues/5)
- [ ] **T07 · เลือกโฮสต์และงบ** ยืนยันตำแหน่ง Jenkins Controller และ Agents, DNS และงบ AWS ก่อนวางทรัพยากรจริง [GitHub Issue #6](https://github.com/ronnakrit303/software-support-tracker/issues/6)
- [ ] **T08 · ตรวจ Staging และ Recovery** ทดสอบ API Timeout, Deploy, Rollback, Infrastructure Drift และกู้ SQLite วัดเวลาที่ใช้จริง [GitHub Issue #7](https://github.com/ronnakrit303/software-support-tracker/issues/7)
- [ ] **T09 · เปิดเว็บและเก็บผล** เปิดใช้งานสาธารณะหลังอนุมัติ Hosting และผ่าน Health Check บันทึกการใช้งานจริงตามวิธีวัดใน [[Requirements]] [GitHub Issue #8](https://github.com/ronnakrit303/software-support-tracker/issues/8)

งานที่แตะ AWS จริงผูกกับผลจาก T07
