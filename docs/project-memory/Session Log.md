# Session Log

เพิ่มรายการใหม่ด้านบนเมื่อ Session มีผลต่อสถานะโปรเจกต์ แต่ละรายการระบุผลที่ตรวจได้ งานค้าง และวิธีรับช่วง

## 2026-12-26 · ตั้งต้นการติดตามงานบน GitHub

**สิ่งที่ทำเสร็จ** เพิ่ม README เป็น Commit ฐาน `06a1299` บน `main` เปิด Issues #1–#8 ตามขอบเขต MVP สร้าง [GitHub Project แบบ Board](https://github.com/users/ronnakrit303/projects/3) และเปิด [Draft PR #9](https://github.com/ronnakrit303/software-support-tracker/pull/9) สำหรับ Project Memory

**หลักฐาน** ตรวจว่า Project แสดงในแท็บ Projects ของ Repo และบอร์ดมี Issue #1–#8 ครบ โดย Issue #1 อยู่ใน In Progress และแสดงลิงก์ไปยัง Draft PR #9

**งานค้าง** ตรวจงานเอกสารผ่าน Draft PR ที่ผูกกับ [Issue #1](https://github.com/ronnakrit303/software-support-tracker/issues/1) เมื่อเจ้าของโปรเจกต์ให้เริ่มพัฒนา ให้ทำ [Issue #2](https://github.com/ronnakrit303/software-support-tracker/issues/2) ตาม [[Requirements]]

## 2026-12-26 · เตรียม Project Memory

**สิ่งที่ทำเสร็จ** ย้ายการทำงานมา Workspace ของ Software Support Tracker, Clone GitHub Repo และเก็บ Architecture ฉบับที่อนุมัติไว้ใน Obsidian Vault ผู้ใช้เลือกให้ Vault อยู่ที่ `docs/project-memory/` จัดทำโน้ตเริ่มต้นและ `AGENTS.md` เพื่อให้ Session ถัดไปอ่านต่อได้

**หลักฐาน** Git root ตรงกับ Workspace, `git remote get-url origin` ตรงกับ Repo และ `git status --short --branch` รายงาน `main` ที่ยังไม่มี Commit ตอนตั้งต้น ตรวจ Wiki Links ทั้งหมดเทียบกับไฟล์จริงและยืนยันว่าไฟล์ภาพตรงกับต้นฉบับ เปิด Vault ใน Obsidian แล้วทดสอบลิงก์จาก Project Index ไป Current State สำเร็จ

**งานค้าง** ดูสถานะพร้อมเริ่มใน [[Current State]] และประเด็นรอยืนยันใน [[Known Issues]] การพัฒนา Local MVP จะเริ่มที่ T03 ใน [[Task and Progress]] หลังผู้ใช้ให้เริ่ม
