# Decision Log

รายการต่อไปนี้มาจากการสนทนาและแบบที่อนุมัติ เก็บรายการเดิมเมื่อมีการเปลี่ยนแนวทางและเชื่อมไปยังรายการที่ใช้ต่อ

| การตัดสินใจ | สถานะ | เหตุผลและข้อจำกัด |
| --- | --- | --- |
| D01 · เว็บสาธารณะภาษาไทยสำหรับข้อมูลสามผลิตภัณฑ์ | อนุมัติ | โจทย์หลักคือทำให้การตรวจเวอร์ชันใช้ขั้นตอนน้อยและเปิดเอกสารทางการได้ ผู้ใช้ทำงานจบได้ในหนึ่งครั้ง MVP จึงเปิดให้ใช้โดยไม่มีบัญชี |
| D02 · EC2 เครื่องเดียว, FastAPI, SQLite และ systemd | อนุมัติสำหรับ MVP | เว็บและ updater ใช้ SQLite ชุดเดียวกันและเจ้าของระบบได้ฝึกดูแล Linux, TLS, Deploy และ Recovery เครื่องเดียวเป็นจุดที่ทำให้เว็บหยุดได้หากโฮสต์ขัดข้อง |
| D03 · Docker Image เดียวสำหรับเว็บและ updater | อนุมัติ | ทดสอบและปล่อย Image เดียวกัน พร้อมรองรับ Rollback ส่วน SQLite เก็บนอก Container บน EBS |
| D04 · GitHub Actions สำหรับ CI/CD | แนวทางเดิม | เป็นข้อเสนอเริ่มต้นเพื่อใช้ Hosted Runner และลดภาระดูแลเครื่อง CI ผู้ใช้เลือก Jenkins ตาม D05 |
| D05 · Jenkins สำหรับ CI/CD และ GitHub สำหรับโค้ด | อนุมัติ | ผู้ใช้เลือก Jenkins สำหรับ Pipeline งาน PR และ Deploy จริงต้องแยก Agent และสิทธิ์ ตำแหน่งโฮสต์ยังรอตัดสินใจ |
| D06 · OpenTofu สำหรับ IaC | แนวทางเดิม | เริ่มจากเครื่องมือ Open Source ที่รองรับ HCL และ Mock Tests ผู้ใช้เลือก Terraform ตาม D07 |
| D07 · Terraform สำหรับ IaC | อนุมัติ | ผู้ใช้เลือกฝึก Terraform โดยตรง รักษา Workflow แบบ Mock Tests, Plan Review และ Apply พร้อม S3 State และ Lock |
| D08 · บังคับผ่าน pip-audit และ Gitleaks ก่อน Merge | อนุมัติ | ตรวจ Known Vulnerabilities ของ Python Dependencies และ Secret ใน PR ให้ Jenkins รายงานผลกลับ GitHub เพื่อบังคับใช้ |
| D09 · Obsidian Vault อยู่ใน Repo | อนุมัติ | ใช้พาธ `docs/project-memory/` ร่วมกันได้ระหว่าง Agent และอยู่ภายใต้ประวัติ Git คัดเฉพาะข้อมูลที่เหมาะกับ Repo สาธารณะ |
| D10 · เตือนใกล้หมดการสนับสนุนที่ 90 วัน และข้อมูลล้าสมัยที่ 48 ชั่วโมง | เจ้าของโปรเจกต์อนุมัติ | เตือนให้มีเวลาตรวจอัปเกรด และแจ้งเมื่อ Snapshot อายุครบ 48 ชั่วโมงโดยยังแสดงข้อมูลล่าสุดที่ตรวจผ่าน รักษาความละเอียดวันที่จากผู้ดูแลตาม [[Lifecycle Rules]] ทบทวนใน [PR #10](https://github.com/ronnakrit303/software-support-tracker/pull/10) |
| D11 · ใช้ Jenkins แบบ Local และส่งสถานะจาก Host สำหรับ Issue #5 | ใช้ตรวจรับในเครื่อง | แยก Controller กับ PR Agent และให้ Host อ่านผล Jenkins แล้วส่ง Commit Status ผ่าน GitHub CLI จึงไม่ต้องให้สิทธิ์ GitHub หรือ AWS Deploy กับ Agent โฮสต์ระยะยาวอยู่ใน Issue #6 ดู [[Jenkins PR CI]] |
| D12 · Jenkins ในเครื่องและ EC2 ใน AWS Thailand สำหรับ Staging | เจ้าของอนุมัติใน Issue #6 | ใช้ PR CI ที่ทดสอบแล้ว แยก Deploy Agent เป็น VM ที่ใช้ STS Session ของงานที่อนุมัติ ซ้อม 48 ชั่วโมงในงบ US$5 ก่อนเครดิต และใช้ DNS ของโดเมนที่ควบคุมได้ผ่าน A record ชื่อจริงและการอนุมัติ Apply อยู่ใน Issue #7 ดู [[AWS Staging Plan]] |
| D13 · ตรวจ Staging ด้วย Terraform Mock ก่อน Plan จากบัญชีจริง | ใช้ใน Issue #7 | ให้เจ้าของตรวจโครงสร้างและค่าใช้จ่ายประมาณการได้ก่อนมี Subdomain หรือสิทธิ์บัญชีจริง แยก Data EBS ออกจาก EC2 เพื่อให้ใช้ Volume เดิมได้เมื่อเปลี่ยน Host และยืนยัน Saved Plan ก่อน Apply ดู [[Terraform Plan Review]] |
| D14 · S3 State แยกสำหรับ Staging พร้อม Native Lockfile | อนุมัติและตรวจแล้ว | สร้าง State Bucket แยกจาก Release และ Backup ใช้ `.tflock` สำหรับล็อก Terraform State และเปิด Versioning สำหรับกู้ State ก่อน Apply ตรวจว่าแผนบน Backend ตรงกับ Saved Plan ที่เจ้าของอนุมัติ ดู [[Terraform Plan Review]] |
| D15 · ใช้ Caddy Internal CA และส่ง Release ผ่าน Windows Host ในรอบซ้อม | เจ้าของอนุมัติสำหรับรอบซ้อม Issue #7 | ใช้ Release Agent แยกใน WSL2 สำหรับ Build และทดสอบ Image ส่วน Windows Host ถือ AWS Session และส่ง Artifact ที่ตรวจแล้วไป S3 กับ SSM เพราะยังไม่มี IAM Operator สำหรับ STS ของโปรเจกต์ การใช้ Public DNS และ Deploy Role ตาม D12 อยู่ในแผนระยะถัดไป ดู [[Staging Rehearsal]] |
| D16 · เก็บยอดรายวันและวัดเวลาผู้ใช้แบบจับคู่ | เตรียมใน Issue #8 | ต้องการวัดปริมาณการใช้งานโดยเก็บเพียงวันและยอดรวม และใช้ผู้ร่วมทดลองคนเดียวกันเทียบทั้งสองวิธี ผลการจับเวลาคนใช้รายงานแยกจาก Baseline แบบสคริปต์ ดู [[Public Launch and Measurement]] |
| D17 · แยก Public pilot และ Staging บน EC2 เดิม | ข้อเสนอ รออนุมัติ | แยก Compose project, Loopback port, ข้อมูล และ Timer เพื่อลดผลกระทบจากการ Deploy ข้ามเว็บ ใช้ Host และ EBS ร่วมกันจึงต้องตรวจความจุและงบก่อนเปิด ดู [[Public Launch and Measurement]] |
| D18 · จัดลำดับอัปเกรดจาก Security Support มาตรฐาน | ใช้ใน Issue #19 | ให้เหตุผลที่ตรวจย้อนกลับถึงประกาศผู้ผลิต แสดง Extended เป็นเงื่อนไขแยกและส่งข้อมูลที่เก่าหรือคลุมเครือไปกลุ่มยืนยันข้อมูล หน้า `/upgrade-plan` ใช้ชุดเวอร์ชันเดียวกับ `/compare` และไม่เพิ่มยอดเปรียบเทียบของ Issue #8 ดู [[Upgrade Planner Plan]] |

| D19 · ใช้รุ่นเริ่มต้นเป็นตัวตรวจความครบของ Feed | ใช้ใน Draft PR #60 | เมื่อขยาย Catalog รุ่นย้อนหลังอาจไม่อยู่ใน Feed ทุกครั้ง วันที่ที่ตรวจจากผู้ผลิตเก็บใน Catalog จึงยังแสดงได้หลังดึงข้อมูลสำเร็จ ส่วน Feed ที่ขาดรุ่นเริ่มต้นยังถือว่าผิดปกติและเก็บ Snapshot เดิม ดู [[Lifecycle Rules]] |
| D20 · แยกหน้าแรก แค็ตตาล็อก ผลเปรียบเทียบ และ Planner | ใช้ใน Draft PR #60 | เจ้าของขอให้แต่ละหน้ามีงานหลักของตัวเอง แยกตัวเลือกไป `/catalog` รักษา Query เดิมของผลลัพธ์ และให้แก้ตัวเลือกโดยเก็บเวอร์ชันกับภาษา ดู [[Session Log]] |
| D21 · ใช้ไทม์ไลน์จาก Snapshot เป็นภาพหลัก | เจ้าของเลือกสำหรับ Draft PR #60 | เปลี่ยนฉาก 3D วงโคจรเป็นตัวอย่างช่วงซัพพอร์ตจาก Planner ให้เห็นกำหนดจริงก่อนเลือกซอฟต์แวร์ และแยกไฮไลต์เคลื่อนไหวออกจากข้อมูลเพื่อให้อ่านได้ขณะพัก ดู [[Session Log]] |

Lambda เป็นทางเลือกที่พิจารณาได้เมื่อทบทวนต้นทุนการโฮสต์ทั้งเว็บ ส่วน Kubernetes อยู่นอกขอบเขต MVP ที่อนุมัติ รายละเอียดการทำงานอยู่ใน [[Architecture]]
