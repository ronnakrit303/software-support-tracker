# AWS Staging Plan

เจ้าของโปรเจกต์อนุมัติแผนรอบแรกของ [Issue #6](https://github.com/ronnakrit303/software-support-tracker/issues/6) เมื่อ 2026-12-27 ตามเวลาไทย ใช้ AWS Thailand 48 ชั่วโมง กรอบ US$5 ก่อนเครดิต ใช้ Jenkins ในเครื่องและ Deploy Agent บน Linux VM ใช้ A record ใน DNS ของโดเมนที่เจ้าของควบคุม และระบุ Subdomain จริงใน [Issue #7](https://github.com/ronnakrit303/software-support-tracker/issues/7) ตรวจราคาเมื่อ 2026-12-26

## ข้อเสนอสำหรับรอบแรก

ซ้อม Staging **48 ชั่วโมง** ที่ **AWS Asia Pacific (Thailand) `ap-southeast-7`** บน EC2 `t3.small` แบบ Linux On-Demand หากบัญชีเลือก Region หรือ Instance Type นี้ไม่ได้ ให้พิจารณา **Singapore `ap-southeast-1`** ด้วยสเปกเดียวกันและยืนยันงบใหม่ก่อนสร้าง [AWS Thailand Region](https://aws.amazon.com/blogs/aws/announcing-the-new-aws-asia-pacific-thailand-region/) · [การเปิดใช้ AWS Region](https://docs.aws.amazon.com/accounts/latest/reference/manage-acct-regions.html) · [EC2 Free Tier](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-free-tier-usage.html)

| ส่วนงาน | ตำแหน่งและความรับผิดชอบ |
| --- | --- |
| Jenkins Controller | Docker Desktop บนเครื่องเจ้าของโปรเจกต์ ใช้ Controller จาก [[Jenkins PR CI]] เปิดทาง Loopback และคง Executor ที่ 0 ตัว |
| PR Agent | Container `pr-linux` ในเครื่องตามที่ทดสอบแล้ว รับงาน PR จากตัวรับงานบน Host และไม่มีสิทธิ์ Deploy |
| Deploy Agent | Linux VM แยกในเครื่องเดียวกัน มี Docker daemon และ workspace ของตัวเอง เชื่อมกับ Controller ผ่านเครือข่ายส่วนตัวของ Host เปิดตอนซ้อมและรับเฉพาะ Release Job ที่เจ้าของโปรเจกต์กดอนุมัติ |
| Web และ updater | Ubuntu Server LTS `linux/amd64` บน EC2 เครื่องเดียวใน Public Subnet หนึ่ง AZ มี Elastic IP หนึ่งหมายเลข Caddy รับ HTTPS แล้วส่งต่อให้ FastAPI ผ่าน Loopback ส่วน updater ใช้ Image เดียวกันตาม [[Architecture]] |
| SQLite และอาร์ติแฟกต์ | gp3 เข้ารหัสด้วย `aws/ebs` รวม 20 GiB แบ่ง Root 12 GiB กับข้อมูล SQLite 8 GiB เก็บ Release Archive, SQLite Backup และ Terraform State แยกกันใน S3 แบบ Private พร้อม SSE-S3 |

ชุด Jenkins ในเครื่องมีค่า AWS เพิ่ม **US$0** การปิดเครื่องทำให้ PR Checks ใหม่และงาน Deploy รอ แต่เว็บบน EC2 ยังทำงานได้ตามเวลาที่เปิด EC2 หากภายหลังต้องเปิด Jenkins ตลอดวัน การวาง Controller บน EC2 `t3.medium` ใน Thailand เพิ่มค่า Compute ราว **US$34.68/เดือน** ที่ 730 ชั่วโมง ส่วน PR Agent และ Deploy Agent ควรแยกจาก Controller และเว็บ ค่าเครื่อง Agent, EBS และเส้นทางเข้าถึงส่วนตัวยังต้องประเมินตามรูปแบบนั้น [เรต EC2 Thailand จาก AWS](https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonEC2/current/ap-southeast-7/index.csv)

## DNS และ HTTPS

ใช้ `staging.example.com` เป็นตัวอย่างชื่อ แล้วเพิ่ม **A record** จาก `staging.<โดเมนที่ควบคุมได้>` ไปยัง Elastic IP ใน DNS Provider ที่ถือโดเมนอยู่ ตั้ง TTL ราว 300 วินาทีถ้าผู้ให้บริการรองรับ หากใช้ Cloudflare ให้ตั้งเป็น **DNS only** ในรอบซ้อม เพื่อให้ตรวจ DNS, HTTPS และ Caddy ตรงกับเครื่องที่ Deploy ใช้พอร์ตสาธารณะ 80/443 สำหรับ Caddy และตรวจการเข้าถึง EC2 ผ่าน SSM [Cloudflare DNS](https://developers.cloudflare.com/dns/faq/) · [Caddy Automatic HTTPS](https://caddyserver.com/docs/automatic-https)

ถ้าใช้ DNS ที่มากับโดเมนเดิมโดยไม่มีค่าเพิ่ม ให้คิด US$0 สำหรับ DNS ในประมาณการนี้ ถ้าเลือก Route 53 และสร้าง **Standard Public Hosted Zone ใหม่** ให้บวก **US$0.50 ต่อ Zone ต่อเดือน** สำหรับ 25 Zone แรก และ **US$0.40 ต่อหนึ่งล้าน Standard Queries** ในช่วงราคาแรก ค่า Zone ไม่คิดตามสัดส่วนชั่วโมง กรณีมี Zone อยู่แล้วให้คิดเฉพาะค่าที่เพิ่มจากการใช้งาน หากยังไม่มีโดเมน ให้ยืนยันชื่อและราคาจด/ต่ออายุแยกจากงบ Staging [Route 53 Pricing](https://aws.amazon.com/route53/pricing/)

## วิธีอนุมัติและขอสิทธิ์ Deploy

1. Jenkins เลือก Commit บน `main` ที่ผ่าน Required Checks แล้ว Build และทดสอบ Image บน Agent สำหรับ Release เก็บ Commit SHA, Image ID และ SHA-256 ของ Archive อ้างอิง [[Container Verification]]
2. เจ้าของโปรเจกต์เป็นผู้อนุมัติงาน Deploy และยืนยัน Commit, Image ID และ Region เมื่ออนุมัติให้ลงชื่อเข้า AWS จากเครื่องเจ้าของด้วยบัญชี Operator ที่เปิด MFA เช่น `aws login` บน AWS CLI รุ่นที่รองรับ แล้วใช้ STS `AssumeRole` เป็นบทบาท Staging Deploy อายุประมาณ 1 ชั่วโมง
3. ส่งเฉพาะสิทธิ์แบบ Session ไปยัง Deploy Job ที่อนุมัติผ่านช่องทาง Jenkins ที่ปกปิดค่า เก็บ Login Cache ของ Operator ไว้บนเครื่องเจ้าของ ให้สิทธิ์กับ Job เท่าที่จำเป็นและหมดอายุตาม Session ส่วน PR Agent ใช้ชุดสิทธิ์เดิมของ [[Jenkins PR CI]]
4. Deploy Agent อัปโหลด Archive ไปยัง S3 แล้วเรียก SSM Run Command สำหรับ EC2 Staging ให้ตรวจ SHA-256 และโหลด Image ที่ระบุ ก่อนตรวจ HTTPS, `/health` และหน้าเปรียบเทียบ

[AWS CLI login](https://docs.aws.amazon.com/cli/latest/userguide/cli-configure-sign-in.html) · [AWS STS AssumeRole](https://docs.aws.amazon.com/STS/latest/APIReference/API_AssumeRole.html) · [Restrict Run Command access](https://docs.aws.amazon.com/systems-manager/latest/userguide/run-command-setting-up.html)

| ขอบเขต | สิทธิ์ที่เสนอ |
| --- | --- |
| Terraform | ใช้บทบาท Provisioning ของ Operator สำหรับ VPC, EC2, EBS, S3, IAM และ SSM Document ใน Staging จำกัด `iam:PassRole` ให้กับ Instance Role ที่เตรียมไว้ Terraform ใช้ S3 State แยกพร้อม versioning และ `use_lockfile` สิทธิ์เขียน State และจัดการ Lock อยู่กับงาน Terraform |
| S3 Release | Deploy Role เขียน Archive และ Manifest ได้เฉพาะ Release Prefix ของ Staging ส่วน Instance Role อ่าน Archive ที่ระบุได้ ใช้ Version ID หรือ key ตาม Commit และตรวจ Checksum ตอนโหลด |
| S3 Backup | Instance Role เขียน SQLite Backup เฉพาะ Prefix ที่กำหนด เมื่อซ้อมกู้ เจ้าของโปรเจกต์อนุมัติ Restore Session เพื่ออ่าน Backup version ที่เลือกและคัดลอกไปยัง Restore Prefix ชั่วคราวที่ Instance Role อ่านได้ |
| SSM | Instance Role ใช้สิทธิ์ Managed Node สำหรับ SSM ส่วน Deploy Role ส่งคำสั่งได้เฉพาะ Document สำหรับ Release และเครื่องที่ติด Tag Staging พร้อมสิทธิ์อ่านผล Build/Command ที่จำเป็น แยก Document สำหรับ Restore ออกจาก Deploy |

ใช้ S3 Block Public Access และการเข้ารหัสสำหรับ Release, Backup และ State บังคับ IMDSv2 บน EC2 แล้วตรวจขอบเขต Policy, Document และ Prefix ใน Terraform Plan ของ Issue #7 [Terraform S3 Backend](https://developer.hashicorp.com/terraform/language/backend/s3) · [S3 Block Public Access](https://docs.aws.amazon.com/AmazonS3/latest/userguide/access-control-block-public-access.html) · [EC2 IMDS Options](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/configuring-instance-metadata-options.html)

## ค่าใช้จ่าย AWS โดยประมาณ

หน่วย USD ก่อนภาษีและก่อนหักเครดิต เทียบเดือนตัวอย่าง 730 ชั่วโมง ใช้ On-Demand `t3.small` หนึ่งเครื่องพร้อม T3 Standard, EBS gp3 ที่ IOPS/Throughput พื้นฐาน, Elastic IP หนึ่งหมายเลข, S3 Standard รวม 1 GB และ 100 PUT/COPY/POST/LIST กับ 1,000 GET ต่อรอบ กรณีคิดค่าข้อมูลบน Internet สมมติว่า Traffic ต่ำและยังอยู่ในโควตา AWS 100 GB/เดือนที่นับรวมทั้งบัญชี

| รายการ | เรต Thailand | 730 ชม. Thailand | เรต Singapore | 730 ชม. Singapore |
| --- | ---: | ---: | ---: | ---: |
| EC2 Linux `t3.small` | $0.0238/ชม. | $17.374 | $0.0264/ชม. | $19.272 |
| EBS gp3 20 GiB | $0.0864/GB-month | $1.728 | $0.0960/GB-month | $1.920 |
| Elastic IP | $0.005/ชม. | $3.650 | $0.005/ชม. | $3.650 |
| S3 Storage และ Requests | $0.0225/GB-month + Requests | $0.02331 | $0.0250/GB-month + Requests | $0.02590 |
| Jenkins ในเครื่อง และ SSM Run Command สำหรับ EC2 | — | $0 | — | $0 |
| **รวม** | | **$22.78** | | **$24.87** |

| วิธีใช้งาน | Thailand | Singapore |
| --- | ---: | ---: |
| เปิด 48 ชม. แล้วเก็บสำเนาที่ต้องใช้ในเครื่อง และยุติการคิดค่า EBS, IPv4, S3 ตามแผนหลังเจ้าของอนุมัติ | **$1.50** | **$1.64** |
| เปิด EC2 48 ชม. แต่เก็บ EBS, IPv4 และ S3 ตลอดเดือน | **$6.54** | **$6.86** |
| เปิดทั้งเดือน 730 ชม. | **$22.78** | **$24.87** |

รอบ 48 ชั่วโมงคิด EBS และ S3 Storage ตามสัดส่วน `48/730` และคิด Requests เต็มตามสมมติฐาน หากมีของที่เก็บต่อให้คิดอายุจริง Elastic IP เสียค่าใช้จ่ายทั้งตอนผูกกับ EC2 และตอนปล่อยไว้เฉย ๆ จนกว่าจะ Release หมายเลข งบนี้แยกค่าจด/ต่ออายุโดเมนออกจาก DNS และสมมติว่าใช้ Internet Gateway, S3 Backup และ Local Logs หากเลือกใช้ NAT Gateway, Load Balancer, EBS Snapshots, Customer-managed KMS key, CloudWatch Logs แบบเสียเงิน หรือใช้ Internet Egress เกินโควตา ให้บวกค่าใช้บริการเหล่านั้นแยกตามจริง [Public IPv4 Pricing](https://aws.amazon.com/vpc/pricing/) · [EC2 Data Transfer](https://aws.amazon.com/ec2/pricing/on-demand/) · [EBS Pricing](https://aws.amazon.com/ebs/pricing/) · [Systems Manager Pricing](https://aws.amazon.com/systems-manager/pricing/)

ตรวจเรตจาก AWS Price List วันที่มีผล 2026-12-01 Thailand ใช้ SKU `TZVPSNQWQ6G9Q857` สำหรับ EC2, `S5JPCZ5JXER72VNP` สำหรับ gp3 และ `PZHU7CXM7SDZK3GS` สำหรับ S3 Standard ส่วน Singapore ใช้ `XRPWTR8AKRN468DK`, `X8SY8CJFS8WV7VQN` และ `M6MTARCQFUQBQ2V3` ตามลำดับ AWS คิด PUT/List กับ GET แยกตามชนิด Request [EC2/EBS Thailand](https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonEC2/current/ap-southeast-7/index.csv) · [EC2/EBS Singapore](https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonEC2/current/ap-southeast-1/index.csv) · [S3 Thailand](https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonS3/current/ap-southeast-7/index.json) · [S3 Singapore](https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonS3/current/ap-southeast-1/index.json)

## แผนบัญชีและกรอบงบ

- เจ้าของอนุมัติกรอบ **US$5 ก่อนเครดิต** สำหรับรอบ 48 ชั่วโมง ส่วน **US$30 ต่อเดือน** เป็นข้อเสนอหากเปิดต่อ ใช้ AWS Budgets แจ้งเตือนตามกรอบที่เลือกและตรวจ Billing หลังซ้อม การแจ้งเตือนอาจมาถึงหลังค่าใช้จ่ายเกิดขึ้นแล้ว [AWS Budgets](https://docs.aws.amazon.com/cost-management/latest/userguide/budgets-managing-costs.html)
- ก่อนเริ่ม ให้เจ้าของตรวจวันหมด Free plan, เครดิตที่ใช้ได้ และการเข้าถึง Region/Instance Type จาก Billing และ EC2 Console ของบัญชีจริง ถ้าใช้ Free plan ให้ซ้อมและนำสำเนา SQLite กับหลักฐานออกมาก่อนวันหมดอายุ หากจะรันต่อหลังหมด Free plan ให้เจ้าของอนุมัติ Paid plan แยกต่างหาก AWS คิดตามการใช้จริง เครดิตที่ยังมีสิทธิ์ใช้จะถูกหักจนหมดหรือหมดอายุ [AWS account plans](https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/free-tier-plans.html) · [AWS Free Tier FAQ](https://aws.amazon.com/free/free-tier-faqs/)

## ขั้นถัดไปสำหรับ Issue #7

1. ให้เจ้าของระบุ **Subdomain จริงและผู้ดูแล DNS Zone** ตรวจสถานะ Free plan, เครดิต และสิทธิ์ใช้ Region กับ Instance Type ในบัญชีจริงก่อนสร้างทรัพยากร ข้อมูล Billing และ Credential ของบัญชีเก็บแยกจาก Repo และ Issue สาธารณะ
2. ตรวจว่า Deploy VM เชื่อม Controller ผ่านเครือข่ายส่วนตัวได้ ปัจจุบัน Controller ผูกกับ Loopback จึงต้องกำหนดและทดสอบเส้นทางสำหรับ VM ก่อนรัน Deploy Job จากนั้นตรวจ Ubuntu AMI `amd64`, สิทธิ์ STS และ HTTPS ไปยัง S3, SSM และแหล่งอัปเดตแพ็กเกจ จัดทำ Terraform Plan สำหรับ EC2, EBS, S3, IAM และ SSM เพื่อให้เจ้าของตรวจและอนุมัติ `apply` เป็นอีกขั้น
3. ซ้อม Release, ตรวจ HTTPS/Health, จำลอง updater ล้มเหลวและ Rollback แล้วซ้อม Restore SQLite จาก S3 แยกเวลาที่วัดสำหรับ Deploy กับ Recovery
4. ก่อนจบรอบซ้อม เก็บหลักฐานและสำเนาที่จำเป็นในเครื่อง ให้เจ้าของตรวจว่าอะไรต้องเก็บ แล้วถอด DNS record ที่ชี้มา Staging ก่อน Release IP หากอนุมัติให้รื้อถอน ตรวจ EBS, S3 และ Billing หลังจบ
