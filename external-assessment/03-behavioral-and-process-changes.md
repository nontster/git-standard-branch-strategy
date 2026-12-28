# 03 — Behavioral & Process Changes (ข้อเสนอการปรับพฤติกรรมและกระบวนการทำงาน)

> [!IMPORTANT]
> **เอกสารแนะนำจากผู้ตรวจสอบภายนอก (External Assessor Advisory — Non-Normative)** — ไม่ใช่มาตรฐานบังคับใช้ขององค์กร

[← กลับไปหน้าสรุปการประเมิน](README.md)

---

## 0. หลักคิด (Why Behavior First)

จากการวิเคราะห์ใน [01 — Context & Constraint Analysis](01-context-and-constraint-analysis.md) ข้อจำกัดหลายข้อ (C3, C4, C6, C7, C8, C11, C12) **ไม่ได้เป็นข้อจำกัดจริงทางเทคนิคหรือกฎหมาย** แต่เกิดจาก *วิธีทำงาน* เช่น การตัด scope ช้า, batch ใหญ่, ปล่อยให้มีหลาย release ซ้อนกัน หรือการใช้ที่ประชุมเป็นกลไกควบคุมความเสี่ยง

เครื่องมือ (ดู [04](04-tooling-and-platform-recommendations.md)) ช่วยได้เพียงครึ่งเดียว — **ถ้าไม่ปรับพฤติกรรม เครื่องมือใหม่จะถูกใช้เพื่อเร่งกระบวนการเดิมที่ซับซ้อนอยู่แล้ว** หลักการที่ใช้ในเอกสารนี้อ้างอิงจาก DORA Capabilities (Working in Small Batches, Limit WIP, Streamlining Change Approval, Test Automation, Generative Culture), Lean Flow และ ITIL 4 Change Enablement

> [!NOTE]
> ทุกข้อเสนอในเอกสารนี้ **คง Core Enterprise Invariants เดิมทั้งหมด** (Build-Once/Digest Promotion, SoD, Signed Artifacts, Immutable Audit Trail, Two-Repo GitOps) — สิ่งที่เปลี่ยนคือ *ลำดับการตัดสินใจ, ขนาดงาน และผู้ที่ต้องมีส่วนร่วม* ไม่ใช่ลดการควบคุม

### สรุปรายการ

