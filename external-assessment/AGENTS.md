# AGENTS.md — บริบทสำหรับ AI Agent ที่ทำงานในโฟลเดอร์ `external-assessment/`

> ไฟล์นี้เขียนให้ **AI coding agent** (Antigravity/Gemini, Codex, Copilot, Cursor, Claude ฯลฯ) ใช้เป็นบริบทก่อนอ่าน แก้ไข หรือขยายผลการประเมินในโฟลเดอร์นี้
> มนุษย์อ่านได้เช่นกัน แต่เอกสารหลักสำหรับผู้อ่านทั่วไปคือ [README.md](README.md)

---

## 1. โฟลเดอร์นี้คืออะไร

- เป็น **รายงานการประเมินจากผู้เชี่ยวชาญ DevOps อิสระภายนอกองค์กร (External Assessor Advisory — Non-Normative)** ที่ประเมินมาตรฐาน Branching & CI/CD ของ **สถาบันการเงิน** ซึ่งอยู่ใน `../README.md` และ `../docs/01`–`../docs/10`
- **เอกสารในโฟลเดอร์นี้เป็นข้อเสนอแนะ ไม่ใช่มาตรฐานบังคับใช้** ถ้าข้อความในนี้ขัดกับ `../docs/` ให้ถือ `../docs/` เป็นมาตรฐานที่ใช้อยู่จริงจนกว่าองค์กรจะรับข้อเสนอไปแก้
- โจทย์ตั้งต้นจากผู้ใช้ (สรุป): สวมบทผู้เชี่ยวชาญ DevOps อิสระจากภายนอก (1) ทำความเข้าใจบริบทจากเอกสารทั้งหมด (2) แนะนำให้ปรับพฤติกรรมหากข้อจำกัดแก้ได้ด้วยพฤติกรรม หรือจัดหาเครื่องมือ/platform (3) แนะนำแนวทางมาตรฐานสากลที่พิสูจน์แล้วว่าปลอดภัยสำหรับสถาบันการเงิน (4) แยกผลประเมินเป็นเอกสารต่างหากที่ระบุชัดว่าเป็นคำแนะนำจากผู้ตรวจสอบภายนอก

### สถานะปัจจุบัน
| รายการ | ค่า |
| :--- | :--- |
| ฉบับ | 1.0 — 27 ธันวาคม 2026 (2569) |
| Baseline ที่ประเมิน | commit `5417bbe` ของ repository (README + docs/01–10) |
| ประเภท | Desk-based design review — **ยังไม่ได้สัมภาษณ์ทีม/ดูข้อมูลจริง** ตัวเลขทั้งหมดเป็นค่าประมาณจากการออกแบบ |
| ภาษา | ภาษาไทย ใช้ศัพท์เทคนิคภาษาอังกฤษ (ตามสไตล์ของ repo) |

---

## 2. กฎที่ต้องปฏิบัติ (MUST / MUST NOT)

1. **MUST** ให้ทุกไฟล์ `.md` สำหรับผู้อ่าน (ยกเว้นไฟล์นี้และไฟล์ใน `prompts/`) ขึ้นต้นด้วย banner นี้และลิงก์กลับ README:
   ```markdown
   > [!IMPORTANT]
   > **เอกสารแนะนำจากผู้ตรวจสอบภายนอก (External Assessor Advisory — Non-Normative)** — ไม่ใช่มาตรฐานบังคับใช้ขององค์กร

   [← กลับไปหน้าสรุปการประเมิน](README.md)
   ```
