# Passive DAST

[Issue #37](https://github.com/ronnakrit303/software-support-tracker/issues/37) ตรวจ response ของ Docker Image ที่รันจริง ตามความเสี่ยง R4 และ R6 ใน [[Threat Model]] ใช้ OWASP ZAP 2.17.1 ผ่าน Automation Framework ให้มีผลแบบ Baseline จาก GET ที่ระบุและ Passive Scan [ZAP Baseline](https://www.zaproxy.org/docs/docker/baseline-scan/) · [ZAP Requestor](https://www.zaproxy.org/docs/desktop/addons/automation-framework/job-requestor/) · [ZAP Passive Scanner](https://www.zaproxy.org/docs/desktop/addons/passive-scanner/)

## ขอบเขต

- [ตัวรัน ZAP](../../ops/dast/zap_baseline.py) รับเฉพาะ Docker Image ID รูปแบบ `sha256:…` ที่มีในเครื่อง และปฏิเสธ `--target` ใช้ `http://127.0.0.1:8000` ภายใน network namespace ของแอปที่เริ่มด้วย Docker `--network none` ให้ ZAP ใช้ namespace เดียวกันโดยไม่เปิดพอร์ตหรือ Mount โฟลเดอร์บน Host
- สร้าง SQLite ใน Container และเติม Lifecycle Fixtures ที่มีใน Repo กำหนด `SUPPORT_TRACKER_USAGE_HOST` เป็นค่าว่าง เก็บ GET ของ `/`, `/health`, `/compare`, `/upgrade-plan` และไฟล์ CSS/JS ที่ระบุไว้ รวม 7 เส้นทาง ใช้เฉพาะ Ubuntu 22.04, Python 3.11 และ PostgreSQL 15 ใน query ที่เตรียมไว้
- Preflight ใช้ HTTP client ที่รับเฉพาะ `200` และหยุดถ้ามี redirect แผน ZAP ใช้ `requestor` สำหรับ GET ตามรายการ บังคับ Passive Scan เฉพาะ context เดียว รอคิว passive จบแล้วค่อยเขียนรายงาน ไม่มีงาน Spider หรือ Active Scan ไม่มีเส้นทางเครือข่ายจาก Container ไป Public หรือ Staging
- ขอบเขตผลคือ HTTP ของ FastAPI ใน Docker การตรวจ TLS และ header ที่ Caddy ส่งยังอ้างผลซ้อมใน [[Staging Rehearsal]] แยกจากรายงานนี้ พักเก็บยอด [Issue #8](https://github.com/ronnakrit303/software-support-tracker/issues/8) ตามเดิม

## เริ่ม หยุด และอ่านผล

ใช้ Docker Desktop โหมด Linux และ Python รันจาก Checkout ที่เชื่อถือได้ เตรียม Image ของ ZAP ตาม digest ในตัวรัน แล้ว Build แอปจาก commit ที่ต้องการตรวจ

```powershell
docker pull ghcr.io/zaproxy/zaproxy@sha256:d0fa70b1d435b883ed66ab97f8b50a5406dc75e9fbaeef80a8884293c8f9437c
New-Item -ItemType Directory -Force data | Out-Null
$revision = git rev-parse HEAD
docker build --label "org.opencontainers.image.revision=$revision" --iidfile data/zap-candidate-image.txt .
$image = (Get-Content data/zap-candidate-image.txt -Raw).Trim()
python ops/dast/zap_baseline.py --image $image
```

ตัวรันแสดง path ใต้ `data/zap-baseline/scan-*` ใช้ `zap-report.json` ดู rule ID, ระดับ และ URL เปิด `evidence.json` เพื่อเทียบ Image ID ที่ Container ใช้จริง, ZAP Image ID, รายการเส้นทาง, header และ SHA-256 ของแผนกับรายงาน ถ้าได้เพียง `zap.log` หรือไม่มี `evidence.json` ให้ถือว่ารอบนั้นยังไม่มีผลตรวจครบ

กด `Ctrl+C` เพื่อหยุด ตัวรันเก็บ Container ของรอบนั้นออกในขั้น cleanup หากโปรแกรมปิดก่อน cleanup ให้ใช้ `docker ps -a --filter name=sst-zap-` ตรวจชื่อ แล้วลบเฉพาะ Container คู่ `sst-zap-scanner-<ชื่อโฟลเดอร์รอบ>` และ `sst-zap-app-<ชื่อโฟลเดอร์รอบ>` ด้วย `docker rm -f -v` โดยใส่ชื่อเต็มของทั้งคู่ รายงานเก็บใน `data/` ที่ Git ไม่ติดตาม

## ผลก่อนและหลังเพิ่ม `nosniff`

ตรวจวันที่ 28 ธันวาคม 2026 ทั้งสอง Image ผ่านด้วย ZAP Image เดียวกัน แผนเดียวกัน และเส้นทางชุดเดียวกัน ตรวจ SHA-256 ของแผนและรายงานกับหลักฐานของแต่ละรอบแล้ว

| ชุดตรวจ | Commit ที่ Build | Docker Image ID | โฟลเดอร์รายงาน |
| --- | --- | --- | --- |
| ก่อนแก้ | `b7b871e` | `sha256:d7504a8c518d7a65f4a09bfd8034e0e988df4bf55b94a3f8a9872f27d12c6ff8` | `data/zap-baseline/scan-pep6vo_1/` |
| หลังแก้ | `96dff6c` | `sha256:db61515afccbdfa98474b8dfa887be79924b926f73982bdb65a760389b78c702` | `data/zap-baseline/scan-ncdzoblz/` |

| ZAP Rule | ก่อน → หลัง | ผลตรวจ |
| --- | --- | --- |
| `10021` · X-Content-Type-Options Header Missing | 5 → 0 ตำแหน่ง | ยืนยันว่า header ขาดใน Image เดิม เพิ่ม `X-Content-Type-Options: nosniff` ใน FastAPI แล้วตรวจได้ครบทั้ง 7 เส้นทางใน Image ใหม่ [ZAP 10021](https://www.zaproxy.org/docs/alerts/10021/) |
| `10038` · Content Security Policy Header Not Set | 3 → 3 ตำแหน่ง | พบว่า response HTML ใน Docker ยังไม่มี CSP เก็บไว้ทบทวนนโยบายเดียวกับการตั้งค่าที่ Caddy ส่งจริงก่อนเปิดใช้ [ZAP 10038](https://www.zaproxy.org/docs/alerts/10038/) |
| `10020` · Missing Anti-clickjacking Header | 3 → 3 ตำแหน่ง | ยืนยันว่ารายงานยังพบช่องว่างของ header สำหรับป้องกันการฝังหน้า เก็บไว้ทบทวนกับ CSP และการใช้งานที่ต้องฝังหน้า [ZAP 10020](https://www.zaproxy.org/docs/alerts/10020/) |
| `10031` · User Controllable HTML Element Attribute | 3 → 3 ตำแหน่ง | แจ้งระดับ Informational สำหรับค่าฟอร์มทั้งสามใน `/compare` ตรวจ Source แล้วค่าที่นำไปแสดงผ่านการเลือกจากชุดเวอร์ชันที่เซิร์ฟเวอร์รับรู้และผ่าน HTML template escaping จัดเป็น possible false positive สำหรับตัวอย่างที่ทดสอบ ยังเก็บ finding ไว้ในรายงาน [ZAP 10031](https://www.zaproxy.org/docs/alerts/10031/) |

ทดสอบว่า CLI ปฏิเสธ URL อื่นก่อนเรียก Docker และตรวจว่าไม่มี Container ของรอบทดสอบค้าง ผล pytest 66 กรณีผ่าน รวมกรณี header บน HTML, JSON, static file และ response 400/404 ผู้ดูแลโปรเจกต์ใช้ผลนี้เป็น baseline สำหรับตรวจซ้ำบน Docker เมื่อเปลี่ยนเส้นทางหรือ header ส่วนงานตรวจผ่าน Caddy และการผูกกับ Release Pipeline ต้องอาศัยผลตรวจเพิ่มเติม

## ผลตรวจรับ Issue #37

- ตรวจกฎ scope กับ `zap.log` ของทั้งสองรอบ ยืนยันว่า ZAP เรียกเฉพาะ GET ทั้ง 7 เส้นทางใน Docker และตรวจซ้ำว่า CLI ปฏิเสธ `--target` ก่อนเรียก Docker
- เทียบ Image ID กับ Docker และตรวจ SHA-256 ของรายงานกับแผนทั้งสองชุด ตรวจผล `10021` จาก 5 เป็น 0 ตำแหน่ง และ `nosniff` ครบ 7 เส้นทาง รายงานยังเก็บ CSP, anti-clickjacking และ `10031` ไว้ตามตารางข้างต้น
- ตรวจ runbook และยืนยันว่าไม่มี Container ทดสอบค้าง รัน `test_zap_baseline.py` และ `test_mvp.py` แยกอีกครั้งผ่าน 37 กรณี ดูผล Required Checks ของ commit ที่ใช้ Merge ใน [PR #46](https://github.com/ronnakrit303/software-support-tracker/pull/46) พักเก็บยอด [Issue #8](https://github.com/ronnakrit303/software-support-tracker/issues/8) ต่อ
