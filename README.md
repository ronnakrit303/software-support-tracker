# Software Support Tracker

เว็บไทย–อังกฤษสำหรับคนดูแลระบบที่ต้องเช็กว่า **ซอฟต์แวร์ที่ใช้อยู่จะหมดอัปเดตความปลอดภัยเมื่อไร และควรเริ่มวางแผนอัปเกรดตัวไหนก่อน** เลือกเทียบได้ 10 ผลิตภัณฑ์ ได้แก่ Ubuntu, Python, PostgreSQL, Node.js, PHP, Django, Debian, .NET, Ruby และ Kubernetes

**[ทดลองใช้เว็บ](https://software-support-tracker.duckdns.org/)**

## จากการเทียบเวอร์ชันสู่แผนอัปเกรด

จากหน้าแรก กด **เริ่มเลือกซอฟต์แวร์** เพื่อค้นหาและเลือกรุ่นในหน้าแค็ตตาล็อก ผลเปรียบเทียบแสดงวันสิ้นสุดการสนับสนุนและแหล่งอ้างอิงของผู้ผลิต จากนั้นเปิด **Upgrade Planner** เพื่อดูไทม์ไลน์และเหตุผลที่แต่ละเวอร์ชันควรเร่งตรวจ วางแผนในรอบนี้ หรือติดตามตามกำหนด

![ไทม์ไลน์ Upgrade Planner สำหรับ Ubuntu 22.04, Python 3.11 และ PostgreSQL 15](docs/assets/upgrade-planner-preview.png)

*ภาพจากแอปในเครื่องที่ใช้ข้อมูลตัวอย่างและวันที่จำลอง 4 สิงหาคม 2027*

Updater ดึงข้อมูลจาก endoflife.date API v1 แล้วตรวจความถูกต้องก่อนบันทึก หากดึงข้อมูลรอบล่าสุดล้มเหลว เว็บยังอ่าน Snapshot ล่าสุดที่ตรวจผ่านได้ พร้อมแสดงเวลาอัปเดตครั้งล่าสุด ดู [กฎ Lifecycle และแหล่งอ้างอิง](docs/project-memory/Lifecycle%20Rules.md)

## สถาปัตยกรรม

Caddy รับ HTTPS แล้วส่งต่อไปยัง FastAPI และ Jinja2 ใน Docker Compose ส่วน Web และ Updater ใช้ Image เดียวกันและเก็บ SQLite บน EBS เว็บ Public และ Staging ใช้ EC2 เครื่องเดียวใน AWS Thailand โดยแยก Container, พอร์ต และไฟล์ SQLite ส่วน Kubernetes `kind` เป็น lab บนเครื่องสำหรับซ้อมเปลี่ยนรุ่นและกู้ Pod

![Architecture แสดงลำดับการใช้งานเว็บ อัปเดตข้อมูล CI/CD และ Monitoring พร้อมขอบเขต EC2 และ kind ในเครื่อง](docs/project-memory/assets/software-support-tracker-architecture.png)

อ่าน [รายละเอียด Architecture](docs/project-memory/Architecture.md) และ [Threat Model](docs/project-memory/Threat%20Model.md)

## หลักฐานด้าน Platform Security

| สิ่งที่ทดสอบ | ผลที่ตรวจได้ | หลักฐาน |
| --- | --- | --- |
| ป้องกันปัญหาก่อน Merge | Jenkins ส่งผลกลับ GitHub ทดสอบแล้วว่า `pip-audit` และ `gitleaks` บล็อก Merge ได้ ส่วน Bandit รายงานผล SAST | [Jenkins PR CI](docs/project-memory/Jenkins%20PR%20CI.md) · [Python SAST](docs/project-memory/Python%20SAST.md) |
| ตรวจ Image ก่อนและหลัง Deploy | Trivy ตรวจ Image ก่อนปล่อย มี SBOM และผลสแกนก่อน–หลังแก้ finding จากนั้นเทียบ Image ที่รันจริงบน Staging กับ Jenkins และสแกนซ้ำ | [Release Security](docs/project-memory/Release%20Security.md) · [Deployed Release Inventory](docs/project-memory/Deployed%20Release%20Inventory.md) |
| จำกัดสิทธิ์และตามรอยการปล่อย | ซ้อมใช้ STS Session ชั่วคราวที่จำกัดสิทธิ์ S3 และ SSM บน Staging ตามรอยจาก Jenkins Build ถึง S3 Object Version และผล SSM | [Staging Deploy Role](docs/project-memory/Staging%20Deploy%20Role.md) · [Deploy Audit](docs/project-memory/Deployment%20Security%20Events.md) |
| กู้บริการและคงข้อมูล | ซ้อม rollback และ restore บน AWS Staging ส่วน kind lab ยืนยันว่า Pod ใหม่อ่าน SQLite จาก PVC เดิมและ checksum ตรงกัน | [Staging Rehearsal](docs/project-memory/Staging%20Rehearsal.md) · [Kubernetes Lab](docs/project-memory/Kubernetes%20Lab.md) |
| ตรวจเว็บและความสดของข้อมูล | ซ้อมเว็บล่ม, Snapshot เก่า และ Probe หยุดส่งผลบน Staging พร้อมตรวจการแจ้งเตือนและการกลับ `OK` | [Staging Monitoring Rehearsal](docs/project-memory/Staging%20Monitoring%20Rehearsal.md) |

ผลหลังจบ Public Monitoring pilot ติดตามใน [Issue #38](https://github.com/ronnakrit303/software-support-tracker/issues/38) ส่วนการเก็บยอดและจับเวลาผู้ใช้ยังพักไว้ใน [Issue #8](https://github.com/ronnakrit303/software-support-tracker/issues/8)

## รันด้วย Docker Compose

เปิด Docker Desktop ในโหมด Linux Containers แล้วรันจากราก Repo

```powershell
New-Item -ItemType Directory -Force -Path .\data\compose | Out-Null
docker compose build web
docker compose up -d --no-build --wait web
docker compose run --rm -T --no-deps updater
Invoke-RestMethod http://127.0.0.1:8000/health
```

เปิด [หน้าเลือกซอฟต์แวร์](http://127.0.0.1:8000/catalog) หลัง updater ทำงานเสร็จ ทั้งสองบริการใช้ Image `software-support-tracker:local` และอ่านหรือเขียน SQLite ที่ `data/compose/lifecycle.sqlite3` บน Host ตั้ง `SUPPORT_TRACKER_PORT` ก่อนรันหากต้องใช้พอร์ตอื่น และเปลี่ยนไดเรกทอรีได้ด้วย `SUPPORT_TRACKER_DATA_DIR`

- บน Linux ให้สร้างไดเรกทอรีของ Bind Mount ล่วงหน้าและให้ UID/GID `10001:10001` เขียนไดเรกทอรีและไฟล์ SQLite ที่มีอยู่ได้
- สร้าง Web Container ใหม่ด้วย `docker compose up -d --no-build --force-recreate --wait web` แล้วตรวจ `/health` และเวลาอัปเดตสำเร็จบนหน้าเปรียบเทียบอีกครั้ง ข้อมูลคงอยู่ที่ Bind Mount
- ใช้ `docker compose down` เพื่อหยุดเว็บและลบ Container ของ Compose ไฟล์ SQLite ยังคงอยู่ในไดเรกทอรีบน Host

ดูผลวัดขนาด Image และหลักฐานทดสอบการคงข้อมูลใน [Container Verification](docs/project-memory/Container%20Verification.md)

## รัน Local MVP บน Windows

ใช้ Python 3.13 เปิด PowerShell ที่ราก Repo แล้วรัน

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m support_tracker.updater
.\.venv\Scripts\python.exe -m uvicorn support_tracker.web:app --host 127.0.0.1 --port 8000
```

เปิด [หน้าเลือกซอฟต์แวร์](http://127.0.0.1:8000/catalog) เลือกเวอร์ชันแล้วกด **เปรียบเทียบเวอร์ชัน** ดูสถานะการอ่าน Snapshot ได้ที่ [Health](http://127.0.0.1:8000/health)

- Updater ดึงข้อมูลจาก endoflife.date และเขียน SQLite ที่ `data/lifecycle.sqlite3` เปลี่ยนพาธได้ด้วยตัวแปร `SUPPORT_TRACKER_DB` โดยให้เว็บและ updater ใช้พาธเดียวกัน
- รัน updater ซ้ำเพื่อดึงข้อมูลล่าสุด ถ้ารอบนั้นล้มเหลว Updater จะคืน exit code 1 และเว็บยังแสดงข้อมูลที่บันทึกสำเร็จครั้งล่าสุดของแต่ละผลิตภัณฑ์ หากยังไม่มี Snapshot จะขึ้น **รอข้อมูล**
- วันที่ที่ยืนยันจากผู้ดูแลอยู่ใน `support_tracker/catalog.py` รุ่นอื่นที่พบจาก API เลือกเปรียบเทียบได้และจะแสดง **ยังยืนยันไม่ได้** จนมีข้อมูลทางการที่ตรวจแล้ว

## รัน Tests

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest -q
```

Fixtures จำลองวันที่และผลจาก API จึงรัน Tests ได้โดยไม่ต้องเชื่อมต่อ endoflife.date ดู [Lifecycle Rules](docs/project-memory/Lifecycle%20Rules.md), [Measurement Baseline](docs/project-memory/Measurement%20Baseline.md) และ [GitHub Issues](https://github.com/ronnakrit303/software-support-tracker/issues) สำหรับรายละเอียดของโครงการ

## Jenkins PR CI

ดูวิธีเปิด Jenkins Controller, รัน PR Agent และตรวจ Required Checks ใน [Jenkins PR CI](docs/project-memory/Jenkins%20PR%20CI.md) ดูบันทึกการออกแบบ การซ้อม และสถานะล่าสุดจาก [Project Memory](docs/project-memory/Project%20Index.md)
