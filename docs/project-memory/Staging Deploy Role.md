# Staging Deploy Role

แผนเสนอให้ตรวจตาม [Issue #34](https://github.com/ronnakrit303/software-support-tracker/issues/34) ใช้เส้นทาง Release เดิมจาก Jenkins ไป S3 และ SSM ตาม [[Release Security]] แยกสิทธิ์ของผู้ส่ง Release ออกจาก EC2 Instance Role และ PR Agent

## Trust และ Session

- AWS Profile ที่ใช้อ่านข้อมูลยังเป็น Root Session การตรวจบัญชีจริงพบ Service Roles, EC2 Instance Role และ Roles ของงานอีกโปรเจกต์หนึ่ง จึงเสนอ Operator แยกสำหรับ Staging โดยไม่เพิ่มสิทธิ์ให้ตัวตนของโปรเจกต์อื่น
- แผนเปิด Trust ใช้ `create_operator = true` ตั้งตัวตน `sst-staging-operator` ให้ขอสิทธิ์ sign-in ผ่าน AWS CLI บนเครื่องเดียวกันและ Assume ได้เฉพาะ Operator Role `sst-staging-operator` จาก IAM user ที่เจาะจง โดย Trust ของ Role นี้ต้องผ่าน MFA
- Operator Role มีสิทธิ์ `sts:AssumeRole` เฉพาะ `sst-staging-deploy` และ Deploy Role เชื่อถือเฉพาะ Operator Role นี้ ทั้งสอง Session จำกัดสูงสุด 3,600 วินาที เจ้าของตรวจ Release SHA, Image ID และ checksum จาก Jenkins ก่อนใช้ Deploy Session
- Terraform ไม่สร้างรหัสผ่าน, Access Key หรือ MFA device ให้ผู้ใช้ใหม่ ผู้ดูแลบัญชีตั้งค่า Console access และลงทะเบียน MFA หลัง Apply ที่ได้รับอนุมัติ PR Agent และ EC2 Instance Role ใช้สิทธิ์เดิม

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

## ผล Plan แบบล็อก Trust ที่ตรวจรอบแรก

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

1. ตรวจ Plan ฉบับเปิด Trust โดยดูสิทธิ์ของทั้ง IAM user, Operator Role และ Deploy Role ขั้นติดตั้ง wrapper ของ Staging ใช้ช่องทางผู้ดูแลเดิมและต้องตรวจไฟล์ก่อนสลับ โดยให้คำสั่ง `deploy` เดิมและ `deploy-scoped` อยู่ร่วมกัน
2. หลังอนุมัติและ Apply ให้ผู้ดูแลบัญชีตั้งค่า Console access และ MFA สำหรับผู้ใช้ใหม่ ทดสอบ sign-in ด้วย `aws login` บนเครื่องเจ้าของและทดสอบการ Assume สองขั้นก่อน Deploy เก็บ Session ชั่วคราวไว้ฝั่งเครื่องผู้ใช้ [AWS CLI sign-in](https://docs.aws.amazon.com/cli/latest/userguide/cli-configure-sign-in.html)
3. ใช้ Deploy Session ส่ง Archive จาก Jenkins ไป Prefix ของ Staging เรียก Document ที่กำหนด แล้วตรวจ HTTPS, Health, Image ID และ SQLite ตาม [[Staging Rehearsal]]
4. เก็บผลตรวจขอบเขตของ S3 และ SSM ด้วย IAM Simulation รวมถึง read-only checks ตาม [Issue #34](https://github.com/ronnakrit303/software-support-tracker/issues/34) บันทึกเฉพาะผลทดสอบและหลักฐาน Release ที่ปกปิดรายละเอียดบัญชีแล้ว
5. หากต้องระงับสิทธิ์ ให้ผู้ดูแลปิดการ Assume ใหม่ที่ Trust ของ Deploy Role แล้วใช้ IAM → Roles → Revoke sessions → Revoke active sessions กับทั้ง Deploy Role และ Operator Role ตรวจว่า Session เดิมใช้สิทธิ์ Deploy ไม่ได้ และเก็บการเปลี่ยนแปลง Trust ไว้เพื่อทบทวนกับ Terraform ก่อน Apply ครั้งต่อไป การเปลี่ยน `create_operator` เป็น `false` มีผลให้ Terraform วางแผนลบ Operator ที่สร้างไว้ จึงต้องตรวจรายการทรัพยากรก่อนใช้แผนนั้น [Revoke IAM role sessions](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_use_revoke-sessions.html)
6. หาก Smoke Test ของรุ่นใหม่ล้มเหลว wrapper จะเรียก Image ก่อนหน้าและตรวจ `/health` กับหน้าเปรียบเทียบซ้ำ หากต้องย้อนรุ่นหลัง Deploy สำเร็จ ให้เลือก Archive รุ่นก่อนหน้าที่ตรวจแล้ว ส่งด้วย STS Deploy Role และ Version ID ของรุ่นนั้น แล้วตรวจ Image ID กับ HTTPS `/health` อีกครั้ง ส่วนการ Restore SQLite ขออนุมัติและใช้ขั้นตอนแยกใน [[Staging Rehearsal]]

รอบนี้พัก [Issue #8](https://github.com/ronnakrit303/software-support-tracker/issues/8) และเก็บงานที่ยังรออนุมัติไว้ใน [[Task and Progress]]

## ผล Plan ฉบับเปิด Trust

เจ้าของตรวจและอนุมัติแผนเดิมให้เดินหน้าตรวจ Operator และทำ Plan ฉบับเปิด Trust รอบนี้ใช้ AWS บัญชีจริงแบบอ่านอย่างเดียว แผนใช้ State key เดิมของ Deploy Role และได้ **7 to add, 0 to change, 0 to destroy** โดย `operator_enabled = true`

| รายการใน Plan | สิ่งที่จะสร้าง |
| --- | --- |
| 2 รายการ | IAM user สำหรับ Sign-in และ Inline Policy ที่อนุญาต `aws login` บนเครื่องเดียวกันกับการ Assume Operator Role ตัวเดียว |
| 2 รายการ | Operator Role ที่บังคับ MFA และ Inline Policy ที่อนุญาต Assume Deploy Role ตัวเดียว |
| 3 รายการ | Deploy Role, Inline Policy เดิมสำหรับ S3/SSM และ SSM Command Document |

Terraform validate และ Mock Tests ผ่าน 6 กรณี รวมการสร้าง Trust สองขั้นและการปฏิเสธเมื่อเลือก Operator ทั้งแบบเดิมและแบบสร้างใหม่พร้อมกัน Saved Plan อยู่ที่ `data/deploy-role/staging-deploy-operator.tfplan` และฉบับปกปิด Account ID กับ Instance ID อยู่ที่ `data/deploy-role/staging-deploy-operator-review.txt` รอตรวจใน [Draft PR #43](https://github.com/ronnakrit303/software-support-tracker/pull/43) ก่อน Apply

ตรวจ policy S3/SSM ของ Deploy Role แล้วตรงกับฉบับเดิมที่จำลองไว้ 14 กรณี จำลองสิทธิ์ใหม่เพิ่ม 7 กรณี ยืนยันว่า IAM user รับ Operator Role ได้ แต่รับ Deploy Role โดยตรงไม่ได้ และ Operator Role เรียก S3/SSM โดยตรงไม่ได้ Access Analyzer ไม่พบ findings ใน Trust ทั้งสองฉบับและ Inline Policies ที่เพิ่ม ตรวจจาก AWS แล้วว่ายังไม่มี IAM user และ Roles ที่เสนอ ผลอยู่ใน `data/deploy-role/operator-policy-review.json` การ sign-in, MFA และการรับ STS Session จริงจะตรวจหลังได้รับอนุมัติและตั้งค่า Console access

## เปิด Console access และทดสอบ STS ครั้งแรก

Apply Saved Plan ฉบับเปิด Trust ที่เจ้าของอนุมัติแล้วผล **เพิ่ม 7 รายการ แก้ไข 0 ลบ 0** ตรวจ AWS State และ API แล้วว่า Trust ของทั้งสอง Role ตรงแผน Session สูงสุด 1 ชั่วโมง และ SSM Document สถานะ `Active` ณ ตอนตรวจ IAM user ไม่มี Access Key เก็บ Apply log ที่ปกปิดข้อมูลกับผลตรวจใน `data/deploy-role/operator-apply-redacted.txt` และ `data/deploy-role/operator-apply-verification.json`

1. หลังตรวจว่า Terraform Apply สำเร็จ ให้เปิด IAM → Users → `sst-staging-operator` → Security credentials ใน Console ของผู้ดูแล เลือก Enable console access และตั้งรหัสผ่านในหน้า AWS โดยตรง เจ้าของบัญชีเก็บไว้ใน Password Manager ของตนเอง
2. ใน Security credentials ของ IAM user ตัวเดิม เลือก Assign MFA device แล้วผูก Authenticator ที่เจ้าของควบคุม ทำขั้นแสดง QR และกรอกรหัสใน AWS Console เท่านั้น ตรวจว่าผู้ใช้มี MFA device และไม่มี Access Key
3. ลงชื่อเข้า AWS CLI ด้วย `aws login --profile software-support-tracker-staging-operator-user` เลือกบัญชีและ IAM user ตัวใหม่ แล้วยืนยันคำสั่ง `aws sts get-caller-identity` แสดง IAM user ตัวนั้น จัดโปรไฟล์สองชั้นให้ Operator Role ใช้ source profile ของ IAM user และให้ Deploy Role ใช้ source profile ของ Operator Role
4. ตรวจ `aws sts get-caller-identity` ของทั้งสอง Role เทียบ ARN และระยะเวลาที่อนุญาต ถ้า AWS ขอ MFA code ให้เจ้าของกรอกใน Terminal ของเครื่องตนเอง ทดสอบสิทธิ์นอกขอบเขตตาม Issue #34 และแยกผลตรวจตัวตนออกจากผลซ้อม Deploy Staging

ตรวจ `iam get-login-profile`, `iam list-mfa-devices` และ `iam list-access-keys` จาก AWS แล้ว พบว่าเปิด Console access มีอุปกรณ์ MFA 1 ตัว และมี Access Key 0 รายการ ภาพ Console ยืนยัน Virtual MFA และ Sign-in duration 1 ชั่วโมง

[AWS IAM console password](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_credentials_passwords_admin-change-user.html) · [AWS IAM virtual MFA](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_credentials_mfa_enable_virtual.html) · [AWS CLI role profiles](https://docs.aws.amazon.com/cli/latest/userguide/cli-configure-role.html)

### ผลทดสอบ STS บน Staging

ตรวจจริงวันที่ 28 ธันวาคม 2026 ใน `ap-southeast-7` หลังเจ้าของลงชื่อเข้า `aws login` ด้วย IAM user และ MFA ใช้ `aws sts get-caller-identity --region ap-southeast-7 --profile <profile>` ตรวจทั้งสามโปรไฟล์ในบัญชีเดียวกัน

| โปรไฟล์ | ตัวตนที่ STS ยืนยัน |
| --- | --- |
| `software-support-tracker-staging-operator-user` | IAM user `sst-staging-operator` |
| `software-support-tracker-staging-operator` | STS Session ของ Operator Role `sst-staging-operator` |
| `software-support-tracker-staging-deploy` | STS Session ของ Deploy Role `sst-staging-deploy` |

- โปรไฟล์ทั้งสอง Role ขอ Session 900 วินาที ทดสอบ `sts assume-role --duration-seconds 900` ด้วย Operator Profile ไปยัง Deploy Role โดยตรง แล้วตรวจเฉพาะ ARN ของ Session และเวลาหมดอายุ AWS คืน Session ที่หมดอายุใน 15 นาที
- ทดสอบ `sts assume-role` ด้วย IAM user ไปยัง Deploy Role โดยตรงและได้ `AccessDenied` ตามข้อกำหนดของ Trust Policy

## ผลซ้อม Deploy ด้วย Deploy Role

ซ้อมวันที่ 28 ธันวาคม 2026 ใน `ap-southeast-7` ด้วย Jenkins `staging-release` Build #7 จาก Commit `5651ca28323c4a8382ca032fd4fb67dd030cde9f` บน `main` Jenkins ทดสอบแอปและ Smoke Test ของ Image แล้ว Trivy ผ่าน Release Gate ทั้งสอง Image โดยพบ 0 รายการที่เข้าข่ายบล็อก และเก็บ CycloneDX SBOM ตรวจ SHA-256 ของ Archive และรายงานทั้งสองชุดเทียบกับ Jenkins manifest ก่อนเริ่ม Deploy

| จุดตรวจ | ผล |
| --- | --- |
| เตรียม EC2 | ใช้ช่องทางผู้ดูแลเดิมติดตั้งเฉพาะ `ops/staging/staging.sh` จาก [Draft PR #43](https://github.com/ronnakrit303/software-support-tracker/pull/43) ตรวจ SHA-256 ของไฟล์เดิมและไฟล์ใหม่ พร้อม `bash -n` ก่อนสลับไฟล์ |
| S3 ด้วย STS Deploy Role | `s3api put-object` เขียนเข้า `releases/staging/` ด้วย `If-None-Match: *` จากนั้น `head-object --checksum-mode ENABLED` ยืนยัน checksum และ Version ID เดียวกัน |
| SSM ด้วย STS Deploy Role | `ssm send-command` ใช้ `SST-Staging-DeployRelease` รุ่น 1 และ `ssm get-command-invocation` คืน `Success` เว็บพร้อมใน 10 วินาที วัดตั้งแต่เริ่ม `deploy-scoped` จนผ่าน Smoke Test ของ wrapper |
| HTTPS จากภายนอก EC2 | ตรวจชื่อ `staging.sst.test` และ Caddy Internal CA ผ่าน `/health` ตอบ HTTP 200, `status=ok`, `database=readable` และ Snapshot ของ Ubuntu, Python, PostgreSQL เป็น `fresh` ทั้งหมด |
| ขอบเขตหลัง Deploy | EC2 รัน Staging Image ตรงกับ Jenkins และใช้ SQLite mount เดิม Staging ไม่มีตัวแปรเปิดตัวนับ Public ตรวจ Public Image ก่อนและหลังแล้วตรงกัน และ Public `/health` ตอบ HTTP 200 |

- SHA-256 ของ Archive ที่ส่ง `ce92c494b342e5be491196902d14126e6e918bceea8230f35d48e92707b17b27`
- Docker Image ID ที่ EC2 รัน `sha256:d06e4a8397823159a46a8b4bb7aa4ae568f15b0ee77e6aa91f1e7a0146cba441`
- เก็บหลักฐานที่ปกปิดข้อมูลบัญชีไว้ที่ `data/deploy-role/scoped-deploy-result.json` ในเครื่อง Jenkins Build #7 จบ `SUCCESS` หลังยืนยันผลทดสอบ PR Agent `pr-linux` ออนไลน์และตรวจไม่พบตัวแปร AWS credential หรือไฟล์ตั้งค่า AWS มาตรฐานใน Agent

### ผลตรวจรับ Issue #34

1. ตรวจ SHA-256 ของ Saved Plan ที่ได้รับอนุมัติและเทียบ Terraform ตรงกับ Source ใน PR ผล Apply เพิ่ม 7 รายการและตรวจ Trust, อายุ Session สูงสุด และ SSM Document แล้ว
2. เทียบ Jenkins Release Build #7 ที่จบ `SUCCESS` กับ Image ID และ checksum ใน manifest และผล SSM ตรวจว่า Deploy ด้วย STS ไปถึง Staging และ HTTPS `/health` ผ่านโดยใช้ผลซ้อมที่บันทึกไว้
3. ตรวจผล IAM Policy Simulation 14 กรณีสำหรับ Deploy Role และอีก 7 กรณีสำหรับ Trust ของ Operator รวมการปฏิเสธ Public Prefix, เครื่องผิดเป้าหมาย, SSM Shell Document ทั่วไป และการขอ Deploy Role โดยตรงจาก IAM user
4. ตรวจ PR Agent `pr-linux` ออนไลน์และไม่มีตัวแปร AWS credential หรือไฟล์ credentials มาตรฐาน ตรวจขั้นตอนถอน Session และย้อนรุ่นในโน้ตนี้ ดูผล Jenkins และสถานะตรวจรับจาก [PR #43](https://github.com/ronnakrit303/software-support-tracker/pull/43)

ตรวจ Terraform root `infra/staging-deploy` แยกด้วย `fmt -check`, `validate` และ `test` แบบ Mock Provider ขณะที่ Jenkins PR CI รัน Terraform Mock Tests ของ root เดิมตาม `ci/agent/checks.sh` พักการเก็บยอดของ [Issue #8](https://github.com/ronnakrit303/software-support-tracker/issues/8) ต่อ
