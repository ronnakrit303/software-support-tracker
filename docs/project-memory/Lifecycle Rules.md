# Lifecycle Rules

กฎสำหรับ Local MVP ตาม [Issue #2](https://github.com/ronnakrit303/software-support-tracker/issues/2) ตรวจเอกสารและตัวอย่าง API เมื่อ 2026-12-26 เขตเวลา Asia/Bangkok เจ้าของโปรเจกต์อนุมัติค่าเตือน 90 วันและเกณฑ์ข้อมูลล้าสมัย 48 ชั่วโมงตาม [[Decision Log]]

## ข้อมูลที่ยืนยันจากเอกสารทางการ

| Release cycle | กำหนดสิ้นสุด Standard | ความหมายและแหล่งอ้างอิง |
| --- | --- | --- |
| Ubuntu 22.04 LTS | พฤษภาคม 2027 (`2027-05`) | Standard security maintenance ของ Canonical ครอบคลุมแพ็กเกจใน Main ส่วน Ubuntu Pro มี Expanded Security Maintenance ถึงพฤษภาคม 2032 (`2032-05`) ตามเงื่อนไขของบริการ [Ubuntu Release Cycle](https://ubuntu.com/about/release-cycle) · [Ubuntu ESM](https://ubuntu.com/security/esm) |
| Python 3.11 | ตุลาคม 2027 (`2027-10`) | CPython อยู่ระยะ security และเผยแพร่ security fixes เป็น source-only ตามความจำเป็น ระยะนี้ยังนับว่ามี security support [Python Release Status](https://devguide.python.org/versions/) · [PEP 664](https://peps.python.org/pep-0664/) |
| PostgreSQL 15 | 11 พฤศจิกายน 2027 (`2027-11-11`) | PostgreSQL Global Development Group ระบุกำหนด final minor release ของ major 15 และแนะนำให้ใช้ minor release ล่าสุดของ major ที่ใช้อยู่ [PostgreSQL Versioning Policy](https://www.postgresql.org/support/versioning/) |

ณ วันที่ตรวจ ทั้งสาม release cycles แสดง `supported` สำหรับ Standard ตัวอย่างนี้ประเมิน lifecycle ของ release cycle เท่านั้น ผู้ใช้ยังต้องตรวจ patch ที่ติดตั้ง, ขอบเขต package และนโยบายของระบบที่นำ upstream ไปจัดจำหน่ายหรือให้บริการ

## จับคู่ Feed กับเอกสารทางการ

1. ใช้ [endoflife.date API v1](https://endoflife.date/docs/api/v1/) ดึงรายการที่ `/api/v1/products/{product}/` โดยอ่าน `result.releases` และจับคู่ด้วย product slug กับ `name` แบบข้อความ เก็บ cycle เป็น `22.04` สำหรับ Ubuntu, `3.11` สำหรับ Python และ `15` สำหรับ PostgreSQL เวอร์ชันตั้งแต่ 10 เป็นต้นไป
2. เทียบ `eolFrom` กับวันสิ้นสุด Standard และ `eoesFrom` กับ Extended เฉพาะเมื่อขอบเขตตรงกัน `eoasFrom` เป็นคนละ milestone จึงไม่นำมาปิด Standard security support คำนวณสถานะจากวันที่อ้างอิงของเราโดยไม่ใช้ `isEol` หรือ `isMaintained` เป็นผลลัพธ์โดยตรง
3. สำหรับแต่ละ cycle ให้ใช้วันที่และความละเอียดที่ยืนยันจากแหล่งทางการ ถ้า feed ระบุวันที่ละเอียดกว่าหรือไม่ตรงกัน ให้เก็บค่านั้นไว้สำหรับตรวจสอบและใช้ค่าทางการต่อ เช่น feed ของ Ubuntu 22.04 ให้ `2027-06-01` และ `2032-04-21` แต่ตาราง Canonical ให้เดือนพฤษภาคม 2027 และพฤษภาคม 2032 หาก feed ไม่ให้วันที่แต่มีวันที่ทางการที่ตรวจไว้ ใช้ค่าทางการได้
4. เก็บวันสิ้นสุดคู่กับลิงก์ทางการและความละเอียด `day` หรือ `month` ถ้าขอบเขตหรือวันที่ยังยืนยันไม่ได้ ให้เก็บค่าที่ใช้ตัดสินสถานะเป็น `null` และแสดง `unknown` จนตรวจเอกสารเพิ่ม รอบแรกมีข้อมูลทางการที่ตรวจไว้ครบสำหรับสาม cycle ในตาราง การเพิ่ม cycle ที่แสดงสถานะได้ต้องตรวจเอกสารของ cycle นั้นด้วย

## คำนวณสถานะ

ใช้วันที่ปฏิทินใน Asia/Bangkok จากเวลาอ้างอิงที่ส่งให้ระบบ Fixtures ระบุวันที่หรือ timestamp คงที่

| ค่า | ข้อความบนเว็บ | วันสิ้นสุดที่ระบุวันที่แน่นอน |
| --- | --- | --- |
| `supported` | ยังได้รับการสนับสนุน | เหลือมากกว่า 90 วัน |
| `near_eol` | ใกล้หมดการสนับสนุน | เหลือ 0–90 วัน รวมวันสุดท้ายที่ระบุ |
| `expired` | หมดการสนับสนุน | เลยวันสุดท้ายที่ระบุแล้ว |
| `unknown` | ยังยืนยันไม่ได้ | ไม่มีวันที่ทางการที่ใช้ได้ หรือวันที่อ้างอิงอยู่ในช่วงที่ยืนยันสถานะไม่ได้ |

- วันสิ้นสุดแบบ `day` คำนวณ `days_to_cutoff` โดยลบวันที่อ้างอิงจากวันสุดท้ายตามปฏิทิน ผลเป็นศูนย์ในวันสุดท้ายและติดลบหลังหมดอายุ หน้าเว็บใช้ข้อความตามสถานะ
- วันสิ้นสุดแบบ `month` แสดงเดือนและปี ก่อนเข้าเดือนดังกล่าวให้เตือน `near_eol` เมื่อถึง 90 วันก่อนวันที่ 1 ภายในเดือนนั้นให้แสดง `unknown` พร้อมข้อความว่าแหล่งทางการยังไม่ระบุวัน ส่วนวันแรกของเดือนถัดไปให้แสดง `expired` ค่า `days_to_cutoff` เป็น `null` ตลอดกรณีนี้เพื่อไม่สื่อว่าทราบจำนวนวันที่เหลือแน่นอน
- สถานะหลักใช้ Standard ส่วน Extended ของ Ubuntu Pro ใช้วันสิ้นสุดของบริการเป็นบรรทัดแยกและระบุว่าต้องตรวจว่าสมัครหรือเปิดใช้และ package อยู่ในขอบเขตบริการ เช่น Ubuntu 22.04 หลังพฤษภาคม 2027 แสดง Standard `expired` พร้อมข้อความว่าอาจมี ESM ถึงพฤษภาคม 2032 เมื่อเข้าเงื่อนไข ไม่รวม Legacy add-on ใน MVP
- เมื่อเรียงผลเทียบหลายรายการ ให้แสดง `expired` ก่อน `near_eol` แล้วตามด้วย `unknown` และ `supported` ผู้ใช้จึงเห็นรายการที่ควรตรวจอัปเกรดหรือหาหลักฐานเพิ่มก่อน

## Snapshot และการอัปเดต

- Updater ตรวจ HTTP, JSON, schema และ release cycles ต่อผลิตภัณฑ์ก่อนแทนที่ snapshot ทั้งชุดในการเขียนครั้งเดียว ปฏิเสธผลลัพธ์ว่าง, cycle ซ้ำ และวันที่ผิดรูปใน field ที่อ่าน วันที่หายไปหรือ `null` เป็นข้อมูลที่รับได้ เมื่อไม่มีวันที่ทางการด้วย สถานะของ cycle นั้นเป็น `unknown`
- ให้ `last_success_at` เป็นเวลาที่ updater บันทึก snapshot ที่ผ่านการตรวจจริง วัดอายุข้อมูลจาก timestamp โดยใช้เวลาที่มี UTC offset เพื่อเทียบช่วงเวลาเดียวกัน แสดง `fresh` เมื่ออายุน้อยกว่า 48 ชั่วโมง และ `stale` ตั้งแต่ 48 ชั่วโมงขึ้นไป
- เมื่อดึงข้อมูลล้มเหลวและมี snapshot ให้คง snapshot กับ `last_success_at` เดิม คำนวณสถานะจากวันปัจจุบัน และแสดงว่าดึงข้อมูลล่าสุดไม่สำเร็จ ถ้า snapshot stale ให้แสดงทั้งเวลาที่อัปเดตสำเร็จและคำเตือนข้อมูลล้าสมัย
- เมื่อดึงข้อมูลล้มเหลวและยังไม่มี snapshot ให้แสดง `unavailable` สำหรับความสดของข้อมูล ข้อความ **รอข้อมูล** กับสถานะ `unknown` และไม่แสดงเวลาอัปเดตสำเร็จ ความล้มเหลวของผลิตภัณฑ์หนึ่งไม่ขัดขวางการบันทึก snapshot ของอีกผลิตภัณฑ์

## ผลิตภัณฑ์ที่เพิ่มใน PR #60

ตรวจแหล่งผู้ผลิตและ Feed วันที่ 29 ธันวาคม 2026 โค้ดใน `support_tracker/catalog.py` ใช้วันที่สิ้นสุด Security Support ที่ตรวจจากผู้ผลิต ส่วน cycle อื่นใน Feed รอยืนยันกำหนดตามกฎเดิม

| ผลิตภัณฑ์ | วันสิ้นสุดซัพพอร์ตที่ตรวจแล้ว | แหล่ง |
| --- | --- | --- |
| Node.js | 22 ถึง `2027-04-30` และ 24 ถึง `2028-04-30` | วันสุดท้ายของ Active อยู่ก่อนวันเริ่ม Maintenance หนึ่งวัน [Node.js Release Schedule](https://github.com/nodejs/Release/blob/main/schedule.json) |
| PHP | 8.4 ถึง `2028-12-31` และ 8.5 ถึง `2029-12-31` | ใช้คอลัมน์ Security Support [PHP Supported Versions](https://www.php.net/supported-versions.php) |
| Django | 5.2 LTS ถึง `2028-04` และ 6.0 ถึง `2027-04` | ใช้ช่วง Extended ของ Django เป็นกำหนด Security Support และคงความละเอียดระดับเดือน [Django Support Schedule](https://www.djangoproject.com/download/#supported-versions) |

ตัวเลือกเริ่มต้นและ `snapshots` ของ `/health` ใช้ Ubuntu, Python และ PostgreSQL ตามเดิมเพื่อให้ Monitoring pilot และโจทย์ #8 ใช้ชุดเดิม ผลิตภัณฑ์เพิ่มเลือกได้จากแบบฟอร์ม โดยสถานะความสดแสดงเมื่อเปรียบเทียบหรือเปิด Planner ตรวจ SQLite Backup ด้วยชุดข้อมูลหกรายการแล้ว fingerprint ตรงกัน

## แค็ตตาล็อก 10 ผลิตภัณฑ์ · 30 ธันวาคม 2026

- ตรวจ Feed ทั้ง 10 ผลิตภัณฑ์ผ่าน Updater ได้ 260 release cycles ขณะตรวจ มี 46 รุ่นที่เปิดให้เลือกได้จาก Catalog แม้ยังไม่มี Snapshot ของรุ่นนั้น ในจำนวนนี้ 42 รุ่นมีวันหรือเดือนสิ้นสุดจากเอกสารผู้ผลิต
- เพิ่มรุ่นที่ใช้งานอยู่และรุ่นเก่าของ Ubuntu, Python, PostgreSQL, Node.js, PHP และ Django ใช้วันหรือเดือนตามเอกสารใน `support_tracker/catalog.py` หน้าเลือกเวอร์ชันเรียงแบบตัวเลขจากรุ่นใหม่ไปเก่าภายในแต่ละกลุ่ม
- Debian แยกวันสิ้นสุด Standard กับ Debian LTS และระบุว่าขอบเขตขึ้นกับแพ็กเกจและสถาปัตยกรรม [.NET](https://dotnet.microsoft.com/en-us/platform/support/policy/dotnet-core) และ [Kubernetes](https://kubernetes.io/releases/) ใช้กำหนดจากโครงการโดยตรง [Debian Releases](https://www.debian.org/releases/)
- Ruby 4.1, 4.0, 3.4 และ 3.3 แสดงว่าไม่มีวันสิ้นสุดที่ยืนยันได้ แหล่งทางการระบุ TBD หรือวันที่คาดการณ์ Feed มีทั้งรูปแบบเลขสองและสามส่วน เช่น `1.9.3` [Ruby Maintenance Branches](https://www.ruby-lang.org/en/downloads/branches/)
- Updater ตรวจ schema, ชื่อผลิตภัณฑ์, cycle, วัน และรุ่นเริ่มต้นก่อนเขียน Snapshot การขาดรุ่นประวัติรุ่นอื่นจาก Feed จะยังดึงข้อมูลได้ เพราะวันที่ที่ตรวจแล้วอยู่ใน Catalog ดู [[Decision Log]]

## Test Fixtures

ใน [`tests/fixtures/lifecycle/`](../../tests/fixtures/lifecycle/) มี `vendor-releases.json` และ `expanded-releases.json` สำหรับเทียบ Feed กับแหล่งทางการ, `status-cases.json` สำหรับผลตามวันที่อ้างอิง และ `refresh-cases.json` สำหรับผลที่หน้าเว็บควรแสดงเมื่อดึงข้อมูลสำเร็จหรือล้มเหลว

- `release` อ้างถึงคีย์ใน `vendor-releases.json` ค่าของ `override.official_standard` และ `override.feed_eol_from` ใช้แทน `official.standard` และ `feed_release.eolFrom` ในกรณีจำลองตามลำดับ ระบุ `null` เพื่อจำลองว่าแหล่งนั้นไม่มีวันที่
- ในกรณี refresh ให้ใช้ release เดิมเป็นข้อมูลใน snapshot ถ้ามี `previous_last_success_at` และใช้ `feed_override` แก้เฉพาะฟิลด์ใน response ที่จำลอง `expected.display` ระบุสิ่งที่หน้าเว็บต้องแสดง
- ใช้ผลที่กำหนดไว้ในแต่ละกรณีตรวจ classifier และ updater ใน [Issue #3](https://github.com/ronnakrit303/software-support-tracker/issues/3) โดยไม่อิงนาฬิกาเครื่องหรือเรียก API จริงจาก Test
