# Kubernetes Lab

[Issue #51](https://github.com/ronnakrit303/software-support-tracker/issues/51) · ซ้อมเมื่อ 29 ธันวาคม 2026 · ต่อจาก [[Enterprise Security Assessment]]

ใช้ kind v0.33.0, Kubernetes v1.37.0 และ Docker Desktop Linux แบบหนึ่ง Node แอปรันหนึ่ง replica ด้วย `Recreate` เพื่อให้ Pod เดิมหยุดก่อนเปิด SQLite จาก PVC เดิมใน Pod ใหม่ `/health` เป็น readiness probe ส่วน Service ใช้ `ClusterIP` และเข้าจากเครื่องผ่าน API หรือ port-forward ที่ bind `127.0.0.1`

## ผลที่ตรวจได้

สร้าง Image A และ B จาก Dockerfile บน `3e549fa` ด้วย OCI label ต่างกัน เพื่อทดสอบเปลี่ยน Image โดยใช้โค้ดแอปชุดเดียวกัน สคริปต์เขียน fixture ของ Ubuntu 22.04, Python 3.11 และ PostgreSQL 15 ลง SQLite ครั้งเดียว หลังอ่าน `/health` ที่แสดงว่าทั้งสาม Snapshot ยังว่าง

| ขั้น | ผลตรวจ | Image ID ที่ Pod รายงาน (ย่อ) | เวลาถึงตรวจผ่าน |
| --- | --- | --- | ---: |
| เริ่ม A และใส่ fixture | `/health` ตอบปกติ และ `/compare` แสดงทั้งสามรายการ | `e80f2dc2f60d` | 9.77 วินาที |
| Rollout A → B | Pod UID เปลี่ยนและทั้งสอง endpoint ผ่าน | `58ea4ddf9008` | 4.24 วินาที |
| Rollback B → A | `kubectl rollout undo` คืน Image ID เดิมและทั้งสอง endpoint ผ่าน | `e80f2dc2f60d` | 5.91 วินาที |
| ลบ Pod A แล้วรอ Pod ใหม่ | Pod UID เปลี่ยน ยังอ่าน Snapshot เดิมได้ | `e80f2dc2f60d` | 4.03 วินาที |

ทั้งสี่ขั้นใช้ PVC UID `a6f146a6-8657-4f4f-bc7c-bb0375d56634` และ SHA-256 ของไฟล์ SQLite เท่ากัน (`d5f58b3d90c683c4b636d7fe5f4739c0f3b6e340ee66d12d2bdbc8d023a82076`) หลังสร้าง Pod ใหม่ลองผ่าน port-forward จากเครื่องซ้ำ ได้ HTTP 200 จาก `/health` และ `/compare` ข้อมูลทั้งสาม Snapshot ยังเป็น `fresh`

ตัวเลขเป็นเวลาตั้งแต่สั่งแต่ละขั้นจนตรวจ Pod, HTTP, PVC และไฟล์ผ่านหนึ่งรอบ ส่วนเวลาเริ่ม A รวมการเขียน fixture ด้วย `docker stats` อ่านครั้งเดียวหลังจบได้ CPU 11.84% และ RAM 701.9 MiB สำหรับ Node ของ kind ค่า AWS ส่วนเพิ่มในรอบนี้ US$0

## ผลตรวจรับ

ตรวจ [PR #52](https://github.com/ronnakrit303/software-support-tracker/pull/52) ครบ 5 เกณฑ์บน `246517b` โดยซ้อมซ้ำบน kind Cluster ใหม่ ใช้ Image A/B เดิมและเขียน fixture หนึ่งครั้ง Rollout ใช้ 4.30 วินาที Rollback 5.22 วินาที และสร้าง Pod ใหม่พร้อมตรวจข้อมูล 3.77 วินาที `/health` และ `/compare` อ่าน fixture ได้ทุกขั้น Image ID หลัง Rollback กลับเป็น A ส่วน PVC UID `252cfb61-e107-44d3-a7a3-d27bf1085af2` และ SHA-256 ของ SQLite (`bb60c5b0abc50aa8d285f60b2dca4bf15c80f302972c781829deeae1340688d9`) ตรงกันตลอดรอบตรวจรับ ลบ Cluster ชั่วคราวหลังซ้อมแล้ว

## ทำซ้ำในเครื่อง

ใช้ Docker แบบ Linux containers, Python 3.11 ขึ้นไป และ `kind` กับ `kubectl` จากรุ่นด้านบน ตรวจ checksum ตามรุ่นที่ดาวน์โหลด รันจากราก Repo บน Cluster `sst-lab` ใหม่ สคริปต์จะหยุดหาก namespace ทดสอบมีอยู่แล้วเพื่อป้องกันการเขียน fixture ทับข้อมูลเดิม [คู่มือ kind](https://kind.sigs.k8s.io/docs/user/quick-start/)

~~~powershell
New-Item -ItemType Directory -Force data/kind-lab | Out-Null
kind create cluster --name sst-lab --kubeconfig data/kind-lab/kubeconfig --wait 180s
docker build -t support-tracker-kind:a --label org.opencontainers.image.version=kind-lab-a .
docker build -t support-tracker-kind:b --label org.opencontainers.image.version=kind-lab-b .
kind load docker-image support-tracker-kind:a support-tracker-kind:b --name sst-lab
python ops/kind/rehearse.py --kubeconfig data/kind-lab/kubeconfig
~~~

หากต้องการเปิดดูเว็บจากเครื่อง ให้รัน `kubectl --kubeconfig data/kind-lab/kubeconfig --context kind-sst-lab -n sst-kind-lab port-forward service/tracker 18080:8000 --address 127.0.0.1` แล้วเปิด `http://127.0.0.1:18080/health`

เมื่อดูผลเสร็จ ใช้ `kind delete cluster --name sst-lab --kubeconfig data/kind-lab/kubeconfig` เพื่อลบ Cluster และข้อมูล fixture ใน Node PVC นี้ทนต่อการเปลี่ยน Pod ใน Cluster เดิม `Recreate` มีช่วงหยุดรับงาน การกู้เมื่อ Node หาย การเก็บข้อมูลข้าม Cluster และการเปลี่ยน schema SQLite อยู่นอกขอบเขตรอบนี้ [Persistent Volumes](https://kubernetes.io/docs/concepts/storage/persistent-volumes/) · [Deployment](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/)