| ID | ข้อเสนอ | แก้ข้อจำกัด / Finding | ผู้ขับเคลื่อนหลัก | Effort |
| :--- | :--- | :--- | :--- | :---: |
| [B-01](#b-01) | Scope Discipline: Definition of Ready, Scope Lock ณ Cut, Drop Deadline | C3, F-01, F-04 | Product Owner / Business | S |
| [B-02](#b-02) | Small Batch, Vertical Slicing และ Branch by Abstraction | C1, C4, F-01 | Tech Lead / Developer | M |
| [B-03](#b-03) | WIP Limit ต่อ service และต่อ SIT slot | C4, C5, F-04 | Release Captain / Eng. Manager | S |
| [B-04](#b-04) | Fixed Release Cadence / Release Train สำหรับระบบที่ coupled | C4, C8 | Head of Engineering | S |
| [B-05](#b-05) | QA Shift-Left: Automation อยู่ใน Definition of Done | C6, F-04, F-05 | QA Lead / Tech Lead | M–L |
| [B-06](#b-06) | CAB Modernization: Risk-Based & Delegated Change Authority | C7, F-03 | Change Manager / IT Risk | M |
| [B-07](#b-07) | Freeze Planning ล่วงหน้า และจำกัด batch หลัง freeze | C7 | Change Manager / Business | S |
| [B-08](#b-08) | ปรับบทบาท Release Manager → Release Captain แบบหมุนเวียน | F-03, F-15 | Head of Engineering | S |
| [B-09](#b-09) | Upstream-First และวินัย Hotfix | C12, F-06 | SRE / Tech Lead | S |
| [B-10](#b-10) | Trunk Habits: branch อายุสั้น, merge บ่อย | C12, F-02 | Developer | S |
| [B-11](#b-11) | Decouple-First และ API Versioning Policy | C8, F-04 | Enterprise Architect | L |
| [B-12](#b-12) | Blameless Post-Incident Review และ Learning Loop | F-09, F-23 | SRE / Problem Manager | S |
| [B-13](#b-13) | Vendor Management & Procurement ที่ผูกกับ Supply-Chain Evidence | C11, F-21 | Procurement / Vendor Mgmt | M |
| [B-14](#b-14) | Metrics-Driven Monthly Delivery Review | F-23 | Head of Engineering / CIO | S |
| [B-15](#b-15) | Role-Based Training และ Documentation Journey | F-14 | Platform Team / L&D | S–M |

---

<a id="b-01"></a>
## B-01 — Scope Discipline: Definition of Ready, Scope Lock ณ Cut, Drop Deadline

**ปัญหาที่พบ:** เอกสารออกแบบรองรับการ "drop/defer feature กลาง SIT/UAT" เป็นเรื่องปกติ (Revert → Re-cut → Re-test ตั้งแต่ SIT) ซึ่งเป็นแหล่งของงานซ้ำที่ใหญ่ที่สุด (ดู [01 §5.2](01-context-and-constraint-analysis.md#52-การทวีคูณของ-rebuildre-test-re-test-amplification))

**ข้อเสนอ:**
1. **Definition of Ready (DoR)** ก่อน feature จะเข้าสู่ `develop`/trunk ต้องมี: acceptance criteria, business owner ที่ตัดสินใจได้, ผลกระทบต่อ downstream/DB, แผน flag (เมื่อมี flag platform) และ test approach
2. **Scope Lock ณ Release Cut:** รายการ feature ใน release ถูก "ล็อก" ใน Release Manifest/ITSM record ณ วันตัด release; การเพิ่ม feature หลัง cut = ไปรอบถัดไป (ไม่มีข้อยกเว้นนอกจาก hotfix)
3. **Drop Deadline:** กำหนดวันสุดท้ายที่ Business ยังขอ drop ได้แบบ "ต้นทุนต่ำ" (เช่น ก่อนเริ่ม SIT วันแรก) — หลังจากนั้นต้องมี **Business Justification + ผู้อนุมัติระดับ Director** และบันทึกเป็น metric `% mid-cycle drops` ([05 §5](05-target-state-and-roadmap.md#5-kpi--success-measures))
4. **เมื่อมี Feature Flags:** "Drop" = **ปิด flag** ไม่ใช่ revert code → ไม่ต้อง rebuild/re-test ทั้ง release (ทดสอบเฉพาะสถานะ flag-off ซึ่งต้องผ่านอยู่แล้วตามกฎ "test both states")

**ตัวชี้วัด:** % mid-cycle drops < 5% ของ feature ต่อไตรมาส, จำนวน RC ต่อ release ลดลง

---

<a id="b-02"></a>
## B-02 — Small Batch, Vertical Slicing และ Branch by Abstraction

**ปัญหาที่พบ:** feature branch ขนาดใหญ่และอายุยาวเป็นเหตุให้ต้องมีกลไก Atomic Merge/Revert, Ancestry Sync และ conflict resolution ระหว่าง release หลายชุด

**ข้อเสนอ:**
- **Vertical Slicing:** แตก feature เป็นชิ้นที่ส่งมอบคุณค่าได้เองภายใน ≤ 3–5 วันทำงาน (เทคนิค: SPIDR, Story Mapping)
- **Branch by Abstraction** สำหรับการเปลี่ยนแปลงใหญ่ (เช่น เปลี่ยน integration กับ core banking): สร้าง abstraction layer → implement ตัวใหม่คู่ขนาน → สลับ → ลบตัวเก่า โดยโค้ดทั้งหมด merge เข้า trunk ได้ตลอดโดยไม่กระทบ prod
- **Dark Launch / Keystone Interface:** deploy โค้ดใหม่ที่ยังไม่มี entry point ให้ผู้ใช้ (เช่น ยังไม่เปิดเมนู/route) — **ใช้ได้ทันทีแม้ยังไม่มี flag platform** และเป็นสะพานไปสู่ [T-01](04-tooling-and-platform-recommendations.md#t-01)
- **Expand/Contract** สำหรับ DB และ API (สอดคล้องกับ docs/07 ที่มีอยู่แล้ว) — ให้เป็น *ค่าเริ่มต้น* ไม่ใช่ทางเลือก

**ตัวชี้วัด:** อายุเฉลี่ยของ feature branch ≤ 3 วัน, PR size (median) ≤ 400 บรรทัด

---

<a id="b-03"></a>
## B-03 — WIP Limit ต่อ Service และต่อ SIT Slot

**ปัญหาที่พบ:** การยอมให้มีหลาย `release/*` พร้อมกันทำให้ต้องใช้ Ancestry Sync, sync PR และ AI agent มาช่วยตรวจ ทั้งยังแย่ง SIT ชุดเดียว

**ข้อเสนอ:**
| ทรัพยากร | WIP Limit ที่แนะนำ | หมายเหตุ |
| :--- | :---: | :--- |
| Active release branch ต่อ service | **≤ 2** (1 กำลังทดสอบ + 1 bake/hotfix) | ครั้งที่ 3 ต้องได้รับอนุมัติยกเว้นจาก Head of Engineering |
| Release ที่ใช้ SIT slot เดียวกัน | **≤ 1** ต่อช่วงเวลา | จองผ่านปฏิทิน/ระบบ lock ที่มีอยู่ — ห้ามแทรกคิว ยกเว้น hotfix |
| Feature ที่อยู่ระหว่างพัฒนาต่อทีม | ≤ จำนวนคนในทีม ÷ 2 | ส่งเสริม pairing/swarming แทนการเริ่มงานใหม่ |

- ใช้ **"Stop starting, start finishing"** เป็นหลักในการวางแผน sprint/PI
- แสดง WIP บน board และ dashboard ([T-14](04-tooling-and-platform-recommendations.md#t-14)) ให้ทุกคนเห็น

**ตัวชี้วัด:** จำนวน sync PR ต่อเดือน, SIT queue time, จำนวน release ที่ซ้อนกัน

---

<a id="b-04"></a>
## B-04 — Fixed Release Cadence / Release Train สำหรับระบบที่ Coupled

**ข้อเสนอ:**
- ระบบที่ยัง coupled (C8) ให้ใช้ **Release Train รอบคงที่** (เช่น ทุก 2 สัปดาห์) — feature ที่ไม่พร้อมตกรถไปรอบถัดไป ไม่ต้อง "รอ" หรือ "ยืด" release
- รอบคงที่ทำให้ Business **ไม่รู้สึกว่าต้องยัดทุกอย่างเข้า release นี้** (ลดแรงกดดันที่นำไปสู่ batch ใหญ่และ drop กลางทาง)
- ระบบที่ decouple แล้วและมี flag ให้ออกจาก train ได้ (independent deployability) — นี่คือ "ทางออก" ที่ทีมต้องพยายามไปถึง
- กำหนดปฏิทิน train ล่วงหน้าอย่างน้อย 1 ไตรมาส และสอดคล้องกับ freeze calendar ([B-07](#b-07))

---

<a id="b-05"></a>
## B-05 — QA Shift-Left: Automation อยู่ใน Definition of Done

**ปัญหาที่พบ:** Manual Regression 3–5 วันเป็นตัวคูณต้นทุนของทุก RC ใหม่ และเป็นเหตุผลหลักของ Defect Batching / Tiered Verification

**ข้อเสนอ:**
1. **Definition of Done** ของทุก story ต้องรวม automated test ที่เกี่ยวข้อง (unit + API/contract + critical-path UI เมื่อจำเป็น) — ไม่ใช่งานของทีม QA ในภายหลัง
2. **ฝัง QA ในทีม (Embedded QA / Quality Engineer):** บทบาท QA เปลี่ยนจาก "ผู้ทดสอบท้ายสาย" เป็น "ผู้ออกแบบกลยุทธ์ทดสอบและโค้ช" ร่วมเขียน acceptance test ตั้งแต่ refinement (BDD/Example Mapping)
3. **Regression Automation Backlog:** จัดลำดับตามความเสี่ยงทางธุรกิจ (เช่น โอนเงิน, ชำระบิล, เปิดบัญชี) ตั้งเป้า automate critical path ≥ 80% ภายใน 12 เดือน
4. **Manual testing ที่เหลือ** = Exploratory testing ตาม charter (มีเวลาจำกัด) ไม่ใช่ scripted regression ซ้ำทุกรอบ
5. **Test Pyramid / Testing Trophy** เป็นแนวทางขององค์กร — ลดการพึ่ง E2E ผ่าน SIT ชุดเดียว (ใช้ contract test + service virtualization, [T-06](04-tooling-and-platform-recommendations.md#t-06), [T-08](04-tooling-and-platform-recommendations.md#t-08))

**ตัวชี้วัด:** Automated regression coverage ของ critical journeys, ระยะเวลา regression ต่อ RC (เป้าหมาย ≤ 4 ชั่วโมง)

---

<a id="b-06"></a>
## B-06 — CAB Modernization: Risk-Based & Delegated Change Authority

**ปัญหาที่พบ:** CAB รายสัปดาห์สำหรับทุก Normal Change เป็นคอขวด และงานวิจัย DORA (Accelerate State of DevOps 2019) พบว่า **การอนุมัติแบบ heavyweight โดยหน่วยงานภายนอกทีมสัมพันธ์กับ performance ที่แย่ลง และไม่ได้ลด change failure rate** ขณะที่ ITIL 4 เปลี่ยนจาก "Change Management" เป็น **"Change Enablement"** และแนะนำ *Change Authority* ที่เหมาะกับความเสี่ยง

**ข้อเสนอ:**
| ระดับความเสี่ยง (คำนวณอัตโนมัติ) | ผู้อนุมัติ (Change Authority) | หลักฐาน |
| :--- | :--- | :--- |
| **Standard** (pre-approved pattern, ผ่าน gate อัตโนมัติครบ) | ไม่ต้องมีมนุษย์อนุมัติเพิ่ม — pipeline evidence = approval | ITSM record สร้าง/ปิดอัตโนมัติ ([T-04](04-tooling-and-platform-recommendations.md#t-04)) |
| **Normal – Low/Medium** | Peer + Service Owner (asynchronous) | Risk score + test evidence แนบอัตโนมัติ |
| **Normal – High** (core banking, payment, DB destructive) | Change Manager + IT Risk (async ภายใน SLA) | + Rollback plan ที่ทดสอบแล้ว |
| **Major / ข้ามหลายระบบ** | CAB (ประชุม) | CAB ทำหน้าที่ *ทบทวนความเสี่ยงเชิงระบบ* ไม่ใช่ตรวจเอกสาร |

- **Risk Score** คำนวณจากข้อมูลจริง: blast radius, ประวัติ change failure ของ service, ขนาด diff, DB change, ช่วงเวลา, coverage
- **ขยาย Standard Change แบบ data-driven:** pattern ใดสำเร็จต่อเนื่อง N ครั้ง (เช่น 10 ครั้ง ไม่มี incident) → เสนอยกระดับเป็น Standard Change ทุกไตรมาส
- **CAB เปลี่ยนบทบาท** เป็นเวทีทบทวน trend (change failure, incident) และปรับ policy — สอดคล้อง ITIL 4 และไม่ขัดหลัก SoD

> [!TIP]
> การลดด่านอนุมัติไม่ได้ลดการควบคุม — **การควบคุมย้ายจาก "คนดูเอกสาร" ไปเป็น "policy-as-code ที่บังคับทุกครั้งและเก็บหลักฐานอัตโนมัติ"** ซึ่งผู้ตรวจสอบ (Internal Audit / ธปท.) ตรวจสอบย้อนหลังได้ดีกว่า

---

<a id="b-07"></a>
## B-07 — Freeze Planning ล่วงหน้าและจำกัด Batch หลัง Freeze

**ข้อเสนอ:**
- เผยแพร่ **Change Freeze Calendar** ล่วงหน้าอย่างน้อย 1 ไตรมาส (สิ้นเดือน/สิ้นปี/วันหยุดยาว/ช่วงปิดงบ)
- **ห้ามสะสม batch** ก่อน freeze — กำหนดว่า 5 วันทำการก่อน freeze รับเฉพาะ change ความเสี่ยงต่ำ
- **จำกัดขนาด batch หลัง freeze** (เช่น ไม่เกิน 1 release ต่อ service ต่อวันในสัปดาห์แรกหลัง freeze) เพื่อป้องกัน "post-freeze big bang"
- ระหว่าง freeze ยังอนุญาต: hotfix, security patch ระดับ Critical, flag toggle ที่เป็นการ *ปิด* (kill switch) ตาม runbook

---

<a id="b-08"></a>
## B-08 — ปรับบทบาท Release Manager → Release Captain แบบหมุนเวียน

**ปัญหาที่พบ:** Release Manager ปรากฏในขั้นตอนอย่างน้อย 5 จุดต่อรอบ release (ดู [01 §5.1](01-context-and-constraint-analysis.md#51-ด่านอนุมัติโดยมนุษย์ใน-normal-release-1-feature-ไม่มี-defect-ไม่มี-db-change)) เป็น single point of failure และคอขวด

**ข้อเสนอ:**
- **Release Captain** หมุนเวียนจากทีมพัฒนา (เช่น รอบละ 2 สัปดาห์) ทำหน้าที่ประสาน release ของ service โดยใช้ Release CLI/ChatOps ([T-03](04-tooling-and-platform-recommendations.md#t-03)) — ความรู้กระจายในทีม ลด bus factor
- **Release Manager (ส่วนกลาง)** เปลี่ยนบทบาทเป็น *Release Process Owner*: ดูแล policy, ปฏิทิน train, metric และการประสาน release ข้ามระบบ (coupled) เท่านั้น
- งาน mechanical (cut branch, tag, finalize, sync) ให้ **platform identity** ทำ — มนุษย์ตัดสินใจ, เครื่องลงมือ
- ปรับ RACI ให้มี **A เพียงคนเดียวต่อกิจกรรม** (สอดคล้อง F-15)

---

<a id="b-09"></a>
## B-09 — Upstream-First และวินัย Hotfix

**ข้อเสนอ:**
- **Hotfix ต้องแตกจากสิ่งที่รันบน Prod จริง** (`prod-live` / signed tag ปัจจุบัน) — โดยเฉพาะระหว่าง Bake Window (ดู F-06)
- เมื่อมี trunk ที่เสถียร ให้ใช้ **Upstream-First** แบบ Microsoft Release Flow: แก้บน trunk ก่อน → cherry-pick ไป release branch ที่ต้องการ (มีหลักฐานลิงก์ commit ต้นทาง) เพื่อไม่ให้ fix หายในรอบถัดไป
- กรณีฉุกเฉินที่ต้องแก้บน release ก่อน ต้องเปิด **forward-port PR อัตโนมัติ** ภายใน 1 วันทำการ และ dashboard แสดง hotfix ที่ยังไม่ forward-port
- จำกัดขอบเขต hotfix: เฉพาะ fix ที่จำเป็น — ห้ามพ่วง feature/refactor

---

<a id="b-10"></a>
## B-10 — Trunk Habits: Branch อายุสั้น, Merge บ่อย

**ข้อเสนอ:**
- Developer merge เข้า trunk/`develop` อย่างน้อย **วันละครั้ง** (Continuous Integration ตามนิยามดั้งเดิม)
- งานที่ยังไม่เสร็จซ่อนด้วย flag/abstraction ([B-02](#b-02)) แทนการค้าง branch
- Rebase/update branch จาก trunk บ่อย ๆ — ลด "stale base" ที่เอกสารต้องใช้ automation มาตรวจ
- ใช้ **merge queue** ([T-02](04-tooling-and-platform-recommendations.md#t-02)) เพื่อให้ trunk เขียวเสมอ แทนการพึ่งวินัยรายบุคคล

---

<a id="b-11"></a>
## B-11 — Decouple-First และ API Versioning Policy

**ข้อเสนอ:**
- ระบุ "coupled pairs" จาก Release Manifest ที่มีอยู่ และทำ **Decoupling Backlog** จัดลำดับตามความถี่ที่ต้อง release ร่วมกัน
- ประกาศ **API Versioning & Compatibility Policy:** backward-compatible by default, deprecation window (เช่น ≥ 2 release train), Tolerant Reader, ห้าม breaking change โดยไม่มี version ใหม่
- **Consumer-Driven Contract Testing** ([T-08](04-tooling-and-platform-recommendations.md#t-08)) เป็นเงื่อนไขก่อนอนุญาตให้ service ออกจาก release train
- เป้าหมาย: ลดจำนวน release ที่ต้องใช้ multi-repo manifest/wave ลงอย่างต่อเนื่อง (metric ใน [05 §5](05-target-state-and-roadmap.md#5-kpi--success-measures))

---

<a id="b-12"></a>
## B-12 — Blameless Post-Incident Review และ Learning Loop

**ข้อเสนอ:**
- ทุก incident ระดับ Sev1–2, rollback และ break-glass ต้องมี **Post-Incident Review (PIR) แบบ blameless** ภายใน 5 วันทำการ (แนวทาง Google SRE)
- Action item จาก PIR มี owner, due date และติดตามใน backlog จริง — รายงานอัตราการปิดในการประชุม [B-14](#b-14)
- **Change failure ทุกครั้ง** (รวม rollback ที่ "สำเร็จ") ถูกบันทึกเพื่อคำนวณ Change Failure Rate และ Rework Rate อย่างซื่อตรง
- ทำ **Game Day / Rollback Drill** อย่างน้อยไตรมาสละครั้ง (สอดคล้อง F-09) เพื่อพิสูจน์ time-to-rollback ≤ 15 นาที

---

<a id="b-13"></a>
## B-13 — Vendor Management & Procurement ที่ผูกกับ Supply-Chain Evidence

**ข้อเสนอ:**
- เพิ่มเงื่อนไขมาตรฐานใน **สัญญาจ้างพัฒนา/ซื้อซอฟต์แวร์**: ส่งมอบ SBOM (SPDX/CycloneDX), provenance (SLSA), VEX, vulnerability remediation SLA, สิทธิ์ใน source escrow/rebuild, การแจ้งเหตุ security ภายในเวลาที่กำหนด (ดู F-21)
- ประเมินผู้ขายตาม **แนวทางการบริหารความเสี่ยงจากการใช้บริการจากผู้ให้บริการภายนอกของ ธปท.** และให้ Vendor Management เป็นเจ้าของ (ไม่ใช่ทีม DevOps)
- จัดให้มี **Vendor Onboarding Kit**: pipeline template, คู่มือส่งมอบ artifact, ช่องทาง quarantine — ลดการต่อรองกรณีต่อกรณี
- ทบทวน scorecard ผู้ขายรายไตรมาส (คุณภาพ artifact, จำนวน waiver, ความเร็วในการ patch)

---

<a id="b-14"></a>
## B-14 — Metrics-Driven Monthly Delivery Review

**ข้อเสนอ:**
- ประชุม **Delivery Performance Review รายเดือน** (≤ 60 นาที) ระดับ Head of Engineering / CIO ใช้ dashboard อัตโนมัติ ([T-14](04-tooling-and-platform-recommendations.md#t-14)) ไม่ใช่สไลด์ทำมือ
- วาระคงที่: DORA 4 metrics + Rework Rate, flow metrics (lead time, WIP, queue time), approvals/release, waiver count/age, PIR action closure, flag debt
- **ใช้ metric เพื่อปรับปรุงระบบ ไม่ใช่ประเมินบุคคล** (หลีกเลี่ยง Goodhart's Law) — ประกาศหลักนี้เป็นลายลักษณ์อักษร
- เลือก **1–2 ข้อจำกัดหลัก** (Theory of Constraints) มาแก้ในเดือนถัดไป แทนการแก้ทุกอย่างพร้อมกัน

---

<a id="b-15"></a>
## B-15 — Role-Based Training และ Documentation Journey

**ปัญหาที่พบ:** เอกสารมาตรฐานยาวมาก (~260 KB) ผสมเนื้อหาบังคับกับคำอธิบาย ทำให้ภาระทางความคิด (cognitive load) สูง ดู [01 §5.3](01-context-and-constraint-analysis.md#53-ภาระด้านเอกสาร-cognitive-load) และ F-14

**ข้อเสนอ:**
| บทบาท | สิ่งที่ต้องรู้ (Must-Know) | รูปแบบ |
| :--- | :--- | :--- |
| Developer | Golden Path ของ archetype ตน, กฎ branch/PR, flag rules, hotfix | Quick-start 1 หน้า + lab 2 ชม. |
| Tech Lead / Release Captain | Release CLI, cut/drop/recut, manifest, merge queue | Workshop ครึ่งวัน + shadowing 1 รอบ |
| QA / Quality Engineer | Test strategy, contract test, test data rules (PDPA/PCI) | Workshop + pairing |
| SRE / Ops | Canary/bake, rollback, break-glass, DR ของ platform | Game Day รายไตรมาส |
| Change / Risk / Audit | หลักฐานอัตโนมัติอยู่ที่ไหน, control catalog | Briefing 1 ชม. + evidence walkthrough |

- เผยแพร่เอกสารผ่าน **IDP/TechDocs** ([T-13](04-tooling-and-platform-recommendations.md#t-13)) โดยจัดตาม *journey* ไม่ใช่ตามหัวข้อ
- วัดผลด้วย **developer survey** รายไตรมาส (เช่น SPACE / DevEx) และจำนวนคำถามซ้ำใน support channel

---

## ความสัมพันธ์กับเอกสารอื่น
- เหตุผลเชิงลึกของแต่ละข้อ: [02 — Findings & Recommendations](02-findings-and-recommendations.md)
- เครื่องมือที่ช่วยให้พฤติกรรมเหล่านี้ยั่งยืน: [04 — Tooling & Platform](04-tooling-and-platform-recommendations.md)
- ลำดับการนำไปใช้: [05 — Target State & Roadmap](05-target-state-and-roadmap.md)
