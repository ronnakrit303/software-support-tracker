# Terraform Plan Review

จุดตรวจแผนของ [Issue #7](https://github.com/ronnakrit303/software-support-tracker/issues/7) อ้างอิง [[AWS Staging Plan]] ที่เจ้าของอนุมัติ ใช้ AWS Thailand `ap-southeast-7` สำหรับรอบซ้อม 48 ชั่วโมง กรอบ US$5 ก่อนเครดิต และใช้ `staging.example.com` เป็นชื่อทดสอบตามที่เจ้าของเลือก

## รายการในแผน

| ส่วน | จำนวน | รายการ |
| --- | ---: | --- |
| เครือข่าย | 12 | VPC, Public Subnet หนึ่ง AZ, Internet Gateway, Route Table, เส้นทาง IPv4, ตัวเชื่อม Subnet กับ Route Table, Elastic IP กับตัวผูก IP และ Security Group กับ Rules 3 ข้อ |
| EC2 และ EBS | 3 | EC2 `t3.small` Standard Credits บน Ubuntu 24.04 LTS amd64 ใช้ Root gp3 เข้ารหัส 12 GiB พร้อม Data gp3 เข้ารหัส 8 GiB และ Volume Attachment |
| S3 | 12 | Release และ Backup แยกสอง Bucket แต่ละ Bucket มี Ownership, Block Public Access, SSE-S3, Versioning และ Bucket Policy ที่บังคับใช้ TLS |
| IAM และ SSM | 4 | EC2 Role, Instance Profile, Policy สำหรับ SSM Managed Node และ Policy ให้ EC2 อ่าน Release เขียน Backup และอ่าน Restore จาก Prefix ที่กำหนด |
| **รวม** | **31** | **เพิ่ม 31 เปลี่ยน 0 ลบ 0** ใน Mock Plan ที่ใช้ State ว่าง |

Public Ingress เปิด TCP 80/443 จาก IPv4 และใช้ Systems Manager สำหรับจัดการเครื่อง EC2 ขอ IMDSv2 และอนุญาต Metadata จาก Host หนึ่ง Hop ระหว่าง Boot สคริปต์ระบุ Data Volume จาก NVMe Serial แล้ว Mount ด้วย `sst-data.service` และสร้างไดเรกทอรี SQLite สำหรับ UID 10001 ของ Container [SSM Agent บน AMI](https://docs.aws.amazon.com/systems-manager/latest/userguide/ami-preinstalled-agent.html) · [EBS NVMe Device Identification](https://docs.aws.amazon.com/ebs/latest/userguide/identify-nvme-ebs-device.html)

## ผลตรวจที่ทำซ้ำได้

ใช้ Terraform 1.14.3 และ AWS Provider 6.75.0 ตาม Lock File ตรวจ `terraform validate` และรัน `terraform -chdir=infra/staging test -verbose -filter=tests/staging.tftest.hcl` ใน Container ที่ปิดเครือข่าย Mock Tests ผ่าน 3 กรณี ได้แก่ แผนพร้อมชื่อทดสอบ แผนที่เว้นชื่อไว้ และการปฏิเสธ URL ที่มี Scheme หรือ Path แนวทางรันอยู่ใน [คู่มือ Terraform](../../infra/staging/README.md)

## ผล Saved Plan จากบัญชีจริง

ตรวจเมื่อ 2026-12-27 ตามเวลาไทย ด้วย AWS CLI Profile ของ Staging ยืนยัน Caller Identity, การเปิดใช้ AWS Thailand และการอ่านสถานะ Billing สำเร็จ การค้นหาด้วย Tag โปรเจกต์และ Staging ไม่พบทรัพยากรเดิม และตรวจชื่อ S3 Bucket กับ IAM Role ตามแผนแล้ว

รัน `terraform plan -input=false -out` จาก Local Backend ที่ยังไม่มี State และเว้นชื่อ Subdomain ไว้ ได้ **เพิ่ม 31 เปลี่ยน 0 ลบ 0** ตรวจจาก `terraform show` ว่ารายการทรัพยากรตรงกับ Mock Plan ทั้ง 31 รายการ EC2 ถูกวางใน `ap-southeast-7a` และตรวจจาก EC2 API ว่า Ubuntu AMI เป็น `x86_64` กำหนด Root Volume ไว้ 8 GiB จึงอยู่ในขนาด Root Disk 12 GiB ที่วางแผนไว้ เก็บไฟล์ Plan แบบ Binary และฉบับอ่านใน `data/staging-plan/` ที่ Git ไม่ติดตาม

## สิ่งที่ต้องทำก่อน Apply

1. ให้เจ้าของตรวจรายการจาก Saved Plan และยืนยันกรอบงบกับสถานะ Billing ก่อนเริ่มรอบซ้อม
2. ตรวจ State ว่ารอบแรกเป็นชุดใหม่หรือมีทรัพยากรเดิม ตรวจ State Bucket แยกและใช้ S3 Locking ก่อนสร้าง Saved Plan ฉบับที่จะใช้ Apply ส่งสรุปการเพิ่ม เปลี่ยน และลบให้เจ้าของอนุมัติ [Terraform Plan](https://developer.hashicorp.com/terraform/cli/commands/plan) · [S3 Backend](https://developer.hashicorp.com/terraform/language/backend/s3)
3. ระบุ Subdomain จริงและผู้ดูแล DNS Zone ก่อนซ้อม HTTPS การเพิ่ม A record และตั้ง Caddy เป็นขั้น Deploy
4. ยืนยันต้นทุนตามสมมติฐานเดิมใน [[AWS Staging Plan]] ซึ่งประเมิน US$1.50 ก่อนเครดิตสำหรับ 48 ชั่วโมงเมื่อเลิกใช้ทรัพยากรหลังซ้อม ค่าใช้จ่ายจริงขึ้นกับ Billing และเวลาที่เก็บ Volume, Elastic IP และ S3 Object Versions

หลังเจ้าของอนุมัติ Apply จึงตรวจ SSM, การ Mount EBS และ S3 บนเครื่องจริง งาน Deploy, Rollback และ Restore ผ่าน Jenkins กับ SSM Documents และการวัดเวลายังค้างใน [Issue #7](https://github.com/ronnakrit303/software-support-tracker/issues/7)

## ผล Apply และตรวจหลังสร้าง

เจ้าของอนุมัติ Saved Plan จากบัญชีจริงเมื่อ 2026-12-27 ตามเวลาไทย สร้าง State Bucket แยกใน AWS Thailand เปิด S3 Versioning และรอให้ครบ 15 นาทีก่อนเขียนออบเจ็กต์ตามคำแนะนำ AWS จากนั้นใช้ Backend ที่เปิด SSE-S3 และ `use_lockfile` เทียบ Action และค่าของทรัพยากรทั้ง 31 รายการ รวม Inputs และ Outputs กับแผนที่อนุมัติแล้ว Apply Saved Plan ฉบับที่ตรงกัน ผลคือ **เพิ่ม 31 เปลี่ยน 0 ลบ 0** [S3 Versioning](https://docs.aws.amazon.com/AmazonS3/latest/userguide/manage-versioning-examples.html) · [Terraform S3 Backend](https://developer.hashicorp.com/terraform/language/backend/s3)

| ส่วนที่ตรวจ | ผลที่สังเกตได้ |
| --- | --- |
| State Backend | S3 State Object มี Version และเข้ารหัส SSE-S3 พบทั้ง Version ของ `.tflock` และหลักฐานการปลด Lock หลัง Apply State มี 31 Managed Resource Instances |
| SSM | EC2 Ubuntu ขึ้น Online และ AWS-RunShellScript สำหรับตรวจ EBS จบสำเร็จ |
| EBS | Root gp3 12 GiB และ Data gp3 8 GiB เข้ารหัสและ Attach กับ EC2 เครื่องเดียว Data Volume ตรงกับ NVMe Device ที่ Mount ที่ `/var/lib/software-support-tracker` เป็น ext4 พร้อม `nosuid,nodev` |
| SQLite บน EBS | ไดเรกทอรี `/var/lib/software-support-tracker/sqlite` ใช้ UID/GID 10001 และ Mode 0750 ทดสอบเขียน เปิดอ่านซ้ำ และ `PRAGMA integrity_check` ผ่านด้วย UID 10001 |
| S3 | State, Release และ Backup เปิด Block Public Access ทั้งสี่ค่า, Bucket Owner Enforced, SSE-S3 และ Versioning มี Bucket Policy บังคับ TLS และตรวจว่า Policy ไม่ Public |

ไฟล์ `infra/staging/backend.tf` และหลักฐานใน `data/staging-plan/` เก็บไว้ในเครื่องและ Git ไม่ติดตาม เกณฑ์ตรวจ Infrastructure ของ [Issue #7](https://github.com/ronnakrit303/software-support-tracker/issues/7) ผ่านแล้ว ผลปล่อย Image จริงและการซ้อมกู้ระบบอยู่ใน [[Staging Rehearsal]]
