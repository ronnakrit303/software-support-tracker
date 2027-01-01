# Portfolio JD Tracker

ใช้ประกาศงานเพื่อเทียบกับหลักฐานของ Software Support Tracker และเลือกงานต่อยอด ตรวจหลักฐานวันที่ 1 มกราคม 2027 บน `main` ที่ `d051329` รวมผลติดตาม Updater การวัดประสิทธิภาพในเครื่อง และการซ้อมกู้คืนบน Staging

สถานะ **มีหลักฐาน** หมายถึงมีผลที่ตรวจย้อนกลับได้ตามขอบเขตที่ระบุ **มีบางส่วน** หมายถึงครอบคลุมเพียงบางงานหรือเป็นผลจาก lab **ยังไม่มีหลักฐาน** หมายถึงยังไม่พบในโปรเจกต์ ณ วันที่ตรวจ ส่วนปีประสบการณ์และใบรับรองให้ประเมินจากประวัติผู้สมัคร

## Accenture Southeast Asia · SOC Analyst L2

แหล่งอ้างอิงคือภาพประกาศ LinkedIn 5 ภาพที่ผู้ใช้ส่งมา ตำแหน่งประจำ ทำงานที่สำนักงานในกรุงเทพฯ

- **หน้าที่** ตรวจและสืบสวน Alert ผ่าน SIEM รับเคสที่ L1 ส่งต่อ ประสาน L3 และทีม Security ทำ triage, containment และ remediation วิเคราะห์ log, network traffic และ endpoint ทำ threat hunting และใช้ threat intelligence พัฒนากฎตรวจจับและขั้นตอนตอบสนอง พร้อมเขียนรายงาน
- **คุณสมบัติหลัก** ประสบการณ์ SOC หรือ Incident Response อย่างน้อย 2 ปี ใช้ SIEM เช่น Microsoft Sentinel, Splunk หรือ IBM QRadar สืบสวน log และ IOC ได้ เข้าใจภัยคุกคามและพื้นฐาน TCP/IP, DNS, HTTP/HTTPS และ firewall คุ้นเคย EDR/XDR สื่อสารภาษาไทยและอังกฤษและทำงานร่วมกับทีมได้
- **คุณสมบัติเสริม** Defender, CrowdStrike หรือระบบ endpoint อื่น, MITRE ATT&CK, threat intelligence, SOAR และ automation, การเฝ้าระวังบน AWS/Azure, Python หรือ PowerShell และใบรับรอง เช่น Security+, CEH หรือ CySA+

| หัวข้อ | สถานะและหลักฐานของโปรเจกต์ | ช่องว่างหรือหลักฐานถัดไป |
| --- | --- | --- |
| Cloud detection และ tuning | **มีหลักฐาน** #39 ทดสอบ EventBridge matcher ด้วย Event จำลอง ส่วน #70 รับเหตุ CloudTrail จริงผ่าน EventBridge ถึง SQS ใน 29.6 วินาที พร้อมกรณีควบคุมและหลักฐานถอดทรัพยากร [[Deployment Security Events]] · [[Staging Live Alert Rehearsal]] | เพิ่มกรณีตรวจจับจากแหล่งข้อมูลอื่นและหลักฐานติดตามต่อเนื่องหากต้องการแสดงการเดินระบบ |
| Triage, investigation และรายงาน | **มีบางส่วน** #70 ตาม Event ID และจัดเป็นการปฏิเสธตามคาด มีรายงานอังกฤษหนึ่งหน้า #38 มีรายงานเหตุ Availability และผลแก้หลัง Deploy [[Staging Live Alert Rehearsal]] · [[Public Probe Incident 2026-12-30]] | เพิ่มเคสรับช่วง L1 → L2 แบบ lab พร้อมระดับความรุนแรง เหตุผลส่งต่อ L3 และผล containment/remediation จากการซ้อม |
| SIEM และการวิเคราะห์ log หลายแหล่ง | **มีบางส่วน** มี CloudTrail, Jenkins และ SSM สำหรับตามรอย Deploy [[Deployment Security Events]] | ยังไม่มีหลักฐานค้นหาและเชื่อมเหตุใน SIEM หรือการวิเคราะห์ network traffic และ endpoint telemetry |
| Threat hunting, IOC และ threat intelligence | **ยังไม่มีหลักฐาน** ที่บันทึกเป็นเคสสืบค้นเชิงรุก | ตั้งสมมติฐานหนึ่งข้อ เก็บ query, IOC ตัวอย่าง, ผลบวก/ลบ และโยง MITRE ATT&CK เมื่อสัมพันธ์กับหลักฐาน |
| EDR/XDR และ SOAR | **ยังไม่มีหลักฐาน** ด้าน EDR/XDR หรือแพลตฟอร์ม SOAR งาน #70 แสดงการส่งต่อ Alert แบบอัตโนมัติ | ถ้าต่อยอด ให้ใช้ lab แยกสำหรับ endpoint telemetry และ playbook ที่มีจุดให้ผู้ตรวจอนุมัติ |
| พื้นฐาน Network และ scripting | **มีหลักฐาน** ด้าน DNS, TLS/HTTPS, AWS Security Group และเครื่องมือ Python ในการตรวจระบบ [[Architecture]] · [[Terraform Plan Review]] · [[Staging Live Alert Rehearsal]] | แยกหลักฐานการอ่าน network traffic ออกเป็นเคสของตัวเอง |

## LINE MAN Wongnai · Senior/Staff Platform Security Engineer

