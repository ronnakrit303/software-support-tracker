# Knowledge Base

เริ่มจากเอกสารผู้ดูแลซอฟต์แวร์ เมื่อต้องยืนยันวันที่หรือพฤติกรรม ให้บันทึกแหล่งอ้างอิงและวันที่ตรวจไว้ในงานที่เกี่ยวข้อง

## Lifecycle

- [endoflife.date API v1](https://endoflife.date/docs/api/v1/) สำหรับรูปแบบข้อมูลต้นทาง
- [Python Release Status](https://devguide.python.org/versions/), [Ubuntu Release Cycle](https://ubuntu.com/about/release-cycle) และ [PostgreSQL Versioning Policy](https://www.postgresql.org/support/versioning/) ใช้ยืนยันความหมายของ support และวันที่ที่แสดงในเว็บ

## Delivery และ Recovery

- [SQLite Online Backup API](https://www.sqlite.org/backup.html) สำหรับแนวทางทำ Backup ขณะฐานข้อมูลใช้งาน
- [Docker Image Save](https://docs.docker.com/reference/cli/docker/image/save/) สำหรับบรรจุ Image ที่ทดสอบแล้วเป็น Archive
- [Jenkins Multibranch Pipeline](https://www.jenkins.io/doc/book/pipeline/multibranch/), [Jenkins Controller Isolation](https://www.jenkins.io/doc/book/security/controller-isolation/) และ [GitHub Checks for Jenkins](https://plugins.jenkins.io/github-checks/) สำหรับแยกงาน PR และ Deploy
- [Terraform Provider Mocking](https://developer.hashicorp.com/terraform/language/tests/mocking) และ [Terraform S3 State Locking](https://developer.hashicorp.com/terraform/language/backend/s3#state-locking) สำหรับ CI และการจัดการ State
- [AWS IAM Roles for EC2](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/iam-roles-for-amazon-ec2.html) สำหรับสิทธิ์ชั่วคราวบน EC2

## การใช้ Vault

- [เปิดโฟลเดอร์เป็น Obsidian Vault](https://obsidian.md/help/manage-vaults) และ [Obsidian Wiki Links](https://obsidian.md/help/links) สำหรับเปิดและเชื่อมโน้ต
- [[Project Index]] และ [[Current State]] เป็นจุดเริ่มของทุก Session ขั้นตอนของ Agent อยู่ใน `AGENTS.md` ที่ราก Repo