2. **MUST NOT** แก้ `../README.md` หรือ `../docs/*` ระหว่างงานประเมิน เว้นแต่ผู้ใช้สั่งชัดเจนให้นำข้อเสนอไปแก้มาตรฐาน
3. **MUST** คง **Core Enterprise Invariants** ของมาตรฐานเดิมไว้ในทุกข้อเสนอ: Build-Once/Digest Promotion, Registry Isolation, Signed Artifacts + SBOM/Provenance, Separation of Duties, Two-Repo GitOps, Immutable Audit Trail, Expand/Contract DB Migration
4. **MUST** เสนอเฉพาะแนวทางที่เป็นมาตรฐานสากล/พิสูจน์แล้วและเหมาะกับสถาบันการเงิน (on-prem ได้, SSO/RBAC, audit log, data residency, third-party risk)
5. **MUST NOT** รับรองผู้ขายรายใด — ชื่อผลิตภัณฑ์เป็น "ตัวอย่าง" เท่านั้น และยึดหลัก "หนึ่งความสามารถ หนึ่งเครื่องมือมาตรฐาน"
6. **MUST NOT** สร้างชื่อบริษัท/ชื่อบุคคลผู้ประเมินขึ้นเอง (ใช้ "ผู้ประเมิน DevOps อิสระจากภายนอก")
7. **MUST NOT** แต่งเลขข้อของกฎเกณฑ์ที่ไม่ได้ตรวจสอบ — อ้างระดับหัวข้อ และระบุให้ Compliance ยืนยัน
8. **MUST NOT** commit/push/เปิด PR เว้นแต่ผู้ใช้สั่ง
9. **SHOULD** ตรวจลิงก์ทุกครั้งหลังแก้ไข (ดู [§6](#6-การตรวจสอบก่อนส่งงาน-verification))

---

## 3. แผนที่ไฟล์และหน้าที่

| ไฟล์ | หน้าที่ | ID ที่เป็นเจ้าของ |
| :--- | :--- | :--- |
| [README.md](README.md) | หน้าปก, ขอบเขต/ข้อจำกัด, Executive Summary, Top-7, สารบัญ, legend, disclaimer | — |
| [01-context-and-constraint-analysis.md](01-context-and-constraint-analysis.md) | บริบทองค์กร, จุดแข็ง, จำแนกข้อจำกัด, Root-Cause Tree, Touchpoint/Toil analysis | `S1`–`S8`, `C1`–`C12` |
| [02-findings-and-recommendations.md](02-findings-and-recommendations.md) | Findings register + รายละเอียดพร้อมหลักฐานอ้างบรรทัดใน `../docs/` | `F-01`–`F-23` |
| [03-behavioral-and-process-changes.md](03-behavioral-and-process-changes.md) | ข้อเสนอด้านพฤติกรรม/กระบวนการ | `B-01`–`B-15` |
| [04-tooling-and-platform-recommendations.md](04-tooling-and-platform-recommendations.md) | เกณฑ์คัดเลือกเครื่องมือ FI + เครื่องมือแยกตามความสามารถ | `T-01`–`T-18` |
| [05-target-state-and-roadmap.md](05-target-state-and-roadmap.md) | Target state, Golden Path "1-TBD", Wave 0–4, Quick Wins, KPI, Guardrails | Wave 0–4 |
| [06-standards-and-regulatory-mapping.md](06-standards-and-regulatory-mapping.md) | จับคู่ข้อเสนอ ↔ มาตรฐาน/กฎเกณฑ์, Control Catalog ตัวอย่าง, References | `CTL-*` |
| [prompts/](prompts/F-06-hotfix-base-prod-live.md) | Prompt สำเร็จรูปสำหรับสั่ง agent ให้นำข้อเสนอไปแก้มาตรฐานจริง ตั้งชื่อ `<ID>-<slug>.md` — ปัจจุบันมี [F-06](prompts/F-06-hotfix-base-prod-live.md) | — |
| [scripts/check-links.py](scripts/check-links.py) | ตรวจลิงก์ไฟล์, anchor และเลขบรรทัด (ทุกไฟล์ `.md` ในโฟลเดอร์รวมโฟลเดอร์ย่อย) | — |

### ข้อตกลงเรื่อง ID และ anchor
- ทุกข้อที่มี ID ต้องมี anchor แบบ explicit ก่อนหัวข้อ เช่น `<a id="f-06"></a>`, `<a id="b-03"></a>`, `<a id="t-01"></a>` (ตัวพิมพ์เล็ก) แล้วลิงก์ข้ามไฟล์แบบ `[T-01](04-tooling-and-platform-recommendations.md#t-01)`
- **ห้ามเปลี่ยนเลข ID เดิม** (มีการอ้างข้ามไฟล์) — ข้อที่ยกเลิกให้คงหัวข้อไว้และระบุ "Withdrawn" ข้อใหม่ให้ต่อท้ายลำดับ (เช่น `F-24`)
- หัวข้อต่อไปนี้ถูกลิงก์ด้วย anchor อัตโนมัติจาก GitHub — **ถ้าเปลี่ยนชื่อหัวข้อต้องแก้ลิงก์ที่อ้างด้วย**:
  - `05` → `## 2. Target State Branching & Release Model`, `## 5. KPI & Success Measures`
  - `06` → `## 2. ตัวอย่างโครงสร้าง Control Catalog`
  - `01` → `### 5.1 …`, `### 5.2 …`, `### 5.3 …`
  - `04` → `## 1. เกณฑ์คัดเลือกเครื่องมือสำหรับสถาบันการเงิน (FI Selection Criteria)`
- สัญลักษณ์ประเภท: 🟥 ข้อจำกัดจริง (Inherent) · 🟨 แก้ด้วยพฤติกรรม · 🟦 แก้ด้วยเครื่องมือ · 🟩 แก้เอกสาร/การออกแบบ
- ระดับ: Critical / High / Medium / Low · Effort: S / M / L (นิยามใน README §3.1)

---

## 4. ข้อสรุปสำคัญที่ได้แล้ว (อย่าวิเคราะห์ใหม่โดยไม่จำเป็น)

**Root causes ของความซับซ้อน** (~60% ของกลไกในมาตรฐานมีไว้ชดเชย RC1/RC2):
1. **RC1 — ไม่มี Feature Flags** (ยังไม่ได้จัดหาเครื่องมือ ไม่ใช่ข้อห้ามของผู้กำกับดูแล) → selective release branch, atomic merge/revert, re-cut, re-test
2. **RC2 — โมเดล "`main` = Prod หลัง Bake"** ซ้ำซ้อนกับ GitOps `envs/prod` → finalization, stale base, post-bake revert, ต้องใช้ automation/AI ช่วย
3. **RC3 — Manual regression 3–5 วัน + SIT ชุดเดียว** → ต้นทุนทุก RC ทวีคูณ
4. **RC4 — การอนุมัติผ่านที่ประชุม** → ~10–11 gates / 12–13 approvals ต่อ normal release, Release Manager อยู่ใน ≥ 5 จุด

**ข้อเสนอหลัก:**
- Flags-as-code: OpenFeature + flagd อ่านไฟล์ flag ใน GitOps repo (ใช้ CODEOWNERS เป็น SoD/audit เดิม) กฎ: default off, TTL ≤ 90 วัน, ≤ 5 release toggles/service, ทดสอบทั้ง on/off
- ระหว่างเปลี่ยนผ่าน: deterministic auto-finalize โดย platform identity + tree-equality proof; ระยะยาว: Release Flow/trunk-based และ prod truth = GitOps + signed tag
- ลดเหลือ **4–5 human gates**: Peer review, Business sign-off, Risk-based change approval, SRE prod deploy, DBA (ถ้ามี DB)
- **ด่วน (F-06, High, Effort S):** hotfix ระหว่าง bake ต้องแตกจาก `prod-live` + Prod Descendant Gate `git merge-base --is-ancestor <prod-live> <candidate>`
- Wave 0 ต้องมี DORA baseline + VSM ก่อนเปลี่ยนแปลงอื่น

**Top-7 ใน README:** F-01, F-06, F-03, F-04, F-05, F-09, F-23 — ถ้าเปลี่ยนลำดับความสำคัญ ต้องแก้ทั้ง README และ 05

---

## 5. ข้อเท็จจริงด้านกฎเกณฑ์ที่ตรวจสอบแล้ว (ณ 27 ธ.ค. 2026)

| ข้อเท็จจริง | หมายเหตุ |
| :--- | :--- |
| ประกาศ ธปท. **สกช. 5/2566** (IT Risk ของสถาบันการเงินและสถาบันการเงินเฉพาะกิจ) **ยกเลิก สนส. 21/2562** | หนังสือ ธปท. 9 พ.ย. 2023 — เลขข้อย่อยยังไม่ได้ตรวจ ต้องให้ Compliance ยืนยัน |
| PCI DSS **v4.0.1** Req. 6.5.1–6.5.6 (6.5.3 แยก pre-prod, 6.5.4 แยกบทบาท, 6.5.5 ห้าม PAN จริงใน pre-prod, 6.5.6 ลบ test data) | ใช้อ้างใน F-05, T-06, T-09 |
| NIST **SP 800-204D** (ก.พ. 2024) — supply chain security ใน CI/CD | |
| DORA State of DevOps **2019** — heavyweight external change approval สัมพันธ์กับ performance ที่แย่ลง | ใช้อ้างใน F-03, B-06 |
| **OpenFeature** = CNCF Incubating (พ.ย. 2023) | |
| **Microsoft Release Flow** — trunk + release branch, hotfix แก้บน main ก่อนแล้ว cherry-pick | |

> ถ้าทำงานหลังวันที่ข้างต้นนานพอสมควร ให้ตรวจซ้ำว่ามีฉบับใหม่หรือไม่ (เช่น PCI DSS, ประกาศ ธปท., รายงาน DORA ปีล่าสุด) ก่อนอ้างอิง

---

## 6. การตรวจสอบก่อนส่งงาน (Verification)

```bash
python3 external-assessment/scripts/check-links.py   # ต้องได้ "errors: 0"
```
- ตรวจว่าทุกไฟล์มี banner: `grep -L "External Assessor Advisory" external-assessment/*.md` ต้องไม่มีผลลัพธ์ (ยกเว้น `AGENTS.md`; ไฟล์ใน `prompts/` ไม่ต้องมี banner)
- Mermaid: ใส่เครื่องหมายคำพูดใน label ที่มีวงเล็บ/อักขระพิเศษ, **ห้ามใช้ HTML tag** (เช่น `<br/>`) ใน label

---

## 7. วิธีทำงานต่อในอนาคต (Playbooks)

### 7.1 เมื่อมาตรฐานใน `../docs/` เปลี่ยน (Re-assessment)
1. `git diff 5417bbe..HEAD -- ../README.md ../docs/` เพื่อดูสิ่งที่เปลี่ยน
2. ตรวจลิงก์หลักฐานแบบเลขบรรทัด (`../docs/xx.md#Lnn-Lmm`) ใน 01/02 — เลขบรรทัดอาจเลื่อน (script ตรวจได้เฉพาะว่าเกินความยาวไฟล์หรือไม่ ต้องเปิดดูเนื้อหาด้วย)
3. ปรับสถานะ finding ที่องค์กรแก้แล้วเป็น **"Resolved (commit xxx)"** แทนการลบ
4. อัปเดต baseline commit, ฉบับ และวันที่ใน README และ [§1](#สถานะปัจจุบัน) ของไฟล์นี้ แล้วเพิ่มบันทึกใน [§8](#8-ประวัติการแก้ไข-changelog)

### 7.2 เมื่อได้ข้อมูลจริง (สัมภาษณ์ / VSM / DORA baseline)
- แทนค่าประมาณใน 01 §5 และ KPI ใน 05 §5 ด้วยข้อมูลจริง ระบุแหล่งและช่วงเวลาที่เก็บ
- ปรับระดับความรุนแรงของ finding ตามหลักฐาน และอัปเดต README §1.3 (ข้อจำกัดของการประเมิน)

### 7.3 เมื่อผู้ใช้สั่งให้นำข้อเสนอไปแก้มาตรฐานจริง
- ถ้ามี prompt สำเร็จรูปใน `prompts/` สำหรับ ID นั้น ให้ทำตาม prompt นั้น; ถ้ายังไม่มีและผู้ใช้ขอ ให้สร้างตามโครงเดียวกัน (บทบาท, อ่านก่อนเริ่ม, ปัญหา, Required Changes, Constraints, Acceptance Scenarios, Definition of Done, รายงานท้ายงาน)
- แก้ `../docs/` ตามข้อเสนอที่อนุมัติเท่านั้น และอ้าง ID (เช่น "ตาม F-06") ใน commit message
- อัปเดตสถานะ finding ในโฟลเดอร์นี้เป็น "Adopted"

### 7.4 ค้างอยู่ (Open Items)
- [ ] Compliance ยืนยันเลขข้อของ สกช. 5/2566 และแนวทาง third-party risk ของ ธปท. ใน 06
- [ ] สัมภาษณ์ทีม + VSM workshop เพื่อยืนยันตัวเลข touchpoint/re-test
- [x] นำ [prompts/F-06-hotfix-base-prod-live.md](prompts/F-06-hotfix-base-prod-live.md) ไปใช้แก้มาตรฐานบน branch `docs/f-06-hotfix-base-prod-live` แล้ว *(รอ Release Process Owner/SRE Lead ยืนยัน Design Decisions และรอคำสั่งผู้ใช้ให้ push/เปิด PR)*
- [x] Commit/push ผลการประเมินขึ้น `main` แล้ว (commit `51c1777`)

---

## 8. ประวัติการแก้ไข (Changelog)

| วันที่ | ฉบับ | การเปลี่ยนแปลง |
| :--- | :--- | :--- |
| 2026-12-27 | 1.0 | จัดทำรายงานฉบับแรก (README, 01–06) และไฟล์บริบทสำหรับ AI agent |
| 2026-12-27 | 1.0.1 | เพิ่ม `prompts/F-06-hotfix-base-prod-live.md` (prompt แก้มาตรฐานตาม F-06 — ยังไม่ได้นำไปใช้) |
| 2026-12-28 | 1.0.2 | นำ **F-06** ไปแก้มาตรฐานจริงใน `README.md` และ `docs/` (`01`, `02`, `03`, `04`, `06`, `08`, `09`, `10`) บน branch `docs/f-06-hotfix-base-prod-live`, ปรับสถานะ F-06 เป็น **Adopted** และอัปเดตลิงก์เลขบรรทัดใน `01`/`02` |