ประกาศนี้เน้น Security as Code, cloud/IAM, Secure SDLC, vulnerability lifecycle, การกำหนดมาตรฐานและหลักฐานตรวจสอบ รวมถึง incident detection และการทำงานกับ SRE, IT, Auditor และฝ่ายกฎหมาย [ประกาศ LINE MAN Wongnai](https://careers.lmwn.com/development/1929-senior-staff-platform-security-engineer)

- **คุณสมบัติหลัก** ปริญญาหรือประสบการณ์เทียบเท่าและประสบการณ์วิชาชีพ Cloud Infrastructure หรือ Software Development อย่างน้อย 4 ปี รวมถึง scripting, cloud และ container security, Terraform, OAuth/OIDC/SAML, TLS/PKI/KMS, พื้นฐาน Linux, network และฐานข้อมูล และสื่อสารภาษาอังกฤษได้
- **หลักฐานที่ช่วยเสริม** ใบรับรองด้าน Cloud Security, การสื่อสารความเสี่ยง, AI agent security, Non-Human Identity governance และเครื่องมือระดับองค์กร เช่น MDM, EDR และ DLP

| หัวข้อ | สถานะและหลักฐานของโปรเจกต์ | ช่องว่างหรือหลักฐานถัดไป |
| --- | --- | --- |
| Secure CI/CD และจัดการช่องโหว่ | **มีหลักฐาน** Bandit แบบรายงานผล, ZAP Passive, Trivy gate และ SBOM มีเคสแก้ finding แล้วสแกนซ้ำ #79 ตรวจ Image ของ Build #9 ที่รันบน Public และ Staging เทียบกับ Jenkins และ SBOM แล้วสแกนซ้ำ [[Python SAST]] · [[Passive DAST]] · [[Release Security]] · [[Deployed Release Inventory]] | ติดตามผลต่างจากการสแกนซ้ำ โดยระบุสถานะ เจ้าของรายการ และรอบทบทวน |
| Cloud IAM, IaC และ container | **มีบางส่วน** MFA → STS → Deploy Role แบบจำกัดสิทธิ์, Terraform และการซ้อม Kubernetes บน kind [[Staging Deploy Role]] · [[Terraform Plan Review]] · [[Kubernetes Lab]] | ยังขาดหลักฐาน OIDC/SAML federation และการถอนสิทธิ์ รวมถึง WAF/CNAPP ที่วัดผลจากการทดลองจริง [[Enterprise Security Assessment]] |
| Threat model, มาตรฐาน และ Audit | **มีบางส่วน** #35 เชื่อมความเสี่ยงกับ controls และผลทดสอบ มี runbook และหลักฐานตามรอย Deploy [[Threat Model]] · [[Deployment Security Events]] | ทำตารางเชื่อม control ที่มีหลักฐานกับ NIST SP 800-53 หรือ ISO 27001 พร้อมรอบทบทวน |
| Monitoring และ Incident Response | **มีบางส่วน** #38 ปิดงานหลังยืนยันผล Availability pilot และ #70 ส่ง Alert จริงบน Staging พร้อม triage [[Public Monitoring Plan]] · [[Staging Live Alert Rehearsal]] | เพิ่มหลักฐานสืบค้นใน SIEM และการเดินระบบตอบสนองต่อเนื่อง |

## KASIKORN Business-Technology Group (KBTG) · Security Analyst

แหล่งอ้างอิงคือภาพประกาศ LinkedIn 7 ภาพที่ผู้ใช้ส่งมา หัวประกาศใช้ชื่อ IT Security Engineer (Defense / Offensive / Validation / Analyst) ส่วนรายละเอียดในภาพระบุสาย Security Analyst ด้าน Security Monitoring, Threat Investigation และ Incident Response ตำแหน่งประจำ ทำงานที่สำนักงานในปากเกร็ด นนทบุรี

- **หน้าที่** วิเคราะห์ Alert จากเครือข่าย Endpoint บัญชีผู้ใช้ แอป และ Cloud เชื่อมเหตุจากหลายแหล่งเพื่อแยกภัยจริงจากผลบวกลวง จัดลำดับเหตุจากความรุนแรง ความสำคัญของสินทรัพย์ สิทธิ์ของบัญชี และผลกระทบต่อธุรกิจ สืบสวนและทำ threat hunting จาก IOC หรือข้อมูลภัยคุกคาม ประสานการจำกัดเหตุ แก้ไข และกู้คืน พร้อมเขียน timeline สรุปสาเหตุและผลกระทบ และปรับกฎตรวจจับกับ playbook
- **คุณสมบัติหลัก** ปริญญาตรีสาขาที่เกี่ยวข้องและประสบการณ์ลงมือด้าน Security Operations, Monitoring, Investigation หรือ Incident Response เข้าใจภัยคุกคาม โปรโตคอลเครือข่าย ระบบปฏิบัติการ และ Identity Security วิเคราะห์ log เชื่อมเหตุและตัดสินใจได้ภายใต้เวลาจำกัด รวมถึงอธิบายผลให้ผู้ฟังหลายกลุ่ม
- **คุณสมบัติเสริม** SIEM, EDR/XDR หรือ SOAR การสืบสวนใน AWS/Azure/Google Cloud, threat hunting, digital forensics, malware analysis หรือ threat intelligence, KQL/SPL หรือ Python/PowerShell, MITRE ATT&CK และ NIST Cybersecurity Framework ประสบการณ์ภาคการเงินหรืออุตสาหกรรมที่มีข้อกำกับ และใบรับรอง เช่น Security+, CySA+, SC-200 หรือ GCIH

| หัวข้อ | สถานะและหลักฐานของโปรเจกต์ | ช่องว่างหรือหลักฐานถัดไป |
| --- | --- | --- |
| Cloud/Identity monitoring และตรวจผลบวกลวง | **มีหลักฐานในขอบเขต Staging** #70 รับเหตุสิทธิ์ถูกปฏิเสธจาก CloudTrail ผ่าน EventBridge ถึง SQS ใน 29.6 วินาที และคำสั่งควบคุมที่ได้รับอนุญาตไม่แจ้งเตือน [[Staging Live Alert Rehearsal]] | เพิ่มตัวอย่าง Alert ที่ต้องเปลี่ยนระดับความเร่งด่วนหรือปรับกฎ หลังวัดผลกับกรณีที่ควรแจ้งและไม่ควรแจ้ง |
| เชื่อมเหตุหลายแหล่งและจัดลำดับ triage | **มีบางส่วน** #39 ตามรอย Jenkins, STS, S3 และ SSM ย้อนหลังได้ #70 จัดเป็นการปฏิเสธตามคาดจากการซ้อม [[Deployment Security Events]] · [[Staging Live Alert Rehearsal]] | เก็บ SIEM query ที่เชื่อมอย่างน้อยสองแหล่ง พร้อมบันทึกเหตุผลจัดลำดับตาม severity, asset criticality, account privilege และ business impact |
| Incident Response และการสื่อสารผลกระทบ | **มีบางส่วน** #38 มี timeline, สาเหตุ และผลแก้เหตุ Availability ส่วน #70 มีรายงานผล triage ภาษาอังกฤษ [[Public Probe Incident 2026-12-30]] · [[Staging Live Alert Rehearsal]] | ซ้อมเหตุ Security ใน lab ให้เห็นการตัดสินใจจำกัดเหตุ แก้ไข กู้คืน และสรุปผลกระทบสำหรับผู้เกี่ยวข้อง |
| Threat hunting, Endpoint และเครื่องมือ SOC | **ยังไม่มีหลักฐาน** ของเคส hunting/IOC, endpoint telemetry, EDR/XDR, digital forensics, malware analysis หรือแพลตฟอร์ม SOAR | ใช้ข้อมูลตัวอย่างใน lab เพื่อบันทึกสมมติฐาน การค้นพบ และข้อจำกัดของข้อมูล |
| Query, scripting และกรอบอ้างอิง | **มีบางส่วน** มี Python สำหรับตรวจและซ้อมกฎ EventBridge และ threat model ที่โยงความเสี่ยงกับผลทดสอบ [[Deployment Security Events]] · [[Threat Model]] | เพิ่ม KQL หรือ SPL ที่รันซ้ำได้ และโยงผลกับ MITRE ATT&CK หรือ NIST CSF ในจุดที่สัมพันธ์กับหลักฐาน |

## KASIKORN Business-Technology Group (KBTG) · Cyber Security Analyst Engineer

แหล่งอ้างอิงคือภาพประกาศ LinkedIn 9 ภาพที่ผู้ใช้ส่งมา ตำแหน่งประจำ แบบผสม ในปากเกร็ด นนทบุรี เก็บเป็นอีกตำแหน่งของ KBTG เพราะรายละเอียดงานชุดนี้เน้นการออกแบบ ติดตั้ง และดูแลแพลตฟอร์มของ Cyber Security Operation Center (CSOC) ในแต่ละวัน

- **Log Management และ Platform Administration** ประเมินสถาปัตยกรรมและเครื่องมือให้เหมาะกับทีม SOC ดูแลการตั้งค่า แพตช์ อัปเดต ทดสอบและปรับแต่งระบบ รวมถึงจัดการข้อมูลที่ CSOC เก็บ
- **SIEM, Threat Intelligence และ Case Management** ออกแบบ detection use case ร่วมกับทีม Threat Intelligence นำ use case และ playbook เข้า Case Management เชื่อม automation กับเครื่องมือ CSOC และสนับสนุนทีม Monitoring ในการตอบสนองเหตุและแก้ไข
- **Reporting** พัฒนารายงาน Dashboard และ visualization ติดตาม KPI และประเมินเทคโนโลยีหรือภัยคุกคามใหม่ ภาพแนบไม่มีเกณฑ์ปีประสบการณ์แบบตัวเลข

| หัวข้อ | สถานะและหลักฐานของโปรเจกต์ | ช่องว่างหรือหลักฐานถัดไป |
| --- | --- | --- |
| Log Management และการดูแลแพลตฟอร์ม | **มีบางส่วน** มี CloudTrail, Jenkins และ SSM สำหรับตามรอย Deploy และมีแผนเก็บ structured logs ของ CloudWatch ใน Public pilot [[Deployment Security Events]] · [[Public Monitoring Plan]] | ยังขาดระบบ ingest และจัดรูปแบบ log หลายแหล่งที่ค้นได้ในที่เดียว รวมถึงผลตรวจข้อมูลตกหล่น สิทธิ์อ่าน รอบเก็บข้อมูล และการอัปเดตแพลตฟอร์ม |
| SIEM use case และ integration | **มีบางส่วน** #39 ทดสอบ EventBridge matcher ด้วย Event จำลอง #70 ส่งเหตุจริงผ่าน EventBridge ถึง SQS ใน 29.6 วินาที พร้อมกรณีควบคุม [[Deployment Security Events]] · [[Staging Live Alert Rehearsal]] | นำกฎตรวจจับเข้า SIEM ใน lab ทดสอบผลบวกและลบ เชื่อม Alert กับเคสเดียวกัน และบันทึกผลการปรับกฎ |
| Threat Intelligence และ Case Management | **ยังไม่มีหลักฐาน** การเชื่อม Threat Intelligence Platform หรือ Case Management System แม้ #70 มีบันทึก triage และรายงานผล [[Staging Live Alert Rehearsal]] | เก็บหลักฐานเคสตั้งแต่รับ Alert กำหนดผู้รับผิดชอบ ทบทวนตาม playbook จนปิดเคส และระบุที่มาของบริบทภัยคุกคามที่นำมาใช้ |
| Dashboard, KPI และคำแนะนำสถาปัตยกรรม | **มีบางส่วน** #38 มีผล CloudWatch และเกณฑ์ตรวจความพร้อม #70 มีเวลาส่งถึง SQS และ #40 มีเอกสารประเมินทางเลือกและค่าใช้จ่าย [[Public Monitoring Plan]] · [[Staging Live Alert Rehearsal]] · [[Enterprise Security Assessment]] | ยังขาด Dashboard สำหรับ SOC ที่แสดงสถานะการรับ log เวลาถึง Alert และจำนวนเคสตามสถานะ โดยนิยาม KPI และช่วงที่วัดชัดเจน |

## Muang Thai Life Assurance · IT Security (Red Team / Blue Team)

แหล่งอ้างอิงคือภาพประกาศ LinkedIn 5 ภาพที่ผู้ใช้ส่งมา ตำแหน่งประจำ แบบผสม ในกรุงเทพฯ

- **หน้าที่** นำงาน penetration testing, vulnerability assessment และ threat hunting สืบสวนเหตุซับซ้อนและทำ Root Cause Analysis (RCA) ออกแบบและทดสอบสถาปัตยกรรมความปลอดภัยของระบบและเครือข่าย ดูแลมาตรฐาน ISO 27001, NIST และ CIS เป็นผู้รับเคสที่ต้องยกระดับและโค้ชทีม ช่วยประเมินเทคโนโลยีและวางแผนร่วมกับผู้บริหาร ประกาศระบุการใช้เครื่องมือ AI/LLM ในงานประเมินความปลอดภัยและ Red Team ด้วย
- **คุณสมบัติหลัก** ปริญญาตรีสาขาที่เกี่ยวข้องและประสบการณ์ด้าน Cybersecurity, Network Security หรือ Security Systems Analysis ระบุช่วง 5–7 ปี เชี่ยวชาญ Windows, Linux และ Unix รวมถึงโปรโตคอลเครือข่าย ใช้ Firewall, IPS, WAF และ VPN ได้ในระดับสูง เขียน Python, Ruby หรือ JavaScript เพื่อทำ automation และมีทักษะนำเสนอ สอนงาน และตัดสินใจภายใต้แรงกดดัน
- **คุณสมบัติเสริมและเงื่อนไขการจ้าง** ให้ความสำคัญกับ OSCP หรือ HTB CPTS และประกาศระบุการตรวจประวัติอาชญากรรมก่อนพิจารณารับเข้าทำงาน

| หัวข้อ | สถานะและหลักฐานของโปรเจกต์ | ช่องว่างหรือหลักฐานถัดไป |
| --- | --- | --- |
| Vulnerability assessment และ remediation | **มีบางส่วน** #33 มีการตรวจ Image แก้ finding แล้วสแกนซ้ำ #37 มี ZAP Passive และตรวจ header หลังแก้ #79 เทียบ Image ที่รันจริงของ Build #9 กับ SBOM และตรวจผลต่างหลังสแกนซ้ำ [[Release Security]] · [[Passive DAST]] · [[Deployed Release Inventory]] | ยังไม่มีหลักฐานการรับผิดชอบ pentest หรือ Red Team ระดับองค์กร |
| Incident investigation และ RCA | **มีบางส่วน** #38 มี timeline, RCA และผลยืนยันหลังแก้เหตุ Availability ส่วน #70 มีการยืนยัน Alert ด้านสิทธิ์และ triage บน Staging [[Public Probe Incident 2026-12-30]] · [[Staging Live Alert Rehearsal]] | ยังขาดเคสสืบสวนข้ามแหล่งข้อมูลและผลซ้อมตอบสนองเหตุ Security ที่แสดงเหตุผลในการตัดสินใจ |
| Security architecture และ Network Controls | **มีบางส่วน** มี threat model, AWS Security Group, TLS/HTTPS และ Deploy Role แบบจำกัดสิทธิ์ ส่วน WAF มีเอกสารประเมินทางเลือก [[Architecture]] · [[Threat Model]] · [[Staging Deploy Role]] · [[Enterprise Security Assessment]] | ยังไม่มีผลทดสอบการทำงานของ WAF, IPS หรือ VPN |
| Governance และการประเมินทางเลือก | **มีบางส่วน** #35 โยงความเสี่ยงกับ controls และผลทดสอบ #40 เปรียบเทียบทางเลือกและค่าใช้จ่าย [[Threat Model]] · [[Enterprise Security Assessment]] | ยังขาดการโยง control กับข้อกำหนดที่เลือกจาก ISO 27001, NIST หรือ CIS พร้อมเจ้าของและรอบทบทวน |
| Leadership, mentoring และ AI | **มีบางส่วนด้านเอกสารและ automation** มี runbook และเครื่องมือ Python สำหรับการตรวจและซ้อม Alert [[Deployment Security Events]] | ยังไม่มีหลักฐานบทบาทโค้ชทีม ผู้รับเหตุยกระดับระดับองค์กร หรือการใช้ AI/LLM ในขอบเขต Red Team ตามประกาศ |

## PwC · Cyber Security Associate – Fresh Graduate

แหล่งอ้างอิงคือภาพประกาศ LinkedIn 4 ภาพที่ผู้ใช้ส่งมา ตำแหน่งประจำ ทำงานที่สำนักงานในกรุงเทพฯ ประกาศระบุสาย Cybersecurity Generalist สำหรับผู้มีประสบการณ์ **0–1 ปี**

- **หน้าที่** ช่วยหาช่องโหว่และพัฒนาระบบให้ปลอดภัยเพื่อคุ้มครองระบบและข้อมูลลูกค้า ทำงานด้านความปลอดภัยหลายด้าน วิเคราะห์ข้อมูลอย่างรับผิดชอบ และปฏิบัติตามขั้นตอนบริหารความเสี่ยง การกำกับดูแล และจรรยาบรรณของบริษัท รวมถึงเสนอการปรับปรุง รับและให้ feedback ทำงานร่วมกัน และสื่อสารผลให้กระชับทั้งปากเปล่าและเอกสาร
- **คุณสมบัติหลัก** ปริญญาตรีวิศวกรรมคอมพิวเตอร์ วิทยาการคอมพิวเตอร์ ระบบสารสนเทศ หรือสาขาที่เกี่ยวข้อง ประสบการณ์ 0–1 ปี ใช้ทักษะหลายด้านเพื่อส่งงานได้ ทำงานทั้งด้วยตนเองและร่วมกับคนหลายระดับ และใช้ภาษาอังกฤษกับภาษาไทยได้ทั้งพูดและเขียน

| หัวข้อ | สถานะและหลักฐานของโปรเจกต์ | ช่องว่างหรือหลักฐานถัดไป |
| --- | --- | --- |
| ประเมินช่องโหว่และปรับปรุงระบบ | **มีหลักฐาน** #33 ตรวจ Image แก้ finding แล้วสแกนซ้ำ ส่วน #37 ตรวจ header ก่อนและหลังแก้ [[Release Security]] · [[Passive DAST]] | สรุปหนึ่งกรณีจากปัญหาและความเสี่ยงไปถึงวิธีแก้ ผลยืนยัน และข้อจำกัดในภาษาที่ผู้รับงานเข้าใจได้ |
| วิเคราะห์ข้อมูลอย่างรับผิดชอบ | **มีหลักฐานในโปรเจกต์** #70 ส่งต่อเฉพาะข้อมูลที่ใช้จับคู่เหตุ ปกปิดข้อมูลในรายงาน และตรวจว่าฐานนับยอด #8 ยังพักและคงเดิม [[Staging Live Alert Rehearsal]] | อธิบายสั้น ๆ ว่าข้อมูลใดจำเป็น ใครควรเห็น และจะเก็บหรือลบหลังทดสอบเมื่อไร |
| บริหารความเสี่ยงและทำงานตามขั้นตอน | **มีบางส่วน** #35 เชื่อมความเสี่ยงกับ controls และผลทดสอบ ส่วน #38 มีแผนค่าใช้จ่าย เกณฑ์อนุมัติ ผลตรวจ และขั้นตอนหยุด pilot [[Threat Model]] · [[Public Monitoring Plan]] | เพิ่มสรุปผลกระทบและข้อเสนอที่ผู้มีส่วนได้ส่วนเสียใช้ตัดสินใจได้ หลักฐานกระบวนการกับลูกค้าจริงและข้อกำกับของบริษัทให้ประเมินแยกจาก Portfolio |
| การสื่อสารและทำงานร่วมกัน | **มีบางส่วน** มีรายงานเหตุภาษาอังกฤษและบันทึกประสานงานภาษาไทย [[Public Probe Incident 2026-12-30]] · [[Staging Live Alert Rehearsal]] · [[Session Log]] | เพิ่มสรุปสำหรับผู้ฟังต่างกลุ่มเป็นไทยและอังกฤษ ส่วนการรับ feedback และทำงานเป็นทีมใช้ตัวอย่างที่เกิดขึ้นจริง |

## CDG Group · Cyber Security Engineer

แหล่งอ้างอิงคือภาพประกาศ LinkedIn 4 ภาพที่ผู้ใช้ส่งมา ตำแหน่งประจำ แบบผสม ในกรุงเทพฯ ประกาศระบุประสบการณ์ด้าน Cybersecurity, Information Security หรือสาขาที่เกี่ยวข้อง **1–3 ปี**

- **หน้าที่** ช่วยนำ policy, procedure และ security framework ไปใช้ ทำ penetration testing, vulnerability assessment และ security risk assessment ของแอปและโครงสร้างพื้นฐานภายใต้การกำกับ เฝ้าระวัง Alert และสนับสนุนการตรวจจับ สืบสวน จำกัดเหตุ และกู้คืน ทำ Root Cause Analysis (RCA) เสนอมาตรการป้องกัน จัดทำรายงาน Security Assessment และสนับสนุนงานที่เกี่ยวกับ ISO 27001, NIST และ PDPA ร่วมกับทีมภายใน
- **คุณสมบัติหลัก** ปริญญาตรีด้าน Computer Science, IT, Cybersecurity หรือสาขาที่เกี่ยวข้อง พร้อมความรู้หรือประสบการณ์ลงมือด้าน penetration testing, ethical hacking และการประเมินช่องโหว่ เข้าใจพื้นฐาน Incident Response, Threat Monitoring, Network Security, ระบบปฏิบัติการ และเครื่องมือความปลอดภัย วิเคราะห์ แก้ปัญหา และสื่อสารได้
- **คุณสมบัติเสริม** ใบรับรอง Security+, CEH, eJPT หรือใบรับรองที่เกี่ยวข้อง

| หัวข้อ | สถานะและหลักฐานของโปรเจกต์ | ช่องว่างหรือหลักฐานถัดไป |
| --- | --- | --- |
| Vulnerability และ Risk Assessment | **มีบางส่วน** #33 มีการแก้ finding และสแกนซ้ำ #37 มี ZAP แบบ Passive และผลตรวจ header #35 เชื่อมความเสี่ยงของระบบกับ controls [[Release Security]] · [[Passive DAST]] · [[Threat Model]] | รวมขอบเขต วิธีประเมิน การจัดลำดับ และผลตรวจซ้ำเป็นรายงาน Security Assessment เคสเดียว ส่วนงาน pentest ภายใต้ผู้กำกับยังไม่มีหลักฐานในโปรเจกต์ |
| Monitoring, Incident Response และ RCA | **มีบางส่วน** #70 ตรวจ Alert จริงบน Staging พร้อม triage และกรณีควบคุม #38 มี RCA ของเหตุ Availability และผลตรวจหลังแก้ [[Staging Live Alert Rehearsal]] · [[Public Probe Incident 2026-12-30]] | เพิ่มหลักฐานการจำกัดเหตุและกู้คืนสำหรับเคส Security ที่ซ้อม พร้อมระบุขอบเขตและผลยืนยันหลังดำเนินการ |
| Policy, Standards และการจัดการข้อมูล | **มีบางส่วน** มี Threat Model, การจำกัดสิทธิ์ Deploy, การปกปิดข้อมูลในหลักฐาน และการพักตัวนับผู้ใช้ [[Threat Model]] · [[Staging Deploy Role]] · [[Staging Live Alert Rehearsal]] | ยังขาดตารางเชื่อม control กับข้อกำหนดที่เลือกจาก ISO 27001/NIST และบันทึกวัตถุประสงค์ ขอบเขต และระยะเก็บข้อมูลสำหรับประกอบการประเมินด้าน PDPA |
| การรายงานและติดตามผล | **มีหลักฐานในโปรเจกต์** รายงานอังกฤษ #38 และ #70 พร้อมผลตรวจและหลักฐานปิดงาน #41 มีบันทึกรายการช่องโหว่ที่ต้องทบทวน [[Public Probe Incident 2026-12-30]] · [[Staging Live Alert Rehearsal]] · [[Deployed Release Inventory]] | สรุปเจ้าของงาน ผลกระทบ และงานคงค้างให้ผู้ตรวจติดตามต่อได้จากรายงานฉบับเดียว |

## Agoda · Security Engineer (Bangkok Based, Relocation Support)

แหล่งอ้างอิงคือภาพประกาศ LinkedIn 9 ภาพที่ผู้ใช้ส่งมา ตำแหน่งประจำ แบบผสม ในกรุงเทพฯ พร้อมระบุการสนับสนุนการย้ายที่อยู่ รายละเอียดงานระบุระดับ Senior Security Engineer ด้าน Cloud และ Platform Security

- **หน้าที่** ออกแบบและดูแลการ Deploy อย่างปลอดภัยบน AWS และ GCP ด้วย Terraform ดูแลเครื่องมือ Security บน Kubernetes ผ่าน GitOps และ Helm สร้างเครื่องมือด้วย Go และ TypeScript ตรวจหาและแก้ Cloud misconfiguration ให้คำแนะนำทีม Engineering และพัฒนากฎแจ้งเตือนสำหรับ Cloud และ Container workloads
- **คุณสมบัติหลัก** ประสบการณ์ด้าน Security Engineering, Cloud Security หรือ Platform Engineering อย่างน้อย 8 ปี ประสบการณ์ป้องกัน production workloads ทั้ง AWS และ GCP ออกแบบและทดสอบ Terraform แก้ปัญหา Kubernetes, Helm และ GitOps เช่น Argo CD หรือ Flux เขียน Go และ TypeScript ใช้ Python ตามความเหมาะสม และฝัง security controls ใน CI/CD ประกาศระบุ **CKA และ CKS เป็นใบรับรองที่ต้องมี**
- **คุณสมบัติเสริม** AWS Certified Security – Specialty, Google Professional Cloud Security Engineer, Terraform Associate, Policy-as-Code เช่น OPA, การดูแล Istio และพื้นฐานงาน Software หรือ Platform Engineering

| หัวข้อ | สถานะและหลักฐานของโปรเจกต์ | ช่องว่างหรือหลักฐานถัดไป |
| --- | --- | --- |
| Cloud/IaC และการจำกัดสิทธิ์ | **มีบางส่วน** มี Terraform สำหรับ AWS, PR tests สำหรับ Security Group และ Deploy Role แบบจำกัดสิทธิ์ผ่าน STS [[Terraform Plan Review]] · [[Staging Deploy Role]] · [[Jenkins PR CI]] | ยังขาดหลักฐาน production บน GCP และการตรวจ วัดผล แล้วแก้ Cloud misconfiguration อย่างต่อเนื่อง |
| Kubernetes, Helm และ GitOps | **มีบางส่วน** #51 ทดสอบ kind ด้วย Deployment, readiness, rollout, rollback และ SQLite PVC [[Kubernetes Lab]] | ยังขาดการส่งงานผ่าน Helm ร่วมกับ Argo CD หรือ Flux ผลทดสอบนโยบาย Kubernetes และหลักฐานดูแล Kubernetes ใน production |
| CI/CD controls และ Security Tooling | **มีหลักฐานด้าน CI/CD** มี Jenkins PR checks, Bandit แบบรายงานผล, Trivy release gate, SBOM และเครื่องมือซ้อมที่เขียนด้วย Python [[Jenkins PR CI]] · [[Release Security]] · [[Staging Live Alert Rehearsal]] | ยังขาดตัวอย่าง Security Tooling ใน Go/TypeScript และการทดสอบ Policy-as-Code ด้วย OPA |
| Cloud/Container Detection | **มีบางส่วน** #70 วัดเส้นทาง CloudTrail → EventBridge → SQS จากเหตุจริงบน Staging ได้ 29.6 วินาทีและยืนยันกรณีควบคุม [[Staging Live Alert Rehearsal]] | ยังขาดหลักฐาน detection จาก Container runtime และการดูแลกฎแจ้งเตือนต่อเนื่อง |

## Agoda · Security Analyst Intern, Security team (Cooperative Internship 2027)

แหล่งอ้างอิงคือภาพหน้าประกาศ Agoda บน Greenhouse 8 ภาพที่ผู้ใช้ส่งมา ตำแหน่งสหกิจในกรุงเทพฯ ช่วง **มกราคม–พฤษภาคม 2027** ตามประกาศ

- **งานที่จะได้ฝึก** เฝ้าระวัง Alert ด่านแรกและช่วย triage อ่าน log หารูปแบบผิดปกติ วิเคราะห์อีเมล phishing เรียนรู้การใช้ EDR และเครื่องมือ Email/Network Security ช่วยสืบสวนเหตุ ทำ automation เพื่อลดงานซ้ำ และจัดทำเอกสาร incident, policy, procedure และสื่อ Security Awareness
- **คุณสมบัติหลัก** กำลังศึกษา Computer Science, IT หรือสาขาที่เกี่ยวข้อง มีพื้นฐาน IT Security, Windows, Linux และ Networking สนใจงาน Cyber Defense และใช้ภาษาอังกฤษได้คล่องทั้งพูดและเขียน
- **คุณสมบัติเสริม** การเขียนโปรแกรมภาษาใดก็ได้ การอ่าน log หรือใช้เครื่องมือ Security ความรู้ Networking/Cybersecurity จากการเรียนหรือฝึกเอง ความพร้อมทำงานในสภาพแวดล้อมที่เปลี่ยนเร็ว และความคุ้นเคยกับเครื่องมือ Agentic AI สำหรับเขียนโค้ด เช่น Cursor, Codex, Claude Code หรือ Grok

| หัวข้อ | สถานะและหลักฐานของโปรเจกต์ | ช่องว่างหรือหลักฐานถัดไป |
| --- | --- | --- |
| L1 Monitoring, log analysis และ triage | **มีหลักฐานในขอบเขต Staging** #70 เทียบ Alert จาก SQS กับ CloudTrail Event ID และจำแนกว่าเป็นการปฏิเสธที่คาดไว้ #39 ตามรอยเหตุ Deploy ข้าม AWS และ Jenkins [[Staging Live Alert Rehearsal]] · [[Deployment Security Events]] | สรุปเป็นบันทึก L1 ที่มีหลักฐาน เหตุผลที่ปิดเคส และเงื่อนไขส่งต่อให้ L2 |
| Automation และพื้นฐานระบบ | **มีบางส่วน** มีเครื่องมือ Python สำหรับทดสอบ EventBridge และ Probe และหลักฐานด้าน Linux, DNS, TLS/HTTPS และ AWS Security Group [[Deployment Security Events]] · [[Architecture]] · [[Public Monitoring Plan]] | แสดงสคริปต์ย่อยที่สรุป log ให้ผู้ตรวจใช้ตัดสินใจ และเพิ่มเคสวิเคราะห์ Windows Endpoint หากต้องการแสดงทักษะด้านนี้ |
| Email Security, phishing analysis และ EDR | **ยังไม่มีหลักฐาน** การคัดกรอง phishing หรือใช้ EDR ในโปรเจกต์ | ทำแบบฝึกวิเคราะห์อีเมลด้วยข้อมูลจำลองที่ไม่มีลิงก์หรือไฟล์แนบใช้งานจริง แล้วบันทึกเหตุผลจำแนกและวิธีรายงาน |
| Incident documentation และ Awareness | **มีบางส่วน** มีรายงานเหตุภาษาอังกฤษและ runbook [[Public Probe Incident 2026-12-30]] · [[Staging Live Alert Rehearsal]] | เพิ่มคู่มือสั้นสำหรับผู้ใช้ทั่วไปในการสังเกตและรายงานอีเมลน่าสงสัย ส่วนภาษาอังกฤษแบบพูดให้แสดงผ่านการอธิบายเคส |

## Agoda · Back-end Internship BKK (Cooperative Internship 2027)

แหล่งอ้างอิงคือภาพหน้าประกาศ Agoda 8 ภาพที่ผู้ใช้ส่งมา ตำแหน่งสหกิจ Back-end Engineering ในกรุงเทพฯ รับสองช่วงตามประกาศคือ **มกราคม–พฤษภาคม 2027** หรือ **สิงหาคม–ธันวาคม 2027**

- **งานที่จะได้ฝึก** พัฒนาระบบและ API ที่รองรับโหลดและรับมือความผิดพลาด ใช้ CI/CD และการทดสอบเพื่อให้ปล่อยรุ่นได้บ่อย สัมผัสวงจรตั้งแต่ความต้องการของผลิตภัณฑ์ การเลือกเทคโนโลยี และมาตรฐานโค้ด ไปจนถึงการทดสอบ Deploy และ Monitoring ตัวอย่างเทคโนโลยีในทีมคือ Scala, C#, Kafka และ Spark
- **คุณสมบัติหลัก** กำลังศึกษาปริญญาตรีหรือโทด้าน Computer Science หรือสาขาที่เกี่ยวข้อง คุ้นเคยพื้นฐาน Object-oriented และ/หรือ Functional Programming รวมถึงฐานข้อมูล relational และ/หรือ non-relational สื่อสารภาษาอังกฤษได้ดีและพร้อมเรียนรู้เร็ว
- **คุณสมบัติเสริม** Scala, C# หรือ Java เคยทำ Back-end Services และเข้าใจพื้นฐานการขยายระบบ คุ้นเคย MS SQL, Cassandra หรือ Hadoop รวมถึง Git, CI/CD และเครื่องมือ AI เช่น Claude หรือ Codex

| หัวข้อ | สถานะและหลักฐานของโปรเจกต์ | ช่องว่างหรือหลักฐานถัดไป |
| --- | --- | --- |
| Back-end, URL routes และข้อมูล | **มีหลักฐาน** FastAPI ให้บริการหน้าเว็บและ `/health` ส่วน Updater ตรวจข้อมูลก่อนเก็บ Snapshot ลง SQLite และเว็บใช้ Snapshot ล่าสุดที่บันทึกไว้เมื่อดึงข้อมูลไม่สำเร็จ [[Architecture]] · [[Lifecycle Rules]] | ทำตัวอย่างอธิบายการตรวจ input และเส้นทางอ่าน/เขียนข้อมูลของหนึ่ง feature พร้อมผลทดสอบ integration ที่รันซ้ำได้ |
| CI/CD และวงจรการปล่อย | **มีหลักฐาน** มี GitHub PR, Jenkins checks, Docker Image, S3/SSM Deploy และการตรวจ HTTPS กับ `/health` หลังปล่อย [[Jenkins PR CI]] · [[Staging Rehearsal]] · [[Public Launch and Measurement]] | เลือกหนึ่ง feature แล้วโยง Requirement → PR → Test → Deploy → ผลตรวจเป็น case study |
| Fault tolerance และการขยายโหลด | **มีบางส่วน** ซ้อม Upstream Timeout, Rollback และ Restore SQLite บน Staging ตรวจข้อมูลหลังเปลี่ยน Pod ใน kind และวัด p95, error rate, CPU และ RAM ของสามหน้าในเครื่องด้วย SQLite และโหลดเดิม [[Staging Rehearsal]] · [[Kubernetes Lab]] · [[Page Performance Benchmark]] | ยังขาดผลวัดขณะ Updater พบปัญหาภายใต้โหลดเดียวกัน และหลักฐานการขยายระบบหรือปล่อยรุ่นโดยไม่มี downtime |
| ภาษาและ data stack | **มีบางส่วน** มี Python/FastAPI, SQLite และ Git/Jenkins ที่ใช้งานจริง [[Architecture]] · [[Jenkins PR CI]] | ยังขาดหลักฐานลงมือกับ Scala/C#/Java, Kafka/Spark หรือ data platform ที่ระบุในประกาศ |

## Agoda · Data Platform Intern, DevOps (Cooperative Internship 2027)

แหล่งอ้างอิงคือภาพหน้าประกาศ Agoda บน Greenhouse 9 ภาพที่ผู้ใช้ส่งมา ตำแหน่งสหกิจในกรุงเทพฯ ช่วง **สิงหาคม–ธันวาคม 2027**

- **งานที่จะได้ฝึก** เข้าหนึ่งในสี่ทีม ได้แก่ Data Pipeline สำหรับระบบส่งข้อมูลข้ามศูนย์ข้อมูล, Data Lake Operations สำหรับ Hadoop Data Lake, Data Applications สำหรับเครื่องมือ ETL และตรวจคุณภาพข้อมูล และ Data Experience สำหรับเว็บที่ช่วยพนักงานเข้าถึงข้อมูล มี onboarding และ mentor เพื่อทำโครงการตั้งแต่ต้นแบบ การทดสอบ และ dashboard ไปจนถึง Deploy, Debug และ Automation
- **เทคโนโลยีที่ประกาศยกตัวอย่าง** Apache Kafka, Elasticsearch, Hadoop, Object Storage, Spark, Docker และ Kubernetes
- **คุณสมบัติหลัก** เป็นนักศึกษาหรือผู้จบสาย IT, Computer Science หรือสาขาเทียบเท่า ใช้ **Go หรือ Python ได้อย่างน้อยหนึ่งภาษา** สื่อสารภาษาอังกฤษได้ดีทั้งพูดและเขียน เรียนรู้เร็ว และทำงานได้ทั้งด้วยตนเองและร่วมกับทีม
- **คุณสมบัติเสริม** ความรู้หรือประสบการณ์กับ Kubernetes, Apache Hive และ Apache Iceberg

| หัวข้อ | สถานะและหลักฐานของโปรเจกต์ | ช่องว่างหรือหลักฐานถัดไป |
| --- | --- | --- |
| Data Pipeline และคุณภาพข้อมูล | **มีหลักฐาน** Updater ใช้ Python ดึงข้อมูล Lifecycle จาก endoflife.date ตรวจข้อมูลก่อนเขียน SQLite เก็บเวลาและผลรายผลิตภัณฑ์ของแต่ละรอบ และใช้ Snapshot ล่าสุดที่ตรวจผ่านเมื่อดึงข้อมูลไม่ได้ [[Architecture]] · [[Lifecycle Rules]] · [[Public Monitoring Plan]] | ยังขาดผลทดสอบ streaming หรือ distributed pipeline |
| Data Applications และ Data Experience | **มีบางส่วน** หน้า Catalog, Compare และ Planner ให้ผู้ใช้ค้นและเปรียบเทียบข้อมูล Lifecycle ได้เอง ผู้ดูแลตรวจประวัติ Updater ผ่าน CLI และ Public Monitoring pilot ตรวจความสดกับรอบที่ขาด [[Architecture]] · [[Public Monitoring Plan]] | ยังขาดหน้าเว็บสำหรับดูผลนำเข้าและเหตุขัดข้องรายรอบ |
| DevOps และการปล่อยระบบ | **มีหลักฐาน** ใช้ Jenkins และ Docker ใน CI/CD เทียบ Image ที่รันกับ Jenkins และ SBOM ซ้อมกู้ SQLite จาก S3 บน Staging และตรวจ rollout, rollback กับข้อมูลคงอยู่หลังเปลี่ยน Pod ใน kind [[Jenkins PR CI]] · [[Deployed Release Inventory]] · [[Staging Rehearsal]] · [[Kubernetes Lab]] | หลักฐาน Kubernetes อยู่ใน lab และ S3 ใช้สำหรับ Backup กับ Release Artifacts |
| Data Lake Operations | **ยังขาดหลักฐาน** | ยังไม่มีผลดูแล Data Lake หรือระบบข้อมูลกระจายด้วย Kafka, Hadoop, Spark, Elasticsearch, Hive หรือ Iceberg |

## Agoda · Infrastructure Internship BKK (Cooperative Internship 2027)

แหล่งอ้างอิงคือภาพหน้าประกาศ Agoda บน Greenhouse 8 ภาพที่ผู้ใช้ส่งมา ตำแหน่ง Software Development Intern ในทีม Infrastructure Platform Development ที่กรุงเทพฯ ช่วง **มกราคม–พฤษภาคม 2027** หรือ **สิงหาคม–ธันวาคม 2027**

- **งานที่จะได้ฝึก** พัฒนาระบบจัดการโครงสร้างพื้นฐานภายใน รวมถึงเครื่องมือและสคริปต์ที่ทำงานกับ OpenStack และ Kubernetes ช่วยแก้ปัญหาด้านการขยายระบบ ความเสถียร งานอัตโนมัติ และการตรวจหาคอขวดเพื่อปรับประสิทธิภาพ ทีมใช้ OpenTelemetry สำหรับ Monitoring และดูแลทั้ง Virtualization, Multi-tenant Compute, Software-defined Networking และ Storage
- **คุณสมบัติหลัก** กำลังศึกษาปริญญาตรีหรือโทด้าน Computer Science หรือสาขาที่เกี่ยวข้อง เขียนโปรแกรมมาในระดับมหาวิทยาลัย โดยประกาศให้ความสำคัญกับ Go หรือ Python มีพื้นฐาน Git และ Docker ใช้ Linux command line และ Bash ได้ สื่อสารและทำงานร่วมกันเป็นภาษาอังกฤษ รับผิดชอบงานของตนเองและพร้อมเรียนรู้
- **คุณสมบัติเสริม** GitLab CI/CD หรือ GitHub Actions และการกำหนด Pipeline ด้วยโค้ด เช่น YAML หรือ Bash การดูแลและปรับประสิทธิภาพ Kubernetes, OpenStack หรือ Virtualization การเขียน Dockerfile แบบ Multi-stage และแก้ปัญหา Container รวมถึงความเข้าใจโครงสร้างพื้นฐานที่รองรับความขัดข้องและพร้อมใช้งานสูง

| หัวข้อ | สถานะและหลักฐานของโปรเจกต์ | ช่องว่างหรือหลักฐานถัดไป |
| --- | --- | --- |
| Python, Linux/Bash, Git และ Docker | **มีหลักฐาน** มี Python Updater, Bash สำหรับ Bootstrap และงาน Staging บน Linux, Git PR และ Dockerfile ที่ใช้สร้าง Image ของแอป [[Architecture]] · [[Container Verification]] · [[Staging Rehearsal]] | Dockerfile ของแอปมี Build Stage เดียว ยังไม่มีตัวอย่าง Multi-stage ที่วัดผลและอธิบายข้อแลกเปลี่ยนได้ |
| CI/CD และ Provisioning | **มีหลักฐาน** มี Jenkinsfile สำหรับ CI/CD, Terraform สำหรับ AWS Staging และการซ้อม Deploy, Rollback และกู้ข้อมูลผ่าน S3/SSM [[Jenkins PR CI]] · [[Terraform Plan Review]] · [[Staging Rehearsal]] | หลักฐาน Pipeline อยู่บน Jenkins ส่วน OpenStack และการจัดเตรียม Bare Metal ยังไม่มีหลักฐานในโปรเจกต์ |
| Kubernetes และความทนทาน | **มีบางส่วน** #51 ซ้อม readiness, rollout และ rollback บน kind หนึ่ง Node และยืนยันว่า SQLite บน PVC คงเดิมหลังเปลี่ยน Pod [[Kubernetes Lab]] | ยังขาดหลักฐาน Custom Operator, การดูแลหลาย Cluster และการทดสอบความพร้อมใช้งานเมื่อ Node ขัดข้อง |
| Observability และ Performance Tuning | **มีบางส่วน** Public Monitoring pilot ตรวจ HTTPS, ความสดของ Snapshot, รอบ Updater ที่ขาด และกรณี Probe ไม่ส่งสัญญาณ วัดคอขวดหน้าเว็บก่อน–หลังในเครื่อง และวัด rollout กับ rollback ใน kind [[Public Monitoring Plan]] · [[Page Performance Benchmark]] · [[Kubernetes Lab]] | ยังขาด OpenTelemetry Trace และผลวัดก่อน–หลังใน Kubernetes ภายใต้โหลดเดียวกัน |

## B.Grimm · Cyber Security Manager / SOC Manager

แหล่งอ้างอิงคือภาพประกาศ LinkedIn 5 ภาพที่ผู้ใช้ส่งมา ตำแหน่งประจำ ทำงานที่สำนักงานย่านกรุงเทพกรีฑา กรุงเทพฯ

- **หน้าที่** นำการติดตั้ง ตั้งค่า ปรับแต่ง และดูแล SIEM/SOAR เชื่อมข้อมูลจาก Endpoint, Network, Cloud และ Identity กับ EDR, Threat Intelligence, ระบบแจ้งเตือน และ Ticketing พัฒนา detection use cases, correlation rules, enrichment, Dashboard และ playbooks เพื่อลดงานซ้ำและผลบวกลวง ติดตามเวลาตรวจพบ (MTTD) และเวลาตอบสนอง (MTTR ตามคำที่ประกาศใช้)
- **การดูแลทีมและกระบวนการ** ทำ threat hunting รวมถึงเคส APT และ insider threat ประสาน IT, Infrastructure, DevOps และทีมแอป โค้ชทีม SOC จัดทำรายงานและหลักฐาน Audit บันทึกขั้นตอนจัดการเหตุ ประเมินเครื่องมือ และสื่อสารกับผู้เกี่ยวข้องภายในและลูกค้าภายนอก
- **คุณสมบัติหลัก** ปริญญาตรีสาขาที่เกี่ยวข้องหรือประสบการณ์เทียบเท่า และประสบการณ์ด้าน Cybersecurity อย่างน้อย **5 ปี** โดยเน้น SIEM, SOAR, XDR หรือเครื่องมือ Monitoring ที่เกี่ยวข้อง ประกาศยก Google SecOps, Splunk และ Microsoft Sentinel เป็นตัวอย่าง SIEM รวมถึง EDR, IDS/IPS, Firewall, Cloud Security (AWS/Azure/GCP), IAM, Incident Response, Threat Intelligence และความคุ้นเคยกับ YARA-L 2.0, PowerShell หรือ Python

| หัวข้อ | สถานะและหลักฐานของโปรเจกต์ | ช่องว่างหรือหลักฐานถัดไป |
| --- | --- | --- |
| SIEM/SOAR และการรวม telemetry | **มีบางส่วน** #39 ตามรอย Jenkins, STS, S3 และ SSM ได้ #70 ส่งเหตุ CloudTrail จริงผ่าน EventBridge ถึง SQS [[Deployment Security Events]] · [[Staging Live Alert Rehearsal]] | ยังขาดการดูแล SIEM/SOAR, การรวม Endpoint และ Network telemetry, การเติมบริบท Threat Intelligence และการเชื่อม Ticketing |
| Detection engineering และ playbook | **มีบางส่วน** #39 ทดสอบเงื่อนไข EventBridge #70 มีทั้งเหตุปฏิเสธจริงและกรณีควบคุมที่ไม่แจ้งเตือน พร้อมผล triage [[Deployment Security Events]] · [[Staging Live Alert Rehearsal]] | ยังขาดผลเปรียบเทียบก่อนและหลัง tuning หลายกรณี และ playbook ที่สร้างเคส เก็บหลักฐาน และระบุผู้อนุมัติการตอบสนอง |
| MTTD, MTTR และ Dashboard | **มีบางส่วน** 29.6 วินาทีของ #70 คือเวลาจากเหตุถึง SQS หนึ่งครั้ง #38 มีผลทดสอบ Alarm และการฟื้นสถานะของ Availability Probe [[Staging Live Alert Rehearsal]] · [[Public Monitoring Plan]] | กำหนดจุดเริ่มและสิ้นสุดของเวลาตรวจพบและเวลาตอบสนอง เก็บหลายรอบก่อนสรุปค่าเฉลี่ย ระบุจำนวนตัวอย่าง และแยกเวลาส่ง Alert จากเวลาที่คนเริ่มตอบสนอง |
| Threat hunting, Audit และบทบาทผู้จัดการ | **มีบางส่วนด้านหลักฐาน** มี runbook, รายงาน triage และ Threat Model ที่โยงความเสี่ยงกับผลทดสอบ [[Staging Live Alert Rehearsal]] · [[Threat Model]] | ยังขาดเคส threat hunting, การเดิน SOC ต่อเนื่อง, การโค้ชทีมจริง และการประสานลูกค้าหรือผู้ตรวจระดับองค์กร |

## Deloitte · T&T – Consultant – Cyber Operate (SOC) – TH

แหล่งอ้างอิงคือภาพประกาศ LinkedIn 9 ภาพที่ผู้ใช้ส่งมา รายละเอียดประกาศลงวันที่ 20 ธันวาคม 2026 ตำแหน่งประจำ ทำงานที่สำนักงานในกรุงเทพฯ สายงาน Cyber

- **หน้าที่** เฝ้าระวังและ triage Alert ของลูกค้าจาก Network, Endpoint, Cloud และ Business Applications สืบสวน ประเมินผลกระทบ และช่วยทำ RCA สนับสนุน containment, eradication, recovery และ post-incident review ดูแลเครื่องมือ SOC ปรับ detection rules/alerting และ playbooks และเชื่อมหลักฐานจากหลายแหล่ง
- **งานที่ปรึกษา** ประสานลูกค้า ทีม IT และ Cybersecurity จัดทำบันทึกเหตุ รายงานปฏิบัติการ ขั้นตอนและเอกสารความรู้ เสนอการปรับปรุง แบ่งปันความรู้ และรับผิดชอบผลของงานร่วมกับทีม
- **คุณสมบัติหลัก** ปริญญาตรี Computer Science, Cybersecurity, IT หรือสาขาที่เกี่ยวข้อง ประสบการณ์ **3–5 ปี** ใน Security Operations, Monitoring, Incident Response หรืองานที่เกี่ยวข้อง ใช้เครื่องมือความปลอดภัยจริงอย่างน้อยหนึ่งประเภท เช่น SIEM, SOAR, EDR, NDR, IDS/IPS, Firewall, Cloud Security หรือ Threat Intelligence วิเคราะห์เหตุ บันทึกผล เสนอการแก้ไข และสื่อสารกับลูกค้าและทีมได้
- **คุณสมบัติเสริม** ความคุ้นเคยกับ NIST CSF, แนวทาง Incident Response ของ NIST หรือ MITRE ATT&CK และใบรับรอง เช่น Security+, CEH, GCIH, GCIA หรือ CISSP

| หัวข้อ | สถานะและหลักฐานของโปรเจกต์ | ช่องว่างหรือหลักฐานถัดไป |
| --- | --- | --- |
| Detection, Triage และ Rule Tuning | **มีบางส่วน** #39 ตรวจเงื่อนไข EventBridge ส่วน #70 ส่ง Alert จาก CloudTrail จริงถึง SQS ใน 29.6 วินาที มีกรณีควบคุมและผล triage [[Deployment Security Events]] · [[Staging Live Alert Rehearsal]] | เพิ่มผลทดสอบก่อนและหลังปรับกฎกับหลายกรณี พร้อมเหตุผลการจัดระดับและการส่งต่อ |
| Investigation และ Incident Response | **มีบางส่วน** #39 ตามรอย Deploy จาก Jenkins, STS, S3 และ SSM ได้ #38 มี RCA และผลตรวจหลังแก้เหตุ Availability [[Deployment Security Events]] · [[Public Probe Incident 2026-12-30]] | ซ้อมเคส Security ที่มีหลักฐานของการจำกัดเหตุ กำจัดสาเหตุ กู้คืน และทบทวนเหตุ พร้อม query ที่เชื่อม log หลายแหล่ง |
| SOC Tooling และ Framework | **มีบางส่วน** ใช้ CloudTrail และ EventBridge จริง มีแนวทางตามรอยและ Threat Model ที่เชื่อมความเสี่ยงกับผลทดสอบ [[Deployment Security Events]] · [[Threat Model]] | ยังขาดหลักฐานเดินระบบ SIEM/SOAR และ Endpoint/Network telemetry รวมถึงการโยงผลซ้อมกับแนวทาง Incident Response ที่เลือก |
| รายงานและการสื่อสารกับลูกค้า | **มีบางส่วน** #38 และ #70 มีรายงานอังกฤษพร้อมข้อค้นพบและหลักฐานตรวจซ้ำ [[Public Probe Incident 2026-12-30]] · [[Staging Live Alert Rehearsal]] | เพิ่มสรุปสำหรับลูกค้าจำลองที่แยกผลกระทบ สิ่งที่ยืนยันแล้ว และ action items พร้อมเจ้าของและเกณฑ์ติดตาม ประสบการณ์ลูกค้าจริงให้ประเมินแยกจาก Portfolio |

## งานต่อยอดที่เสนอ

1. **ถ้าเน้น SOC และหลักฐานที่ใช้ร่วมกันได้** ทำ SIEM lab หนึ่งเคส ใช้เหตุ CloudTrail ที่ปกปิดข้อมูลร่วมกับ log ตัวอย่างอีกแหล่ง สำหรับงาน Analyst ให้เก็บ query, timeline, severity, ผลกระทบ และบันทึกส่งต่อ สำหรับสาย CSOC Platform ให้เก็บผลรับและจัดรูปแบบ log ผลกฎทดสอบ และเส้นทางจาก Alert ถึงเคส สำหรับสาย SOC Manager ของ B.Grimm ให้ซ้อมเคสเดิมหลายรอบเพื่อวัดเวลาตรวจพบ เวลาส่ง Alert และเวลาตอบสนองแยกกัน พร้อมจำนวนตัวอย่างและผลบวกลวง
2. **ถ้าเน้น Platform Security** ใช้ผลเทียบ Image และการสแกนซ้ำของ Build #9 ใน [[Deployed Release Inventory]] จัดลำดับและติดตาม findings ที่พบ สำหรับสาย Kubernetes แบบ Agoda ให้ต่อยอด #51 ใน kind ด้วย Helm และ GitOps controller หนึ่งตัว เก็บผล sync, rollback และการตรวจนโยบายหนึ่งข้อกับ manifest ตัวอย่าง
3. **ถ้าเน้น Governance** เลือก controls ที่มีผลทดสอบจริงจาก [[Threat Model]] แล้วจัดทำตารางข้อกำหนดอ้างอิง หลักฐาน เจ้าของ และรอบทบทวน เป็นหลักฐานใช้ร่วมกันสำหรับ LINE MAN Wongnai เมืองไทยประกันชีวิต และ CDG
4. **ถ้าเน้นงานที่ปรึกษาและการรายงานผล** ใช้หลักฐาน #33, #38 หรือ #70 เขียน case study ไทยและอังกฤษ สรุปขอบเขต ความเสี่ยง ผลกระทบ วิธีแก้ ผลก่อน–หลัง และสิ่งที่ยังต้องติดตาม สำหรับ Deloitte ให้เพิ่มสรุปเหตุสำหรับลูกค้าจำลอง พร้อม action items และเกณฑ์ตรวจยืนยันหลังแก้
5. **ถ้าเน้นสหกิจ Security Analyst ของ Agoda** ใช้หลักฐาน #70 ทำบันทึก L1 triage ภาษาอังกฤษหนึ่งหน้า แล้วเสริมตัวอย่างวิเคราะห์อีเมลจำลองอีกหนึ่งเคสพร้อมวิธีรายงาน เพื่อแสดงทั้งการอ่านหลักฐานและการสื่อสารให้ผู้ใช้เข้าใจ
6. **ถ้าเน้นสหกิจ Back-end ของ Agoda** ต่อยอด [[Page Performance Benchmark]] โดยเทียบรอบปกติกับรอบจำลอง Upstream Timeout ใน Updater ใช้โหลดและ SQLite ชุดเดียวกัน พร้อมตรวจพฤติกรรมเมื่อเว็บใช้ Snapshot เดิม
7. **ถ้าเน้นสหกิจ Data Platform ของ Agoda** ใช้ประวัติ Updater ที่มีอยู่ใน [[Public Monitoring Plan]] ทำมุมมองสำหรับผู้ดูแลเพื่อเทียบผลดึงข้อมูลรายรอบกับอายุ Snapshot และใช้ fixture ตรวจการแสดงผลกรณีข้อมูลผ่าน ไม่ผ่าน และ Upstream Timeout
8. **ถ้าเน้นสหกิจ Infrastructure ของ Agoda** ใช้ [[Kubernetes Lab]] และชุดโหลดจาก [[Page Performance Benchmark]] เพิ่ม OpenTelemetry Trace สำหรับหนึ่งเส้นทาง ใช้ Trace และ CPU/RAM ของ Pod หาคอขวดหนึ่งจุด แล้วเทียบ p95 latency, error rate และการใช้ทรัพยากรก่อนกับหลังปรับด้วย fixture และโหลดชุดเดียวกัน

## วิธีเพิ่มประกาศ

เมื่อได้รับ JD ถัดไป ให้เพิ่มบริษัท ตำแหน่ง และแหล่งที่มา สรุปหน้าที่และคุณสมบัติหลัก/เสริม แล้วเติมตารางที่โยงกับหลักฐานและขอบเขตของผล แยกช่องว่างที่หลาย JD ต้องการร่วมกันเพื่อใช้จัดลำดับงาน
