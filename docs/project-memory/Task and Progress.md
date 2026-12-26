# Task and Progress

ใช้หน้านี้อ้างอิงงานรายข้อและดูสถานะร่วมกันบน [GitHub Project](https://github.com/users/ronnakrit303/projects/3) ดู [[Current State]] สำหรับลำดับรับช่วงงาน และ [[Session Log]] สำหรับหลักฐานของแต่ละ Session

## เสร็จแล้ว

- [x] **T01** อนุมัติ Architecture และ Clone Repo ตรวจ `git remote get-url origin` และ `git status --short --branch`

## รอตรวจ

- [ ] **T02** Obsidian Project Memory และ `AGENTS.md` พร้อมให้ตรวจใน [Draft PR #9](https://github.com/ronnakrit303/software-support-tracker/pull/9) ซึ่งเชื่อมกับ [GitHub Issue #1](https://github.com/ronnakrit303/software-support-tracker/issues/1)

## คิวงาน

- [ ] **T03 · เตรียมข้อมูลสำหรับ Local MVP** ยืนยันความหมายของ support แต่ละชนิดจากเอกสารทางการ ทำ Fixtures ให้ครอบคลุม supported, expired, missing, extended และ failed refresh [GitHub Issue #2](https://github.com/ronnakrit303/software-support-tracker/issues/2)
- [ ] **T04 · พัฒนาและตรวจ Local MVP** ทำ FastAPI, Jinja2, SQLite และ updater ตาม [[Requirements]] ตรวจผลและวัดเวลาที่ใช้เปิดเอกสารทีละแหล่งเป็น Baseline [GitHub Issue #3](https://github.com/ronnakrit303/software-support-tracker/issues/3)
- [ ] **T05 · ทดสอบ Docker** Build Image เดียวสำหรับเว็บและ updater ทดสอบ Bind Mount, ข้อมูลคงอยู่หลังสร้าง Container ใหม่ และบันทึกขนาด Image กับพื้นที่จริง [GitHub Issue #4](https://github.com/ronnakrit303/software-support-tracker/issues/4)
- [ ] **T06 · ทดสอบ Jenkins PR CI** ต่อ Ruff, pytest, pip-audit, Gitleaks และ Terraform Mock Tests ให้ส่งผลกลับ GitHub และยืนยัน Merge Gate กับ PR ทดสอบ [GitHub Issue #5](https://github.com/ronnakrit303/software-support-tracker/issues/5)
- [ ] **T07 · เลือกโฮสต์และงบ** ยืนยันตำแหน่ง Jenkins Controller และ Agents, DNS และงบ AWS ก่อนวางทรัพยากรจริง [GitHub Issue #6](https://github.com/ronnakrit303/software-support-tracker/issues/6)
- [ ] **T08 · ตรวจ Staging และ Recovery** ทดสอบ API Timeout, Deploy, Rollback, Infrastructure Drift และกู้ SQLite วัดเวลาที่ใช้จริง [GitHub Issue #7](https://github.com/ronnakrit303/software-support-tracker/issues/7)
- [ ] **T09 · เปิดเว็บและเก็บผล** เปิดใช้งานสาธารณะหลังอนุมัติ Hosting และผ่าน Health Check บันทึกการใช้งานจริงตามวิธีวัดใน [[Requirements]] [GitHub Issue #8](https://github.com/ronnakrit303/software-support-tracker/issues/8)

T03 เป็นจุดเริ่มเมื่อผู้ใช้ให้เริ่ม Local MVP ส่วนงานที่แตะ AWS จริงผูกกับผลจาก T07
