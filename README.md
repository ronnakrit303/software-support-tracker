# Software Support Tracker

เว็บภาษาไทยสำหรับเปรียบเทียบระยะเวลาการสนับสนุนด้านความปลอดภัยของ Ubuntu, Python และ PostgreSQL ในหน้าเดียว

## รัน Local MVP บน Windows

ใช้ Python 3.13 เปิด PowerShell ที่ราก Repo แล้วรัน

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m support_tracker.updater
.\.venv\Scripts\python.exe -m uvicorn support_tracker.web:app --host 127.0.0.1 --port 8000
```

เปิด [หน้าเปรียบเทียบ](http://127.0.0.1:8000/) เลือกเวอร์ชันแล้วกด **เปรียบเทียบเวอร์ชัน** ดูสถานะการอ่าน Snapshot ได้ที่ [Health](http://127.0.0.1:8000/health)

- Updater ดึงข้อมูลจาก endoflife.date และเขียน SQLite ที่ `data/lifecycle.sqlite3` เปลี่ยนพาธได้ด้วยตัวแปร `SUPPORT_TRACKER_DB` โดยให้เว็บและ updater ใช้พาธเดียวกัน
- รัน updater ซ้ำเพื่อดึงข้อมูลล่าสุด ถ้ารอบนั้นล้มเหลว Updater จะคืน exit code 1 และเว็บยังแสดงข้อมูลที่บันทึกสำเร็จครั้งล่าสุดของแต่ละผลิตภัณฑ์ หากยังไม่มี Snapshot จะขึ้น **รอข้อมูล**
- วันที่ที่ยืนยันจากผู้ดูแลอยู่ใน `support_tracker/catalog.py` รุ่นอื่นที่พบจาก API เลือกเปรียบเทียบได้และจะแสดง **ยังยืนยันไม่ได้** จนมีข้อมูลทางการที่ตรวจแล้ว

## รัน Tests

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest -q
```

Fixtures จำลองวันที่และผลจาก API จึงรัน Tests ได้โดยไม่ต้องเชื่อมต่อ endoflife.date ดู [Lifecycle Rules](docs/project-memory/Lifecycle%20Rules.md), [Measurement Baseline](docs/project-memory/Measurement%20Baseline.md) และ [GitHub Issues](https://github.com/ronnakrit303/software-support-tracker/issues) สำหรับรายละเอียดของโครงการ
