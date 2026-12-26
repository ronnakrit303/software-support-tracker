# AWS Staging Terraform

ดูโครงสร้างที่อนุมัติไว้ใน [AWS Staging Plan](../../docs/project-memory/AWS%20Staging%20Plan.md) และผลตรวจใน [Terraform Plan Review](../../docs/project-memory/Terraform%20Plan%20Review.md)

## ตรวจแบบ Mock

รันจากราก Repo ด้วย Terraform 1.14.3 รุ่นเดียวกับ Jenkins PR Agent ใช้ AWS Provider ตาม Lock File การโหลด Provider ต้องเข้าถึง Terraform Registry ส่วน Test ใช้ Mock Provider ทุกกรณี

```sh
terraform -chdir=infra fmt -check -recursive
terraform -chdir=infra/staging init -backend=false -input=false -lockfile=readonly
terraform -chdir=infra/staging validate
terraform -chdir=infra/staging test -verbose -filter=tests/staging.tftest.hcl
```

ใน Mock Plan ชื่อ `staging.example.com` เป็นตัวอย่าง ส่วน DNS จริงอยู่นอก Terraform root นี้ เจ้าของโดเมนเพิ่ม A record ชี้ไป Elastic IP เมื่อพร้อมซ้อม HTTPS

Jenkins ใช้สคริปต์ตรวจจาก PR Agent Image หลัง Merge การเปลี่ยน CI ให้ Rebuild Agent ด้วย `python ci/start.py` จาก `main` เพื่อให้ขั้น Terraform ตรวจทั้งโมดูล Security Group และ Staging root

## เตรียม Plan กับบัญชีจริง

ให้เจ้าของตรวจ Billing, เงื่อนไข Account Plan, เครดิต และสิทธิ์ใช้ Thailand กับ EC2 `t3.small` ก่อนเริ่มใช้ทรัพยากร ใช้ AWS CLI Profile สำหรับ Staging โดยเฉพาะ นำ Account ID จาก `aws sts get-caller-identity` มาเทียบกับบัญชีที่อนุมัติ แล้วเก็บไว้ใน `infra/staging/review.tfvars` ซึ่ง Git ไม่ติดตาม กรอก `aws_account_id` และ `staging_hostname` เมื่อมีชื่อจริง Provider จะปฏิเสธบัญชีที่ไม่ตรงกับ `aws_account_id`

หาก State Bucket ยังไม่มี ให้ตรวจ Plan รอบแรกด้วย Local Backend จากโฟลเดอร์ที่ยังไม่มี State หากมี Staging State อยู่แล้ว ให้ใช้ State และ Backend เดิมก่อนวางแผน เพื่อให้ Terraform เปรียบเทียบของที่มีอยู่ได้ถูกต้อง

```sh
terraform -chdir=infra/staging init -input=false -lockfile=readonly
terraform -chdir=infra/staging plan -input=false -var-file=review.tfvars -out=staging.tfplan
terraform -chdir=infra/staging show -no-color staging.tfplan
```

เก็บไฟล์ Plan, State และค่าเฉพาะบัญชีในเครื่อง ไฟล์ Plan อาจมีข้อมูลละเอียดของบัญชี ส่งสรุปการเพิ่ม เปลี่ยน และลบทรัพยากรให้เจ้าของตรวจ ก่อน Apply ต้องยืนยันสิทธิ์ Provisioning และเตรียม State Bucket แบบ Private แยกจากสอง Bucket ของระบบ ตั้ง Versioning และ Block Public Access ใช้ `backend.tf.example` เป็นแบบ ตั้งชื่อ Bucket และ Region จริงในไฟล์ `backend.tf` ที่ Git ไม่ติดตาม ใช้ S3 State Locking แล้วสร้าง Plan ใหม่จาก Backend ที่จะใช้จริง [S3 Backend](https://developer.hashicorp.com/terraform/language/backend/s3)

## ตรวจหลังเจ้าของอนุมัติ Apply

ตรวจว่า EC2 ลงทะเบียนเป็น SSM Managed Node, Data Volume ขึ้นกับ `sst-data.service` และ `/var/lib/software-support-tracker/sqlite` อยู่บน Volume แยก ตรวจการตั้งค่า Private และ Encryption ของ S3 ทั้งสอง Bucket

งาน Deploy ต้องตรวจว่า `sst-data.service` สำเร็จและจุด Mount ใช้งานได้ก่อนเริ่ม Web หรือ Updater ใช้ `SUPPORT_TRACKER_DATA_DIR=/var/lib/software-support-tracker/sqlite` กับ Compose กำหนด Release, Rollback และ Restore ด้วย SSM Documents ที่จำกัดงานและสิทธิ์ของ Deploy Session แล้วซ้อมตาม [Issue #7](https://github.com/ronnakrit303/software-support-tracker/issues/7)

การแก้ Cloud-init อาจเปลี่ยน EC2 ให้ตรวจแผน Replace ก่อนเสมอ เก็บ Backup และหยุด Web กับ Updater ก่อน Detach Data Volume เพื่อให้ SQLite ปิดไฟล์เรียบร้อย

เมื่อถึงรอบรื้อถอน ให้เก็บ Backup และหลักฐานที่ต้องใช้ก่อน ตรวจรายการ S3 Object Versions กับ Delete Markers แล้วให้เจ้าของยืนยันการลบตามรายการ Terraform ตั้ง `force_destroy = false` สำหรับ Bucket ที่มีข้อมูล
