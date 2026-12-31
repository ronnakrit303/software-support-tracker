# Deployed Release Inventory

[Issue #41](https://github.com/ronnakrit303/software-support-tracker/issues/41) ตรวจ Image ที่กำลังรันบน Staging ตั้งแต่แหล่ง Release ถึงผล Trivy รอบใหม่ ดูประวัติการ Deploy ใน [[Deployment Security Events]]

## Image ที่ยืนยันแล้ว

| หลักฐาน | Staging |
| --- | --- |
| ตรวจ Docker บน Staging | 29 ธันวาคม 2026 เวลา 05:37:57 UTC, `sst-staging-web-1` กำลังรัน Image เดียวกันทั้งก่อนและหลัง rescan |
| แหล่ง Release | Jenkins `staging-release` Build #7 จบ `SUCCESS` สำหรับ commit `5651ca28323c4a8382ca032fd4fb67dd030cde9f` |
| Docker Image ID | `sha256:d06e4a8397823159a46a8b4bb7aa4ae568f15b0ee77e6aa91f1e7a0146cba441` |
| SHA-256 ของ `good.tar.gz` | `ce92c494b342e5be491196902d14126e6e918bceea8230f35d48e92707b17b27` ตรงกับ Jenkins manifest |
| SHA-256 ของ CycloneDX SBOM | `e4b0d3dc67a372c2fd656ab42bf04450b146a390e15f343a7e6d5e528280bef1` ตรงกับ Jenkins security summary มี 117 components |

Image ID ที่ Docker รายงานเป็น OCI manifest digest ส่วน Trivy รายงาน config digest สคริปต์ตรวจความเชื่อมโยงจาก Archive เดียวกัน และเทียบ hash ของรายงานเดิมกับ summary ที่ manifest อ้างถึง

## ผล Trivy รอบใหม่

ใช้ Trivy 0.77.0 digest เดียวกับ Jenkins อัปเดตฐานข้อมูลจาก 28 ธันวาคม เวลา 01:20 UTC เป็น 29 ธันวาคม 2026 เวลา 01:15 UTC แล้วสแกนสำเนา Archive ที่ตรวจ checksum แบบ offline

| รายการ | ตอน Build #7 | Rescan |
| --- | ---: | ---: |
| Findings ที่ไม่ซ้ำกันในรายงาน | 285 | 287 |
| `CRITICAL` | 2 | 2 |
| `HIGH` | 19 | 19 |
| `UNKNOWN` | 29 | 31 |
| `CRITICAL` หรือ `HIGH` ที่ Trivy ระบุเวอร์ชันแก้สำหรับ Image นี้ | 0 | 0 |

เพิ่ม 2 รายการใน `perl-base` โดยรายการเดิมไม่มีรายการหายหรือเปลี่ยนระดับ สถานะ หรือเวอร์ชันแก้ หลักฐานอยู่ใน `data/deployed-release-reassessment/reassessment.json` และรายงาน `rescan.trivy.json` SHA-256 `addd8df6e929ec6993f06aa08f0b4ace20b7083193cd2b46575da49c10e3e3a9`

## รายการที่ต้องทบทวน

ผู้รับผิดชอบคือผู้ดูแล Release ทบทวนครั้งถัดไปวันที่ **5 มกราคม 2027** หรือทันทีเมื่อ Debian ออก fix หรือเปลี่ยน Image รายการนี้บันทึกผลประเมินรอบ Staging สำหรับให้เจ้าของตรวจ

| Finding และเวอร์ชันที่ตรวจพบ | หลักฐานลดความเสี่ยงและสิ่งที่ติดตาม |
| --- | --- |
| `CVE-2025-7458` · `libsqlite3-0` `3.40.1-2+deb12u2` · Trivy `CRITICAL` | Debian ยืนยัน Bookworm เวอร์ชันนี้ยังได้รับผลกระทบ โค้ด [storage.py](../../support_tracker/storage.py) ใช้คำสั่ง SQL ตายตัว และ [web.py](../../support_tracker/web.py) รับตัวเลือกเวอร์ชันผ่านหน้าเว็บ ติดตาม fix ของ Bookworm หรือทดสอบ base image ที่แก้แล้วบน Staging. [Debian advisory](https://security-tracker.debian.org/tracker/CVE-2025-7458) |
| `CVE-2023-45853` · `zlib1g` `1:1.2.13.dfsg-1+deb12u1` · Trivy `CRITICAL` | Debian ระบุว่า Bookworm ไม่ build MiniZip จาก source package `zlib` และ SBOM ของ Image นี้ไม่มีรายการ `minizip` หรือ `pyminizip` เก็บผลนี้ใช้ประเมินการเข้าถึงองค์ประกอบที่กระทบ และทบทวนเมื่อ SBOM เปลี่ยน. [Debian advisory](https://security-tracker.debian.org/tracker/CVE-2023-45853) |
| `CVE-2026-147836` และ `CVE-2026-147837` · `perl-base` `5.36.0-7+deb12u4` · Trivy `UNKNOWN` | Debian ระบุ source package `perl` เวอร์ชัน Bookworm นี้ว่ายังได้รับผลกระทบ SBOM มี `perl-base` ส่วนการตรวจแอป, Dockerfile และ Compose ไม่พบการเรียก Perl ในทางรันปกติ ติดตาม fix ของ Bookworm และประเมินการใช้งานแพ็กเกจอีกครั้งเมื่อ Image เปลี่ยน. [Debian 147836](https://security-tracker.debian.org/tracker/CVE-2026-147836) · [Debian 147837](https://security-tracker.debian.org/tracker/CVE-2026-147837) |

## ตรวจและติดตามรอบถัดไป

1. ตรวจ Staging Image ID ผ่าน SSM แบบอ่านอย่างเดียว แล้วดาวน์โหลด manifest, Archive, security summary, baseline report และ SBOM จาก Build ที่ตรงกัน
2. อัปเดต Trivy DB ใน cache แยก แล้วสแกน Archive แบบ offline ด้วย `trivy image --input good.tar.gz --skip-db-update --offline-scan --scanners vuln --format json` เก็บผลที่ `rescan.trivy.json` กับฐานข้อมูล `cache/db/metadata.json` รัน `python -m ci.staging.reassess_release data/deployed-release-reassessment` จากราก Repo เพื่อยืนยัน digest และสรุปผลต่าง
3. ตรวจรายสัปดาห์และหลังเปลี่ยน Release หรือพบ advisory ที่เกี่ยวข้อง ให้ความสำคัญกับสิ่งที่กระทบทางรันจริงและมี fix ใช้ combined key `environment/ecosystem/package/CVE` ค้นในรายการนี้และ GitHub ก่อนเปิดงานแก้ อัปเดต finding เดิมเมื่อ Image, เวอร์ชัน, fix หรือความเสี่ยงเปลี่ยน และเปิด Issue แยกเมื่อมีขอบเขตแก้ที่ชัด

การซ้อมรอบนี้อ่านและสแกนเฉพาะ Staging โดยใช้ Archive ที่ตรวจแล้ว ส่วน Issue #38 ยังเปิดรอตรวจจบ pilot และ Issue #8 ยังเปิดพร้อมพักเก็บยอด

## Build #9 · ตรวจ Staging และ Public วันที่ 31 ธันวาคม 2026

[Issue #79](https://github.com/ronnakrit303/software-support-tracker/issues/79) ตรวจผ่าน SSM ว่า Web Container ทั้งสองใช้ Jenkins Release Build #9 จาก `e05a9dc` และ Image ID `sha256:52048fbbd9b4d90414d6d677824bcb34ac90d5be28328aa09949a9a1cdf2a9a1` เดียวกัน อ่าน OCI manifest ใน Archive เพื่อยืนยันว่าอ้างถึง Config ID `sha256:b5e2599f919eb165dd661d7e9d308840812e07bbabd0b9a21335cea4e55e995b` ที่ Trivy รายงาน ตรวจ SHA-256 ของ Archive, รายงาน Trivy เดิมและ CycloneDX SBOM **117 components** กับ Jenkins manifest และ security summary แล้ว

| รายการ | ตอนสร้าง Build #9 | สแกนซ้ำ |
| --- | ---: | ---: |
| Findings ที่ไม่ซ้ำกัน | 297 | 303 |
| `CRITICAL` | 2 | 2 |
| `HIGH` | 19 | 20 |
| `MEDIUM` | 138 | 154 |
| `LOW` | 104 | 104 |
| `UNKNOWN` | 34 | 23 |
| `CRITICAL` หรือ `HIGH` ที่ Trivy ระบุเวอร์ชันแก้ในรายการนี้ | 0 | 0 |

ใช้ Trivy 0.77.0 digest เดียวกับ Jenkins สแกน Archive เดิมแบบ offline หลังอัปเดตฐาน advisory จาก 30 ธันวาคม เวลา 07:18 UTC เป็น 31 ธันวาคม เวลา 07:08 UTC ใช้ path `/input/good.tar.gz` เหมือนตอน Build เพื่อให้จับคู่ Target ในรายงานได้ถูกต้อง ผลต่างเป็นรายการใหม่ 6 รายการใน `libsqlite3-0` ทั้งหมดเป็น `UNKNOWN` และรายการเดิมเปลี่ยนจาก `UNKNOWN` เป็น `MEDIUM` 16 รายการกับ `HIGH` 1 รายการ รายงานอยู่ใน `data/reassess-build9-recovery/reassessment.json` และ `rescan.trivy.json` [วิธีสแกน Container Image ด้วย Trivy](https://trivy.dev/docs/latest/target/container_image/)

| รายการติดตาม | ผลทบทวนสำหรับ Image ที่รันจริง |
| --- | --- |
| `CVE-2026-159452` · `libsqlite3-0` · เปลี่ยนเป็น `HIGH` | Debian ระบุ Bookworm `3.40.1-2+deb12u2` ว่ายังได้รับผลกระทบ สคีมาของแอปใช้ตาราง SQLite ทั่วไป ติดตามแพ็กเกจรุ่นแก้และตรวจซ้ำเมื่อเปลี่ยนฐาน Image [Debian Security Tracker](https://security-tracker.debian.org/tracker/CVE-2026-159452) |
| `CVE-2025-7458` · `libsqlite3-0` · `CRITICAL` | Debian ยังระบุแพ็กเกจ Bookworm ที่ติดตั้งเป็น vulnerable และ Trivy ไม่ระบุเวอร์ชันแก้สำหรับรายการนี้ ตรวจซ้ำตามรอบทบทวนเดิมหรือหลังเปลี่ยน Image [Debian Security Tracker](https://security-tracker.debian.org/tracker/CVE-2025-7458) |
| `CVE-2023-45853` · `zlib1g` · `CRITICAL` | Debian ระบุว่า zlib ของ Bookworm ไม่ build MiniZip และ SBOM ของ Build #9 ไม่พบ Minizip component คงรายการไว้เพื่อทบทวนเมื่อ SBOM เปลี่ยน [Debian Security Tracker](https://security-tracker.debian.org/tracker/CVE-2023-45853) |

ผลกู้ Backup และผลตรวจหลังซ้อมอยู่ใน [[Staging Rehearsal]]
