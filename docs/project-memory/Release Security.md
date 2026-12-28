# Release Security

เริ่มจาก [Issue #33](https://github.com/ronnakrit303/software-support-tracker/issues/33) เพื่อใช้ Trivy ตรวจ Docker Image ก่อน Jenkins เปิด Archive ให้ Deploy และบันทึกหลักฐานการแก้ช่องโหว่จริงหนึ่งเคสบน Staging ดูเส้นทางเดิมและขั้นกู้คืนใน [[Staging Rehearsal]]

## Gate และหลักฐาน

- ให้ Release Agent สแกน `good.tar.gz` และ `rollback.tar.gz` ที่ Jenkins สร้างและ Smoke Test แล้ว โดยตรวจ SHA-256 ของ Archive เทียบกับ Manifest ในกรณี Docker รายงาน OCI manifest digest ตรวจว่า manifest นั้นอ้าง image config เดียวกับที่ Trivy สแกน
- ตรึง Docker Image ของ Trivy 0.77.0 ด้วย Digest อัปเดตฐานข้อมูลช่องโหว่หนึ่งครั้งต่อ Build แล้วใช้ฐานข้อมูลเดียวกันกับทั้งสอง Archive สแกนใน Container ที่ไม่มี network และไม่มี Docker socket โดย mount Archive แบบอ่านอย่างเดียว
- เก็บ Trivy JSON และ CycloneDX SBOM เป็น Jenkins Artifacts พร้อม `security-evidence/summary.json` สรุปผลและ hash ของหลักฐาน ต่อให้ gate ไม่ผ่านก็เก็บรายงานที่สร้างเสร็จแล้ว
- บล็อก `CRITICAL` ที่มีเวอร์ชันแก้แล้ว รวมถึงกรณี scanner หรือการตรวจหลักฐานล้มเหลว Finding ที่เหลืออยู่ในรายงานเพื่อทบทวนตามผลกระทบ เมื่อผ่านให้ Manifest เชื่อมไปยังสรุปด้วย SHA-256 แล้วจึง Archive ไฟล์ที่ใช้ Deploy
- ใช้เฉพาะ Staging สำหรับการตรวจครั้งนี้ และพัก [Issue #8](https://github.com/ronnakrit303/software-support-tracker/issues/8) ตามเดิม

[Trivy Container Image](https://trivy.dev/docs/latest/guide/target/container_image/) · [Trivy SBOM](https://trivy.dev/docs/latest/guide/supply-chain/sbom/)

## เคสที่เลือกสำหรับ Staging

- Baseline คือ Archive ของ Jenkins Release Build #6 จาก `8a0ef66` ที่ SHA-256 ตรงกับหลักฐานตอน Deploy ตรวจ Image ที่กำลังรันบน Staging ก่อนเริ่มแล้วว่าเป็น `sha256:5bf91c0a3e1f9dd61be0a966618c6cfc414c650abf88df0cd891a0f22f6ccaf5`
- Trivy พบ `CVE-2026-114613` ระดับ `HIGH` ใน `msgpack` 1.1.2 ซึ่งอยู่ในไลบรารีที่ `pip` พกมาจาก Python base image ผู้ดูแลระบุว่าแก้แล้วใน 1.2.3 แอปไม่มี dependency โดยตรงบน MessagePack จึงเลือกถอด `pip` หลังติดตั้งและตรวจ dependencies ใน Dockerfile แล้วประเมินผลจาก Image ที่สร้างใหม่ [Advisory ของ msgpack](https://github.com/advisories/GHSA-j586-36cw-2gc2)
- ก่อนแก้ Trivy รายงาน 293 findings และ SBOM มี 136 components สแกนสำเนา Archive โดยไม่รัน Image เดิมซ้ำ รายงานอยู่ใน `data/release-security/before.json` และ `data/release-security/before.cyclonedx`
- Jenkins Review Build #1 หยุดที่ขั้น Trivy เพราะตัวเลือก CLI อยู่ผิดตำแหน่ง และยืนยันจาก Jenkins API ว่าไม่มี Release Archive ให้ดาวน์โหลด แก้ตำแหน่งตัวเลือกแล้วรันใหม่ ดูรายละเอียดใน [Draft PR #42](https://github.com/ronnakrit303/software-support-tracker/pull/42)

### ผลสแกนก่อนและหลัง

| รายการ | ก่อนแก้ · Build #6 | หลังแก้ · Review Build #2 |
| --- | --- | --- |
| `CVE-2026-114613` | พบใน `msgpack` 1.1.2 | ไม่พบ finding และ SBOM ไม่มี `msgpack` |
| Findings ที่ Trivy รายงาน | 293 | 285 |
| ระดับ `HIGH` | 24 | 19 |
| ระดับ `CRITICAL` | 2 | 2 |
| Components ใน SBOM | 136 | 117 |

ทั้งสองรอบใช้ Trivy 0.77.0 และชุดข้อมูลช่องโหว่ที่อัปเดต `2026-12-28T01:20:46.319750264Z` เก็บผลหลังแก้และ SBOM ของทั้ง `good` และ `rollback` ใน Artifacts ของ Review Build #2 ผลสรุปอยู่ใน `data/release-security/review-summary.json`

สองรายการ `CRITICAL` ที่ยังแสดงใน Debian 12 ไม่มี fixed version ในผลสแกน `CVE-2025-7458` ใน `libsqlite3-0` และ `CVE-2023-45853` ใน `zlib1g` ผู้ดูแล Debian ระบุว่า Bookworm ไม่ได้ build MiniZip จาก `zlib` ให้ติดตามการประเมินรายแพ็กเกจและ advisory ใหม่ใน [Issue #41](https://github.com/ronnakrit303/software-support-tracker/issues/41) [Debian sqlite3 advisory](https://security-tracker.debian.org/tracker/CVE-2025-7458) · [Debian zlib advisory](https://security-tracker.debian.org/tracker/CVE-2023-45853)

### ผล Deploy บน Staging

- Jenkins Review Build #2 ใช้ commit `a494ad4408ac4b726284a962c5725eb3fc43fb4d` และจบ `SUCCESS` ใช้ Review Job แยกที่รับเฉพาะ commit ของรอบซ้อม ส่วน Release Job ปกติใช้การตรวจว่า commit อยู่บน `main` ตามเดิม
- ตรวจ SHA-256 ของ Archive `2ddcbd905f2f2760daf31a2128d43db45358c1bda8301d3aeced77a75e4a7e7d` ตรงกับ Manifest และ S3 Object Version ที่ส่งผ่าน SSM Image ที่รันบน Staging ตรงกับ Jenkins เป็น `sha256:3c95007caf5533a5df3fd9c03cf0a0957d2b997c0aae76ec2ffe29c32c8d8ea4`
- ใช้ 11 วินาทีจน Healthy ตรวจ HTTPS ด้วย Internal CA จากภายนอก, `/health` อ่าน SQLite เดิมและ Snapshot ทั้งสาม `fresh` และ `/compare` ของ Staging แสดงครบสามเวอร์ชัน ตรวจ Public `/health` ก่อนและหลัง และยืนยัน Public ยังใช้ Image เดิม ไม่มีคำขอ `/compare` บน Public และไม่อ่านยอดผู้ใช้
- ผลดิบอยู่ใน `data/release-security/staging-release-result.json` และ Jenkins `staging-release-security-review/2/` เก็บรายงานก่อน–หลังไว้ในเครื่อง ส่วน Repo เก็บผลสรุปและค่า hash ที่ใช้ตรวจย้อนกลับ

### ตรวจซ้ำหลังรับ PR

1. หลัง Merge ให้ลงทะเบียน Release Pipeline จาก `main` ด้วย `python -m ci.staging.register_agent --job-only` หาก Controller ยังโหลด Pipeline รุ่นก่อน เชื่อม Release Agent ตาม [[Staging Rehearsal]]
2. รัน Release Job ด้วย SHA ที่อนุมัติ ตรวจ `security-evidence/summary.json` ว่าผ่านและ Image ID กับ SHA-256 ตรงกับ `release/manifest.json` ใช้ digest ของ summary และรายงานเพื่อตรวจไฟล์ที่ดาวน์โหลดจาก Jenkins
3. หาก Gate หยุด ให้ดูผล JSON ที่ Jenkins เก็บก่อนตัดสินใจ ตรวจ advisory ของผู้ดูแล แล้วเปิด Issue พร้อม package, Image ID, เวอร์ชันที่กระทบ และแนวทางแก้ เมื่อแก้แล้ว Build ใหม่และใช้ Release จาก Build ที่ผ่านตามขั้นตอนเดิม

### ผลตรวจรับ Issue #33

- ตรวจลำดับ Jenkinsfile และยืนยันจาก Jenkins ว่า Review Build #1 ที่ Trivy ล้มเหลวไม่มี `release/` Artifacts ส่วน Build #2 จบ `SUCCESS` มีรายงานและ SBOM ครบทั้งสอง Image และ checksum ตรงกับ Security Summary
- ตรวจ checksum ของ Build #6, ตัวระบุ Image เดิมกับ Trivy report และผลสแกน Candidate ทั้งสอง Image ยืนยันว่าไม่พบ `CVE-2026-114613` แล้ว รายการที่เหลือติดตามใน [Issue #41](https://github.com/ronnakrit303/software-support-tracker/issues/41)
- เทียบหลักฐาน Jenkins, S3 Object Version, Image ID ที่รันจริงบน Staging, External HTTPS และ SQLite ก่อนรับงาน ใช้ผลซ้อมเดิมสำหรับการตรวจรับ และเก็บ [Issue #8](https://github.com/ronnakrit303/software-support-tracker/issues/8) เปิดไว้โดยพักเก็บยอด
- รัน Ruff และ pytest ซ้ำ ผ่านครบ 60 กรณี ดู Commit Status สำหรับ `pip-audit` และ `Gitleaks` ที่ [PR #42](https://github.com/ronnakrit303/software-support-tracker/pull/42)

## งานถัดไป

| Issue | ผลที่ต้องการ |
| --- | --- |
| [#34 · Deploy Role](https://github.com/ronnakrit303/software-support-tracker/issues/34) | Deploy ด้วย STS Session อายุสั้น ทดลองทั้งการอนุญาตและการปฏิเสธสิทธิ์นอกขอบเขต |
| [#35 · Threat Model](https://github.com/ronnakrit303/software-support-tracker/issues/35) | เชื่อม trust boundary ของ Release กับความเสี่ยง Control และผลตรวจ |
| [#36 · SAST](https://github.com/ronnakrit303/software-support-tracker/issues/36) | ตรวจโค้ด Python บน PR Agent พร้อมเกณฑ์ triage |
| [#37 · DAST](https://github.com/ronnakrit303/software-support-tracker/issues/37) | ตรวจเว็บที่รันจริงแบบ passive ในสภาพแวดล้อมทดสอบที่จำกัดเป้าหมาย |
| [#38 · Public Monitoring](https://github.com/ronnakrit303/software-support-tracker/issues/38) | แผนค่าใช้จ่ายและการแจ้งเตือน HTTPS กับ Snapshot ต่อเนื่อง แยกจากการวัดยอด |
| [#39 · Security Events](https://github.com/ronnakrit303/software-support-tracker/issues/39) | เชื่อมเหตุการณ์ Deploy หนึ่งเส้นทาง และซ้อมอ่านเหตุแจ้งเตือนใน Staging |
| [#40 · Enterprise Controls](https://github.com/ronnakrit303/software-support-tracker/issues/40) | ประเมิน Kubernetes lab, WAF, CNAPP, SSO และหลักฐาน Audit ตามความเสี่ยงกับงบ |
| [#41 · Deployed Image Inventory](https://github.com/ronnakrit303/software-support-tracker/issues/41) | ติดตาม Image ที่รันจริงและตรวจ advisory ใหม่หลัง Deploy |
