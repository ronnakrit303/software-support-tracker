# Project Index

Software Support Tracker เป็นเว็บสาธารณะสำหรับเปรียบเทียบสถานะซัพพอร์ตและจัดลำดับแผนอัปเกรด ดูชุดผลิตภัณฑ์ใน [[Lifecycle Rules]] และสถานะการปล่อยใน [[Current State]]

เริ่มที่ [[Current State]] ทุก Session แล้วเปิดเฉพาะโน้ตที่เกี่ยวข้องกับงานปัจจุบัน

| โน้ต | ใช้เมื่อ |
| --- | --- |
| [[Project Context]] | ต้องการเข้าใจที่มา ผู้ใช้ และเป้าหมายของโปรเจกต์ |
| [[Current State]] | ต้องการรู้ว่าอยู่ขั้นไหน มีอะไรค้าง และควรเริ่มตรงไหน |
| [[Requirements]] | ต้องการตรวจขอบเขต MVP และเงื่อนไขรับงาน |
| [[Lifecycle Rules]] | ต้องการดูกฎ Lifecycle, แหล่งทางการ, เกณฑ์เวลาที่อนุมัติ และ Test Fixtures |
| [[Measurement Baseline]] | ต้องการดูวิธีและผลจับเวลาเปิดเอกสารทางการสำหรับ Issue #8 |
| [[Page Performance Benchmark]] | ต้องการดูวิธีวัดและผล p95, error rate, CPU และ RAM ของ Catalog, Compare และ Planner |
| [[Public Launch and Measurement]] | ต้องการเปิด Public pilot ตรวจ HTTPS นับยอด และจับเวลาผู้ใช้เทียบกับการเปิดเอกสาร |
| [[Paired Timing Study]] | ต้องการโจทย์ ขั้นตอนจับเวลา และเฉลยสำหรับรอบทดลองกับผู้ใช้ |
| [[Upgrade Planner Plan]] | ต้องการดูขอบเขต กฎจัดลำดับ และแผนพัฒนา Stack Timeline |
| [[Container Verification]] | ต้องการดู Image ID ขนาด และผลทดสอบ SQLite เมื่อสร้าง Container ใหม่ |
| [[Jenkins PR CI]] | ต้องการดูวิธีเปิด Jenkins ตรวจสถานะ GitHub และผลทดสอบ Merge Gate |
| [[Python SAST]] | ต้องการดูขอบเขต Bandit, การอ่านรายงาน, Fixture และแนวทางทบทวน finding |
| [[Passive DAST]] | ต้องการรัน OWASP ZAP บน Docker และตรวจรายงานก่อน–หลังตาม Image ID |
| [[AWS Staging Plan]] | ต้องการตรวจข้อเสนอ Region, Jenkins, DNS, IAM และค่าใช้จ่ายก่อนสร้าง Staging |
| [[Staging Deploy Role]] | ต้องการดู Terraform Plan, Trust Policy, ขอบเขต STS/S3/SSM และเงื่อนไขก่อนเปิดใช้ |
| [[Terraform Plan Review]] | ต้องการตรวจรายการ Terraform ของ Staging และเงื่อนไขก่อน Apply |
| [[Staging Rehearsal]] | ต้องการดูวิธีซ้อม Release, HTTPS และ Recovery บน AWS Staging |
| [[Monitoring and Alerting]] | ต้องการดูการตรวจเว็บล่มและ Snapshot เก่า การแจ้งเตือนทางอีเมล งบ และผลซ้อม Staging |
| [[Public Monitoring Plan]] | ต้องการตรวจกติกา Alarm ประวัติ Updater ผลรอบทดลอง ค่าใช้จ่าย และ runbook ของ Public Monitoring |
| [[Public Probe Incident 2026-12-30]] | ต้องการอ่าน incident report ภาษาอังกฤษและผลแก้ Probe ที่แจ้งผิดหลังปรับ UI |
| [[Staging Monitoring Rehearsal]] | ต้องการซ้อม Alarm ทั้งสามตามคาบของ Public วัดเวลาถึงกล่องเมลและตรวจการกู้คืน |
| [[Deployment Security Events]] | ต้องการตามรอย Jenkins, STS, S3 และ SSM หรือตรวจผลซ้อมแจ้งเตือนเรื่องสิทธิ์ Deploy |
| [[Staging Live Alert Rehearsal]] | ต้องการดูผลแจ้งเตือนจาก CloudTrail จริง เวลาถึง SQS ผล triage และการถอดทรัพยากรของ #70 |
| [[Deployed Release Inventory]] | ต้องการยืนยัน Image ที่รันอยู่กับ Jenkins และ SBOM หรือดูผล Trivy rescan กับรายการที่ต้องติดตาม |
| [[Enterprise Security Assessment]] | ต้องการเทียบ Kubernetes, WAF, CNAPP และ SSO กับงบและหลักฐาน Portfolio ก่อนเพิ่มบริการ |
| [[Portfolio JD Tracker]] | ต้องการบันทึก JD รายบริษัท เทียบหลักฐานปัจจุบัน และจัดลำดับงานต่อยอด Portfolio |
| [[Kubernetes Lab]] | ต้องการทำซ้ำการตรวจ readiness, rollout, rollback และ SQLite บน kind ในเครื่อง |
| [[Release Security]] | ต้องการดู Trivy Release Gate, SBOM, หลักฐานแก้ช่องโหว่ และ Issue ด้าน Security ที่วางไว้ |
| [[Threat Model]] | ต้องการดู Data Flow Diagram, trust boundaries, ความเสี่ยง, Control และหลักฐานที่ใช้ตรวจรับ |
| [[Architecture]] | ต้องการดูโครงสร้างระบบและภาพฉบับที่อนุมัติ |
| [[Decision Log]] | ต้องการทราบเหตุผลของการเลือกเครื่องมือหรือทบทวนแนวทางเดิม |
| [[Task and Progress]] | ต้องการตามสถานะงานและเกณฑ์การส่งมอบแต่ละช่วง |
| [[Known Issues]] | ต้องการดูปัญหาที่ตรวจพบ ข้อจำกัด และประเด็นที่ยังต้องยืนยัน |
| [[Session Log]] | ต้องการรับช่วงจากการทำงานครั้งก่อน |
| [[Knowledge Base]] | ต้องการหาเอกสารอ้างอิงและความรู้ทางเทคนิค |

ขั้นตอนการอ่านและอัปเดต Memory อยู่ใน `AGENTS.md` ที่ราก Repo ไฟล์ใต้ Vault เป็น Markdown และ Wiki Links ใช้ได้เมื่อเปิด `docs/project-memory/` ด้วย **Open folder as vault** ใน Obsidian
