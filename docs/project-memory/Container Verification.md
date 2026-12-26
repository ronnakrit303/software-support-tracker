# Container Verification

บันทึกผลตรวจ [Issue #4](https://github.com/ronnakrit303/software-support-tracker/issues/4) เมื่อ 2026-12-26 เขตเวลา Asia/Bangkok ใช้ Docker Desktop 4.44.3, Engine 28.3.2 และ Compose v2.39.1 บน Linux Engine ของเครื่อง Windows

## Image ที่ตรวจ

| รายการ | ผลที่วัดได้ |
| --- | --- |
| Commit ที่ใช้ Build | `4ae2a27` |
| Tag ในเครื่อง | `software-support-tracker:issue-4` |
| Platform | `linux/amd64` |
| Image ID | `sha256:1b70325123a1e302b4c0bcb35f39d0c395767914b5e7a433495cd5b375857a6e` |
| ขนาดจาก `docker image inspect` ฟิลด์ `Size` | **50,736,790 bytes (50.74 MB)** |
| UID/GID ที่ใช้รันทั้งสองบริการ | `10001:10001` |
| ขนาด SQLite หลังนำเข้าข้อมูล | 24,576 bytes (24 KiB) |

ใช้ Image ID และขนาดนี้เป็นหลักฐานจากการ Build ในเครื่องสำหรับ [Issue #7](https://github.com/ronnakrit303/software-support-tracker/issues/7) วัดขนาด Image ของ Release ที่ Staging ใช้จริงอีกครั้งเพื่อเทียบกัน

## ทดสอบ SQLite ข้ามการสร้าง Container ใหม่

1. สร้างไดเรกทอรีทดสอบว่างใต้ `data/` ตั้ง `SUPPORT_TRACKER_DATA_DIR` ให้ชี้มาที่ไดเรกทอรีนั้น และกำหนด `SUPPORT_TRACKER_IMAGE` เป็น tag ที่ต้องการวัด รัน `docker compose build web` ครั้งเดียว
2. รัน `docker compose up -d --no-build --wait web` แล้วตรวจ `/health` ตอนยังไม่มี Snapshot ได้ `status=ok` และ `unavailable` ครบทั้งสามผลิตภัณฑ์
3. เรียก updater แบบ one-shot เก็บ Container ที่หยุดแล้วไว้ชั่วคราวเพื่อเช็กด้วย `docker inspect` พบว่าเว็บ `a7c8b836a102` กับ updater `f5a7aa7b518e` ใช้ Image ID และ Bind Mount ไป `/data` เดียวกัน Updater จบรอบด้วย exit code 0 และบันทึก Ubuntu 45, Python 23 และ PostgreSQL 33 release cycles จาก API จริง
4. บันทึกเวลาอัปเดตสำเร็จทั้งสามรายการจากหน้าเปรียบเทียบและ SHA-256 ของ SQLite บน Host จากนั้นรัน `docker compose up -d --no-build --force-recreate --wait web`
5. Web Container ใหม่ใช้ ID `25acb5a6e4ef` หน้าเปรียบเทียบยังแสดงผลทั้งสามรายการพร้อมเวลาอัปเดตเดิม และ `/health` รายงาน `fresh` ครบ ค่า SHA-256 ของ SQLite ก่อนและหลังตรงกันที่ `51c387c0d7df1bd379e748b7752d41a3eb1fcb33eb2bf44385540190521f63ca`

ตรวจซ้ำใน [PR #12](https://github.com/ronnakrit303/software-support-tracker/pull/12) ด้วยไดเรกทอรี SQLite ใหม่และ Image ID เดิม Web Container เปลี่ยนจาก `b660c3a86f05` เป็น `28fe139c3a18` โดยยังอ่านเวลาอัปเดตและ Snapshot ชุดเดิมได้ ค่า SHA-256 ของไฟล์ตรงกันก่อนและหลังการสร้างใหม่

คำสั่งรันปกติรวมอยู่ใน [README](../../README.md) สำหรับตรวจขนาดและยืนยัน Snapshot ในรอบอื่น ใช้ `docker image inspect <tag> --format '{{.Id}} {{.Size}}'`, `docker compose ps -q web` และ `Get-FileHash <path-to-sqlite>` ก่อนและหลังสร้าง Container ใหม่

[Docker Compose services](https://docs.docker.com/reference/compose-file/services/) · [Docker bind mounts](https://docs.docker.com/engine/storage/bind-mounts/)
