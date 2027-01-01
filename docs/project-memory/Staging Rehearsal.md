# Staging Rehearsal

ขั้นตอนซ้อมของ [Issue #7](https://github.com/ronnakrit303/software-support-tracker/issues/7) ใช้ EC2 และ S3 จาก [[Terraform Plan Review]] กับโครงสร้าง Release ที่ตกลงไว้ใน [[AWS Staging Plan]]

## การจัดวางสำหรับรอบซ้อม

- Jenkins Controller อยู่บน Windows ผ่าน Docker Desktop และใช้ Release Agent ชื่อ `sst-wsl-release` จาก WSL2 Distro แยก Agent นี้รันงานจาก Commit บน `main` และปิดการ Mount Windows Drive ที่ระดับ Distro
- รอบนี้เจ้าของอนุมัติให้ AWS CLI ฝั่ง Windows ใช้ Session ของโปรเจกต์เป็นตัวส่ง Artifact เข้า S3 และเรียก SSM Jenkins เก็บ Artifact, Image ID และ Checksum พร้อมรอผลการซ้อม ขั้น Deploy Role สำหรับ Agent ระยะยาวยังอยู่ในแผนเดิม
- Caddy ใช้ `tls internal` ที่ `staging.sst.test` ฝั่ง Windows ใช้ Python TLS เชื่อมกับ Elastic IP โดยตรวจ CA Certificate จาก EC2 และชื่อโฮสต์สำหรับคำขอทดสอบ การเปิดเว็บที่เบราว์เซอร์ทั่วไปเชื่อถือจะใช้ DNS และ Public CA ตาม [[AWS Staging Plan]] [Caddy Local HTTPS](https://caddyserver.com/docs/running#local-https-with-systemd)

## วิธีรันซ้ำ

เริ่ม Jenkins Controller, Docker ใน WSL2 Distro `sst-staging-release` และ Agent ก่อน รัน `python -m ci.staging.register_agent` บน Windows เมื่อจำเป็นต้องลงทะเบียนและเชื่อม Agent ถ้า Agent Online อยู่แล้ว ใช้ `--job-only` สำหรับอัปเดต Job Definition เมื่อไม่มี Release Build กำลังรัน ไฟล์ Job คือ `ci/staging/Release.Jenkinsfile`

ใช้ AWS CLI Profile ของโปรเจกต์ในเครื่องเจ้าของและผล Terraform Apply ใน `data/staging-plan/` จากราก Repo เลือก Commit บน `origin/main` ที่ต้องการซ้อม ติดตั้ง Runtime ผ่าน SSM ในรอบแรกหรือเมื่อแก้ไฟล์ Runtime แล้วจึงเริ่ม Release Job

```powershell
$sha = git rev-parse origin/main
python -m ci.staging.rehearse --sha $sha --bootstrap
python -m ci.staging.rehearse --sha $sha
```

Bootstrap ตรวจว่า Data EBS Mount แล้ว ติดตั้ง Docker Compose, Caddy และ AWS CLI ที่ตรวจลายเซ็นจาก AWS แล้ว ส่งสคริปต์ใน `ops/staging/` ไปยัง EC2 ไฟล์ที่มีค่าบัญชี, Endpoint และผลตรวจดิบอยู่ใน `data/` ซึ่ง Git ไม่ติดตาม [AWS CLI Installer](https://docs.aws.amazon.com/cli/latest/userguide/getting-started-install.html)

## สิ่งที่เช็กในรอบซ้อม

1. Agent ทดสอบแอปและรัน Smoke Test ใน Image ทั้งสอง ใช้ Image หลักกับ Candidate ที่มี Image ID ต่างกัน จากนั้น Archive และ Fingerprint ใน Jenkins
2. Host ตรวจ SHA-256 ของ Archive และส่ง S3 Object แบบมี Version จากนั้น EC2 ดาวน์โหลด Version เดียวกันผ่าน SSM ตรวจ SHA-256 และตรวจ Image ID ที่ Docker เริ่มรัน
3. ตรวจ `/health` และ `/compare` ผ่าน HTTPS แล้วเก็บ SQLite Backup แบบ Online ไป S3 ใช้ SHA-256 ของข้อมูล Snapshot เพื่อเปรียบเทียบก่อนและหลังทดสอบ
4. สร้าง Read Timeout ใน Loopback ของ Updater Container ยืนยันว่าข้อมูลล่าสุดทั้งสามผลิตภัณฑ์ยังใช้ได้ และซ้อมให้ Candidate ตอบ 404 ที่ Smoke Probe เพื่อยืนยันว่า Image เดิมกลับมาทำงาน
5. กู้ SQLite จาก Backup Version ที่เลือก ตรวจ Checksum และ Snapshot ก่อนกลับมาให้บริการ บันทึกเวลา Deploy จน Healthy แยกจากเวลา Rollback และเวลา Restore จน Healthy

Jenkins จะจบ Stage `Staging verification` เมื่อ Host ยืนยันผลทั้งหมด หาก Build หมดเวลารอผล ให้รัน Release Job ใหม่เพื่อเก็บผลตั้งแต่ Build จนถึงการตรวจ Staging ในครั้งเดียว

## ผลการซ้อม 2026-12-27

[Jenkins Release Build #3](http://127.0.0.1:8095/job/staging-release/3/) จบ `SUCCESS` จาก Commit `64611fc5be41a77f7cea734f63b6b3fb28a416ea` บน `main` ขั้นทดสอบแอปผ่าน 35 กรณี และ Smoke Test ใน Agent ผ่านทั้งสอง Image

| การตรวจ | ผลที่สังเกตได้ |
| --- | --- |
| Deploy และ HTTPS | เริ่มจาก SSM ดาวน์โหลด Archive ถึง Caddy ตอบ HTTPS Healthy ใช้ **12 วินาที** การรันซ้ำด้วย Image เดิมใช้ **3 วินาที** ตรวจจาก Windows ว่า `/health` และ `/compare` ตอบผ่าน TLS ที่ตรวจทั้ง CA และชื่อโฮสต์ |
| Image และ S3 | Image ที่กำลังรันตรงกับ Image ที่ Jenkins ทดสอบ ตรวจ SHA-256 ของ Archive ก่อน Upload และหลังดาวน์โหลด Version จาก S3 เปรียบเทียบ Image ID หลัง Docker Load |
| API Timeout | Updater เจอ `ReadTimeout` 3 ครั้งจาก HTTP Server แบบ Loopback ที่ตอบช้า Snapshot และเวลาที่อัปเดตสำเร็จของทั้งสามผลิตภัณฑ์ตรงกับก่อนทดสอบ และหน้าเปรียบเทียบยังเปิดได้ |
| Rollback | Candidate มี Image ID ต่างจาก Image หลัก และได้ HTTP 404 ที่ Smoke Probe ใช้ **7 วินาที** จากเริ่มย้อน Release ถึง HTTPS Healthy ตรวจว่า Image ID เดิมและ Snapshot เดิมกลับมาใช้งาน |
| Restore | กู้ SQLite จาก S3 Object Version ที่เลือกและตรวจ SHA-256 กับ `PRAGMA quick_check` ใช้ **6 วินาที** จากหยุดเว็บหลังตรวจไฟล์ Backup จน HTTPS Healthy อีกครั้ง Snapshot ตรงกับไฟล์ที่สำรอง และ Updater Timer อยู่ในสถานะ Active |

Image หลัก `sha256:5b849253e4b8edfba69302df49ffea3d6f64f332725b685d5b49af75f1a83cd0` และ SHA-256 ของ Archive `7cabad8a8d78a21bc46c7bcddb7d850d71ee320d489ac5ea3c782bf8a2dbc392` ผลตรวจดิบอยู่ที่ `data/staging-rehearsal/rehearsal-result.json`

เวลาข้างต้นเป็นเวลาที่วัดได้ในรอบซ้อมนี้ 12 วินาทีรวมเวลาโหลด Release จาก S3 ส่วน 6 วินาทีวัดช่วงเว็บหยุดหลังดาวน์โหลดและตรวจ Backup เสร็จแล้ว

## Upgrade Planner เฟส A · 2026-12-27

[Issue #22](https://github.com/ronnakrit303/software-support-tracker/issues/22) ใช้ [Jenkins Release Build #5](http://127.0.0.1:8095/job/staging-release/5/) จาก Commit `46da15b5c59c546a1948c744c3dbe7a12bff4b79` จบ `SUCCESS` ส่งเฉพาะ Image ที่ตรวจแล้วผ่าน S3 แบบมี Version ตรวจ SHA-256 และ Image ID จาก Manifest จนถึง Container ที่รันบน EC2

| การตรวจ | ผลที่สังเกตได้ |
| --- | --- |
| SSM Deploy | **10 วินาที** จากเริ่มสคริปต์โหลด Release จาก S3 ถึง Healthy |
| HTTPS และ `/health` | ตอบ `200` ผ่านการตรวจ CA และชื่อ `staging.sst.test` ฐานข้อมูลอ่านได้และ Snapshot เป็น `fresh` ทั้งสาม |
| `/compare` และ `/upgrade-plan` | ตอบ `200` ด้วย Ubuntu 22.04, Python 3.11 และ PostgreSQL 15 ลิงก์จาก Compare พาชุดเดิมไปหน้าแผนและแสดงกำหนดตรงกับ [[Lifecycle Rules]] |
| มือถือ | เปิด HTML และ CSS ที่ดึงผ่าน HTTPS จาก Staging ใน Chrome ที่ 400 พิกเซล ตรวจเส้นวันนี้ ช่วง 90 วัน แท่ง Support ตารางเหตุผล และเงื่อนไข Ubuntu Pro ESM โดยไม่ใช้ JavaScript |
| ตัวนับ | Container ทดสอบใช้ Image เดียวกับ Staging และ SQLite แยกบน EC2 ทดสอบ HTTP จริง ยอด **0 → 1** หลัง `/compare` ที่ถูกต้อง และคง **1** หลัง `/upgrade-plan`, ตัวเลือกผิด, Host อื่น และ `/health` |
| Public pilot | ทดสอบกับ Staging เท่านั้น และยืนยันว่า Public web Container เดิมยังรันอยู่ [Issue #8](https://github.com/ronnakrit303/software-support-tracker/issues/8) ยังเปิดรอผลจากผู้ใช้จริง |

SHA-256 ของ Archive คือ `0ad41b2354e94bcbbd7bbbc4c8211e0ae895b9fe817bf673186980ec72fc6ce4` ผลตรวจและพรีวิวอยู่ใน `data/staging-rehearsal/upgrade-planner/` ผลหลังเจ้าของอนุมัติเปิด Public อยู่ใน [[Public Launch and Measurement]]

## UI จาก PR #26 · 2026-12-28

[Issue #28](https://github.com/ronnakrit303/software-support-tracker/issues/28) ใช้ Jenkins Release Build #6 จาก `8a0ef66c4c2c0f11c5304fe6854ac941047644bb` บน `main` จบ `SUCCESS` ตรวจ SHA-256 ของ Archive และ S3 Object Version จนถึง Image ที่รันบน Staging แล้ว

| การตรวจ | ผล |
| --- | --- |
| SSM Deploy | **9 วินาที** จากเริ่มโหลด Release จาก S3 ถึง Healthy |
| HTTPS และ `/health` | ตอบ `200` ผ่าน Caddy Internal CA และการตรวจชื่อโฮสต์ ฐานข้อมูลอ่านได้และ Snapshot ทั้งสามเป็น `fresh` |
| Catalog บนมือถือ | Chrome ที่ 390 พิกเซลค้น Ubuntu, Python และ PostgreSQL ทั้งจากชื่อและหมวด กด Enter ข้ามไปช่องเวอร์ชันได้ และแสดงข้อความเมื่อไม่พบผล |
| Compare และ Planner บนมือถือ | ทั้งสองหน้าตอบ `200` ด้วย Ubuntu 22.04, Python 3.11 และ PostgreSQL 15 ส่งต่อเวอร์ชันครบ แสดง Timeline และตารางโดยไม่ล้นแนวนอน |
| ตัวนับ | Image เดียวกันใน Container และ SQLite แยกบน EC2 นับ 0 → 1 หลัง `/compare` ที่ถูกต้อง คง 1 เมื่อเปิด Planner ส่งตัวเลือกผิด ใช้ Host อื่น หรือเรียก `/health` |
| Public pilot | Public web Container ยังตรงกับก่อนซ้อม และ Issue #8 ยังเปิดรอผลจากผู้ใช้จริง |

ผลตัวเลขอยู่ใน `data/staging-rehearsal/catalog-interface/result.json` พรีวิว `127.0.0.1:18135` ส่งคำขอไปยัง Staging ผ่านการตรวจ CA และชื่อโฮสต์ ดูผลหลังเจ้าของอนุมัติปล่อยใน [[Public Launch and Measurement]]

## UI จาก PR #60 · 2026-12-30

[Issue #61](https://github.com/ronnakrit303/software-support-tracker/issues/61) ปล่อย Jenkins Release Build #8 จาก `777f9c8` ขึ้น Staging พร้อม Trivy Gate และ CycloneDX SBOM ใช้ Deploy Role ส่ง Archive ไปยัง S3 และเรียก `SST-Staging-DeployRelease` ด้วย Object Version ที่ตรวจ checksum แล้ว Build จบ `SUCCESS` หลังตรวจ HTTPS และเบราว์เซอร์

| การตรวจ | ผล |
| --- | --- |
| SSM Deploy | `Success` และ Healthy ใน **10 วินาที** จากเริ่มโหลด Release จาก S3 Image ID ที่รันตรงกับ Jenkins |
| HTTPS และ `/health` | TLS 1.3 ผ่าน Internal CA และชื่อโฮสต์ `/health` ตอบ 200 SQLite อ่านได้และ Snapshot ของ Ubuntu, Python และ PostgreSQL เป็น `fresh` ครบ |
| ค้นหาบนมือถือ | Chrome 390 พิกเซลแสดงผลเมื่อค้น Node.js และข้อความเมื่อไม่พบผล เลือก Node.js 22 ได้ |
| Compare และ Planner | ทั้งสองหน้า 200 ส่งเวอร์ชัน Node.js 22 ครบ สลับไทยแล้วยังคงเวอร์ชัน แสดงกราฟ ช่วงซัพพอร์ตเต็ม และตารางโดยไม่ล้นแนวนอน หลังรัน Updater ตรวจซ้ำได้วันสิ้นสุดของ Node.js 22 เป็น 30 เม.ย. 2027 |
| Snapshot และตัวนับ | Fingerprint ของ Snapshot หลักคงเดิมระหว่างการสลับ Image จากนั้นรัน Updater ปกติบน Staging หนึ่งรอบเพื่อเติมข้อมูลผลิตภัณฑ์ใหม่ Timer ยัง Active และ Container พักตัวนับไว้ |

เบราว์เซอร์รอบแรกพบ URL แบบ HTTP บนหน้า HTTPS จึงเพิ่มตัวเลือก Compose `SUPPORT_TRACKER_FORWARDED_ALLOW_IPS` และตั้งค่าใน `/opt/software-support-tracker/staging.env` เฉพาะ Docker gateway ที่ Uvicorn เห็นจริง พอร์ตของแอปยัง bind ที่ loopback ใช้ Image เดิมหลังเริ่ม Container ใหม่ หากสร้างเครือข่าย Staging ใหม่หรือเขียน `staging.env` ใหม่หลัง Bootstrap ให้ตรวจ gateway และ URL ของ assets ผ่าน HTTPS อีกครั้ง การใช้ forwarded headers ที่เชื่อถือได้ให้ดู [Caddy reverse_proxy](https://caddyserver.com/docs/caddyfile/directives/reverse_proxy)

## ซ้อมกู้ Backup ของ Build #9 · 31 ธันวาคม 2026

[Issue #79](https://github.com/ronnakrit303/software-support-tracker/issues/79) พบว่า `sqlite_tools.py` บน Staging ยังยอมรับเฉพาะ Snapshot สามผลิตภัณฑ์ ทั้งที่ฐานจริงมีครบสิบ ซิงก์ตัวช่วยจาก `main` เฉพาะ Staging หลังเทียบความต่างและตรวจ fingerprint ผ่าน พร้อมเก็บไฟล์ก่อนซิงก์ที่ `/opt/software-support-tracker/sqlite_tools.py.pre-issue79` จากนั้นรัน Online Backup ผ่านสคริปต์เดิมและยืนยันว่าต้นฉบับอยู่ใน S3 แบบมี Version

กู้จาก S3 ด้วย Object Version ที่ระบุไปยังโฟลเดอร์แยกบน EBS ของ Staging ใช้ Image ที่รันจริงของ Build #9 เปิด Container ชั่วคราวที่ loopback ตรวจ SHA-256 ของไฟล์ `PRAGMA integrity_check`, `/health` และการอ่านหน้า Compare แล้วจึงเทียบจำนวนแถวและ SHA-256 ของ SQLite logical dump ทุกตาราง

| ช่วง | เวลาที่วัดได้ |
| --- | ---: |
| ดาวน์โหลด Backup จาก S3 | 0.938 วินาที |
| ตรวจ SHA-256 และตั้งสิทธิ์ไฟล์ | 0.007 วินาที |
| เริ่ม Container จน `/health` ผ่าน | 2.504 วินาที |
| ตรวจ Compare, integrity และข้อมูล | 0.090 วินาที |
| **รวมตั้งแต่เริ่มดาวน์โหลดจนตรวจเสร็จ** | **3.541 วินาที** |

ผลกู้ครบ **10 Snapshots, 260 release cycles และประวัติ Updater 1 แถว** ตรงกับ SQLite ต้นทางก่อนและหลังซ้อม ผลนี้วัดการกู้บนเครื่อง Staging ที่มี Image พร้อม ขอบเขตคือฐาน `lifecycle.sqlite3` และการตรวจบริการที่กู้ได้ เก็บหลักฐานที่ `data/reassess-build9-recovery/restore-result.json`

ถอด Container, โฟลเดอร์ชั่วคราว และ S3 Version ของสำเนาที่ใช้กู้แล้ว ยืนยันว่า Backup เดิมยังอยู่ Web Container ของ Staging และ Public ใช้ Image เดิมและตอบ HTTPS หลังซ้อม ดูผลเทียบ Image และสแกนใน [[Deployed Release Inventory]]

- Image ID `sha256:4187a5fb982475f3da3aed29a9ae8ca080ef97f6c78ba5b1270dd0e3f9142f38`
- SHA-256 ของ Archive `bfe1224c9371b9859c6d85102acac4e2dbf9bbf2533ac4647c7a7f875c7e8d6f`
- หลักฐาน S3, SSM และ Chrome อยู่ใน `data/staging-pr60/` ดูผลตรวจรับใน [PR #62](https://github.com/ronnakrit303/software-support-tracker/pull/62) และผลหลังอนุมัติปล่อย Image เดียวกันใน [[Public Launch and Measurement]]
