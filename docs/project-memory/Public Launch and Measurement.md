# Public Launch and Measurement

หลักฐานและแผนวัดผลสำหรับ [Issue #8](https://github.com/ronnakrit303/software-support-tracker/issues/8) เจ้าของอนุมัติเปิดเว็บไซต์บน EC2 เดิมแล้ว [Software Support Tracker](https://software-support-tracker.duckdns.org/)

## Public Release ของ UI จาก PR #60 · 2026-12-30

- ปล่อยตาม [Issue #63](https://github.com/ronnakrit303/software-support-tracker/issues/63) ใช้ Image เดียวกับที่ผ่าน [[Staging Rehearsal]] จาก Jenkins Release Build #8 ที่ `777f9c8` ตรวจ Trivy และ SBOM จาก Jenkins เทียบ Image ID กับ Staging และตรวจ SHA-256 ของ Archive `bfe1224c9371b9859c6d85102acac4e2dbf9bbf2533ac4647c7a7f875c7e8d6f` ก่อนส่งไป S3 prefix ของ Public
- SSM ดึง Archive ด้วย Object Version ตรวจ checksum และ Image ID แล้วสลับเฉพาะ Public web จน Healthy ใน **7 วินาที** ตรวจ Container ของ Staging ว่าเป็นตัวเดิม Public ใช้ Docker gateway ที่กำหนดไว้และพอร์ต backend ที่ loopback รัน Updater ปกติหนึ่งรอบและยืนยัน Timer ยัง Active
- จากภายนอก HTTP เปลี่ยนเป็น HTTPS ด้วย `308` ใช้ TLS 1.3 ผ่าน trust store ปกติและตรวจชื่อโฮสต์ `/health` ตอบ `200` ฐานข้อมูลอ่านได้และ Snapshot ของ Ubuntu, Python และ PostgreSQL สดครบ
- Chrome ที่ 390 พิกเซลตรวจหน้าแรก ค้นหา กรณีไม่พบผล และส่ง Node.js 22 ไป Compare และ Planner ทั้งสี่หน้าตอบ `200` วันที่ 30 เม.ย. 2027 แสดงทั้ง Compare และ Planner สลับไทยแล้วยังคงเวอร์ชัน สเกลกราฟและตารางอ่านได้โดยไม่ล้นจอ
- พักตัวนับก่อนทดสอบ `/compare` ตรวจว่า Container ใช้ตัวแปร Host ว่างและยืนยันแบบ read-only ว่าไฟล์ SQLite เดิมกับยอดรายวันเท่ากันก่อนสลับ Image ก่อนเริ่มทดสอบ และหลังทดสอบ Issue #38 และ #8 ยังเปิดอยู่ หลักฐานรวมถึงภาพมือถือเก็บที่ `data/public-pr60/`

## Public Release ของ UI จาก PR #26 · 2026-12-28

- ใช้ Image เดียวกับที่ผ่าน [[Staging Rehearsal]] จาก Jenkins Release Build #6 ที่ `8a0ef66` ตาม [Issue #30](https://github.com/ronnakrit303/software-support-tracker/issues/30) SSM โหลด S3 Object Version ที่ตรวจ SHA-256 `1904036b85e24cae01f66c27f9ce0ed82c6e65dde4b5b47a373edea7c0dba34c` แล้วตรวจ Image ID ใช้ **7 วินาที** ตั้งแต่สลับ Public web จน Healthy
- ตรวจจากภายนอกว่า HTTP ตอบ `308` ไป HTTPS ใบรับรองผ่าน Trust Store ปกติบน TLS 1.3 `/health` อ่านฐานข้อมูลได้และ Snapshot ทั้งสามเป็น `fresh` หน้าแรก `/compare` และ `/upgrade-plan` ตอบ `200`
- ตรวจ Chrome ที่ 390 พิกเซลผ่าน Local Proxy ที่ยืนยัน TLS ของ Public และใช้ Host สำหรับ Smoke Test ค้น Ubuntu, Python และ PostgreSQL ได้ครบ มีสถานะเมื่อไม่พบผล และส่ง Ubuntu 22.04, Python 3.11, PostgreSQL 15 จาก `/compare` ไป Planner โดยไม่ล้นแนวนอน
- ยืนยัน Host จาก URL ในแบบฟอร์มก่อนทดสอบ `/compare` ใช้ SQLite เดิมและเปิดตัวนับสำหรับ Host จริงตลอดรอบตรวจ ยอดสะสมแบบ read-only เท่ากับ **5 ก่อนตรวจ, 5 หลัง HTTP Smoke Test และ 5 หลังตรวจมือถือ** ตัวเลขนี้ใช้ยืนยันการปล่อยและยังไม่ใช่ผลจับเวลา Public updater timer ยัง Active และ Staging Container ยังเป็นตัวเดิม ผลดิบอยู่ใน `data/public-launch/catalog-interface-result.json`

## Public Release ของ Upgrade Planner · 2026-12-27

- ปล่อยตาม [Issue #24](https://github.com/ronnakrit303/software-support-tracker/issues/24) ใช้ Image ที่ผ่าน [[Staging Rehearsal]] จาก Jenkins Release Build #5 ที่ `46da15b` ดึง S3 Object Version ที่ตรวจแล้วผ่าน SSM ตรวจ SHA-256 กับ Image ID และสลับ Public web จน Healthy ใน **7 วินาที**
- ตรวจจากภายนอกว่า HTTP ตอบ `308` ไป HTTPS โดยใบรับรองผ่าน Trust Store ปกติบน TLS 1.3 `/health` ตอบ `200` และ Snapshot ทั้งสามเป็น `fresh` `/compare` กับ `/upgrade-plan` ตอบ `200` สำหรับ Ubuntu 22.04, Python 3.11 และ PostgreSQL 15 แสดงกำหนดและผลที่คาดไว้
- สำหรับ Smoke Test ของ `/compare` ใช้ TLS ที่พอร์ต 443 กับชื่อจริง และส่ง HTTP Host ที่มีพอร์ตทดสอบ ยืนยันจาก URL ในแบบฟอร์มว่า FastAPI ได้รับ Host ดังกล่าวก่อนเรียก `/compare` ตัวนับยังเปิดสำหรับ Host ของผู้ใช้จริง ตรวจ SQLite เดิมแบบอ่านอย่างเดียวพบ **1 ก่อนและหลัง** การทดสอบรอบนี้ ตัวเลขนี้เป็นยอดสะสมเพื่อยืนยันการทดสอบและยังไม่ใช่ผลทดลองจับเวลา
- Public updater timer ยัง Active และ Container ของ Staging ยังตรงกับก่อนปล่อย ผลดิบอยู่ใน `data/public-launch/upgrade-planner-result.json` เก็บ Issue #8 เปิดไว้จนได้ผลทดลองตาม [[Paired Timing Study]]

## ผลเปิด Public pilot

- [PR #17](https://github.com/ronnakrit303/software-support-tracker/pull/17) ผ่าน Jenkins PR Build #29 ทั้งห้า Checks ที่ Head `ddad079` รวม Required Checks `pip-audit` และ `gitleaks` แล้ว Merge โดยเก็บ Issue #8 เปิดไว้เพื่อวัดผลจริง
- Jenkins Release Build #4 จาก Commit `f964503c78e5fe0e22d2ccc8ba6eee9bdc37f0e7` บน `main` จบ `SUCCESS` ใช้ AWS CLI ฝั่งเครื่องเจ้าของส่ง Archive ที่ Jenkins ตรวจแล้วไปยัง S3 แบบมี Version และสั่ง SSM ให้ EC2 ดาวน์โหลด Version เดียวกัน ตรวจ SHA-256 และตรวจ Image ID หลัง Docker Load
- Public ใช้ Compose project `sst-public` ที่ Loopback `8001` มี SQLite และ systemd timer แยกจาก Staging ตรวจว่า EBS Mount ก่อนเริ่มบริการและบันทึก Caddy config สำหรับย้อนกลับ Public hostname ไปหน้า Probe ถ้าตรวจแอปไม่ผ่าน
- ยืนยันจากภายนอกว่า HTTP เปลี่ยนเส้นทางด้วย `308` ใบรับรอง Let's Encrypt ผ่าน Trust Store ปกติ `/health` ตอบ `200` และ Snapshot ของทั้งสามผลิตภัณฑ์เป็น `fresh` ตรวจ `/compare` ด้วย Ubuntu 22.04, Python 3.11 และ PostgreSQL 15 พร้อมวันที่สิ้นสุดตาม [[Lifecycle Rules]] และตรวจว่า CSS กับ URL ในฟอร์มใช้ HTTPS Staging Health ผ่านหลังสลับ Caddy
- เปิดตัวนับหลัง Smoke Test เวลา **09:45:40 น. วันที่ 27 ธันวาคม 2026** ตามเวลาไทย ยืนยันว่า Public web และ timer ทำงานหลังเปิดตัวนับ และ Export ครั้งแรกได้ 0 การเปรียบเทียบ ดูผลคำสั่งใน `data/public-launch/result.json` ซึ่งเก็บในเครื่อง ผลการจับเวลาและยอดตัดรอบยังรอการเก็บข้อมูล

## ผลตรวจ HTTPS ก่อนเปิดเว็บ

วันที่ 2026-12-27 ตามเวลาไทย ตั้ง `software-support-tracker.duckdns.org` ให้ชี้ไปยัง Elastic IP ของ EC2 ใน AWS Thailand แล้วตรวจ A record จาก `1.1.1.1` และ `8.8.8.8` ทั้งสองแห่งคืน IP ที่ตั้งไว้

เพิ่ม Site Block ของ Caddy ผ่าน SSM ให้ตอบข้อความตรวจที่ `/__https-check` สำรอง Config เดิม ตรวจ `caddy validate` แล้ว Reload และตรวจ Health ของ Staging ก่อนและหลัง จากภายนอก AWS พบว่า HTTP ตอบ `308` ไปยัง HTTPS ส่วน [หน้า HTTPS probe](https://software-support-tracker.duckdns.org/__https-check) ตอบ `200` ด้วย TLS 1.3 ใบรับรองของ Let's Encrypt ตรงกับชื่อและผ่านการตรวจด้วย Trust Store ปกติ โดยใบรับรองที่ตรวจมีวันหมดอายุ 2027-03-27 เวลา UTC

ระหว่างตรวจ Probe เส้นทาง `/`, `/compare` และ `/health` ตอบ `404` เมื่อได้รับอนุมัติแล้วจึงเปลี่ยน Site Block ของ Probe เป็น Reverse Proxy และตรวจเส้นทางของแอปจากภายนอกตามผลเปิด Public pilot ด้านบน

## ก่อนเปิดเว็บ

1. ให้เจ้าของโปรเจกต์ระบุ Subdomain, ผู้ดูแล DNS, ระยะเวลาเปิดทดลอง และงบก่อนเครดิต ตรวจสถานะ AWS Account Plan และค่าใช้จ่ายในช่วงดังกล่าวอีกครั้ง แผน 48 ชั่วโมงและ US$5 ใน [[AWS Staging Plan]] ใช้กับรอบซ้อม หาก Free account plan หมดอายุ การเข้าถึงทรัพยากรจะถูกระงับตามเงื่อนไขบัญชี [AWS Account Plans](https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/free-tier-plans.html)
2. ข้อเสนอสำหรับ Public pilot คือใช้ EC2 เดิมเมื่อเจ้าของอนุมัติ และตรวจพื้นที่ EBS, RAM และ CPU ก่อนเปิดพร้อมกับ Staging ใช้ Compose project `sst-public` บน `127.0.0.1:8001` และแยกโฟลเดอร์ `/var/lib/software-support-tracker/public-sqlite` บน EBS ที่ Mount แล้ว ให้ UID/GID `10001` เขียนได้ แยก Image ที่กำลังรัน, Updater Timer, Backup และการ Rollback จาก Staging ทั้งสองเว็บยังอาศัย EC2 และ EBS ชุดเดียวกัน
3. ใช้ Image จาก Release ที่ Jenkins ตรวจบน `main` และทำตามขั้นตอน S3/SSM ใน [[Staging Rehearsal]] เพื่อตรวจ checksum และ Image ID ก่อนใช้งาน ใช้ `compose.yaml` คู่กับ `compose.public.yaml` จาก Commit เดียวกัน ตั้ง `SUPPORT_TRACKER_IMAGE`, `SUPPORT_TRACKER_DATA_DIR` และ `SUPPORT_TRACKER_PORT=8001` ตาม Public pilot ตั้ง `SUPPORT_TRACKER_USAGE_HOST` เป็นค่าว่างสำหรับรอบ Smoke Test ก่อนนับยอด
4. รันคำสั่งด้านล่างจากโฟลเดอร์ Release บน EC2 หลัง Mount EBS และ Load Image คำสั่งชุดนี้เป็นขั้นตอนหลังอนุมัติ ให้ตั้ง Public systemd Service และ Timer ที่อ้างพาธและ Image ของ Public โดยเฉพาะ ให้เริ่มหลัง Data Mount และ Docker พร้อม ตรวจว่าบริการกลับมาได้หลัง Host Restart และ Timer ดึงข้อมูลตามรอบ

   ```bash
   docker compose -p sst-public -f compose.yaml -f compose.public.yaml config
   docker compose -p sst-public -f compose.yaml -f compose.public.yaml up -d --no-build --wait web
   docker compose -p sst-public -f compose.yaml -f compose.public.yaml run --rm --no-deps updater
   ```

5. ตั้ง A record ให้ชี้ Elastic IP ตรวจ AAAA ให้ตรงกับเส้นทางที่รองรับ ใช้ `ops/public/public.Caddyfile.example` เป็นตัวอย่าง Site Block โดยแทน `tracker.example.com` ด้วยชื่อที่อนุมัติและเก็บ Site Block ของ Staging ไว้ ตรวจ Caddy config ก่อน reload และให้ Caddy ออกใบรับรองสาธารณะ เว็บรับ HTTPS ที่ Caddy ส่วน Uvicorn รับจาก Loopback [Caddy Automatic HTTPS](https://caddyserver.com/docs/automatic-https)
6. จากเครือข่ายภายนอก ตรวจ Certificate ด้วย Trust Store ปกติ, HTTP Redirect, HTTPS `/health` อ่านฐานข้อมูลได้และ Snapshots ครบและเป็น `fresh` และ `/compare?ubuntu=22.04&python=3.11&postgresql=15` แสดงสถานะและกำหนดตาม [[Lifecycle Rules]] ตรวจว่า Caddy ไม่เปิด Access Log สำหรับ Site นี้ และ Public Overlay ใช้ `--no-access-log` สำหรับ Uvicorn [Caddy log](https://caddyserver.com/docs/caddyfile/directives/log) · [Docker Compose merge](https://docs.docker.com/compose/how-tos/multiple-compose-files/merge/)
7. เมื่อเจ้าของอนุมัติให้เริ่มเก็บผลหลัง Smoke Test ให้ตั้ง `SUPPORT_TRACKER_USAGE_HOST` เป็นชื่อจริง สร้าง Public web Container ใหม่ด้วย Compose ชุดเดิม แล้วบันทึกเวลาเริ่มสังเกตตาม `Asia/Bangkok` จากนั้นส่ง URL ให้กลุ่มทดลอง เมื่อจบรอบ ให้ Export ยอดและบันทึกเวลาตัดยอด สำรองไฟล์ข้อมูลของ Public ตามแผน แล้วหยุดหรือเปิดต่อภายในขอบเขตที่เจ้าของอนุมัติ

ถ้า Release มีปัญหา ให้ใช้ Image ก่อนหน้าของ `sst-public` บนฐานข้อมูล Public เดิมแล้วตรวจ HTTPS ซ้ำ หากต้องหยุดเปิดเว็บ ให้ถอดเฉพาะ Public Site Block ออกจาก Caddy ตรวจ Config และ Reload แล้วหยุด Public web และ Timer ตามแผน เก็บผลวัดและหลักฐานไว้สำหรับตรวจสอบ

## ยอดการเปรียบเทียบ

- [Issue #8](https://github.com/ronnakrit303/software-support-tracker/issues/8) กลับมาเปิดตัวนับ Public วันที่ 31 ธันวาคม 2026 เวลา **16:38:55 น. ตามเวลาไทย** ยืนยัน HTTPS, Snapshot สด และใช้ Image เดิมจาก Jenkins Release Build #9 ตัวนับก่อนเปิดมี 7 การเปรียบเทียบสะสมในวันที่ 27–29 ธันวาคม เก็บเป็นยอดตั้งต้นเพื่อหักจากยอดสะสมเมื่อตัดผลรอบใหม่ การตรวจเปิดตัวนับใช้ `/health` และ Export แบบอ่านอย่างเดียว ผลตรวจในเครื่องอยู่ที่ `data/public/issue8-resume-receipt.json`

- Snapshot จาก Public SQLite รอบแรกหลังเปิดเว็บ ครอบคลุม **27 ธันวาคม 2026 เวลา 09:45:40–09:50:14 น. ตามเวลาไทย** พบ **0 การเปรียบเทียบสำเร็จ** อ่านด้วยคำสั่ง Export จาก Container โดยไม่เรียกหน้าเปรียบเทียบ ช่วงนี้เป็นช่วงสั้นของวันและรอผลรอบวัดจริงเพิ่มเติม
- นับหนึ่งครั้งเมื่อ FastAPI สร้างผล `/compare` สถานะ 200 จากตัวเลือกเวอร์ชันที่ผ่านการตรวจอย่างน้อยหนึ่งรายการ และ Host ตรงกับชื่อ Public ที่ตั้งไว้ ผลที่ยังรอข้อมูลหรือมี Snapshot เก่านับได้เมื่อสร้างหน้าผลลัพธ์สำเร็จ
- เก็บเฉพาะวันที่ตามเวลาไทยและยอดรวมใน `lifecycle.comparisons.sqlite3` บน EBS เว็บไม่บันทึก IP, User-Agent, เวอร์ชันที่เลือก หรือรหัสผู้ใช้ลงตัวนับ เมื่อ SQLite เขียนไม่ได้ เว็บยังตอบผลเปรียบเทียบและลง Warning โดยไม่เก็บรายละเอียดคำขอ
- การโหลดซ้ำ, Bot และการเปิดลิงก์ตรงอาจเพิ่มยอดได้ การเขียนที่ล้มเหลวอาจทำให้ยอดต่ำกว่าจริง รายงานเป็นจำนวนครั้งที่แสดงผลสำเร็จ ใช้ `/health` สำหรับการเฝ้าดูระหว่างเก็บผล และทดสอบ `/compare` แบบอัตโนมัติบน Staging หลังเริ่มนับ
- คำสั่ง Export บน EC2 ใช้ Public Compose project และ Environment ชุดเดียวกับเว็บ แทนวันตัวอย่างด้วยวันเริ่มและวันสิ้นสุดจริง ระบุเวลาเริ่มและเวลาตัดยอดด้วยหากวันแรกหรือวันสุดท้ายเก็บไม่ครบวัน หากมีการศึกษาจับเวลาบน Public URL ให้นับคำขอเหล่านั้นในยอดรวมและระบุไว้ในรายงาน

  ```bash
  base=/opt/software-support-tracker-public
  docker compose -p sst-public --env-file "$base/public.env" \
    -f "$base/compose.yaml" -f "$base/compose.public.yaml" -f "$base/compose.runtime.yaml" exec -T web \
    python -m support_tracker.usage --from 2027-01-01 --through 2027-01-02
  ```

## จับเวลาผู้ใช้จริง

ใช้ข้อความโจทย์ เฉลย และกติกาบันทึกใน [[Paired Timing Study]] สำหรับผู้ดำเนินการทดลอง

1. ให้ผู้ร่วมทดลองแต่ละคนใช้ทั้งสองวิธีบนเครื่องและเครือข่ายเดียวกัน สลับลำดับ `docs-first` กับ `tracker-first` ให้ใกล้เคียงกัน เริ่มจากหน้าเปล่าและใช้ลิงก์ต้นทางชุดเดียวกันสำหรับแต่ละวิธี
2. โจทย์เดียวกันทั้งสองวิธีคือระบุสถานะและกำหนดสิ้นสุดการสนับสนุนมาตรฐานของ Ubuntu 22.04, Python 3.11 และ PostgreSQL 15 ให้ครบ ใช้วันประเมินเดียวกันและให้กติกา 90 วันก่อนเริ่ม จับเวลาตั้งแต่เริ่มเปิดเอกสารทางการหรือเว็บจนผู้ร่วมทดลองตอบครบ ตรวจคำตอบกับ [[Lifecycle Rules]] โดยแยก Ubuntu Pro ESM และรักษาความละเอียดวันที่ตามผู้ดูแลผลิตภัณฑ์
3. คัดลอก `ops/public/study.csv` ไปยัง `data/public/paired-results.csv` หนึ่งแถวต่อผู้ร่วมทดลอง บันทึกวัน ลำดับ เวลา และ `true` หรือ `false` แยกตามวิธี เก็บผลผิดและผลที่ทำไม่เสร็จ เวลาฝั่งที่ทำไม่เสร็จเว้นว่างได้ ไม่บันทึกชื่อหรือช่องทางติดต่อในไฟล์
4. รัน `python -m ops.public.summarize_study data/public/paired-results.csv` รายงานช่วงวันที่ จำนวนผู้ร่วมทดลองทั้งหมด จำนวนคู่ที่ตอบถูกทั้งสองวิธี จำนวนที่ผิดหรือทำไม่เสร็จแยกตามวิธี ค่ามัธยฐานของทั้งสองวิธีจากคู่ที่ถูก และมัธยฐานของเปอร์เซ็นต์ที่ลดลงรายคู่ ค่าติดลบหมายถึงวิธีใช้เว็บช้าลง ระบุผลของขนาดตัวอย่างและการจำคำตอบข้ามรอบ

[[Measurement Baseline]] บันทึกการวัดแบบสคริปต์ 3 รอบ มัธยฐาน **2.787 วินาที** สำหรับดึงและตรวจ HTML เอกสารทางการ ถ้าจะเปรียบเทียบผลแบบสคริปต์ ให้รันสองเส้นทางในช่วงเวลาและเครื่องเดียวกัน ตรวจคำตอบแบบเดียวกันทั้งสองเส้นทาง และแสดง Baseline จาก Issue #3 แยกตามวันที่ เปอร์เซ็นต์เวลาของผู้ใช้คำนวณจากเวลาของแต่ละคนที่ใช้ทั้งสองวิธีเท่านั้น

## หลักฐานที่จะเก็บหลังเปิดเว็บ

| หลักฐาน | สถานะ |
| --- | --- |
| การอนุมัติ Public URL และหลักฐาน HTTPS, Health และการเปรียบเทียบจากภายนอก | ผ่าน เปิดเว็บบน EC2 เดิมตามที่เจ้าของอนุมัติและตรวจเส้นทางจากภายนอกแล้ว |
| ช่วงเวลาและผลการจับเวลา พร้อม Baseline และจำนวนตัวอย่าง | แบบจับเวลาพร้อมตาม [[Paired Timing Study]] วันที่ 31 ธันวาคม 2026 มีผู้ร่วมทดลอง 0 คน |
| วันเวลาเริ่มและตัดยอด พร้อมจำนวนการเปรียบเทียบที่สำเร็จ | กลับมาเปิดนับ 31 ธันวาคม 2026 เวลา 16:38:55 น. ตามเวลาไทย จากยอดสะสมเดิม 7 ครั้ง รอตัดยอดรอบใหม่ |
| Portfolio Evidence และ Issue ติดตามปัญหาที่พบจากการใช้งาน | รอหลักฐานจริง |

ใช้ประโยคใน Portfolio เมื่อมีหลักฐานครบ เช่น “ลดเวลามัธยฐานรายคู่ในการตรวจสถานะซอฟต์แวร์สามเวอร์ชันลง X% จากผู้ร่วมทดลองที่ตอบถูกด้วยทั้งสองวิธี N คน และบันทึกการเปรียบเทียบสำเร็จ Y ครั้งในช่วงวันที่ A ถึง B” ถ้าผลวัดไม่พบว่าลดลง ให้รายงานตัวเลขที่ได้ตามจริง
