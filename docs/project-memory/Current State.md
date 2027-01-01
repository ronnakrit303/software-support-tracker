# Current State

อัปเดต 2027-01-01 เขตเวลา Asia/Bangkok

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
- เจ้าของอนุมัติ Apply และ Terraform สร้าง Staging ครบ 31 รายการใน AWS Thailand จากแผนบน S3 Backend ที่ตรวจตรงกับแผนอนุมัติ ตรวจ State Object ที่เข้ารหัส มี Version และมีประวัติ S3 Lock แล้ว
- EC2 Ubuntu อยู่ใน SSM สถานะ Online และ Run Command ผ่าน EBS แบบ gp3 เข้ารหัสทั้ง Root 12 GiB และ Data 8 GiB ทดสอบเขียน อ่าน และตรวจ Integrity ของ SQLite บน Data Volume ด้วย UID 10001 แล้ว S3 ทั้ง State, Release และ Backup เป็น Private พร้อม SSE-S3, Versioning และบังคับ TLS ดู [[Terraform Plan Review]]
- ซ้อม [Issue #7](https://github.com/ronnakrit303/software-support-tracker/issues/7) ครบแล้วด้วย Jenkins Release Build #3 ใช้ Image ที่ตรวจแล้วผ่าน S3 และ SSM ตรวจ HTTPS ด้วย Caddy Internal CA และผ่าน API Timeout, Rollback กับ Restore วัด Deploy ครั้งแรก 12 วินาที, Rollback 7 วินาที และ Restore 6 วินาที ดู [[Staging Rehearsal]]
- ตรวจรับ [PR #16](https://github.com/ronnakrit303/software-support-tracker/pull/16) ครบ 5 เกณฑ์ โดยเทียบ Terraform State และผลตรวจ Infrastructure, Jenkins Release Manifest, Versioned S3 Objects และผล SSM ของการซ้อมจริง
- เตรียมตัวนับผลเปรียบเทียบรายวันและวิธีจับเวลาผู้ใช้สำหรับ [Issue #8](https://github.com/ronnakrit303/software-support-tracker/issues/8) แล้ว pytest ผ่าน 41 กรณี ดูขั้นตอนเปิดและวัดผลใน [[Public Launch and Measurement]]
- ตั้ง `software-support-tracker.duckdns.org` ตามที่เจ้าของเลือก ชี้ถึง EC2 และตรวจ [HTTPS probe](https://software-support-tracker.duckdns.org/__https-check) จากภายนอกผ่านด้วยใบรับรอง Let's Encrypt ดูผลใน [[Public Launch and Measurement]]
- เจ้าของอนุมัติเปิดเว็บบน EC2 เดิม [PR #17](https://github.com/ronnakrit303/software-support-tracker/pull/17) ผ่าน Required Checks แล้ว Merge และปล่อยด้วย Jenkins Release Build #4 ผ่าน S3 และ SSM ตรวจ HTTPS, `/health` และ `/compare` จากภายนอกผ่านก่อนเปิดตัวนับเวลา 09:45:40 น. วันที่ 27 ธันวาคม 2026 ดูผลที่ [[Public Launch and Measurement]] และ [เว็บไซต์](https://software-support-tracker.duckdns.org/)
- อ่านยอด Public SQLite ถึง 09:50:14 น. วันที่ 27 ธันวาคม 2026 ตามเวลาไทย ได้ 0 ครั้งในช่วงวัดแรก เตรียมโจทย์และวิธีจับเวลาใน [[Paired Timing Study]] แล้ว
- เฟส A ของ [[Upgrade Planner Plan]] สำหรับ Ubuntu, Python และ PostgreSQL อยู่บน `main` แล้วผ่าน [PR #20](https://github.com/ronnakrit303/software-support-tracker/pull/20) ที่ Merge Commit `6714232` ตรวจครบ 5 เกณฑ์และยืนยันว่า [Issue #19](https://github.com/ronnakrit303/software-support-tracker/issues/19) ปิดแล้ว Jenkins ผ่านทั้ง 5 Checks บน `7ee3c5e` และ pytest ในเครื่องผ่าน 49 กรณี การตรวจ URL กับตัวนับยืนยันว่า Issue #8 ใช้โจทย์เดิมได้
- [Issue #22](https://github.com/ronnakrit303/software-support-tracker/issues/22) ซ้อม Upgrade Planner บน Staging ผ่าน Jenkins Release Build #5 ที่ `46da15b` ส่ง Archive ผ่าน S3 และติดตั้งด้วย SSM ใช้ 10 วินาทีจน Healthy ตรวจ HTTPS, ตัวนับแบบแยกข้อมูลบน EC2 และหน้าจอ 400 พิกเซลแล้ว ดู [[Staging Rehearsal]]
- เจ้าของอนุมัติ Public Release สำหรับ [Issue #24](https://github.com/ronnakrit303/software-support-tracker/issues/24) ใช้ Image เดียวกับ Staging จาก Jenkins Build #5 ผ่าน S3 และ SSM สลับ Public web จน Healthy ใน 7 วินาที ตรวจ HTTPS, `/health`, `/compare` และ `/upgrade-plan` จากภายนอกผ่าน ตัวนับอ่านได้ 1 ก่อนและหลัง Smoke Test ดู [[Public Launch and Measurement]]
- ปรับหน้าเลือกเวอร์ชัน ผลเปรียบเทียบ และ Planner เข้า `main` แล้วผ่าน [PR #26](https://github.com/ronnakrit303/software-support-tracker/pull/26) ที่ Merge Commit `9ecf623` ตรวจครบทั้ง 5 เกณฑ์ของ [Issue #25](https://github.com/ronnakrit303/software-support-tracker/issues/25) และ Issue ปิดแล้ว Jenkins ผ่าน 5 Checks บน `438ec14` และ pytest ในเครื่องผ่าน 49 กรณี
- ซ้อมปล่อย UI ตาม [Issue #28](https://github.com/ronnakrit303/software-support-tracker/issues/28) บน Staging ผ่าน Jenkins Release Build #6 ที่ `8a0ef66` ส่งผ่าน S3 และ SSM ใช้ 9 วินาทีจน Healthy ตรวจ HTTPS, การค้นหา, Compare, Planner ที่ 390 พิกเซล และตัวนับแยกบน EC2 ผ่าน ดู [[Staging Rehearsal]]
- ปล่อย UI จาก PR #26 ขึ้น Public ตาม [Issue #30](https://github.com/ronnakrit303/software-support-tracker/issues/30) ใช้ Image ที่ผ่าน Staging จาก Jenkins Build #6 ผ่าน S3 และ SSM ใช้ 7 วินาทีจน Healthy ตรวจ HTTPS, `/health`, การค้นหา, Compare และ Planner ที่ 390 พิกเซลผ่าน ยอดอ่านได้ 5 ทั้งก่อนและหลังตรวจ ดู [[Public Launch and Measurement]]

- ตรวจรับการซ้อม Monitoring บน Staging ครบ 4 เกณฑ์ของ [Issue #31](https://github.com/ronnakrit303/software-support-tracker/issues/31) ผู้รับยืนยันว่าทั้งสอง Alarm มาถึง Gmail ภายใน 4 นาทีจากเริ่มเหตุเมื่อวัดระดับนาที Staging ใช้ SQLite เดิมและถอดทรัพยากรรอบซ้อมครบ ดู [[Monitoring and Alerting]] และผล Required Checks ใน [PR #32](https://github.com/ronnakrit303/software-support-tracker/pull/32)
- ตรวจรับ Release Security Gate ครบ 4 เกณฑ์ของ [Issue #33](https://github.com/ronnakrit303/software-support-tracker/issues/33) เทียบ checksum ของ Archive, รายงานและ SBOM ทั้งสอง Image กับ Jenkins Review Build #2 ยืนยันว่า `CVE-2026-114613` หายจาก Candidate ที่ส่งไป Staging ผ่าน S3 และ SSM แล้ว Healthy ใน 11 วินาที ดู [[Release Security]] และผล Jenkins บน commit ที่ใช้ Merge ใน [PR #42](https://github.com/ronnakrit303/software-support-tracker/pull/42)
- ตรวจรับ [Issue #34](https://github.com/ronnakrit303/software-support-tracker/issues/34) ครบ 4 เกณฑ์ เทียบ Plan ที่อนุมัติ ผลจำลอง IAM 21 กรณี และผล Deploy จริงจาก Jenkins Release Build #7 ด้วย STS Deploy Role ใช้ 10 วินาทีจน Healthy และ HTTPS `/health` ผ่าน ตรวจจาก PR Agent ว่าแยก AWS credentials ออกจาก CI ดู [[Staging Deploy Role]] และผล Required Checks ใน [PR #43](https://github.com/ronnakrit303/software-support-tracker/pull/43)
- ตรวจรับ [[Threat Model]] ครบ 4 เกณฑ์ของ [Issue #35](https://github.com/ronnakrit303/software-support-tracker/issues/35) เรนเดอร์ DFD ทั้งสองภาพ ตรวจการเชื่อม 7 ความเสี่ยงกับ Control และหลักฐาน รวมถึงขั้นทบทวนเมื่อ Pipeline, สิทธิ์ หรือโฮสต์เปลี่ยน ดูผล Required Checks ใน [PR #44](https://github.com/ronnakrit303/software-support-tracker/pull/44)
- ตรวจรับ Bandit แบบรายงานผลครบ 4 เกณฑ์ของ [Issue #36](https://github.com/ronnakrit303/software-support-tracker/issues/36) ตรวจรายงาน Jenkins ที่สแกน Python 19 ไฟล์ พบ 24 รายการ ยืนยัน Fixture `B101` แยกจากผลโค้ดจริง และ pytest ผ่าน 63 กรณี ดู [[Python SAST]] และผล Checks ใน [PR #45](https://github.com/ronnakrit303/software-support-tracker/pull/45)
- ตรวจรับ [[Passive DAST]] ครบ 4 เกณฑ์ของ [Issue #37](https://github.com/ronnakrit303/software-support-tracker/issues/37) ตรวจขอบเขต Docker, Image ID กับ checksum ของรายงาน และ runbook แล้ว ผล ZAP `10021` ลดจาก 5 ตำแหน่งเหลือ 0 หลังเพิ่ม `nosniff` และตรวจ header ได้ครบ 7 เส้นทาง ดูผล Required Checks ใน [PR #46](https://github.com/ronnakrit303/software-support-tracker/pull/46)
- ซ้อม Monitoring บน Staging ตามคาบ Public 5 นาทีครบสามเหตุ ยืนยัน `ALARM` และ `OK` รวมการส่ง SNS ทั้งสองสถานะครบ และ Staging กลับมาใช้ SQLite เดิม ดู [[Staging Monitoring Rehearsal]] สำหรับเวลาจริง สถานะอีเมลที่ถึงกล่อง และผลถอดทรัพยากร
- ตรวจ Public Probe ผ่าน 3 คาบด้วยการเรียกเอง CloudWatch รับข้อมูลครบและ Alarm ทั้งสามเป็น `OK` ตอนตรวจ SNS รับ Publish ทดสอบใน topic ที่ยังไม่มีผู้รับ ดู [[Public Monitoring Plan]]
- เปิด Public Monitoring pilot วันที่ 29 ธันวาคม 2026 หลังผู้รับยืนยันอีเมลทดสอบ และ Probe จาก Scheduler ผ่าน 3 คาบติดกัน ตรวจเมื่อ 04:34 น. ว่า Alarm Actions เปิดครบทั้งสามตัวและสถานะเป็น `OK` จบ pilot 31 ธันวาคม 2026 เวลา 04:15:23 น. ตามเวลาไทย ดู [[Public Monitoring Plan]]

- ตรวจรับ [Issue #39](https://github.com/ronnakrit303/software-support-tracker/issues/39) ครบ 4 เกณฑ์ เทียบหลักฐาน Jenkins–STS–S3–SSM ของ Build #7 และซ้อม EventBridge ซ้ำได้ผลตรงทั้ง 7 กรณี ดูหลักฐานและขอบเขตของการซ้อมใน [[Deployment Security Events]] และผล Checks ใน [PR #48](https://github.com/ronnakrit303/software-support-tracker/pull/48)

- ตรวจรับ [Issue #41](https://github.com/ronnakrit303/software-support-tracker/issues/41) ครบ 4 เกณฑ์ ตรวจซ้ำว่า Image ที่รันใน Staging ตรงกับ Jenkins Build #7 และ SBOM ผล Trivy เพิ่ม 2 รายการระดับ `UNKNOWN` ใน `perl-base` ตรวจรายการที่ต้องติดตามและวันทบทวน 5 มกราคม 2027 ได้ที่ [[Deployed Release Inventory]] และ [PR #49](https://github.com/ronnakrit303/software-support-tracker/pull/49)

- ตรวจรับ [Issue #40](https://github.com/ronnakrit303/software-support-tracker/issues/40) ครบ 4 เกณฑ์ใน [PR #50](https://github.com/ronnakrit303/software-support-tracker/pull/50) ดูผลเทียบ Kubernetes, WAF, CNAPP และ SSO พร้อมหลักฐานตาม R1–R7 ใน [[Enterprise Security Assessment]]

- ตรวจรับ [Issue #51](https://github.com/ronnakrit303/software-support-tracker/issues/51) ครบ 5 เกณฑ์ใน [PR #52](https://github.com/ronnakrit303/software-support-tracker/pull/52) ซ้อมซ้ำบน kind Cluster ใหม่ ยืนยัน `/health`, rollout, rollback และการอ่าน SQLite fixture หลังเปลี่ยน Pod ดู [[Kubernetes Lab]]

- ตรวจรับ [Issue #53](https://github.com/ronnakrit303/software-support-tracker/issues/53) ครบ 3 เกณฑ์ใน [PR #54](https://github.com/ronnakrit303/software-support-tracker/pull/54) ภาพและคำอธิบายใน [[Architecture]] ตรงกับโค้ดและผลตรวจถึง `5c1a64d` แสดงขอบเขต Public, Staging, Monitoring pilot และ kind ในเครื่อง

- ตรวจรับ [Issue #55](https://github.com/ronnakrit303/software-support-tracker/issues/55) ครบ 4 เกณฑ์ใน [PR #56](https://github.com/ronnakrit303/software-support-tracker/pull/56) [README](../../README.md) มีภาพ Planner จาก fixture, Architecture และหลักฐาน Platform Security พร้อมวิธีรันและทดสอบเดิม

- ตรวจรับ [Issue #57](https://github.com/ronnakrit303/software-support-tracker/issues/57) ครบ 4 เกณฑ์ใน [PR #58](https://github.com/ronnakrit303/software-support-tracker/pull/58) ภาพ Architecture ที่เจ้าของเลือกใช้ TH Sarabun New และมีเลขกำกับเส้นทางงาน แสดง PNG ไฟล์เดียวกันทันทีใน [README](../../README.md) และ [[Architecture]]

- ตรวจรับ UI ของ [Issue #59](https://github.com/ronnakrit303/software-support-tracker/issues/59) ใน [PR #60](https://github.com/ronnakrit303/software-support-tracker/pull/60) ครอบคลุมการค้นหาและเลือกเวอร์ชันจาก 10 ผลิตภัณฑ์ การคงค่าที่เลือกเมื่อสลับภาษา กราฟแท่งจำนวนวันในหน้าแรกและ Planner กับ Aurora ที่เล่นตามการตั้งค่าของเบราว์เซอร์ ตรวจ Preview ด้วย SQLite แยก ผลตรวจอยู่ใน [[Session Log]] สถานะ Deploy ให้ดูจาก Release ของ Staging และ Public

- UI จาก PR #60 ใช้งานทั้ง Staging และ Public จาก Jenkins Release Build #8 ที่ `777f9c8` ตรวจรับ [Issue #61](https://github.com/ronnakrit303/software-support-tracker/issues/61) และ [Issue #63](https://github.com/ronnakrit303/software-support-tracker/issues/63) ใน [PR #62](https://github.com/ronnakrit303/software-support-tracker/pull/62) เทียบ Image เดียวกันผ่าน S3 และ SSM, HTTPS, `/health` และเส้นทางค้นหา → Compare → Planner ด้วย Chrome 390 พิกเซล Public Healthy ใน 7 วินาที ยอดรายวันคงเดิมและตัวนับพักอยู่ ดู [[Public Launch and Measurement]] และ [[Staging Rehearsal]]

- ตรวจรับ [README](../../README.md) ฉบับปรับตาม [Issue #64](https://github.com/ronnakrit303/software-support-tracker/issues/64) ใน [PR #65](https://github.com/ronnakrit303/software-support-tracker/pull/65) เริ่มจากวิธีลองใช้และภาพ Planner จาก Public ตามด้วยที่มาข้อมูล สถาปัตยกรรม หลักฐาน Release Build #8 และวิธีรันในเครื่อง ตรวจว่าภาพทั้งสองแสดงใน GitHub แล้ว

- ตรวจรับ GitHub About และ [Release v0.1.0](https://github.com/ronnakrit303/software-support-tracker/releases/tag/v0.1.0) ตาม [Issue #66](https://github.com/ronnakrit303/software-support-tracker/issues/66) ใน [PR #67](https://github.com/ronnakrit303/software-support-tracker/pull/67) Release อ้างอิง Commit `777f9c8` ที่ใช้สร้าง Image ของ Jenkins Release Build #8 และหน้า GitHub Packages สาธารณะของ Repo แสดง 0 รายการ ดู [[Session Log]]

- Public Monitoring pilot ของ [Issue #38](https://github.com/ronnakrit303/software-support-tracker/issues/38) จบตามกำหนด แล้ว Deploy Probe จาก [PR #68](https://github.com/ronnakrit303/software-support-tracker/pull/68) ตรวจ HTTPS ทั้งสามเส้นทางผ่านและ Alarm ทั้งสามเป็น `OK` หลังเรียก Probe 3 คาบ ณ 04:36:10 น. วันที่ 31 ธันวาคม 2026 ตามเวลาไทย Schedule พ้นกำหนดและ Actions ปิดครบ ดู [[Public Monitoring Plan]]

- ตรวจรับ [Issue #70](https://github.com/ronnakrit303/software-support-tracker/issues/70) ใน [PR #71](https://github.com/ronnakrit303/software-support-tracker/pull/71) เหตุ `AccessDenied` บน Staging จาก CloudTrail ถึง SQS ใน 29.6 วินาที กรณีควบคุมไม่แจ้งเตือน และถอดทรัพยากรชั่วคราวครบ ดู [[Staging Live Alert Rehearsal]]

- [PR #75](https://github.com/ronnakrit303/software-support-tracker/pull/75) Merge แล้วและ Deploy Jenkins Release Build #9 ที่ `e05a9dc` บน Staging และ Public ยืนยันประวัติ Updater, Snapshot สดครบ 10 ผลิตภัณฑ์ และ Timer ทำงาน CloudWatch รับผลครบสามคาบก่อนเปิดอีเมลแจ้งเตือนทั้งสี่ Alarm ของ [Issue #74](https://github.com/ronnakrit303/software-support-tracker/issues/74) รอบทดลองสิ้นสุด 2 มกราคม 2027 เวลา 11:35:32 น. ตามเวลาไทย ดู [[Public Monitoring Plan]]

- [Issue #79](https://github.com/ronnakrit303/software-support-tracker/issues/79) ยืนยัน Image ของ Public/Staging ตรงกับ Jenkins Build #9 และ SBOM 117 components สแกนซ้ำด้วยฐาน Trivy วันที่ 31 ธันวาคมพบ 303 รายการ เทียบกับ 297 เดิม กู้ Backup ใน Container แยกบน Staging ใช้ 3.541 วินาที ยืนยันครบ 10 Snapshots, 260 รุ่น และประวัติ Updater 1 แถว ดู [[Deployed Release Inventory]] และ [[Staging Rehearsal]]

- [Issue #77](https://github.com/ronnakrit303/software-support-tracker/issues/77) วัด Catalog, Compare และ Planner ก่อน–หลังด้วยโหลดและ SQLite จำลองเดียวกัน พบ CPU ของ Catalog ลดจาก 84.41% เหลือ 74.19% ของหนึ่ง logical CPU ไม่พบ HTTP error ใน 12,000 คำขอ [PR #78](https://github.com/ronnakrit303/software-support-tracker/pull/78) รวม `main` โดยแก้ conflict เฉพาะใน Project Memory ดู [[Page Performance Benchmark]]

- [Issue #72](https://github.com/ronnakrit303/software-support-tracker/issues/72) เก็บ 14 ประกาศจาก 9 บริษัทใน [[Portfolio JD Tracker]] พร้อมหลักฐาน ช่องว่าง และวิธีเพิ่ม JD ถัดไป ตรวจใน [PR #73](https://github.com/ronnakrit303/software-support-tracker/pull/73)

## รอตัดสินใจ

- AWS Free เดิมหมดอายุวันที่ 7 มกราคม 2027 ตามเวลาไทย การเปิด Monitoring ต่อเนื่องหลัง pilot ต้องทบทวนแผนบัญชีและงบ ดู [[Public Monitoring Plan]]
- เจ้าของให้กลับมาเก็บผล [Issue #8](https://github.com/ronnakrit303/software-support-tracker/issues/8) แล้ว เปิดตัวนับ Public เวลา 16:38:55 น. วันที่ 31 ธันวาคม 2026 ตามเวลาไทย จากยอดตั้งต้น 7 ครั้ง แบบจับเวลาและวิธีให้คะแนนพร้อม อยู่ระหว่างรอผู้ร่วมทดลอง ดู [[Paired Timing Study]] และ [[Public Launch and Measurement]]

## ขั้นถัดไป

ใช้ [README](../../README.md) เป็นจุดเริ่มต้นสำหรับดู Portfolio และตามไปยังหลักฐานใน [[Enterprise Security Assessment]]

เมื่อมีผู้ร่วมทดลอง [Issue #8](https://github.com/ronnakrit303/software-support-tracker/issues/8) ให้เก็บผลสองวิธีตาม [[Paired Timing Study]] และตัดยอดตาม [[Public Launch and Measurement]] ใช้ `/health` สำหรับตรวจบริการระหว่างเก็บยอด

หากรอบจับเวลาคร่อมการปล่อย UI จาก PR #26 ให้บันทึกเวอร์ชัน UI ที่ผู้เข้าร่วมแต่ละรอบใช้กำกับผล
