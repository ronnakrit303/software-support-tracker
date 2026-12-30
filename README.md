# Software Support Tracker

เช็กว่าเวอร์ชันที่คุณใช้อยู่จะได้รับอัปเดตความปลอดภัยถึงเมื่อไร แล้วดูว่าควรวางแผนอัปเกรดตัวไหนก่อน เว็บใช้ได้ทั้งภาษาไทยและอังกฤษโดยไม่ต้องสมัครบัญชี

**[เปิดเว็บไซต์](https://software-support-tracker.duckdns.org/)** · [ดูตัวอย่างแผนอัปเกรด](https://software-support-tracker.duckdns.org/upgrade-plan?ubuntu=22.04&python=3.11&postgresql=15&nodejs=22)

## วิธีใช้

1. กด **เลือกซอฟต์แวร์** ค้นหาชื่อในแค็ตตาล็อก แล้วเพิ่มเฉพาะซอฟต์แวร์ที่คุณใช้
2. เลือกเวอร์ชันแล้วกด **เปรียบเทียบเวอร์ชัน** เพื่อดูสถานะ วันสิ้นสุดซัพพอร์ต และลิงก์อ้างอิง
3. กด **ดูแผนอัปเกรด** เพื่อดูจำนวนวันที่เหลือและเหตุผลที่ควรตรวจแต่ละเวอร์ชันก่อนหรือหลัง

เลือกได้ 10 ผลิตภัณฑ์ ได้แก่ Ubuntu, Python, PostgreSQL, Node.js, PHP, Django, Debian, .NET, Ruby และ Kubernetes

![กราฟแผนอัปเกรดภาษาไทยบนเว็บจริง แสดงจำนวนวันที่เหลือของ Node.js 22, Ubuntu 22.04, Python 3.11 และ PostgreSQL 15](docs/assets/upgrade-planner-preview.png)

*ภาพจากเว็บ Public วันที่ 30 ธันวาคม 2026 แกนศูนย์คือวันนี้ ลายเฉียงแสดงช่วงวันที่ที่เป็นไปได้เมื่อผู้ผลิตระบุเพียงเดือน*

## ข้อมูลมาจากไหน

Updater ดึงข้อมูลจาก [endoflife.date](https://endoflife.date/) วันละครั้งและตรวจความถูกต้องก่อนบันทึกลง SQLite วันที่สิ้นสุดการอัปเดตความปลอดภัยที่เว็บใช้ประเมินอ้างอิงข้อมูลที่ตรวจจากผู้ผลิต หากยังยืนยันวันที่ของรุ่นใดไม่ได้ เว็บจะแสดงสถานะให้ตรวจสอบ ถ้าดึงข้อมูลไม่สำเร็จ เว็บยังใช้ข้อมูลล่าสุดที่บันทึกไว้และแสดงเวลาอัปเดตครั้งล่าสุด

[กฎการประเมินและแหล่งอ้างอิงรายผลิตภัณฑ์](docs/project-memory/Lifecycle%20Rules.md)

## ระบบทำงานอย่างไร

Caddy รับ HTTPS แล้วส่งคำขอให้ FastAPI และ Jinja2 ใน Docker Compose เว็บกับตัวอัปเดตใช้ Docker Image เดียวกัน โดยเก็บ SQLite บน EBS เว็บ Public และ Staging อยู่บน EC2 เครื่องเดียวใน AWS Thailand แต่ละสภาพแวดล้อมมี Container, พอร์ต, ฐานข้อมูล และรอบอัปเดตของตัวเอง ส่วน Kubernetes `kind` ใช้สำหรับทดสอบ rollout, rollback และการคงข้อมูลหลังเปลี่ยน Pod ในเครื่อง

![สถาปัตยกรรม Software Support Tracker แสดงเส้นทางเว็บ การอัปเดตข้อมูล CI/CD บน AWS และ Kubernetes lab](docs/project-memory/assets/software-support-tracker-architecture.png)

[รายละเอียดสถาปัตยกรรม](docs/project-memory/Architecture.md) · [Threat Model](docs/project-memory/Threat%20Model.md)

## การปล่อยเว็บและหลักฐานการทดสอบ

UI รุ่นปัจจุบันมาจาก [PR #60](https://github.com/ronnakrit303/software-support-tracker/pull/60) Jenkins Release Build #8 สร้าง Image จาก `777f9c8` แล้วใช้ Image เดียวกันบน Staging และ Public ผ่าน S3 และ SSM หลังปล่อย ตรวจ HTTPS และ `/health` ผ่าน และลองค้นหา เปรียบเทียบ และเปิด Planner บนจอ 390 พิกเซลแล้ว [ผลตรวจรับและปล่อยรุ่นใน PR #62](https://github.com/ronnakrit303/software-support-tracker/pull/62)

| เรื่อง | สิ่งที่ตรวจแล้ว |
| --- | --- |
| ก่อน Merge | Jenkins ส่งผลกลับ GitHub โดยใช้ `pip-audit` และ `gitleaks` เป็น Required Checks ส่วน Bandit รายงานผลตรวจโค้ด Python [Jenkins PR CI](docs/project-memory/Jenkins%20PR%20CI.md) · [Python SAST](docs/project-memory/Python%20SAST.md) |
| ก่อนและหลัง Deploy | Trivy ตรวจ Docker Image และสร้าง SBOM มีผลเทียบ Image ที่รันบน Staging กับ Jenkins และผลสแกนซ้ำ [Release Security](docs/project-memory/Release%20Security.md) · [Deployed Release Inventory](docs/project-memory/Deployed%20Release%20Inventory.md) |
| สิทธิ์ Deploy และการกู้คืน | Staging ใช้สิทธิ์ STS ชั่วคราวที่จำกัด S3 และ SSM ตามรอยได้จาก Jenkins ถึงผล Deploy และเคยทดสอบย้อน Image กับกู้ SQLite [Staging Deploy Role](docs/project-memory/Staging%20Deploy%20Role.md) · [Staging Rehearsal](docs/project-memory/Staging%20Rehearsal.md) |
| Monitoring | ทดสอบแจ้งเตือนบน Staging เมื่อเว็บล่ม ข้อมูลเก่า หรือ Probe หยุดส่งผล และติดตามผลการเปิด Monitoring แบบ pilot บน Public [ผลซ้อมบน Staging](docs/project-memory/Staging%20Monitoring%20Rehearsal.md) · [Issue #38](https://github.com/ronnakrit303/software-support-tracker/issues/38) |

การเก็บยอดเปรียบเทียบและจับเวลาผู้ใช้พักอยู่ตาม [Issue #8](https://github.com/ronnakrit303/software-support-tracker/issues/8)

## รันในเครื่อง

### Docker Compose

เปิด Docker Desktop ในโหมด Linux Containers แล้วรันคำสั่ง PowerShell จากราก repository

```powershell
New-Item -ItemType Directory -Force -Path .\data\compose | Out-Null
docker compose build web
docker compose up -d --no-build --wait web
docker compose run --rm -T --no-deps updater
Invoke-RestMethod http://127.0.0.1:8000/health
```

จากนั้นเปิด [หน้าเลือกซอฟต์แวร์](http://127.0.0.1:8000/catalog) ข้อมูลอยู่ใน `data/compose/lifecycle.sqlite3` บนเครื่องและยังอยู่หลัง `docker compose down` หากใช้ Docker บน Linux ให้สร้างไดเรกทอรี Bind Mount ล่วงหน้าและให้ UID/GID `10001:10001` เขียนได้ เปลี่ยนพอร์ตด้วย `SUPPORT_TRACKER_PORT` หรือพาธข้อมูลด้วย `SUPPORT_TRACKER_DATA_DIR`

### Python บน Windows

ใช้ Python 3.13 แล้วรันจากราก repository

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m support_tracker.updater
.\.venv\Scripts\python.exe -m uvicorn support_tracker.web:app --host 127.0.0.1 --port 8000
```

เปิด [เว็บในเครื่อง](http://127.0.0.1:8000/) หรือดูสถานะที่ [`/health`](http://127.0.0.1:8000/health) ค่าเริ่มต้นของฐานข้อมูลคือ `data/lifecycle.sqlite3` หากตั้ง `SUPPORT_TRACKER_DB` ให้ updater และเว็บใช้พาธเดียวกัน

### รันชุดทดสอบ

ใช้ virtual environment จากขั้นตอน Python ด้านบน

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest -q
```

ชุดทดสอบใช้ข้อมูลจำลองและรันได้โดยไม่ต้องเรียก endoflife.date อ่านบันทึกการออกแบบและวิธีทดสอบส่วนอื่นได้ใน [Project Memory](docs/project-memory/Project%20Index.md)
