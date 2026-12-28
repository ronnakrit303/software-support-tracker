# Python SAST

[Issue #36](https://github.com/ronnakrit303/software-support-tracker/issues/36) เพิ่ม Bandit สำหรับคัดกรองความเสี่ยงในโค้ด Python ตาม R4 ของ [[Threat Model]] ใช้ผลช่วงแรกเพื่อจัดลำดับและทบทวน false positive ก่อนตัดสินใจเรื่อง Merge Gate

## ขอบเขตและการรายงาน

- [Dockerfile ของ PR Agent](../../ci/agent/Dockerfile) ล็อก Bandit `1.9.4` ไว้ใน image ของ Agent ส่วน [ตัวสแกน](../../ci/agent/bandit_report.py) กำหนดไฟล์ Python ใน `support_tracker/`, `ci/` และ `ops/` ไม่รวม test suites, `data/`, virtual environments ที่ราก Repo หรือไฟล์ symlink ใช้กฎและระดับ severity/confidence ของ Bandit ทั้งหมดในช่วงเก็บ baseline และยังแสดงผลจากบรรทัดที่มี `nosec`
- [Jenkinsfile](../../Jenkinsfile) รัน Bandit ทันทีหลัง Checkout และเก็บ `bandit-report.json` ก่อนขั้นที่รัน Tests Agent ต้องผ่านการตรวจว่าไม่มี AWS settings, `~/.aws` หรือ Docker socket ก่อนเริ่ม ตัวสแกนเก็บเฉพาะรหัสกฎ ชื่อกฎ พาธไฟล์ เลขบรรทัด severity, confidence และลิงก์คำแนะนำจาก Bandit โดยไม่เก็บ snippet หรือข้อความ finding ดิบที่อาจมีค่าจาก source
- GitHub Context `jenkins/pr/bandit` แสดงจำนวน findings พร้อมลิงก์ Artifact ของ Jenkins เครื่องเดิม รายงานที่สร้างครบมีสถานะ `success` แม้มี findings หากสแกนไม่ครบ Fixture ผิดคาด หรือรายงานหายจะรายงาน `error` แยกจาก Checks เดิม Required Checks ของ `main` ยังคงเป็น `jenkins/pr/pip-audit` และ `jenkins/pr/gitleaks`
- Fixture ใช้ `assert` กับตัวเลขและฟังก์ชันคู่ที่ใช้ `raise ValueError` เป็นตัวควบคุม Bandit อ่าน Fixture เป็น source และต้องพบ `B101` ตัวเดียว ผล Fixture อยู่ใน `fixture_rules` แยกจากจำนวน findings ของโค้ดโปรเจกต์ [Bandit B101](https://bandit.readthedocs.io/en/latest/plugins/b101_assert_used.html)

## วิธีรันและเปิดรายงาน

ใช้ `python ci/start.py` จาก Checkout ที่เชื่อถือได้เพื่อ Build Agent ใหม่แล้วตรวจว่า `pr-linux` ออนไลน์ ถ้า Jenkins ขอรับรอง SSH host key หลังสร้าง Container ใหม่ ให้เทียบ public key ที่ Jenkins เสนอกับ public host key ใน PR Agent ตัวจริงก่อนยืนยัน จากนั้นใช้ `python -m ci.report --pr <หมายเลข PR>` ตาม [[Jenkins PR CI]]

ใน GitHub เปิด Details ของ `jenkins/pr/bandit` หรือเปิด `bandit-report.json` ใน Artifacts ของ Jenkins Build เดียวกัน ลิงก์ `127.0.0.1` ต้องเปิดบนเครื่องที่รัน Jenkins ถ้าผลเป็น `error` ให้ตรวจสถานะ Stage กับ Fixture แล้วรันซ้ำบน SHA เดิม

## Baseline สำหรับทบทวน

การตรวจในเครื่องและรายงานจาก [Jenkins PR CI Build #45](http://127.0.0.1:8095/job/pull-request-ci/45/artifact/bandit-report.json) ที่ commit `13978a0` พบ 24 รายการจากไฟล์ Python 19 ไฟล์ โดยแยก Fixture ออกจากผลสแกนจริง ทุก finding รอบนี้อยู่ในสคริปต์ CI และงานปฏิบัติการ ตรวจ JSON แล้วว่าทุก finding มีเฉพาะ metadata และลิงก์คำแนะนำ ดูสถานะของ commit ที่ตรวจรับจาก [PR #45](https://github.com/ronnakrit303/software-support-tracker/pull/45)

| กฎ | ผลรอบแรก | แนวทางทบทวน |
| --- | --- | --- |
| `B310` | 1 Medium / High confidence | `monitoring_rehearse.py` เรียก Public `/health` ด้วย URL HTTPS คงที่ ตรวจการจัดการ redirect ในรอบทบทวนถัดไปก่อนพิจารณาข้อยกเว้น [คำแนะนำ Bandit](https://bandit.readthedocs.io/en/latest/blacklists/blacklist_calls.html#b310-urllib-urlopen) |
| `B101` | 5 Low / High confidence | Guard ในสคริปต์ซ้อม Monitoring ใช้ `assert` ให้ตรวจจุดที่ควรเปลี่ยนเป็นเงื่อนไขและ `raise` ที่ยังทำงานเมื่อเปิด Python optimization [คำแนะนำ Bandit](https://bandit.readthedocs.io/en/latest/plugins/b101_assert_used.html) |
| `B404`, `B603`, `B607` | 18 Low / High confidence | ทบทวนจุดเรียกโปรแกรมในสคริปต์ CI ว่าใช้ executable และ arguments จากแหล่งที่ควบคุมได้ เช็ก PATH ที่ Agent/Host ใช้และรักษาการเรียกแบบ argument list [คำแนะนำ Bandit](https://bandit.readthedocs.io/en/latest/plugins/b603_subprocess_without_shell_equals_true.html) |

ยังไม่มีการปิดกฎหรือยกเว้น finding จากรายงาน ให้ผู้ดูแลโปรเจกต์ทบทวน baseline วันที่ 4 มกราคม 2027 หรือทันทีเมื่อเปลี่ยนขอบเขต Python, Agent หรือเวอร์ชัน Bandit หากจะยอมรับ finding เฉพาะจุด ให้บันทึกรหัสกฎกับพาธ เหตุผล Control ที่ยังมี ผู้รับผิดชอบ และวันทบทวนใน Issue หรือ PR

หลังทบทวน baseline และเห็นรายงานเสถียร ให้พิจารณา Gate แยกเฉพาะ finding ใหม่ที่เป็น **High severity และ High confidence** ผ่านการตกลงกับเจ้าของโปรเจกต์ก่อนเปลี่ยน branch protection เก็บความผิดพลาดของเครื่องมือแยกจาก finding ในรอบประเมิน

## ผลตรวจรับ Issue #36

- ตรวจ Source และ Bandit ที่ติดตั้งใน PR Agent แล้วตรงกับ `1.9.4` และสแกนตามขอบเขตในเอกสาร [Jenkins Build #46](http://127.0.0.1:8095/job/pull-request-ci/46/) บน `06aebbb` สแกน 19 ไฟล์ ได้ baseline 24 รายการ และ pytest ผ่าน 63 กรณี
- เทียบ GitHub Commit Status กับ Artifact ของ Build #46 แล้วรายงานแสดง `B101` ใน `fixture_rules` แยกจาก findings จริง รายการใน JSON มีเฉพาะ metadata และลิงก์วิธีแก้ ทดสอบตัวส่งผลกรณีมี finding, Artifact หาย และ Bandit Stage ล้มเหลวอีกครั้งผ่านครบ
- ยืนยัน Required Checks จาก GitHub ว่ามี `pip-audit` และ Gitleaks ส่วน Bandit เป็น report-only ใช้ Baseline และวันที่ทบทวนข้างต้นก่อนประเมินว่าจะนำมาใช้เป็น Required Check หรือไม่ ดูผล Checks ของ commit ที่ใช้ Merge ใน [PR #45](https://github.com/ronnakrit303/software-support-tracker/pull/45)
