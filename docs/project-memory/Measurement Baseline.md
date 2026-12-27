# Measurement Baseline

ข้อมูลตั้งต้นสำหรับ [Issue #8](https://github.com/ronnakrit303/software-support-tracker/issues/8) เก็บใน [Issue #3](https://github.com/ronnakrit303/software-support-tracker/issues/3) เมื่อ 2026-12-26 เขตเวลา Asia/Bangkok

## เปิดเอกสารทางการทีละแหล่ง

ใช้ Python 3.13.3 บน Windows เครื่องพัฒนา รัน 3 รอบ แต่ละรอบส่ง HTTPS GET ทีละหน้าเรียงตามตารางด้วย `urllib.request.urlopen` อ่าน HTML แล้วหาแถวของเวอร์ชันด้วย `HTMLParser` ตรวจว่าแถวมีวันสิ้นสุดตาม [[Lifecycle Rules]] จับเวลาด้วย `time.perf_counter()` ตั้งแต่ก่อน GET แรกจนตรวจครบสามแถว โดยไม่ใช้ cache ในสคริปต์

| รอบ | Ubuntu 22.04 | Python 3.11 | PostgreSQL 15 | รวม |
| --- | ---: | ---: | ---: | ---: |
| 1 | 1.948 วินาที | 0.375 วินาที | 1.205 วินาที | 3.528 วินาที |
| 2 | 1.470 วินาที | 0.128 วินาที | 0.967 วินาที | 2.565 วินาที |
| 3 | 1.657 วินาที | 0.101 วินาที | 1.029 วินาที | 2.787 วินาที |

ค่ามัธยฐาน **2.787 วินาที** วัดเฉพาะเวลาดึง HTML และตรวจแถวด้วยสคริปต์ ผลขึ้นกับเครือข่ายและเวลาที่เซิร์ฟเวอร์ตอบกลับ สำหรับการวัดเวลาที่คนใช้จริง ให้จับเวลาตั้งแต่เริ่มเปิดเอกสารหรือเปิดเว็บจนบอกสถานะและกำหนดสิ้นสุดของสามเวอร์ชันได้ครบ แล้วรายงานผลจากการทดลองนั้นแยกกัน

[Ubuntu Release Cycle](https://ubuntu.com/about/release-cycle) · [Python Release Status](https://devguide.python.org/versions/) · [PostgreSQL Versioning Policy](https://www.postgresql.org/support/versioning/)

ขั้นตอนจับเวลาแบบจับคู่และรูปแบบรายงานอยู่ใน [[Public Launch and Measurement]]
