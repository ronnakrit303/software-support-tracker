# Threat Model

ทบทวนวันที่ 28 ธันวาคม 2026 จาก `main` ที่ `50048a0` สำหรับ [Issue #35](https://github.com/ronnakrit303/software-support-tracker/issues/35) ใช้ Data Flow Diagram ระบุขอบเขตความเชื่อถือ แล้วใช้ STRIDE คัดความเสี่ยงตามผลกระทบและความเป็นไปได้ในระบบนี้ [OWASP Threat Modeling](https://cheatsheetseries.owasp.org/cheatsheets/Threat_Modeling_Cheat_Sheet.html)

## ขอบเขตและทรัพย์สินที่ปกป้อง

| ทรัพย์สิน | ผู้ใช้หรือเขียนข้อมูล | ผลกระทบหากผิดพลาด |
| --- | --- | --- |
| Source Code, `main` และผล Required Checks | ผู้ดูแล Repo, PR Agent และตัวรายงานผลบนเครื่องผู้ดูแล | โค้ดที่ไม่ผ่านการตรวจอาจถูกเลือกเป็น Release |
| Docker Image, Manifest, SHA-256, ผล Trivy และ SBOM | Release Agent สร้างและเก็บใน Jenkins ผู้ดูแลตรวจเทียบก่อนส่ง AWS | Image ที่รันจริงอาจต่างจาก Image ที่ตรวจ หรือย้อนหาที่มาของ Release ไม่ได้ |
| IAM, Terraform State, S3 Archive และ SSM Command Document | ผู้ดูแล Infrastructure ใช้ State แยกจาก Release, Operator รับ Deploy Role ชั่วคราว, EC2 Instance Role อ่าน Archive | สิทธิ์หรือคำสั่งเปลี่ยนผิดขอบเขต กระทบเว็บหรือข้อมูลบน EC2 |
| Lifecycle Snapshot, วันที่อ้างอิง และ Backup | Python Updater เขียน SQLite แยกตามเว็บ ผู้ดูแลตรวจวันที่จากผู้ผลิตใน catalog และจัดการ Recovery | ผู้ดูแลระบบอาจจัดลำดับอัปเกรดผิด หรือกู้ข้อมูลล่าสุดไม่ได้ |
| HTTPS และความพร้อมใช้งานของ Public | ผู้ใช้ทั่วไปเปิดเว็บโดยไม่สมัครบัญชี Caddy รับ HTTPS และส่งต่อไปยัง FastAPI | ผู้ใช้เข้าเว็บไม่ได้ หรือได้รับข้อมูลที่ไม่ตรงกับบริการจริง |

## Data Flow Diagram

### จาก Pull Request ไปถึง EC2

```mermaid
flowchart TB
    contributor["ผู้พัฒนา"] -->|เปิด PR| pr["GitHub PR"]
    subgraph git["GitHub"]
        pr
        main["main ที่มีกฎคุ้มครอง"]
        pr -->|Merge เมื่อ Checks ผ่าน| main
    end
    subgraph windows["เครื่อง Windows ของผู้ดูแล"]
        jenkins["Jenkins Controller และ Artifact"]
        reporter["ตัวรายงาน Checks ผ่าน GitHub CLI"]
        operator["ผู้ดูแลตรวจ Release และลงชื่อเข้า AWS CLI"]
        jenkins -->|ผลแต่ละ Stage| reporter
        jenkins -->|Archive, Manifest, Trivy, SBOM| operator
        subgraph pr_zone["PR Agent แยกสิทธิ์"]
            checks["ตรวจคุณภาพและ Security Checks"]
        end
        subgraph build_zone["Release Agent แยกใน WSL2"]
            build["Build, Smoke Test, Trivy และ SBOM"]
        end
        checks -->|ผลทดสอบ| jenkins
        build -->|Release จาก commit ที่เลือก| jenkins
    end
    pr -->|Checkout ตาม SHA| checks
    reporter -->|Commit status| pr
    main -->|ตรวจ SHA และ Build| build
    subgraph aws["AWS Thailand"]
        sts["IAM user ผ่าน MFA<br/>Operator Role → Deploy Role"]
        s3[("S3 Release<br/>Private และ Versioned")]
        ssm["SSM Document สำหรับ Staging"]
        public_command["SSM ผ่านช่องทางผู้ดูแลสำหรับ Public"]
        subgraph shared["EC2 ร่วมของ Staging และ Public"]
            stage["Staging Compose"]
            public["Public Compose"]
        end
        sts -->|เขียน Staging Prefix| s3
        sts -->|ส่งคำสั่งเฉพาะ EC2 ที่กำหนด| ssm
        ssm -->|เรียก deploy-scoped| stage
        public_command -->|Release ที่อนุมัติแยก| public
        s3 -->|Instance Role อ่าน Version ID| stage
        s3 -->|Instance Role อ่าน Public Archive| public
    end
    operator -->|ยืนยัน MFA| sts
    operator -->|สิทธิ์ผู้ดูแลเมื่อปล่อย Public| public_command
    operator -->|Upload Public Archive ที่อนุมัติ| s3
```

### เว็บ ข้อมูล Lifecycle และการกู้คืน

```mermaid
flowchart LR
    browser["ผู้ใช้ทั่วไป"] -->|Public HTTPS ผ่าน Duck DNS| tls
    verifier["ผู้ทดสอบ Staging"] -->|HTTPS ตรวจ Caddy Internal CA| tls
    feed["endoflife.date API v1"] -->|HTTPS JSON ที่ต้องตรวจ| public_updater
    feed -->|HTTPS JSON ที่ต้องตรวจ| staging_updater
    subgraph host["EC2 ร่วมและ EBS ที่เข้ารหัส"]
        tls["Caddy"]
        subgraph public_zone["Public Compose"]
            public_web["FastAPI + Jinja2"]
            public_updater["systemd เรียก Python Updater"]
            public_db[("Public SQLite")]
            public_db -->|Lifecycle Snapshot| public_web
            public_updater -->|เขียนข้อมูลแยกตามผลิตภัณฑ์| public_db
        end
        subgraph staging_zone["Staging Compose"]
            staging_web["FastAPI + Jinja2"]
            staging_updater["systemd เรียก Python Updater"]
            staging_db[("Staging SQLite")]
            staging_db -->|Lifecycle Snapshot| staging_web
            staging_updater -->|เขียนข้อมูลแยกตามผลิตภัณฑ์| staging_db
        end
        tls -->|Loopback 8001| public_web
        tls -->|Loopback 8000| staging_web
    end
    ref["เอกสารทางการของผู้ผลิต"] -->|ผู้ดูแลทบทวนวันที่ใน catalog| catalog["catalog ที่รวมใน Release"]
    catalog -->|วันที่ที่ทบทวนแล้ว| public_web
    catalog -->|วันที่ที่ทบทวนแล้ว| staging_web
    staging_db -->|Online Backup รอบซ้อม| backup[("S3 Backup แบบ Private")]
    backup -->|Restore รุ่นที่ตรวจแล้ว| staging_db
```

| ขอบเขตความเชื่อถือ | ข้อจำกัดที่ใช้ประเมิน |
| --- | --- |
| **B1 · GitHub, PR Agent และ Release Agent** | PR Agent ตรวจโค้ดจาก PR มีการตรวจว่าไม่มี AWS settings, โฟลเดอร์ AWS หรือ Docker socket ก่อน checkout ส่วน Release Agent มี Docker และ Build จาก commit บน `main` Jenkins และตัวรายงานผลยังพึ่งความน่าเชื่อถือของเครื่องผู้ดูแล |
| **B2 · เครื่องผู้ดูแลกับ AWS** | Staging ใช้ MFA และ STS สองขั้นในการส่ง Archive และสั่ง SSM Public ใช้ช่องทางผู้ดูแลเดิมตามหลักฐานการปล่อยครั้งล่าสุดที่บันทึกไว้ งาน Terraform ใช้สิทธิ์และ State แยกจาก Deploy Role |
| **B3 · Staging กับ Public บน EC2** | แยก Compose project, พอร์ต Loopback, SQLite และ updater timer แต่แชร์ Caddy, EC2, EBS, SSM Agent และ Instance Role สิทธิ์ที่ระดับ Host จึงมีผลถึงทั้งสองเว็บ |
| **B4 · ผู้ใช้ HTTPS และแหล่งข้อมูลภายนอก** | Public ใช้ใบรับรองที่เบราว์เซอร์เชื่อถือ Staging ใช้ Internal CA เพื่อตรวจตัวตนเซิร์ฟเวอร์ Internal CA อย่างเดียวไม่ได้ยืนยันตัวตนผู้เข้าถึง Staging API ต้นทางเป็นแหล่งข้อมูลภายนอก แม้เชื่อมต่อผ่าน HTTPS และผ่าน schema ก็ยังต้องตรวจความถูกต้องของวันที่กับผู้ผลิต |

## ความเสี่ยงและหลักฐาน

เรียงตามความเสี่ยงที่เหลือหลังมี Control **สูง** เมื่อเหตุเดียวอาจกระทบทั้งบริการ ความน่าเชื่อถือของ Release หรือทำให้ผู้ใช้ตัดสินใจผิดในวงกว้าง **กลาง** เมื่อเหตุมีขอบเขตแคบลงหรือถูกตรวจพบได้จาก Control ที่พิสูจน์แล้ว ลำดับนี้ใช้จัดงานต่อโดยไม่อ้างความถี่ของเหตุที่ยังไม่มีข้อมูลวัด

| ความเสี่ยงและผลกระทบ | ลำดับ | Control ที่ใช้อยู่ | หลักฐานและช่องว่าง |
| --- | --- | --- | --- |
| **R1 · เว็บหรือข้อมูลบนโฮสต์ร่วมใช้ไม่ได้** (D) EC2, Caddy หรือ EBS มีปัญหาแล้วทั้งสองเว็บอาจล่มพร้อมกัน | สูง | EBS ข้อมูลแยกจาก Root Disk, สำรอง SQLite ไป S3, Rollback Compose เมื่อ Smoke Test ล้มเหลว | **E1, E2** พิสูจน์ Restore, Rollback และ Alarm ใน Staging ชุดซ้อม Monitoring ถูกถอดแล้ว ยังไม่ยืนยันการกู้ทั้ง EC2 หรือการแจ้งเตือน Public ต่อเนื่อง [#38](https://github.com/ronnakrit303/software-support-tracker/issues/38) |
| **R2 · Deploy โดยผู้ใช้ผิดสิทธิ์หรือข้ามสภาพแวดล้อม** (S, E) เปลี่ยน Image หรือกระทบข้อมูลบนโฮสต์ร่วม | สูง | MFA และ Trust สองขั้น, STS Session ชั่วคราว, S3 Prefix เฉพาะ Staging, SSM Document คงที่และ EC2 ที่ตรวจ Tag | **E3** ยืนยัน Deploy ด้วย STS จริงและการปฏิเสธ IAM user ที่ขอ Role โดยตรง ส่วนการปฏิเสธข้าม Prefix/Target เป็นผลจำลอง IAM การ Deploy Public ผ่านช่องทางผู้ดูแลและยังมีงานเชื่อมเหตุการณ์สิทธิ์สูง [#39](https://github.com/ronnakrit303/software-support-tracker/issues/39) |
| **R3 · Archive หรือ Manifest ถูกเปลี่ยน** (T) EC2 อาจรัน Image คนละตัวกับที่ผ่าน Release Gate | สูง | ตรวจ SHA-256 กับ Jenkins, S3 แบบ Versioned และเขียน Staging ด้วย `If-None-Match: *`, อ่าน Version ID ที่ระบุแล้วตรวจ checksum กับ Docker Image ID บน EC2 | **E3, E4** ผูก Jenkins Archive ถึง Image ที่รันจริงและทดสอบการจับ Image ID ไม่ตรงกัน การอนุมัติบน Windows กับ Manifest ยังเป็นจุดที่ต้องเชื่อถือร่วมกัน ยังไม่มีหลักฐานยืนยันแหล่งที่มาของ Artifact แบบอิสระ งาน Inventory [#41](https://github.com/ronnakrit303/software-support-tracker/issues/41) ช่วยตรวจความสอดคล้องย้อนหลัง ส่วนการประเมิน provenance ที่ตรวจได้ด้วยลายเซ็นเป็นข้อเสนอสำหรับ [#40](https://github.com/ronnakrit303/software-support-tracker/issues/40) |
| **R4 · Release มีช่องโหว่หรือพบ advisory หลัง Deploy** (T, E) กระทบแอปหรือโฮสต์ที่ใช้ร่วมกัน | สูง | pip-audit และ Gitleaks เป็น Required Checks, Trivy ตรวจ Docker Image ก่อนส่งและบล็อก Critical ที่มีเวอร์ชันแก้, เก็บ CycloneDX SBOM, รันแอปด้วย UID ที่ไม่ใช่ root | **E4, E5** มีการบล็อก Merge และหลักฐาน finding ก่อน–หลังบน Staging เงื่อนไข Gate ยังไม่ครอบคลุมทุก severity และการตรวจหลัง Deploy อยู่ใน [#41](https://github.com/ronnakrit303/software-support-tracker/issues/41) ส่วน SAST และการตรวจแอปที่รันจริงอยู่ใน [#36](https://github.com/ronnakrit303/software-support-tracker/issues/36), [#37](https://github.com/ronnakrit303/software-support-tracker/issues/37) |
| **R5 · Snapshot ผิด ล้าสมัย หรือให้วันที่ที่ไม่น่าเชื่อถือ** (T, D) ผู้ใช้อาจเลื่อนหรือจัดลำดับอัปเกรดผิด | สูง | Updater ตรวจ product, schema, release cycle และรูปแบบวันที่ เขียนแบบ Transaction เก็บ Snapshot เดิมเมื่อดึงไม่ได้และเตือนที่ 48 ชั่วโมง วันที่ที่ผ่านการทบทวนอ้าง catalog กับแหล่งทางการ | **E1, E2, E6** ยืนยัน Timeout, Fixture ผิดรูปแบบ และ Alarm Snapshot เก่า การตรวจรูปแบบและความสดยังตรวจไม่ได้ว่า API หรือ catalog ให้วันที่ที่ถูกต้องเสมอ บันทึกช่องว่างการทบทวนกับแหล่งทางการใน Issue #35 ส่วนการแจ้งเตือนข้อมูลเก่าอยู่ใน [#38](https://github.com/ronnakrit303/software-support-tracker/issues/38) |
| **R6 · ข้อมูลหรือ Credential รั่วจาก CI, Storage หรือบริการที่เปิดให้เข้าถึง** (I, E) ผู้ที่ไม่เกี่ยวข้องอาจเห็น Secret หรือใช้สิทธิ์ต่อได้ | กลาง | PR Agent แยกจาก Deploy, Gitleaks, Jenkins ผูก Loopback, S3 Block Public Access และบังคับ TLS, EBS เข้ารหัส, EC2 ใช้ IMDSv2 และ Security Group เปิด HTTP/HTTPS | **E3, E5, E7** ยืนยันการแยก Agent, Merge Gate, การตั้งค่า Infrastructure และ TLS ผล Smoke Test ไม่ครอบคลุมพฤติกรรมหรือ Security Headers ทุกเส้นทาง ติดตาม Passive DAST เฉพาะสภาพทดสอบใน [#37](https://github.com/ronnakrit303/software-support-tracker/issues/37) |
| **R7 · ระบุผู้สั่ง Deploy หรือเรียงเหตุการณ์ย้อนหลังไม่ได้** (R) แยกการเปลี่ยนแปลงที่อนุมัติจากเหตุผิดปกติได้ช้า | กลาง | เก็บ Jenkins Build, Commit SHA, Image ID, S3 Version ID และผล SSM สำหรับรอบซ้อม | **E3, E4** เชื่อมหลักฐาน Release หนึ่งรอบได้ งานกำหนดการเก็บรักษาและเทียบเหตุการณ์ AWS กับ Jenkins ต่อเนื่องอยู่ใน [#39](https://github.com/ronnakrit303/software-support-tracker/issues/39) ส่วนหลักฐาน Audit ระดับองค์กรอยู่ใน [#40](https://github.com/ronnakrit303/software-support-tracker/issues/40) |

STRIDE ใช้อักษร S สำหรับการสวมตัวตน, T สำหรับการแก้ข้อมูล, R สำหรับการปฏิเสธความรับผิด, I สำหรับการเปิดเผยข้อมูล, D สำหรับการหยุดบริการ และ E สำหรับการขยายสิทธิ์

## หลักฐานที่ตรวจกลับได้

| หลักฐาน | ประเภทและสิ่งที่ยืนยัน | ที่ตรวจกลับ |
| --- | --- | --- |
| **E1** | ซ้อมจริงใน Staging · Release Build #3 รักษา Snapshot เดิมเมื่อ API Timeout, Rollback ได้ใน 7 วินาที และ Restore SQLite ได้ใน 6 วินาทีตามช่วงที่วัดในรอบซ้อม | [[Staging Rehearsal]] · [PR #16](https://github.com/ronnakrit303/software-support-tracker/pull/16) · `data/staging-rehearsal/rehearsal-result.json` |
| **E2** | ซ้อมจริงใน Staging · Lambda ตรวจจากนอก EC2 และ CloudWatch/SNS แยกเว็บล่มจาก Snapshot เก่า ผู้รับเห็นอีเมลภายใน 4 นาทีที่ความละเอียดระดับนาที ชุด Monitoring ชั่วคราวถูกถอดแล้ว | [[Monitoring and Alerting]] · [PR #32](https://github.com/ronnakrit303/software-support-tracker/pull/32) |
| **E3** | ซ้อมจริงและจำลองแยกกัน · Jenkins Release Build #7 ส่งผ่าน S3 และ SSM ด้วย Deploy Role แล้ว Healthy ใน 10 วินาที Public Image ตรงกับก่อนซ้อม AWS ปฏิเสธ IAM user ที่ขอ Deploy Role โดยตรง ส่วน Policy Simulator ตรวจ 14 กรณีของ Deploy และ 7 กรณีของ Operator | [[Staging Deploy Role]] · [PR #43](https://github.com/ronnakrit303/software-support-tracker/pull/43) · `data/deploy-role/scoped-deploy-result.json` |
| **E4** | Release Gate และซ้อมจริง · Release Security Review Build #1 เมื่อขั้น Trivy ล้มเหลวไม่เผยแพร่ Release Archive และ Build #2 ผูก SBOM กับ Image ที่ deploy จริง ยืนยันว่ารายการที่แก้หายจากผลสแกน ใน Fixture ทดสอบการจับ report ที่อ้าง Image ผิดตัว | [[Release Security]] · [PR #42](https://github.com/ronnakrit303/software-support-tracker/pull/42) · [test_release_security.py](../../tests/test_release_security.py) |
| **E5** | GitHub และ Jenkins · [PR #14](https://github.com/ronnakrit303/software-support-tracker/pull/14) ยืนยันว่า pip-audit และ Gitleaks บล็อก Merge แยกกัน บนรอบทบทวนนี้ตรวจ `main` ว่ายังบังคับสอง Check กับผู้ดูแล และตรวจว่า PR CI Build #42 สำเร็จ | [[Jenkins PR CI]] · [checks.sh](../../ci/agent/checks.sh) |
| **E6** | Fixture และเอกสารผู้ผลิต · rerun pytest 45 กรณีผ่านจาก `test_mvp.py`, `test_release_security.py` และ `test_monitoring_probe.py` รวม malformed rows, refresh ซ้อน และความสดของ Snapshot | [[Lifecycle Rules]] · [PR #10](https://github.com/ronnakrit303/software-support-tracker/pull/10) · [test_mvp.py](../../tests/test_mvp.py) |
| **E7** | ผลตรวจ Infrastructure และ Smoke Test · PR #16 ตรวจ State/AWS ของ Security Group, EBS และ S3 ส่วน [Issue #30](https://github.com/ronnakrit303/software-support-tracker/issues/30) ตรวจ Public HTTPS หลัง Deploy รอบทบทวนนี้เรียกเฉพาะ `/health` ของ Public และ Staging จากนอก EC2 ได้ HTTP 200, SQLite readable และ Snapshot สดครบสามผลิตภัณฑ์ทั้งสองเว็บ | [[Terraform Plan Review]] · [PR #16](https://github.com/ronnakrit303/software-support-tracker/pull/16) · [[Public Launch and Measurement]] |

ไฟล์ใน `data/` เป็นหลักฐานในเครื่องผู้ดูแล ส่วนโน้ตและ PR ที่ลิงก์ไว้เผยแพร่เฉพาะผลสรุป รอบทบทวนนี้ไม่เรียก `/compare` บน Public และยังพักการวัดการใช้งานใน [Issue #8](https://github.com/ronnakrit303/software-support-tracker/issues/8)

## วิธีทบทวนเมื่อระบบเปลี่ยน

1. ผู้ดูแลโปรเจกต์เปิดโน้ตนี้เมื่อ PR เปลี่ยน Pipeline หรือ Agent, IAM/SSM หรือ S3, โฮสต์/DNS/TLS หรือ Updater/schema ตรวจว่าเส้นทางใดใน DFD และทรัพย์สินใดได้รับผลกระทบ
2. ใน PR ระบุ Risk ID ที่กระทบ เช่น R2 เมื่อเปลี่ยน Trust หรือ R5 เมื่อเปลี่ยน Feed พร้อม Control ที่ต้องคงไว้และหลักฐานที่ต้องตรวจใหม่ ถ้าเพิ่มขอบเขตความเชื่อถือ ให้แก้ DFD และเพิ่มแถวความเสี่ยง
3. ตรวจซ้ำให้ตรงกับสิ่งที่เปลี่ยน ใช้ Required Checks และ Archive/manifest สำหรับ Pipeline, Plan กับ IAM Simulation สำหรับสิทธิ์, HTTPS `/health` และการซ้อม Restore บน Staging สำหรับโฮสต์ ส่วนข้อมูล Lifecycle ใช้ Fixture และเทียบประกาศผู้ผลิต แยกผลจากระบบจริง ผลจำลอง และสิ่งที่ยังไม่ทดสอบ
4. บันทึก commit หรือ Build, สภาพแวดล้อม, เวลา และผลจริงใน PR หรือ Project Memory หากยังมีช่องว่าง ให้ลิงก์ Issue ที่รับช่วง ระบุผู้รับผิดชอบและเงื่อนไขทบทวนก่อนใช้ผลเดิมกับ Release หรือโฮสต์ใหม่
