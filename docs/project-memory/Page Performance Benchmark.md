# Page Performance Benchmark

[Issue #77](https://github.com/ronnakrit303/software-support-tracker/issues/77) · 31 ธันวาคม 2026

## วิธีวัด

- Baseline คือ `bee7892` ใช้ Uvicorn หนึ่งโปรเซสและ Python 3.13.3 ชุดเดียวกันบน Windows กับ Ryzen 7 7735HS ส่งคำขอผ่าน HTTP loopback
- ใช้ SQLite จำลองไฟล์เดียวที่มี 10 ผลิตภัณฑ์และ 260 รุ่น กำหนดเวลาแอปคงที่และพักตัวนับการเปรียบเทียบ รอบวัดสลับ URL ภาษาไทยแบบสามผลิตภัณฑ์กับภาษาอังกฤษแบบสิบผลิตภัณฑ์ หน้า Catalog ใช้หน้าค้นหาเริ่มต้นกับหน้าที่เลือกครบสิบผลิตภัณฑ์
- แต่ละรอบเริ่มโปรเซสใหม่และ warm up 82 requests ต่อหน้า จากนั้นปล่อย 1,000 requests ต่อหน้าในอัตราที่ตั้งไว้ 200 requests/วินาที ผู้ส่งทำงานได้พร้อมกันสูงสุดแปดคำขอ สลับลำดับการวัดเป็นก่อน → หลัง → หลัง → ก่อน
- p95 คำนวณแบบ nearest rank เฉพาะคำขอที่ตอบ HTTP 200 นับ HTTP status อื่นและข้อผิดพลาดการเชื่อมต่อใน error rate เวลารวมคิวฝั่งส่งคำขอและการอ่าน response CPU ใช้เวลาที่โปรเซสเซิร์ฟเวอร์ใช้เทียบเวลาจริง โดย 100% เท่ากับหนึ่ง logical CPU ส่วน RAM เป็นค่า RSS สูงสุดที่สุ่มวัดประมาณทุก 60 ms
- ขอบเขตการวัดคือเวลาตอบ HTML ของ Catalog, Compare และ Planner การทำงานของ JavaScript ในเบราว์เซอร์, TLS, CDN และ AWS อยู่นอกชุดวัดนี้

## คอขวดและการปรับ

รัน `cProfile` แยกจากรอบโหลดบนคำขอสิบผลิตภัณฑ์หลัง warm-up พบว่า Jinja ใช้เวลาประมาณ 2–5 ms ต่อคำขอในโปรไฟล์ และการอ่าน SQLite ประมาณ 1–2 ms การเรียงเวอร์ชันทั้งแค็ตตาล็อกเกิดขึ้นด้วยแม้ใน Compare และ Planner

- Catalog ใช้ผลการเรียงเวอร์ชันซ้ำจาก cache ที่จำกัดขนาด โดยชุดหมายเลขเวอร์ชันเป็น cache key และอ่าน Snapshot ล่าสุดทุกคำขอ
- Compare กับ Planner ตรวจเฉพาะรุ่นที่ผู้ใช้เลือกโดยค้นจากแผนที่รุ่นที่มีอยู่ จึงตัดการสร้างรายการสำหรับตัวเลือก Catalog ออกจากสองหน้า
- Planner และกราฟกำหนดซัพพอร์ตอ่านสมาชิกของ mapping โดยตรง เพื่อลดการค้นหา attribute ในเทมเพลต

## ผลวัด

p95, CPU และ RAM แสดงค่ากลางของผลสองรอบในแต่ละรุ่น ส่วน error rate รวมคำขอ 2,000 รายการต่อหน้าต่อรุ่น

| หน้า | p95 ก่อน → หลัง (ms) | Error rate ก่อน → หลัง | CPU ก่อน → หลัง (% ของหนึ่ง logical CPU) | Peak RSS ก่อน → หลัง (MiB) |
| --- | ---: | ---: | ---: | ---: |
| Catalog | 34.79 → 31.60 | 0% → 0% | 84.41 → 74.19 | 57.76 → 58.64 |
| Compare | 32.53 → 31.12 | 0% → 0% | 72.59 → 70.85 | 58.25 → 58.56 |
| Planner | 50.06 → 35.40 | 0% → 0% | 92.53 → 88.76 | 59.69 → 57.93 |

| หน้า | p95 ก่อนรอบ A / B (ms) | p95 หลังรอบ A / B (ms) |
| --- | ---: | ---: |
| Catalog | 33.48 / 36.10 | 30.83 / 32.36 |
| Compare | 30.17 / 34.89 | 30.04 / 32.20 |
| Planner | 37.34 / 62.78 | 36.77 / 34.02 |

Catalog ใช้ CPU ลดลงทั้งสองรอบและ p95 หลังแก้ต่ำกว่าทั้งสองรอบก่อนแก้ Compare ขยับเล็กน้อยเมื่อเทียบกับช่วงความผันผวนของสองรอบ Planner ลดการเรียก Jinja `getattr` จาก 1,009 เหลือ 202 ครั้งในคำขอที่ทำ profiling แต่ p95 ก่อนแก้กระจายตั้งแต่ 37.34 ถึง 62.78 ms จึงยังสรุปขนาดของผลในสภาพแวดล้อมอื่นไม่ได้

ไม่มีข้อผิดพลาดใน 12,000 คำขอ HTML ของ URL ทั้งหกรูปแบบก่อนและหลังมี SHA-256 ตรงกันทุกคู่ SQLite มี SHA-256 ตรงกันทั้งสี่รอบ (`23f27e902b8d…`) Ruff และ pytest 92 กรณีผ่าน รวมกรณีที่ Catalog, Compare และ Planner เห็นรุ่นใหม่หลัง Updater เขียน Snapshot โดยไม่ต้องรีสตาร์ต ผลรายรอบและโปรไฟล์อยู่ใน `data/perf-pages-results/` บนเครื่องที่วัด

## รันซ้ำ

รันจาก checkout ของ PR ใน Python environment ที่ติดตั้ง dependencies ของโปรเจกต์และ `psutil==7.2.2` สำหรับการวัดเท่านั้น เตรียม worktree ของ commit `bee7892` ที่ `../baseline` และใช้ SQLite จำลองไฟล์ใหม่ในโฟลเดอร์ผลวัด เครื่องมือจะสร้าง fixture ในรอบแรก

```powershell
New-Item -ItemType Directory -Force data/performance
python -m ops.performance.benchmark --checkout ../baseline --db data/performance/fixture.sqlite3 --out data/performance/before-a.json
python -m ops.performance.benchmark --checkout . --db data/performance/fixture.sqlite3 --out data/performance/after-a.json
python -m ops.performance.benchmark --checkout . --db data/performance/fixture.sqlite3 --out data/performance/after-b.json
python -m ops.performance.benchmark --checkout ../baseline --db data/performance/fixture.sqlite3 --out data/performance/before-b.json
```

เพิ่ม `--profile` และให้ `--out` เป็นชื่อโฟลเดอร์เพื่อเก็บ `.prof` สำหรับตรวจด้วย Python `pstats` แยกจากรอบวัดโหลด
