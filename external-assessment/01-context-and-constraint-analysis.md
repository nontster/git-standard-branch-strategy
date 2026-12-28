# 01 — Context Understanding & Constraint Analysis

> [!IMPORTANT]
> **เอกสารแนะนำจากผู้ตรวจสอบภายนอก (External Assessor Advisory — Non-Normative)** — ไม่ใช่มาตรฐานบังคับใช้ขององค์กร

[← กลับไปหน้าสรุปการประเมิน](README.md)

---

## 1. ความเข้าใจบริบทขององค์กร (Organizational Context as Understood)

จากเอกสารทั้งหมด ผู้ประเมินสรุปบริบทขององค์กรได้ดังนี้:

| มิติ | สิ่งที่เข้าใจจากเอกสาร | แหล่งอ้างอิง |
| :--- | :--- | :--- |
| **ประเภทองค์กร** | สถาบันการเงินภายใต้การกำกับของ ธปท. มีระบบชำระเงิน/บัตร (PCI DSS) และอ้างอิง ISO/IEC 27001 | [README.md](../README.md#L3) |
| **รูปแบบระบบ** | ผสมหลายแบบ: Polyrepo Microservices (หลัก), Web/Mobile, Modular Monolith, Domain Monorepo, Distributed Monolith 3–10 repos, VM/Batch/API Gateway และระบบจาก Vendor/Outsource | [README.md](../README.md#L28-L37) |
| **Runtime หลัก** | Kubernetes + GitOps (ArgoCD/Flux + Argo Rollouts) และมีระบบ Non-Container ใช้ Ansible/Terraform | [02](../docs/02-release-and-artifact-promotion.md), [05](../docs/05-application-adaptations.md#L87-L96) |
| **สภาพแวดล้อม** | DEV → SIT → UAT → Staging → Prod โดย **SIT/UAT อาจมีชุดเดียว** เพราะเชื่อมต่อ Core Banking/Mainframe/Payment Switch ที่มีปลายทางเดียว | [01 §6.3](../docs/01-branching-strategy.md#L165-L172) |
| **ลักษณะการทำงาน** | พัฒนาหลาย feature พร้อมกัน, Business อาจสั่ง drop/defer กลาง SIT/UAT, มีหลาย release ซ้อนกัน | [01 §1](../docs/01-branching-strategy.md#L9-L11) |
| **การทดสอบ** | ยังพึ่ง **Manual Regression 3–5 วันต่อรอบ** | [02 §5.1](../docs/02-release-and-artifact-promotion.md#L155-L161) |
| **Change Management** | CAB รายสัปดาห์, ECAB, Change Freeze (สิ้นเดือน/วันเงินเดือนออก/ปิดงบ/เทศกาล), เริ่มมี Standard Change | [04 §2.6](../docs/04-governance-and-compliance-gates.md#L104-L115) |
| **เครื่องมือที่ยังไม่มี** | **Feature Flag Platform** (ระบุชัดว่า "ยังไม่มี") และยังไม่ระบุว่ามี Developer Portal, Merge Queue, Test Automation Platform หรือ DORA Metrics | [README.md](../README.md#L3), [05 §6](../docs/05-application-adaptations.md#L121-L137) |
| **ความพร้อมด้าน AI** | กำลังพิจารณานำ AI Agent มาช่วยแบบ Advisory/Draft-Only ภายใต้ SoD | [08](../docs/08-platform-automation-and-ai-guardrails.md) |

---

## 2. จุดแข็งที่ต้องรักษาไว้ (Strengths to Preserve)

ผู้ประเมินเห็นว่าองค์ประกอบต่อไปนี้ **สอดคล้องหรือดีกว่าแนวปฏิบัติสากล** และ **ไม่ควรลดระดับ** ระหว่างการปรับปรุง:

| # | จุดแข็ง | เทียบกับมาตรฐานสากล |
| :---: | :--- | :--- |
| S1 | **Build-Once, Promote by Immutable Digest** และห้าม rebuild ข้าม environment | ตรงกับ Continuous Delivery / SLSA Build Integrity |
| S2 | **Two-Repo GitOps + Registry Isolation + Promotion Gate แบบ fail-closed** | ตรงกับ OpenGitOps v1.0 และ NIST SP 800-204D |
| S3 | **Supply Chain Controls** (SAST/SCA/Secret Scan/SBOM/Cosign/Admission Control) และ **VEX-as-Code พร้อม TTL** | ตรงกับ NIST SSDF, SLSA, CISA SBOM/VEX guidance |
| S4 | **Expand-and-Contract** ทั้ง DB และ API, ห้าม automated down-migration บน Prod, Liquibase แบบ immutable changeset + least-privilege DB role | ตรงกับ DORA capability "Database change management" |
| S5 | **SoD ที่บังคับด้วยระบบ** (CODEOWNERS ราย env, Bot แยกสิทธิ์, ห้าม PAT ถาวร, OIDC short-lived credentials) | ตรงกับ ISO 27001 A.5.3, PCI DSS 6.5.4 |
| S6 | **Progressive Delivery + Auto-Abort** และ Artifact-First Rollback | ตรงกับ Google SRE canarying practice |
| S7 | **AI Guardrails** (Deterministic gate always wins, Draft-only, prompt-injection defense, private LLM boundary) | สอดคล้องแนวคิด ISO/IEC 42001 และ NIST AI RMF |
| S8 | **"Simple by Default, Specialized by Exception"** และ ARB gate สำหรับ Monorepo แบบอิสระ | ตรงกับแนวคิด Platform Engineering / Paved Road |

---

## 3. การจำแนกข้อจำกัด (Constraint Classification)

หลักการสำคัญของการประเมินคือ **ไม่ยอมรับข้อจำกัดทุกข้อว่าเปลี่ยนไม่ได้** โดยจำแนกเป็น 3 กลุ่ม:

- 🟥 **ข้อจำกัดจริง (Inherent):** มาจากกฎหมาย/ผู้กำกับดูแล/ฟิสิกส์ของระบบ → ต้อง *ออกแบบรองรับ*
- 🟨 **แก้ได้ด้วยการปรับพฤติกรรม (Behavioral):** มาจากวิธีทำงาน การตัดสินใจ หรือวัฒนธรรม → ต้อง *เปลี่ยนวิธีทำงาน*
- 🟦 **แก้ได้ด้วยเครื่องมือ/แพลตฟอร์ม (Tooling):** มาจากการขาดเครื่องมือที่ตลาดมีอยู่แล้ว → ต้อง *จัดหา/สร้าง*

| # | ข้อจำกัดตามเอกสาร | ประเภท | ต้นเหตุจริง (Root Cause) | แนวทางที่เอกสารใช้อยู่ | ข้อเสนอของผู้ประเมิน |
| :---: | :--- | :---: | :--- | :--- | :--- |
| C1 | หลาย feature พร้อมกัน แต่ไม่ใช่ทุก feature จะ release | 🟦🟨 | แยก "deploy" กับ "release" ไม่ได้ เพราะไม่มี flag | Selective Release Branch | Feature Flags + Trunk-Based (F-01) |
| C2 | **ไม่มี Feature Flags** | 🟦 | **ยังไม่ได้จัดหา** (ไม่ใช่ข้อห้ามจากผู้กำกับดูแล) | Atomic Merge / Revert / Re-cut | จัดหา Flag Platform แบบติดตั้งภายใน + SoD (F-01) |
| C3 | Business สั่ง drop/defer กลาง SIT/UAT | 🟨 | ตัด scope ช้า, Definition of Ready ไม่ชัด, batch ใหญ่ | Revert/Re-cut + re-test ตั้งแต่ SIT | Scope Discipline + Drop = ปิด Flag (B-01) |
| C4 | หลาย release ซ้อนกัน | 🟨 | ไม่มี WIP limit, release ใหญ่และนาน | หลาย `release/*` + Ancestry Sync | WIP Limit + Cadence (B-03, B-04) |
| C5 | SIT/UAT มีชุดเดียว | 🟥🟦 | ปลายทาง Core Banking มีชุดเดียวจริง แต่ *ทุกการทดสอบ* ไม่จำเป็นต้องใช้ปลายทางจริง | Env Lock + Queue | Service Virtualization/Simulator + Ephemeral Env (T-06) |
| C6 | Manual Regression 3–5 วัน | 🟨🟦 | ยังไม่ได้ลงทุน Test Automation, QA แยกจากทีมพัฒนา | Defect Batching + Tiered Verification | QA Shift-Left + Automation เป็น Definition of Done (B-05, T-07) |
| C7 | CAB ช้า / Change Freeze | 🟥🟨 | Freeze มีเหตุผลทางธุรกิจจริง 🟥 แต่ *CAB รายสัปดาห์สำหรับทุก change* เป็นการเลือกของกระบวนการ 🟨 | Freeze Gate + Standard Change | Risk-Based Automated Change Approval (B-06, T-04) |
| C8 | Coupled Multi-Repo (Distributed Monolith) | 🟨 | สถาปัตยกรรม coupling สูง, ไม่มี API versioning policy | Release Manifest + Waves | Decouple-First + Contract Testing + API Versioning (F-04, T-08) |
| C9 | Unfixable / False-Positive CVE | 🟥🟦 | Upstream ยังไม่ออก patch (จริง) แต่จำนวน waiver ลดได้ด้วย dependency hygiene | VEX-as-Code + TTL | Renovate + Minimal/Distroless base + Reachability (F-20) |
| C10 | Non-Container / Hybrid Runtime | 🟥 | ระบบ legacy จริง | Immutable Package Bundle | **เห็นด้วย** คงแนวทางเดิม |
| C11 | Outsource / Vendor boundary | 🟥🟨 | IP/Access boundary จริง แต่ข้อกำหนดในสัญญาจ้างเป็นเรื่องที่ต่อรองได้ | Isolated Rebuild + Quarantine | เพิ่มเงื่อนไข SBOM/Provenance/Vuln SLA ในสัญญา (F-21) |
| C12 | ลืม merge `release/* → main` / แตก branch จาก `main` เก่า | 🟨 *(เกิดจากการออกแบบเอง)* | **โมเดล "`main` = Prod หลัง Bake"** ทำให้เกิด state ค้าง | Automation 2 ชั้น + AI Agent | ระยะสั้น: Deterministic Auto-Finalize; ระยะยาว: ตัดต้นเหตุ (F-02) |

> [!TIP]
> จาก 12 ข้อจำกัด มีเพียง **C10 ข้อเดียวที่เป็นข้อจำกัดจริงล้วน** ข้อจำกัดที่เหลือ **มีองค์ประกอบที่แก้ได้ด้วยพฤติกรรมหรือเครื่องมือ** และ C12 เป็นข้อจำกัดที่ **การออกแบบสร้างขึ้นเอง**

---

## 4. Root-Cause Tree: ความซับซ้อนมาจากไหน

```mermaid
flowchart LR
  RC1["Root Cause 1: No Feature Flags (Tooling Gap)"]
  RC2["Root Cause 2: main must equal Prod after Bake (Design Choice)"]
  RC3["Root Cause 3: Manual Regression + Single SIT/UAT (Behavior + Tooling)"]
  RC4["Root Cause 4: Approval-by-Meeting Governance (Behavior)"]

  RC1 --> M1["Selective release/* per version"]
  RC1 --> M2["Atomic Feature Merge rule"]
  RC1 --> M3["Mid-cycle Drop: revert or Clean Re-cut"]
  RC1 --> M4["Long-lived feature branches until Finalize"]
  RC1 --> M5["DB drift in SIT/UAT from dropped features"]

  RC2 --> M6["Post-Bake Finalization PR"]
  RC2 --> M7["prod-live ref + Reconciliation Lock"]
  RC2 --> M8["Stale-Base CI + Portal scaffolding"]
  RC2 --> M9["Post-Bake revert -m 1 + Revert-of-Revert trap"]
  RC2 --> M10["AI Finalization + Sync Agents"]

  M3 --> M11["rc.N+1 rebuild and restart at SIT"]
  M6 --> M12["main-Ancestry Sync into all active release/*"]
  M12 --> M11
  RC3 --> M13["Defect Batching + Tiered Verification + Env Lock Queue"]
  M11 --> M13
  RC4 --> M14["10-12 human gates per release, RM bottleneck"]
  M13 --> OUT["Long lead time, large batches, pressure to bypass gates"]
  M14 --> OUT
```

**การตีความ:** การเพิ่ม automation/AI ใน [08](../docs/08-platform-automation-and-ai-guardrails.md) เป็นการ **รักษาอาการ (symptom)** ของ Root Cause 2 ได้ดี แต่การ **ลดหรือตัดต้นเหตุ** จะให้ผลที่ดีกว่าและดูแลระยะยาวง่ายกว่า (ลดจำนวนสิ่งที่ต้องดูแลลง ไม่ใช่เพิ่ม)

---

## 5. Toil & Touchpoint Analysis (ประมาณจากการออกแบบ)

### 5.1 ด่านอนุมัติโดยมนุษย์ใน Normal Release (1 feature, ไม่มี defect, ไม่มี DB change)

| # | ด่าน | ผู้อนุมัติ | แหล่งอ้างอิง |
| :---: | :--- | :--- | :--- |
| 1 | Feature PR → `release/*` | Tech Lead / Peer | [04 RACI](../docs/04-governance-and-compliance-gates.md#L17) |
| 2 | GitOps PR → `envs/sit` | Tech Lead / QA | [09 §2.2](../docs/09-two-repo-workflows-and-cicd-pipelines.md#L63) |
| 3 | GitOps PR → `envs/uat` | QA Lead | [09 §2.2](../docs/09-two-repo-workflows-and-cicd-pipelines.md#L64) |
| 4 | UAT Business Sign-off | Business Owner | [04 RACI](../docs/04-governance-and-compliance-gates.md#L21) |
| 5 | GitOps PR → `envs/staging` | **Release Manager** + QA Lead | [09 §2.2](../docs/09-two-repo-workflows-and-cicd-pipelines.md#L65) |
| 6 | CAB Approval (CR) | CAB (**RM** เป็น R) | [04 RACI](../docs/04-governance-and-compliance-gates.md#L25) |
| 7 | Trigger Registry Promotion Gate | **Release Manager** (หรือ ITSM webhook) | [09 §4.3](../docs/09-two-repo-workflows-and-cicd-pipelines.md#L171) |
| 8 | GitOps PR → `envs/prod` | **Release Manager** + SRE | [09 §2.2](../docs/09-two-repo-workflows-and-cicd-pipelines.md#L66) |
| 9 | Finalization PR `release/* → main` | **Release Manager** / SRE | [01 §7](../docs/01-branching-strategy.md#L189) |
| 10 | Sync PR `main → release/*` อื่นที่ active (ต่อ 1 release) | Tech Lead | [01 §6.2](../docs/01-branching-strategy.md#L153-L162) |
| (+1) | DBA review `update-sql` (กรณีมี DB change) | DBA | [07 §5.2](../docs/07-database-migration-liquibase.md#L177) |

**ผล:** ประมาณ **10–11 ด่าน / 12–13 การอนุมัติ** ต่อ release และ **Release Manager อยู่ใน ≥ 5 ด่าน** (ไม่รวม Scope Manifest, `env-lock.yaml`, การถอด feature) — ถ้า RM ลาหรือติดประชุม release ทั้งหมดหยุด (Single Point of Failure)

### 5.2 การทวีคูณของ Rebuild/Re-test (Re-test Amplification)

ใน 1 release (`1.5.0`) ที่ทำงานซ้อนกับ `1.4.0`:

1. Defect batch 2 รอบ → `rc.2`, `rc.3` (เริ่ม SIT ใหม่ทุกครั้ง)
2. `1.4.0` finalize เข้า `main` → `1.5.0` ติด Ancestry Gate → sync → `rc.4` → re-verify
3. มี P1 hotfix ระหว่างทาง → sync อีกครั้ง → `rc.5` → re-verify
4. ถ้าแต่ละรอบ re-verify ใช้ Manual Regression 3–5 วัน และ SIT มีชุดเดียว → **release หนึ่งรอบอาจใช้ SIT 2–4 สัปดาห์** และไปบล็อก release ถัดไปต่อเนื่อง

> [!WARNING]
> สภาพนี้สร้าง **แรงกดดันให้ทีมขอข้ามด่าน** ซึ่งเอกสาร [02 §5.1](../docs/02-release-and-artifact-promotion.md#L157) ระบุไว้เองว่าเป็นความเสี่ยง — การลดเวลาวงรอบ (cycle time) จึงเป็น **มาตรการด้านความปลอดภัย** ด้วย ไม่ใช่แค่เรื่องความเร็ว

### 5.3 ภาระด้านเอกสาร (Cognitive Load)

- 10 เอกสาร + README รวมประมาณ **260 KB** และ **8 รูปแบบ Golden Path/Variant**
- เนื้อหาที่ "บังคับ" (normative) ปนกับ "คำอธิบาย/เหตุผล" (informative) ทำให้ผู้ปฏิบัติแยกไม่ออกว่าข้อใดเป็น MUST/SHOULD
- Developer ทั่วไปต้องเข้าใจ Git ระดับสูง (`revert -m 1`, revert-of-revert, re-cut, ancestry) ซึ่งเป็นจุดที่ผิดพลาดง่ายที่สุด
