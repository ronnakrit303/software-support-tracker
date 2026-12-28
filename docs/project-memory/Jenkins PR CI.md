# Jenkins PR CI

คู่มือรัน Jenkins PR CI ของ [Issue #5](https://github.com/ronnakrit303/software-support-tracker/issues/5) บนเครื่องพัฒนา การเลือกโฮสต์สำหรับ Jenkins และ Deploy ยังอยู่ใน [Issue #6](https://github.com/ronnakrit303/software-support-tracker/issues/6)

## เริ่มบนเครื่องพัฒนา

ใช้ Docker Desktop โหมด Linux, Python, OpenSSH และ GitHub CLI ที่ลงชื่อเข้าใช้ด้วยบัญชีที่ส่ง Commit Status ของ Repo ได้ รันจาก Checkout ที่เจ้าของโปรเจกต์ตรวจแล้ว

```powershell
python ci/start.py
```

เมื่อ [Jenkins บนเครื่อง](http://127.0.0.1:8095/) พร้อม ให้รันตัวรับงาน PR บน Host

```powershell
python ci/report.py --watch
```

ตัวรับงานตรวจ PR ที่เปิดอยู่และมาจาก Repo เดียวกันเป็นรอบทุก 60 วินาที ส่ง Commit Status ไปที่ SHA ของ PR Head พร้อมลิงก์ Jenkins Build ใช้ `python ci/report.py --pr <หมายเลข PR>` เพื่อรันซ้ำเฉพาะงานหนึ่ง ตัวรับงานและ Docker Desktop ต้องทำงานอยู่จึงจะเห็นผลของ Commit ใหม่ ลิงก์ Jenkins ใช้ได้จากเครื่องนี้

## แยกสิทธิ์คนละส่วน

- Controller เปิดเฉพาะ Loopback และมี Executor 0 ตัว Job ใช้ Jenkinsfile จาก Checkout ที่เชื่อถือได้
- PR Agent `pr-linux` มี Executor 1 ตัว รันด้วยบัญชี `jenkins` ใน Container แยก ตรวจว่าไม่มีตัวแปร `AWS_*`, ไฟล์ `~/.aws` และ Docker Socket ก่อน Checkout กับ Terraform
- Host ใช้ GitHub CLI ส่งสถานะจากผล Jenkins Agent จึงรันโค้ดและ Tests ได้โดยไม่มี GitHub credential สำหรับเขียนสถานะหรือ AWS Deploy credential
- ไฟล์ Bootstrap อยู่ใต้ `data/jenkins-pr/` ซึ่ง Git ignore Jenkins UI ใช้บัญชี `ci-admin` ที่สร้างตอนเริ่มในเครื่อง

## Checks

| Context บน GitHub | สิ่งที่ตรวจ |
| --- | --- |
| `jenkins/pr/ruff` | Ruff ตรวจ Python รวมสคริปต์ CI |
| `jenkins/pr/pytest` | รัน Tests ด้วย dependencies ของโปรเจกต์ใน virtual environment แยก |
| `jenkins/pr/pip-audit` | ตรวจ dependencies ที่ resolve แล้วจาก runtime และ test requirements |
| `jenkins/pr/gitleaks` | ตรวจ commit ของ PR ตั้งแต่จุดแยกกับ `main` และปกปิดค่าที่ตรวจพบใน log |
| `jenkins/pr/terraform` | ตรวจ format, validate และรัน Terraform Mock Tests ด้วย AWS provider ที่ล็อกเวอร์ชันไว้ |
| `jenkins/pr/bandit` | รายงาน SAST ของ Python และผลตรวจ Fixture เปิด Artifact ตาม [[Python SAST]] |

Terraform module ทดสอบว่าอนุญาตเฉพาะ TCP 80 และ 443 ตามค่าเริ่มต้น และปฏิเสธ SSH สาธารณะทั้ง `0.0.0.0/0` และ `::/0` ตั้งแต่ `plan` ตัว Mock Provider ใช้ทดสอบโดยไม่ต้องเปิด AWS

[GitHub required status checks](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches) · [Jenkins Pipeline REST API](https://plugins.jenkins.io/pipeline-rest-api) · [Terraform Provider Mocking](https://developer.hashicorp.com/terraform/language/tests/mocking)

## ผลตรวจรับบน GitHub

ทดสอบกับ [PR #13](https://github.com/ronnakrit303/software-support-tracker/pull/13) ที่ commit `80ce050a745b68320a7ca874645daebe15e7c41b` วันที่ 2026-12-26 ตั้ง `jenkins/pr/pip-audit` และ `jenkins/pr/gitleaks` เป็น Required Checks ของ `main` และเปิดให้กฎใช้กับผู้ดูแล Repo ด้วย GitHub รับสถานะจาก Host ที่ยืนยันตัวตนผ่าน GitHub CLI

| กรณี | Jenkins | ผลที่ GitHub รายงาน |
| --- | --- | --- |
| รันปกติหลังเปิดกฎ | [Build 3](http://127.0.0.1:8095/job/pull-request-ci/3/) | ทั้งห้าขั้นผ่าน สถานะ Merge `CLEAN` |
| pip-audit เจอ dependency จาก fixture แบบตรวจเฉพาะ metadata | [Build 4](http://127.0.0.1:8095/job/pull-request-ci/4/) | pip-audit ล้มเหลว อีกสี่ขั้นผ่าน สถานะ Merge `BLOCKED` |
| Gitleaks พบข้อความจำลองที่สร้างในไฟล์ชั่วคราว | [Build 5](http://127.0.0.1:8095/job/pull-request-ci/5/) | Gitleaks ล้มเหลว อีกสี่ขั้นผ่าน สถานะ Merge `BLOCKED` |

Terraform Validate ผ่านและ Mock Tests ผ่าน 3 กรณี รวมการปฏิเสธ Public SSH ทั้ง IPv4 และ IPv6 ตรวจ Controller มี Executor 0 ตัว ขณะที่ PR Agent มี Executor 1 ตัว Agent ผ่านการตรวจว่าไม่มี AWS Deploy credential และไม่มี Host Bind Mount ส่วน PR สำหรับตรวจ Gate ปิดหลังบันทึกผล

รอบแรก pip-audit พบ `PYSEC-2026-1845` ใน pytest 9.0.2 จึงอัปเดตเป็น 9.0.3 และทดสอบผ่าน 34 กรณี [PyPA advisory](https://github.com/pypa/advisory-database/blob/main/vulns/pytest/PYSEC-2026-1845.yaml)

## ตรวจรับ PR #14

[Jenkins Build 6](http://127.0.0.1:8095/job/pull-request-ci/6/) ตรวจ PR `14` ที่ Commit `1a3d14f257dfbd4dd364e37327dcb5c28f8488b2` ผ่าน Ruff, pip-audit, Gitleaks, pytest 34 กรณี และ Terraform Mock Tests 3 กรณี ตรวจประวัติ Commit Status บน GitHub แล้วตรงกับผลของ Builds 3–5 สำหรับ Merge Gate ทั้งสองกรณี

ดู SHA และ Required Checks ที่ใช้ก่อน Merge จาก [PR #14](https://github.com/ronnakrit303/software-support-tracker/pull/14)

Build 7 ผ่านบน Commit `7085815` แต่ตัวส่งสถานะได้รับ HTTP error ระหว่างอ้างถึงคิว Jenkins จึงกู้ Build จาก Queue ID เมื่อรายการคิวตอบ 404 และให้ตัวรับงานลองใหม่เมื่อผลเดิมเป็น `ERROR` ทดสอบว่าตัวส่งผลเลือก Build ของ Queue ID เดิมแม้มี Build ใหม่กว่าอยู่ในรายการ
