# Architecture

ภาพนี้อ้างอิง `main` ที่ `5c1a64d` และผลตรวจที่บันทึกไว้ถึง 29 ธันวาคม 2026 ดูสถานะล่าสุดใน [[Current State]] เหตุผลใน [[Decision Log]] และขอบเขตความเสี่ยงใน [[Threat Model]]

![Architecture ปัจจุบันของ Software Support Tracker](assets/software-support-tracker-architecture.png)

[ต้นฉบับแผนภาพ SVG](assets/software-support-tracker-architecture.svg)

ภาพใช้ TH Sarabun New, เลขกำกับเส้นทางงาน และลูกศรแยกคำขอหรือข้อมูลออกจากการสั่งงานหรือสิทธิ์ ไอคอนจาก [AWS Architecture Icons](https://aws.amazon.com/architecture/icons/), [Jenkins Project](https://www.jenkins.io/artwork/) และ [Kubernetes / CNCF](https://github.com/cncf/artwork/tree/main/projects/kubernetes)

## เว็บและข้อมูล

- Public ใช้ Duck DNS ชี้ไปยัง Elastic IP และเข้า HTTPS ผ่าน Caddy บน EC2 `t3.small` (Ubuntu 24.04) ใน AWS Thailand (`ap-southeast-7`) หนึ่ง AZ Caddy ส่งต่อไปยัง Compose ผ่าน loopback เว็บ FastAPI และ Jinja2 ให้ค้นหา เปรียบเทียบ และดู Upgrade Planner ของ Ubuntu, Python และ PostgreSQL ดู [[Public Launch and Measurement]]
- Staging อยู่บน EC2 เครื่องเดียวกับ Public โดยใช้ Compose project, พอร์ต loopback, SQLite และ updater timer แยกกัน ทดสอบ HTTPS ด้วย Caddy Internal CA ดู [[Staging Rehearsal]]
- Web และ Updater ใช้ Docker Image เดียวกัน Timer เรียก Updater ให้ดึง endoflife.date API v1 ตรวจข้อมูล แล้วเขียน SQLite บน encrypted gp3 EBS แยกตามผลิตภัณฑ์ หาก API ล้มเหลว เว็บอ่าน snapshot ล่าสุดที่ตรวจผ่าน สำรอง SQLite ไป Private S3 และซ้อม Restore แล้ว
- Issue #8 ยังเปิดและพักเก็บยอดกับจับเวลาผู้ใช้ ดู [[Public Launch and Measurement]]

## CI, Release และสิทธิ์

- Jenkins Controller อยู่บน Docker Desktop และ PR Agent แยกจาก WSL2 Release Agent PR CI ส่งผล Ruff, pytest, pip-audit, Gitleaks, Terraform Mock Tests และ Bandit แบบรายงานกลับ GitHub โดย `pip-audit` และ `gitleaks` เป็น Required Checks ดู [[Jenkins PR CI]] และ [[Python SAST]]
- Release Agent สร้างและ Smoke Test Image จาก `main` ตรวจ Trivy Gate และเก็บ CycloneDX SBOM, Image ID, Commit และ checksum ของ Archive ก่อนส่งมอบให้ผู้ปล่อย ดู [[Release Security]]
- เส้นทาง STS ที่ซ้อมบน Staging เริ่มจากเจ้าของลงชื่อผ่าน AWS CLI ด้วย MFA เข้า Operator Role แล้ว Assume Deploy Role ชั่วคราว สิทธิ์ครอบคลุม S3 และ SSM ตามขอบเขต Staging แยกจาก EC2 Instance Role และ PR Agent EC2 ใช้ Instance Role ดึง Archive ที่ระบุ S3 Object Version ตามคำสั่ง SSM ตรวจ checksum และ Image ID ก่อนสลับ Compose ตรวจ HTTPS กับ `/health` และซ้อม Rollback แล้ว ดู [[Staging Deploy Role]]
- Public ใช้ Release ที่ผ่าน Staging และเจ้าของอนุมัติปล่อยผ่าน S3 และ SSM ดู [[Public Launch and Measurement]]
- OWASP ZAP Passive รันบน Docker และผูกผลกับ Image ID ส่วนการตามรอย Staging เทียบ Jenkins, CloudTrail, S3 และผล SSM ซ้อม EventBridge ด้วย Event จำลอง และเทียบ Image ที่รันกับ SBOM/Trivy ดู [[Passive DAST]], [[Deployment Security Events]] และ [[Deployed Release Inventory]]

## Monitoring, Infrastructure และ Local lab

- Public Monitoring pilot ใช้ EventBridge Scheduler เรียก Lambda ทุก 5 นาทีจากนอก EC2 ตรวจเว็บล่ม, Snapshot เก่า และ Probe หยุดส่งผล ส่งตัวชี้วัดเข้า CloudWatch และแจ้งทางอีเมลผ่าน SNS กำหนดจบ 31 ธันวาคม 2026 เวลา 04:15:23 น. ตามเวลาไทย Issue #38 รอตรวจการหยุดตามกำหนด ดู [[Public Monitoring Plan]]
- Terraform จัดการ AWS Infrastructure และ IAM เก็บ State และ Lock ใน S3 backend แบบ Private แยกจาก Backup และ Release Archive ใช้ Plan → เจ้าของตรวจ → Apply ดู [[Terraform Plan Review]]
- Kubernetes แบบ kind หนึ่ง Node เป็น lab ในเครื่อง มี readiness probe ที่ `/health` และ SQLite บน PVC ตรวจ rollout, rollback และข้อมูลหลังเปลี่ยน Pod แล้ว ดู [[Kubernetes Lab]]
