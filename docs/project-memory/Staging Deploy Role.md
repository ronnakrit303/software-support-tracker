# Staging Deploy Role

แผนเสนอให้ตรวจตาม [Issue #34](https://github.com/ronnakrit303/software-support-tracker/issues/34) ใช้เส้นทาง Release เดิมจาก Jenkins ไป S3 และ SSM ตาม [[Release Security]] แยกสิทธิ์ของผู้ส่ง Release ออกจาก EC2 Instance Role และ PR Agent

## Trust และ Session

- AWS Profile ที่ใช้อ่านข้อมูลในรอบ Plan ยังเป็น Root Session จากการตรวจบัญชีจริง และยังไม่พบ Operator Role ของโปรเจกต์ที่ยืนยันได้ จึงใช้ค่า `operator_role_arn = null` ซึ่งทำให้ Trust Policy ปฏิเสธ `sts:AssumeRole` ทั้งหมด
- ตอนเปิดใช้ ให้ระบุ ARN เต็มของ Operator Role ที่มีอยู่จริงในบัญชีเดียวกัน และให้ Operator ได้สิทธิ์ `sts:AssumeRole` เฉพาะ `sst-staging-deploy` ใช้ MFA ในขั้นเข้าสู่ระบบของ Operator โดยเฉพาะกรณี federated access เจ้าของอนุมัติ Release SHA, Image ID และ checksum หลังตรวจผล Jenkins ก่อนใช้ Session
- Deploy Role จำกัด Session สูงสุด 3,600 วินาที และเก็บ temporary credentials ฝั่งเครื่องส่ง Release ในรอบแรก PR Agent และ EC2 Instance Role ใช้สิทธิ์เดิม

## ขอบเขตใน Terraform Plan

| ส่วน | ขอบเขตที่เสนอ |
| --- | --- |
| IAM Role และ Inline Policy | เพิ่ม `sst-staging-deploy` กับ policy `staging-release-only` ทรัพยากรอยู่ใน State แยกของเส้นทาง Deploy |
| S3 | `PutObject` และ `GetObject` จำกัดที่ `releases/staging/*.tar.gz` ใน Release Bucket เดิม `PutObject` ต้องส่ง `If-None-Match: *` เพื่อให้สร้างได้เฉพาะ key ที่ยังไม่มี ส่วน `GetObject` ใช้ตรวจ checksum ของ Archive เดิมเมื่อ retry |
| SSM SendCommand | อนุญาต Document `SST-Staging-DeployRelease` และ EC2 ที่ระบุเท่านั้น ผู้ส่งต้องผ่านทั้ง ARN เครื่องและ Tag `Environment=staging`, `Project=software-support-tracker` |
| SSM Document | รับ Commit SHA, Archive SHA-256, Docker Image ID และ S3 Version ID เป็น `ENV_VAR` เรียกคำสั่งคงที่ `staging.sh deploy-scoped` สำหรับ `good` Image จาก Prefix ของ Staging |
| SSM GetCommandInvocation | AWS กำหนดให้ใช้ Resource `*` สำหรับ API นี้ จึงจำกัด Region เป็น `ap-southeast-7` Session สามารถอ่านผลคำสั่งอื่นใน Region เดียวกันได้หากรู้ Command ID และข้อมูล invocation ที่จำเป็น |

Instance Role เดิมอ่าน `releases/*` จึงครอบคลุม `releases/staging/` อยู่แล้ว ส่วนเส้นทางส่ง Public ใช้ `releases/<commit>/…` ตามเดิม Plan นี้จำกัดเส้นทาง Release ที่ผู้ถือ Deploy Role เรียกได้ ทั้งสองบริการยังแชร์ EC2 และ SSM Agent การอนุมัติ Archive จาก Jenkins ยังเป็นหน้าที่ของ Operator การตรวจ checksum ยืนยันความตรงกันของไฟล์ในเส้นทางขนส่ง

SSM Agent บนเครื่องที่ตรวจจริงอยู่ในสถานะ `Online` รุ่น `3.3.4793.0` รองรับ `ENV_VAR` พารามิเตอร์ ถ้า Host ยังมี wrapper รุ่นเดิมหรือ Agent ไม่ได้ส่งตัวแปร คำสั่งใหม่จะล้มเหลวก่อนสลับ Image

[AWS STS AssumeRole](https://docs.aws.amazon.com/STS/latest/APIReference/API_AssumeRole.html) · [AWS MFA และ IAM](https://docs.aws.amazon.com/IAM/latest/UserGuide/best-practices.html) · [AWS SSM permissions](https://docs.aws.amazon.com/service-authorization/latest/reference/list_ssm.html) · [AWS SSM input variables](https://docs.aws.amazon.com/en_en/systems-manager/latest/userguide/documents-creating-content.html) · [S3 conditional writes](https://docs.aws.amazon.com/en_en/AmazonS3/latest/userguide/conditional-writes-enforce.html)

## ผล Plan ก่อน Apply

Terraform 1.14.3 และ AWS Provider 6.75.0 อ่านเครื่อง EC2, Release Bucket และ State Backend ในบัญชีจริง โดยใช้ State key `software-support-tracker/staging/deploy-role.tfstate` แยกจาก State ของ EC2 และรัน Plan แบบ `-lock=false` เพื่อให้รอบตรวจอ่านอย่างเดียว

| Action | Resource |
| --- | --- |
| Create | `aws_iam_role.deploy` |
| Create | `aws_iam_role_policy.deploy` |
| Create | `aws_ssm_document.deploy` |

**3 to add, 0 to change, 0 to destroy** และ `operator_enabled = false` ตรวจ `terraform fmt -check`, `terraform validate`, Mock Tests 4 กรณี และ `bash -n` ของ wrapper แล้ว Saved Plan อยู่ใน `data/deploy-role/staging-deploy-locked.tfplan` ส่วน `data/deploy-role/staging-deploy-locked-review.txt` ปกปิด Account ID และ EC2 Instance ID สำหรับเปิดตรวจในเครื่อง

IAM Policy Simulator ตรงตามคาดทั้ง 14 กรณี อนุญาตสร้าง Archive ใหม่ใน Staging พร้อมเงื่อนไขไม่เขียนทับและใช้ Document กับเครื่องที่ถูก Tag ปฏิเสธ Prefix เดิมที่ Public ใช้ การลบ Archive, Backup, Shell Document ทั่วไป, เครื่องอื่นหรือ Tag ผิด และการเปิด interactive SSM session ทั้งหมดเป็นผลจำลองจาก policy ใน Saved Plan ก่อนสร้าง Role ผลอยู่ใน `data/deploy-role/policy-review-result.json`

Access Analyzer ไม่พบ error และแจ้ง `WILDCARD_WITHOUT_LIKE_OPERATOR` หนึ่งรายการที่เงื่อนไข `StringEquals` ของ `s3:if-none-match` คงการเทียบอักขระ `*` ตรงตัวเพราะ S3 กำหนดค่า header นี้เป็น `*` สำหรับการสร้าง object เฉพาะกรณีที่ key ยังไม่มี [S3 PutObject](https://docs.aws.amazon.com/AmazonS3/latest/API/API_PutObject.html)

## Rollout และวิธีถอยกลับหลังอนุมัติ

1. ยืนยัน ARN ของ Operator ที่จะใช้และตรวจ Plan ฉบับที่จะเปิด Trust ใหม่ ขั้นติดตั้ง wrapper ของ Staging ใช้ช่องทางผู้ดูแลเดิมและต้องตรวจไฟล์ก่อนสลับ โดยให้คำสั่ง `deploy` เดิมและ `deploy-scoped` อยู่ร่วมกัน
2. หลังอนุมัติและ Apply ให้ Operator ใช้ STS Session เพื่อส่ง Archive จาก Jenkins ไป Prefix ของ Staging เรียก Document ที่กำหนด แล้วตรวจ HTTPS, Health, Image ID และ SQLite ตาม [[Staging Rehearsal]]
3. เก็บผลตรวจขอบเขตของ S3 และ SSM ด้วย IAM Simulation รวมถึง read-only checks ตาม [Issue #34](https://github.com/ronnakrit303/software-support-tracker/issues/34) บันทึกเฉพาะผลทดสอบและหลักฐาน Release ที่ปกปิดรายละเอียดบัญชีแล้ว
4. หากต้องปิดสิทธิ์ ให้คืน Trust เป็นสถานะปฏิเสธและยกเลิก Session ที่ยังใช้งานจาก IAM สำหรับ Role นี้ หากรุ่นใหม่ไม่ Healthy ใช้การย้อน Image เดิมของ wrapper ส่วน Restore SQLite ใช้การอนุมัติของผู้ดูแลแยก [Revoke IAM role sessions](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_use_revoke-sessions.html)

รอบนี้พัก [Issue #8](https://github.com/ronnakrit303/software-support-tracker/issues/8) และเก็บงานที่ยังรออนุมัติไว้ใน [[Task and Progress]]
