# Task and Progress

ใช้หน้านี้อ้างอิงงานรายข้อและดูสถานะร่วมกันบน [GitHub Project](https://github.com/users/ronnakrit303/projects/3) ดู [[Current State]] สำหรับลำดับรับช่วงงาน และ [[Session Log]] สำหรับหลักฐานของแต่ละ Session

## เสร็จแล้ว

- [x] **T01** อนุมัติ Architecture และ Clone Repo ตรวจ `git remote get-url origin` และ `git status --short --branch`

- [x] **T02** จัดทำ Obsidian Project Memory และ `AGENTS.md` และตรวจครบตาม [GitHub Issue #1](https://github.com/ronnakrit303/software-support-tracker/issues/1) ติดตามการ Merge ได้จาก [PR #9](https://github.com/ronnakrit303/software-support-tracker/pull/9)

- [x] **T03 · เตรียมข้อมูลสำหรับ Local MVP** ตรวจ [[Lifecycle Rules]] และ Fixtures ครบตาม [GitHub Issue #2](https://github.com/ronnakrit303/software-support-tracker/issues/2) บันทึกการอนุมัติเกณฑ์ 90 วันและ 48 ชั่วโมงใน [PR #10](https://github.com/ronnakrit303/software-support-tracker/pull/10)

- [x] **T04 · พัฒนาและตรวจ Local MVP** ผ่านเกณฑ์ทั้ง 5 ข้อของ [Issue #3](https://github.com/ronnakrit303/software-support-tracker/issues/3) ทดสอบหน้าเปรียบเทียบและ updater ผ่าน 34 กรณี ตรวจ `/health` ด้วยข้อมูลจริงและบันทึก [[Measurement Baseline]] ดูผลตรวจใน [PR #11](https://github.com/ronnakrit303/software-support-tracker/pull/11)

- [x] **T05 · ทดสอบ Docker** ตรวจครบทั้ง 4 ข้อของ [Issue #4](https://github.com/ronnakrit303/software-support-tracker/issues/4) ยืนยัน Image เดียวสำหรับเว็บและ updater, SQLite คงอยู่เมื่อสร้าง Container ใหม่ และมีคำสั่งทำซ้ำ ดูผลตรวจใน [PR #12](https://github.com/ronnakrit303/software-support-tracker/pull/12) และ Image ID กับขนาดที่วัดใน [[Container Verification]]

- [x] **T06 · ทดสอบ Jenkins PR CI** ตรวจครบ 4 ข้อของ [Issue #5](https://github.com/ronnakrit303/software-support-tracker/issues/5) ยืนยัน Required Checks ทั้งสองบน Commit ของ [PR #14](https://github.com/ronnakrit303/software-support-tracker/pull/14) และตรวจหลักฐานว่าทั้งสองสามารถบล็อก Merge ได้เมื่อทดสอบทีละตัว ดู [[Jenkins PR CI]]
- [x] **T07 · เลือกโฮสต์และงบ** เจ้าของอนุมัติ Region, งบรอบซ้อม, ตำแหน่ง Jenkins และวิธีจัดการ DNS ใน [[AWS Staging Plan]] ตรวจแผนและขอบเขตสิทธิ์ใน [PR #15](https://github.com/ronnakrit303/software-support-tracker/pull/15) สำหรับ [Issue #6](https://github.com/ronnakrit303/software-support-tracker/issues/6)
- [x] **T08 · ตรวจ Staging และ Recovery** ตรวจรับครบ 5 เกณฑ์ของ [Issue #7](https://github.com/ronnakrit303/software-support-tracker/issues/7) ใน [PR #16](https://github.com/ronnakrit303/software-support-tracker/pull/16) ผล Infrastructure อยู่ใน [[Terraform Plan Review]] และ Jenkins Release Build #3 ยืนยัน HTTPS, API Timeout, Rollback และ Restore ตาม [[Staging Rehearsal]]
- [x] **T10 · Upgrade Planner เฟส A** ตรวจครบ 5 เกณฑ์ของ [Issue #19](https://github.com/ronnakrit303/software-support-tracker/issues/19) และ Merge [PR #20](https://github.com/ronnakrit303/software-support-tracker/pull/20) เข้า `main` แล้ว ดูหลักฐานใน [[Session Log]] และขั้นตรวจ Staging ก่อน Release ใน [[Upgrade Planner Plan]]
- [x] **T11 · ซ้อม Release ของ Upgrade Planner** ทำตาม [Issue #22](https://github.com/ronnakrit303/software-support-tracker/issues/22) ครบจาก Jenkins Build #5 ตรวจผล HTTPS, มือถือ และตัวนับแยกบน EC2 แล้ว ดู [[Staging Rehearsal]]
- [x] **T12 · เปิด Upgrade Planner บน Public** ทำตาม [Issue #24](https://github.com/ronnakrit303/software-support-tracker/issues/24) ส่ง Image เดียวกับ Staging ผ่าน S3 และ SSM ตรวจจากภายนอกและยืนยัน Smoke Test ไม่เพิ่มยอด ดู [[Public Launch and Measurement]]
- [x] **T13 · ปรับ UX/UI ของ Software Catalog และ Compare** ตรวจครบ 5 เกณฑ์ของ [Issue #25](https://github.com/ronnakrit303/software-support-tracker/issues/25) และ Merge [PR #26](https://github.com/ronnakrit303/software-support-tracker/pull/26) เข้า `main` แล้ว ดู [[Session Log]] สำหรับผลตรวจและ [[Current State]] สำหรับการปล่อย
- [x] **T14 · ซ้อม Staging สำหรับ UI จาก PR #26** ตรวจครบตาม [Issue #28](https://github.com/ronnakrit303/software-support-tracker/issues/28) บันทึกผลใน [[Staging Rehearsal]]
- [x] **T15 · เปิด UI จาก PR #26 บน Public** ตรวจครบตาม [Issue #30](https://github.com/ronnakrit303/software-support-tracker/issues/30) บันทึกผล Jenkins Build #6 และตัวนับก่อนกับหลัง Smoke Test ใน [[Public Launch and Measurement]]
- [x] **T16 · ซ้อม Monitoring และ Email Alert** ตรวจครบ 4 เกณฑ์ของ [Issue #31](https://github.com/ronnakrit303/software-support-tracker/issues/31) ทั้ง Probe, การซ้อมสองเหตุ, ผลจาก Gmail, Public Health และการถอดทรัพยากร ดู [[Monitoring and Alerting]] และผล Required Checks ใน [PR #32](https://github.com/ronnakrit303/software-support-tracker/pull/32)
- [x] **T17 · ตรวจ Image ก่อน Deploy และซ้อมแก้ช่องโหว่** ตรวจครบ 4 เกณฑ์ของ [Issue #33](https://github.com/ronnakrit303/software-support-tracker/issues/33) ยืนยัน SBOM และ Trivy report, ผลก่อน–หลัง, Image ที่รันบน Staging และขั้นตอนรับช่วงใน [[Release Security]] ดูผล Checks และ Merge ที่ [PR #42](https://github.com/ronnakrit303/software-support-tracker/pull/42)
- [x] **T19 · เปิดใช้ Staging Deploy Role** ตรวจครบ 4 เกณฑ์ของ [Issue #34](https://github.com/ronnakrit303/software-support-tracker/issues/34) จาก Plan ที่อนุมัติ, IAM policy simulation, การ Deploy จริงด้วย STS และการตรวจ PR Agent กับ runbook ดู [[Staging Deploy Role]] และ [PR #43](https://github.com/ronnakrit303/software-support-tracker/pull/43)
- [x] **T20 · ทบทวน Threat Model ของ Release** ตรวจครบทั้ง 4 เกณฑ์ของ [Issue #35](https://github.com/ronnakrit303/software-support-tracker/issues/35) ทั้ง DFD, การจัดลำดับ 7 ความเสี่ยง, หลักฐานและขั้นตอนทบทวน ดู [[Threat Model]] และ [PR #44](https://github.com/ronnakrit303/software-support-tracker/pull/44)
- [x] **T21 · เพิ่ม Python SAST แบบรายงานผล** ตรวจครบ 4 เกณฑ์ของ [Issue #36](https://github.com/ronnakrit303/software-support-tracker/issues/36) ทั้งเวอร์ชันและขอบเขต, รายงาน Jenkins/GitHub, Fixture `B101` และแนวทางทบทวน findings ดู [[Python SAST]] และ [PR #45](https://github.com/ronnakrit303/software-support-tracker/pull/45)
- [x] **T22 · ตรวจ Passive DAST บน Docker** ตรวจครบ 4 เกณฑ์ของ [Issue #37](https://github.com/ronnakrit303/software-support-tracker/issues/37) ทั้งขอบเขต, หลักฐานเทียบ Image ID, ผลตรวจซ้ำหลังแก้ `nosniff` และ runbook ดู [[Passive DAST]] และ [PR #46](https://github.com/ronnakrit303/software-support-tracker/pull/46)

- [x] **T24 · ตรวจเหตุการณ์ด้านความปลอดภัยของ Deploy** ตรวจรับ [Issue #39](https://github.com/ronnakrit303/software-support-tracker/issues/39) ครบ 4 เกณฑ์ ยืนยันหลักฐาน Build #7 และซ้อม Trigger 2 จาก 7 กรณีผ่าน EventBridge ดู [[Deployment Security Events]] และ [PR #48](https://github.com/ronnakrit303/software-support-tracker/pull/48)

- [x] **T25 · ตรวจช่องโหว่ของ Image ที่ Deploy แล้ว** ตรวจรับ [Issue #41](https://github.com/ronnakrit303/software-support-tracker/issues/41) ครบ 4 เกณฑ์ ตรวจซ้ำจาก Archive ของ Jenkins Build #7 ได้ผลเดิม รายการที่ต้องทบทวนและวิธีติดตามอยู่ใน [[Deployed Release Inventory]] ดู Checks ใน [PR #49](https://github.com/ronnakrit303/software-support-tracker/pull/49)

- [x] **T26 · ประเมิน Enterprise Security สำหรับ Portfolio** ตรวจรับ [Issue #40](https://github.com/ronnakrit303/software-support-tracker/issues/40) ครบ 4 เกณฑ์ ดูราคา เงื่อนไขก่อนทดลอง และหลักฐานที่ตรวจได้ใน [[Enterprise Security Assessment]] และ [PR #50](https://github.com/ronnakrit303/software-support-tracker/pull/50) แยกงาน kind ไปที่ T27 ตามที่เจ้าของเลือก

- [x] **T27 · ซ้อม Kubernetes บน kind** ตรวจรับ [Issue #51](https://github.com/ronnakrit303/software-support-tracker/issues/51) ครบ 5 เกณฑ์ ซ้อมซ้ำบน Cluster ใหม่แล้ว `/health` ผ่าน Image เปลี่ยนและย้อนกลับได้ ส่วน Pod ใหม่ยังอ่าน SQLite จาก PVC เดิม ดู [[Kubernetes Lab]] และ [PR #52](https://github.com/ronnakrit303/software-support-tracker/pull/52)

- [x] **T28 · อัปเดต Architecture** ตรวจรับ [Issue #53](https://github.com/ronnakrit303/software-support-tracker/issues/53) ครบ 3 เกณฑ์ เทียบภาพกับการตั้งค่าและผลซ้อม ตรวจ PNG และลิงก์ใน [[Architecture]] ดู [PR #54](https://github.com/ronnakrit303/software-support-tracker/pull/54)

- [x] **T29 · ปรับ README สำหรับ Portfolio** ตรวจรับ [Issue #55](https://github.com/ronnakrit303/software-support-tracker/issues/55) ครบ 4 เกณฑ์ใน [PR #56](https://github.com/ronnakrit303/software-support-tracker/pull/56) ตรวจการแสดงผลบน GitHub, ภาพตัวอย่าง, ลิงก์หลักฐาน และคำสั่งรันเดิมใน [README](../../README.md)

- [x] **T30 · แสดงภาพ Architecture ฉบับที่เลือก** ตรวจรับ [Issue #57](https://github.com/ronnakrit303/software-support-tracker/issues/57) ครบ 4 เกณฑ์ เทียบ PNG และ SVG กับภาพที่เลือก และยืนยันการแสดงภาพทันทีใน [README](../../README.md) และ [[Architecture]] ดู [PR #58](https://github.com/ronnakrit303/software-support-tracker/pull/58)

- [x] **T23 · ซ้อมและตรวจการหยุด Public Monitoring pilot** [Issue #38](https://github.com/ronnakrit303/software-support-tracker/issues/38) ยืนยันการรับอีเมลตอนเปิด pilot แล้ว ตรวจ CloudTrail, Alarm History และ Heartbeat หลังครบกำหนดแล้ว ดู [[Public Monitoring Plan]]
- [x] **T36 · แก้ Public Probe ให้ตรงกับหน้าเว็บปัจจุบัน** [PR #68](https://github.com/ronnakrit303/software-support-tracker/pull/68) มี regression tests และผลซ้อมบน Staging ฉบับแก้ Deploy บน Public แล้ว CloudWatch รับผล 3 คาบครบและ Alarm ทั้งสามผ่านโดยปิด Actions ตาม [[Public Monitoring Plan]]

- [x] **T37 · ตรวจแจ้งเตือน CloudTrail จริงบน Staging** ตรวจรับ [Issue #70](https://github.com/ronnakrit303/software-support-tracker/issues/70) ครบ 4 เกณฑ์ใน [PR #71](https://github.com/ronnakrit303/software-support-tracker/pull/71) ผลถึง SQS ใน 29.6 วินาที สรุป triage และยืนยันการถอดทรัพยากร ดู [[Staging Live Alert Rehearsal]]

## คิวงาน
- [x] **T41 · ตรวจ Image Build #9 และซ้อมกู้ Backup บน Staging** [Issue #79](https://github.com/ronnakrit303/software-support-tracker/issues/79) เทียบ Public/Staging กับ Jenkins และ SBOM สแกนซ้ำและตรวจผลต่าง กู้จาก S3 Version ที่ระบุใน 3.541 วินาที ผลตรวจ SQLite ทุกตารางตรงกับต้นฉบับ ดู [[Deployed Release Inventory]] และ [[Staging Rehearsal]]
- [x] **T39 · ติดตามประวัติ Updater และแจ้งเมื่อข้อมูลเก่าหรือขาดรอบ** [Issue #74](https://github.com/ronnakrit303/software-support-tracker/issues/74) Merge [PR #75](https://github.com/ronnakrit303/software-support-tracker/pull/75) และปล่อย Build #9 บน Staging/Public แล้ว ตรวจประวัติ Updater ผ่านและเปิดอีเมลหลัง CloudWatch รับผลครบสามคาบ ยืนยันวันหยุดรอบทดลองใน [[Public Monitoring Plan]]
- [x] **T31 · ปรับ UI หน้าเลือกเวอร์ชันและ Planner** ตรวจครบตาม [Issue #59](https://github.com/ronnakrit303/software-support-tracker/issues/59) ใน [PR #60](https://github.com/ronnakrit303/software-support-tracker/pull/60) ตรวจการค้นหาด้วยคีย์บอร์ด Compare และ Planner ทั้งสองภาษา กราฟเชิงเส้น และ Aurora บนเดสก์ท็อปกับมือถือ ดู [[Session Log]]
- [x] **T32 · ปล่อย UI ใหม่บน Staging** ตรวจรับครบ 5 เกณฑ์ของ [Issue #61](https://github.com/ronnakrit303/software-support-tracker/issues/61) ใน [PR #62](https://github.com/ronnakrit303/software-support-tracker/pull/62) Jenkins Release Build #8 จบ `SUCCESS` เทียบผล Chrome 390 พิกเซลและ Image ใน [[Staging Rehearsal]]
- [x] **T33 · ปล่อย UI ใหม่บน Public** ตรวจรับครบ 4 เกณฑ์ของ [Issue #63](https://github.com/ronnakrit303/software-support-tracker/issues/63) ใน [PR #62](https://github.com/ronnakrit303/software-support-tracker/pull/62) เทียบผลตรวจจากภายนอกและยืนยันยอดรายวันก่อนและหลังทดสอบเท่ากัน ยังพักการเก็บยอด ดู [[Public Launch and Measurement]]
- [x] **T34 · ปรับ README ให้ตรงกับเว็บปัจจุบัน** ตรวจรับครบ 5 เกณฑ์ของ [Issue #64](https://github.com/ronnakrit303/software-support-tracker/issues/64) ใน [PR #65](https://github.com/ronnakrit303/software-support-tracker/pull/65) ยืนยันตัวอย่าง Planner บน Public ภาพทั้งสองแสดงบน GitHub ลิงก์ภายในเปิดได้ และคำสั่งรันกับทดสอบตรงกับ Repo
- [x] **T35 · ปรับ About และเตรียม GitHub Release** ตรวจครบ 3 เกณฑ์ของ [Issue #66](https://github.com/ronnakrit303/software-support-tracker/issues/66) ใน [PR #67](https://github.com/ronnakrit303/software-support-tracker/pull/67) About ชี้ไปเว็บ Public, [Release v0.1.0](https://github.com/ronnakrit303/software-support-tracker/releases/tag/v0.1.0) อ้างอิง Commit ของ Jenkins Build #8 และ GitHub Packages สาธารณะแสดง 0 รายการ
- [ ] **T09 · เปิดเว็บและเก็บผล** Deploy และตรวจจากภายนอกผ่านแล้ว มีขั้นตอน Export ใน [[Public Launch and Measurement]] และเตรียม [[Paired Timing Study]] ไว้แล้ว เจ้าของขอพักการเก็บผลผู้ใช้ [Issue #8](https://github.com/ronnakrit303/software-support-tracker/issues/8) ยังเปิดอยู่
- [ ] **T18 · ต่อยอด Platform Security** ติดตาม Issue #38–#41 สำหรับ Public Monitoring, Security Events, การประเมิน Enterprise Controls และการติดตามช่องโหว่ของ Image ที่ Deploy แล้ว ดูเกณฑ์ในแต่ละ Issue จาก [[Release Security]]

เจ้าของโปรเจกต์ตรวจ Terraform Plan และอนุมัติ Apply ใน T08 ก่อนสร้างทรัพยากร AWS
