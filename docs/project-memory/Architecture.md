# Architecture

ภาพนี้เป็นแบบอ้างอิงของ MVP ที่ผู้ใช้อนุมัติ สถานะการนำไปใช้อยู่ใน [[Current State]] ส่วนเหตุผลและประวัติการเปลี่ยนเครื่องมืออยู่ใน [[Decision Log]]

ดู [[Threat Model]] สำหรับเส้นทางที่ใช้งานจริงหลังเพิ่ม STS Deploy Role ขอบเขตระหว่าง PR Agent กับ Release Agent และความเสี่ยงจากการใช้ EC2 ร่วมกัน

![[assets/software-support-tracker-architecture.png]]

ไอคอนประกอบจาก [AWS Architecture Icons](https://aws.amazon.com/architecture/icons/), [Jenkins Project](https://jenkins.io/), [Docker](https://docs.docker.com/extensions/extensions-sdk/build/frontend-extension-tutorial/) และ [HashiCorp](https://www.hashicorp.com/en/brand/hcp-product-logos)

## การเปิดเว็บและการอัปเดตข้อมูล

1. ผู้ใช้เข้า HTTPS ผ่าน Caddy บน Ubuntu EC2 ภายในหนึ่ง Region และหนึ่ง Availability Zone ที่วางไว้สำหรับ MVP Caddy ส่งคำขอผ่าน Host Loopback ไปยัง FastAPI และ Jinja2 ใน Docker Web Container
2. Web Container อ่าน Lifecycle Snapshot จาก SQLite บน EBS โดยใช้ไดเรกทอรีข้อมูลที่ mount จาก Host
3. `systemd timer` เรียก Python Updater เป็น One-shot Container วันละครั้งจาก Docker Image เดียวกับเว็บ ตัวอัปเดตดึง endoflife.date API v1 แล้วเขียนข้อมูลที่ผ่าน Validation ลง SQLite เป็น Transaction ตามผลิตภัณฑ์
4. สำรอง SQLite แบบ Online Backup ไปยัง S3 แบบ Private ใช้ Backup กู้ข้อมูลหากต้องสร้างเครื่องหรือ Volume ใหม่

## การตรวจและปล่อย Release

1. Jenkins PR CI ใช้ CI Agent แยกจาก Controller และ Deploy Agent ตรวจ Ruff, pytest, pip-audit, Gitleaks และ Terraform แบบ Mock แล้วส่งผล Checks กลับ GitHub
2. Jenkins Build Docker Image จาก Commit ที่ผ่าน Checks บน `main` ทดสอบ Image ที่จะปล่อย และบันทึก Commit SHA, Image ID และ Archive Checksum
3. เจ้าของระบบสั่ง Deploy ผ่าน Jenkins จากนั้น Deploy Agent อัปโหลด Image Archive ไป S3 แบบ Private และใช้ AWS Systems Manager Run Command ให้ EC2 ดาวน์โหลด ตรวจ Checksum โหลด Image และสลับ Release ด้วย Docker Compose
4. ตรวจ HTTPS, Health และหน้าเปรียบเทียบ หาก Smoke Test ล้มเหลวให้ย้อนใช้ Image เดิม Docker Container อ่านหรือเขียน SQLite บน EBS เดิมตามหน้าที่

## Infrastructure และสิทธิ์

- Terraform จัดการ VPC, Subnet, Security Group, EC2, EBS, S3 และ IAM ตามที่จำเป็น เก็บ State ใน S3 Bucket แบบ Private แยกจากไฟล์ Release และ Backup พร้อม State Locking
- การเปลี่ยน Infrastructure ใช้ `terraform plan` → เจ้าของระบบตรวจ → `terraform apply` ผ่านงานแยกจากการ Deploy แอป
- แผนเว็บเปิดเฉพาะพอร์ต 80 และ 443 ใช้ SSM สำหรับงานดูแลเครื่อง และแยกสิทธิ์ AWS ของ Deploy Agent จาก PR CI
- Jenkins Controller กับ PR Agent อยู่ในเครื่อง Deploy Agent แยกเป็น Linux VM และใช้ STS Session สำหรับงานที่เจ้าของอนุมัติ ดู [[AWS Staging Plan]]
- Terraform root ของ Staging อยู่ที่ `infra/staging/` แยก EBS สำหรับ SQLite ออกจาก Root Disk และจัดการ DNS ผ่านผู้ให้บริการโดเมน ดู [[Terraform Plan Review]]
