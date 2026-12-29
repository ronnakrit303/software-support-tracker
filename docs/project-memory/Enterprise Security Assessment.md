# Enterprise Security Assessment

[Issue #40](https://github.com/ronnakrit303/software-support-tracker/issues/40) · ประเมินวันที่ 29 ธันวาคม 2026

โปรเจกต์ใช้ Docker Compose บน EC2 เครื่องเดียวกับ Caddy, SQLite/EBS และเส้นทาง Deploy ผ่าน Jenkins, S3, STS และ SSM หลักฐาน Portfolio ที่พร้อมใช้แล้วคือการคุมสิทธิ์ Deploy การตรวจ Image ก่อนและหลังปล่อย และการซ้อมแจ้งเตือนกับกู้คืน ดู [[Architecture]] และ [[Threat Model]]

**ข้อเสนอ** เริ่มจัดชุดหลักฐานจากงานที่เสร็จแล้ว และหากเลือกลงมือเพิ่มหนึ่งเรื่องสำหรับ Portfolio ให้ทำ Kubernetes lab ในเครื่องก่อน สำหรับเว็บจริง WAF มีประโยชน์เมื่อพบโจทย์ที่วัดผลได้ เช่น การเรียกซ้ำเกินกำลังหรือทราฟฟิกที่ควรจำกัดที่ขอบเครือข่าย SSO คุ้มขึ้นเมื่อมีผู้ดูแลหลายคน และ CNAPP ควรมีโจทย์ด้านการมองเห็นทรัพยากรที่เครื่องมือเดิมยังครอบคลุมไม่พอ

## ทางเลือกและงบประมาณ

ตัวเลขเป็น USD ค่าใช้จ่ายส่วนเพิ่มโดยประมาณ คิดเดือนละ 730 ชั่วโมงก่อนภาษีและเครดิต สมมติ WAF ตรวจ 100,000 requests/เดือนเพื่อเทียบราคา ตัวเลขนี้เป็นสมมติฐานและไม่ได้ใช้ยอดจาก Issue #8

| ทางเลือก | คุ้มตรงไหน | ค่าใช้จ่ายตัวอย่าง | หลักฐาน Portfolio ที่ควรแสดง |
| --- | --- | --- | --- |
| **Kubernetes · kind ในเครื่อง** | เหมาะสำหรับแสดง deployment, readiness, rollout และการกู้ pod ขอบเขตของ lab อยู่บนเครื่องเดียว โปรเจกต์จริงยังใช้ Compose ที่ซ้อม rollback และ SQLite restore แล้ว | AWS **$0** ใน local lab ใช้ CPU, RAM และพื้นที่จากเครื่องเดิม ถ้าใช้ EKS แบบ standard support ค่าคลัสเตอร์ **$73/เดือน** ก่อนค่า worker, storage, load balancer และ traffic | manifest แบบย่อ, ผล `/health`, rollout/rollback, เวลากู้ pod และหลักฐานว่า SQLite fixture ยังอ่านได้หลังสร้าง pod ใหม่. [kind](https://kind.sigs.k8s.io/docs/user/quick-start/) · [ราคา EKS](https://aws.amazon.com/eks/pricing/) |
| **WAF · AWS WAF ผ่าน CloudFront** | เหมาะเมื่อมีเหตุที่ต้องกรอง HTTP หรือจำกัดอัตราที่ edge เว็บเดิมใช้ Caddy บน EC2 จึงต้องเพิ่มจุดรับทราฟฟิกที่ WAF รองรับและตรวจทางเข้าตรงถึง origin | CloudFront Flat-rate Free **$0/เดือน** รวม WAF ตามฟีเจอร์ของแผน โควตา 1 ล้าน requests และ transfer 100 GB/เดือน ส่วน WAF pay-as-you-go อย่างเดียวประมาณ **$7.06/เดือน** ถึง 31 ม.ค. 2027 สำหรับ 1 ACL และ 2 rules และ **$7.36/เดือน** ตั้งแต่ 1 ก.พ. 2027 สำหรับ 1 protected resource รวม 100,000 requests ทั้งสองตัวอย่างยังไม่รวมค่า ingress, log หรือบริการอื่นที่เลือกใช้ | rule ที่สัมพันธ์กับเหตุ, ผล Count mode ด้วยทราฟฟิกจำลอง, ตัวอย่างรายการปกติที่ควรผ่าน, ผลทดสอบ origin และแผน rollback. [ราคา WAF](https://aws.amazon.com/waf/pricing/) · [ราคา CloudFront](https://aws.amazon.com/cloudfront/pricing/) |
| **CNAPP · ประเมิน AWS Security Hub Essentials** | เพิ่มมุมมอง posture และช่องโหว่ของ AWS/EC2 ส่วน Image ที่เก็บเป็น Archive บน S3 ใช้ Trivy/SBOM จาก #41 ต่อ หากจะใช้ Inspector enhanced image scanning ต้องมี Image ใน ECR | Thailand Price List คิด EC2 **$0.0056944/ชม.** ประมาณ **$4.16/เดือน** ต่อ EC2 หรือ **$4.50/เดือน** เมื่อรวม Lambda หนึ่งตัวที่ $0.0004745/ชม. ยังต้องนับ IAM, ECR หรือ add-on ตามขอบเขตและสิทธิ์จริงของบัญชี | coverage ของทรัพยากร, finding ที่ตัดข้อมูลอ่อนไหว, เจ้าของงานและผลตรวจซ้ำหลังแก้ เทียบว่าครอบคลุมอะไรเพิ่มจาก Trivy กับ CloudTrail เดิม. [ราคา Security Hub](https://aws.amazon.com/security-hub/pricing/) · [Thailand Price List](https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AWSSecurityHub/current/ap-southeast-7/index.json) · [Inspector สำหรับ ECR](https://docs.aws.amazon.com/inspector/latest/user/assessing-coverage.html) |
| **SSO · IAM Identity Center สำหรับ Operator** | คุ้มเมื่อแยกหน้าที่ผู้ดูแลกับผู้ตรวจ หรือต้องถอนสิทธิ์หลายคน ใช้ permission sets สำหรับคนเข้า AWS และให้แอป Public เปิดอ่านได้ตามเดิม | IAM Identity Center **$0 ค่าบริการโดยตรง** ค่า IdP ภายนอกหรือบริการ AWS ที่เรียกใช้คิดแยก การใช้ SSO เข้า AWS accounts ต้องใช้ organization instance การเข้าร่วม AWS Organizations จะเปลี่ยน Free account plan เป็น Paid อัตโนมัติ | ตาราง Operator/Reviewer, MFA, การทดสอบสิทธิ์ที่อนุญาตและปฏิเสธ, ผลถอนการเข้าถึง และ CloudTrail ที่ตัดข้อมูลอ่อนไหวแล้ว. [ค่าใช้จ่าย IAM](https://docs.aws.amazon.com/IAM/latest/UserGuide/introduction.html) · [ประเภท Identity Center instance](https://docs.aws.amazon.com/singlesignon/latest/userguide/identity-center-instances.html) · [เงื่อนไข Free account plan](https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/free-tier-plans.html) |

ตัวอย่าง WAF pay-as-you-go ใช้ `5 + (2 × 1) + (0.1 × 0.60)` ก่อนเปลี่ยนราคา และ `(730 × 0.01) + (0.1 × 0.60)` หลังเปลี่ยนราคา ราคาของ CloudFront Free ใช้ได้ตามโควตาและฟีเจอร์ของแผน ให้ตรวจว่าบัญชีและ rule ที่เลือกใช้ได้ก่อนเสนอ Apply

## แผนก่อนลงมือ

1. **Portfolio ทำได้ด้วยหลักฐานเดิม** ใช้ตารางด้านล่างทำชุดสั้นที่อ่านจาก requirement ไปถึงผลจริงได้ เก็บเฉพาะ Commit, Check, Build, digest และผลซ้อมที่ตัดข้อมูลบัญชีแล้ว
2. **Kubernetes local lab เป็นตัวเลือกแรก** หากเจ้าของเลือก ให้เปิดงานแยกสำหรับ kind หนึ่ง node ใช้ Image ที่ตรวจแล้วกับ SQLite fixture และผูกทางเข้าในเครื่อง ทดสอบว่าพร้อมรับงานเมื่อ `/health` ผ่าน กู้ pod ได้ และ rollback กลับ Image เดิมโดยยังอ่าน fixture ได้ เก็บ CPU/RAM และเวลาที่วัดได้เพื่อเทียบกับ Compose ผลของ lab แสดงการกู้ภายในเครื่องเดียว
3. **WAF ใช้ sandbox เมื่อพบโจทย์ชัด** เสนอ hostname, rule และงบแยก ทดสอบ Count mode และผลบวก/ผลลบด้วยทราฟฟิกจำลองก่อน Block ตรวจ TLS, `/health`, ความเสี่ยงจากการเข้าถึง origin โดยตรง และวิธีย้อนเส้นทาง ก่อนเสนอการเปลี่ยน DNS หรือ ingress ของเว็บจริง
4. **CNAPP และ SSO รอ use case เพิ่ม** สำหรับ CNAPP ใช้ sandbox ที่ได้รับอนุมัติและระบุขอบเขต Region, จำนวน resource/identity, ระยะเวลา และเกณฑ์ว่าพบอะไรเพิ่มจาก #39/#41 ก่อนเปิด สำหรับ SSO ให้มีโจทย์ Operator/Reviewer หรือการถอนสิทธิ์ที่ต้องทดสอบก่อน และให้อ่านผลต่อบัญชีกับงบก่อนสร้าง Organizations หรือเปลี่ยน IAM ในบัญชีเดิม

หลังเจ้าของเลือกจึงเปิด Issue สำหรับการทดลองที่เลือก รอบประเมินนี้ยังไม่มีค่า AWS ส่วนเพิ่มจากการสร้างบริการ และใช้หลักฐานเดิมโดยไม่เรียก `/compare` บน Public

## หลักฐานสำหรับผู้ตรวจ

| สิ่งที่ต้องพิสูจน์ | Control ที่ใช้อยู่ | ผลตรวจและหลักฐาน |
| --- | --- | --- |
| **R2, R6 · คุมสิทธิ์ Deploy และ Credential** | STS Deploy Role จำกัด S3 prefix และ SSM Document | Policy simulation อนุญาตและปฏิเสธตามขอบเขต Jenkins Build #7 Deploy ผ่าน SSM และ PR Agent ตรวจไม่พบ AWS credentials ตามจุดตรวจ. [PR #43](https://github.com/ronnakrit303/software-support-tracker/pull/43) |
| **R3, R4 · ผูก Artifact กับ Image ที่ใช้งานจริง** | checksum, Image ID, SBOM และ Trivy gate/rescan | ยืนยัน Archive และ Image ที่ผ่าน Jenkins เทียบกับ Staging แล้วสแกนซ้ำด้วย DB ใหม่ พร้อมบันทึกรายการที่ต้องทบทวน. [PR #42](https://github.com/ronnakrit303/software-support-tracker/pull/42) · [PR #49](https://github.com/ronnakrit303/software-support-tracker/pull/49) |
| **R7 · สอบกลับผู้สั่ง Deploy และผลลัพธ์** | CloudTrail, Release manifest, S3 Version ID และ SSM | ตามรอย Deploy จริงของ Build #7 ถึง SSM `Success` และซ้อม EventBridge 7 กรณี ออกแจ้งเตือนที่ปลายทางจำลอง 2 กรณี. [PR #48](https://github.com/ronnakrit303/software-support-tracker/pull/48) |
| **R1, R5 · ตรวจความพร้อมใช้งานและความสดของข้อมูล** | `/health`, Alarm แยกสามเหตุ, SNS และ runbook | ซ้อม Staging ทั้งสามเหตุและตรวจว่ากลับ `OK` มีเวลาอีเมลที่ผู้รับยืนยัน Public pilot ใช้ Terraform Plan ที่อนุมัติ และ PR มี Jenkins Checks รอตรวจการหยุดหลังครบเวลา. [PR #47](https://github.com/ronnakrit303/software-support-tracker/pull/47) · [Issue #38](https://github.com/ronnakrit303/software-support-tracker/issues/38) |

ผู้ตรวจใช้หลักฐานข้างต้นประกอบแบบประเมิน ส่วนผลของ Kubernetes, WAF, CNAPP และ SSO ในตารางทางเลือกเป็นหลักฐานที่วางแผนจะเก็บหากเลือกทดลอง คง Issue #38 เปิดรอตรวจจบ pilot และ Issue #8 เปิดพร้อมพักเก็บยอด
