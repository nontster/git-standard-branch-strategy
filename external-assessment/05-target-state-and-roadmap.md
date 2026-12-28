# 05 — Target State & Roadmap (สถาปัตยกรรมเป้าหมายและแผนดำเนินการ)

> [!IMPORTANT]
> **เอกสารแนะนำจากผู้ตรวจสอบภายนอก (External Assessor Advisory — Non-Normative)** — ไม่ใช่มาตรฐานบังคับใช้ขององค์กร

[← กลับไปหน้าสรุปการประเมิน](README.md)

---

## 1. หลักการของการเปลี่ยนผ่าน (Transition Principles)

1. **Evolution, not Revolution:** เปลี่ยนทีละ value stream โดยมี pilot และเกณฑ์ผ่าน (exit criteria) ก่อนขยายผล — มาตรฐานเดิมยังใช้ได้ตลอดช่วงเปลี่ยนผ่าน
2. **Invariants ไม่เปลี่ยน:** Build-Once/Digest Promotion, Registry Isolation, Signed Artifacts + Provenance, SoD, Two-Repo GitOps, Immutable Audit Trail, Expand/Contract DB
3. **Measure First:** ไม่มี baseline = ไม่มีการเปลี่ยนแปลง (Wave 0)
4. **Remove root causes before adding automation:** ลงทุนที่ต้นเหตุ (flags, test automation, risk-based approval) ก่อนสร้าง automation/AI เพื่อประคองอาการ
5. **Exceptions are explicit:** ระบบที่ยังต้องใช้ selective release branch (เช่น coupled legacy, vendor) ยังทำได้ แต่ต้องอยู่ในทะเบียนข้อยกเว้นพร้อมแผนออก

---

## 2. Target State Branching & Release Model

### 2.1 ภาพรวมเป้าหมาย (ระยะ 12–18 เดือน)

```mermaid
flowchart LR
    subgraph AppRepo["Application Repo"]
        FB["short-lived branch (≤ 1-3 วัน)"] -->|"PR + review + merge queue"| Trunk["main (trunk) — always releasable"]
        Trunk -->|"cut เมื่อจำเป็น (exception / regulated window)"| Rel["release/x.y (ทางเลือก, อายุสั้น)"]
        Trunk -->|"hotfix: fix on main first, then cherry-pick"| Rel
    end
    Trunk -->|"build once"| Img["Signed image digest + SBOM + provenance"]
    Rel -->|"build once"| Img
    subgraph GitOpsRepo["GitOps Repo (single source of prod truth)"]
        Envs["envs/dev, sit, uat, prod — digest pins"]
        Flags["flags/*.yaml — release decisions"]
    end
    Img -->|"promotion PR (digest only)"| Envs
    Envs --> Clusters["Clusters (Kyverno verifyImages enforce)"]
    Flags --> Flagd["flagd / flag service"]
    Flagd --> Clusters
```

| ประเด็น | ปัจจุบัน (ตามเอกสาร) | เป้าหมาย |
| :--- | :--- | :--- |
| แยก deploy กับ release | ไม่ได้ → ใช้ selective release branch | **ได้ด้วย Feature Flags** — deploy ทุกอย่างที่ merge แล้ว, release ด้วยการเปิด flag |
| Branch หลัก | `develop` + `release/*` + `main` (= prod หลัง bake) | **`main` = trunk** ที่ releasable เสมอ; `release/*` เฉพาะกรณีจำเป็น (Microsoft Release Flow) |
| สถานะ prod อยู่ที่ไหน | `main` + GitOps `envs/prod` (ซ้ำซ้อน) | **GitOps `envs/prod` + signed tag** เพียงแหล่งเดียว (OpenGitOps) |
| Finalization | merge `release/* → main` หลัง bake + automation/AI ตรวจ | **ไม่ต้องมี** (หรือ deterministic auto-finalize ระหว่างเปลี่ยนผ่าน — F-02) |
| Drop feature | revert + re-cut + re-test | **ปิด flag** (ไม่ rebuild) |
| Hotfix | แตกจาก `main` | **fix on main first → cherry-pick** ไป release ที่ยังใช้; ระหว่างเปลี่ยนผ่าน: แตกจาก `prod-live` (F-06) |
| Approval | ~10–11 gates / 12–13 approvals | **4–5 human gates** + policy-as-code |

### 2.2 Golden Path แบบใหม่: "1-TBD" (Trunk-Based with Flags)

เสนอเพิ่มเป็น archetype ใหม่ใน docs/06 สำหรับบริการที่พร้อม (ไม่แทนที่ archetype เดิมทันที):

| ขั้น | สิ่งที่เกิดขึ้น | ผู้ตัดสินใจ (Human Gate) |
| :---: | :--- | :--- |
| 1 | Developer เปิด PR (โค้ดใหม่อยู่หลัง flag default-off) | — |
| 2 | Peer review + automated checks (SAST, SCA, test, contract) ผ่าน merge queue | **Gate 1: Peer Review** |
| 3 | Build once → sign → promote digest อัตโนมัติไป dev/SIT (ephemeral + virtualization) | — (policy-as-code) |
| 4 | UAT: Business ทดสอบโดยเปิด flag ใน UAT | **Gate 2: Business Sign-off** |
| 5 | Change record สร้างอัตโนมัติ + risk score → อนุมัติตามระดับ | **Gate 3: Risk-Based Change Approval** (Standard = auto) |
| 6 | SRE อนุมัติ promotion PR ไป prod (canary + SLO analysis) | **Gate 4: SRE Prod Deploy** |
| 7 | Business Owner เปิด flag บน prod (progressive %) ผ่าน PR ใน GitOps repo | (อยู่ใน Gate 2/3 หรือ PR แยกตาม policy) |
| 8 | DB change (ถ้ามี) | **Gate 5: DBA** |
| 9 | ลบ flag ภายใน TTL | — (pipeline เตือน/บล็อกเมื่อเกิน) |

### 2.3 สิ่งที่ยังคงไว้ (Retained Exceptions)
- **Coupled legacy / Distributed monolith** ที่ยังไม่ decouple → Release Train + selective release branch + manifest (ตามมาตรฐานเดิม)
- **Vendor-delivered artifacts** → Isolated Rebuild + Quarantine (ตามมาตรฐานเดิม)
- **Non-container runtime** → Immutable Package Bundle (ตามมาตรฐานเดิม)

---

## 3. แผนดำเนินการเป็นระยะ (Wave 0–4)

```mermaid
flowchart LR
    W0["Wave 0 (0-30 วัน): Fix and Baseline"] --> W1["Wave 1 (1-3 เดือน): Standardize and Automate"]
    W1 --> W2["Wave 2 (3-6 เดือน): Pilot Flags and Decouple Testing"]
    W2 --> W3["Wave 3 (6-12 เดือน): Scale and Modernize Approval"]
    W3 --> W4["Wave 4 (12-18 เดือน): Trunk-Based by Default"]
```

### Wave 0 — Fix & Baseline (0–30 วัน)
| งาน | อ้างอิง | ผู้รับผิดชอบ |
| :--- | :--- | :--- |
| แก้ hotfix base ระหว่าง bake → `prod-live` + เพิ่ม Prod Descendant Gate | F-06 | Platform + SRE |
| ย้าย signed tag ไปอยู่บน commit ที่ build จริง | F-07 | Platform |
| แก้ RACI ให้มี A เดียว, ปรับจำนวน reviewer ให้ตรงกัน | F-15 | Process Owner |
| กำหนดรูปแบบ rollback tag ตาม SemVer | F-16 | Platform |
| Kyverno บนทุก cluster (non-prod = audit) | F-19 | Platform |
| อ้างอิง **ธปท. สกช. 5/2566** แทนฉบับที่ถูกยกเลิก (ให้ Compliance ยืนยัน) | F-12 | IT Risk / Compliance |
| ติดตั้ง DORA metrics baseline + VSM workshop 2–3 value streams | F-23, T-14 | Head of Eng. |
| ประกาศ WIP limit และ Drop Deadline (pilot) | B-01, B-03 | Eng. Managers / PO |

**Exit criteria:** มี baseline DORA + flow metrics ครบ 4 สัปดาห์, F-06 ปิดแล้ว

### Wave 1 — Standardize & Automate (1–3 เดือน)
- Reusable pipeline templates + ephemeral runners (T-12), policy engine เดียว (T-17)
- Merge queue บน `develop`/trunk (T-02), Release CLI v1: `cut/drop/recut/hotfix/rollback` (T-03)
- **Deterministic auto-finalize** โดย platform identity + tree-equality proof (F-02) และปรับกฎ SoD bot ใน docs/04
- ITSM change automation — สร้าง/แนบหลักฐาน/ปิด record อัตโนมัติ (T-04)
- คัดเลือกเครื่องมือหนึ่งตัวต่อความสามารถ (tech radar) (F-13), Renovate + golden images (T-10)
- Break-glass / platform DR runbook + rollback drill ครั้งแรก (F-09, B-12)
- Test automation baseline: critical journeys 3–5 รายการ (T-07, B-05)
- Signing ผ่าน KMS/HSM หรือ private Sigstore (T-18)

**Exit criteria:** ≥ 80% ของ repo ใช้ template กลาง, finalize lag ≤ 1 วัน, time-to-rollback ≤ 15 นาทีใน drill

### Wave 2 — Pilot Flags & Decouple Testing (3–6 เดือน)
- **Feature flag pilot** กับ 2–3 บริการที่ไม่ใช่ core (T-01) พร้อมกฎ flag ([04 §T-01](04-tooling-and-platform-recommendations.md#t-01))
- Ephemeral env + service virtualization/simulator (T-06), contract testing กับ coupled pairs สำคัญ (T-08)
- Synthetic test data + masking policy (T-09, F-05), SLO catalog สำหรับบริการ Tier-1 (T-15, F-11)
- Test Strategy standard (F-05) และ QA embedded ในทีม pilot (B-05)

**Exit criteria (pilot):** drop ผ่าน flag ≥ 1 ครั้งโดยไม่ rebuild, RCs/release ลดลง ≥ 30%, ไม่มี incident ที่เกิดจาก flag misconfiguration ระดับ Sev1–2

### Wave 3 — Scale & Modernize Approval (6–12 เดือน)
- ขยาย flags ไปบริการส่วนใหญ่ที่ deploy อิสระได้; เปิดใช้ Golden Path 1-TBD สำหรับบริการที่ผ่านเกณฑ์
- **Risk-based CAB** + delegated change authority + data-driven standard change (B-06)
- Backstage IDP: templates, TechDocs, scorecards (T-13); ปรับโครงสร้างเอกสารตาม RFC 2119 (F-14)
- Release Captain หมุนเวียน (B-08), Release Train สำหรับระบบที่ยัง coupled (B-04)

**Exit criteria:** approvals/release ≤ 5 สำหรับ 1-TBD, ≥ 40% ของ change เป็น Standard Change

### Wave 4 — Trunk-Based by Default (12–18 เดือน)
- ยกเลิก selective release branch สำหรับบริการส่วนใหญ่ — prod truth = GitOps + signed tag (F-02 ระยะยาว)
- คงข้อยกเว้นตาม [§2.3](#23-สิ่งที่ยังคงไว้-retained-exceptions) พร้อมแผนออก
- ทบทวน AI agent ที่ใช้ประคองกระบวนการเดิม — ปลดออกเมื่อต้นเหตุหมดไป และกำกับ agent ที่เหลือตาม ISO/IEC 42001 / NIST AI RMF (F-22)

---

## 4. Quick Wins (ทำได้ภายใน 2–4 สัปดาห์ ต้นทุนต่ำ)

| # | Quick Win | ผลที่คาดหวัง |
| :---: | :--- | :--- |
| 1 | Prod Descendant Gate: `git merge-base --is-ancestor <prod-live> <candidate>` | ป้องกัน hotfix/release ที่ทำให้ fix บน prod หาย (F-06) |
| 2 | Drop Deadline + ช่องทางขอ drop ที่ต้องมี justification | ลด mid-cycle drop ทันที (B-01) |
| 3 | WIP limit ≤ 2 active release/service | ลด sync PR และการแย่ง SIT (B-03) |
| 4 | Dark launch / keystone interface เป็นแนวปฏิบัติ | แยก deploy-release ได้บางส่วนก่อนมี flag platform (B-02) |
| 5 | Async approval ผ่าน PR/ITSM แทนการรอประชุมสำหรับ Low risk | ลด lead time ทันที (B-06) |
| 6 | เปิด GitHub/GitLab merge queue บน branch หลัก | trunk เขียวเสมอ (T-02) |
| 7 | Dashboard DORA จากข้อมูลที่มีอยู่ (DevLake) | baseline สำหรับทุกการตัดสินใจ (T-14) |
| 8 | แก้ข้อความอ้างอิง ธปท. ให้เป็นฉบับปัจจุบัน | ลด audit finding (F-12) |

---

## 5. KPI & Success Measures

> [!NOTE]
> ค่าเป้าหมายด้านล่างเป็น **ค่าชี้นำ (indicative)** อ้างอิงช่วงของกลุ่ม high performer ในงานวิจัย DORA และประสบการณ์ในอุตสาหกรรม — ควรปรับหลังได้ baseline จริงใน Wave 0

| กลุ่ม | KPI | นิยาม | เป้าหมาย 12 เดือน (indicative) |
| :--- | :--- | :--- | :--- |
| DORA | Deployment Frequency | จำนวน deploy ไป prod ต่อบริการ | รายสัปดาห์ → หลายครั้งต่อสัปดาห์ (บริการ 1-TBD) |
| DORA | Lead Time for Changes | commit → running in prod | ลดลง ≥ 50% จาก baseline |
| DORA | Change Failure Rate | % deploy ที่ต้อง rollback/hotfix/incident | ≤ 15% และไม่เพิ่มขึ้นระหว่างเปลี่ยนผ่าน |
| DORA | Failed Deployment Recovery Time | เวลาฟื้นจาก deploy ที่ล้มเหลว | ≤ 1 ชั่วโมง (rollback ≤ 15 นาที) |
| DORA | Rework Rate | % deploy ที่ไม่ได้วางแผน (แก้ปัญหาจาก deploy ก่อน) | ลดลงต่อเนื่อง |
| Flow | Human approvals / release | จำนวนคนที่ต้องอนุมัติต่อ normal release | ≤ 5 (1-TBD), ≤ 8 (selective) |
| Flow | RCs / release | จำนวน release candidate ต่อ release | ≤ 2 (median) |
| Flow | SIT queue time | เวลารอใช้ SIT | ลดลง ≥ 50% |
| Flow | Sync PRs / เดือน | ancestry/sync PR | ลดลง ≥ 70% |
| Flow | % mid-cycle drops | feature ที่ถูก drop หลังเริ่ม SIT | < 5% (หรือ 100% ทำผ่าน flag) |
| Flow | Finalize lag | bake สิ้นสุด → finalize เสร็จ | ≤ 1 วัน (ก่อนยกเลิก finalization) |
| Quality | Automated regression coverage | % critical journeys ที่ automate | ≥ 80% |
| Quality | Regression duration / RC | เวลาทดสอบถดถอยต่อ RC | ≤ 4 ชั่วโมง |
| Security | Waiver count / median age | จำนวนและอายุ VEX/waiver | ลดลง; ไม่มี waiver หมดอายุค้าง |
| Security | Admission policy coverage | % cluster ที่ enforce verifyImages | 100% prod, ≥ 90% non-prod |
| Flags | Flag debt | flag ที่เกิน TTL | 0 เกิน 30 วัน |
| People | Developer experience score | survey รายไตรมาส | เพิ่มขึ้นต่อเนื่อง |

---

## 6. Transition Guardrails (การ์ดเรลระหว่างเปลี่ยนผ่าน)

| ความเสี่ยง | การ์ดเรล |
| :--- | :--- |
| Flag misconfiguration บน prod | flag change ผ่าน PR + CODEOWNERS (Business + SRE), progressive rollout, kill switch, test both states |
| Flag debt สะสม | TTL ≤ 90 วัน, จำกัด ≤ 5 release toggles/service, dashboard + pipeline block |
| ลดด่านอนุมัติแล้วความเสี่ยงสูงขึ้น | ติดตาม Change Failure Rate รายเดือน — หากเพิ่มขึ้นเกิน baseline ให้ระงับการขยาย standard change และทบทวน |
| Auditor ไม่คุ้นกับหลักฐานแบบอัตโนมัติ | Evidence walkthrough กับ Internal Audit ก่อน Wave 3, control catalog ([06 §2](06-standards-and-regulatory-mapping.md#2-ตัวอย่างโครงสร้าง-control-catalog)) |
| ทีมเปลี่ยนไม่พร้อมกัน | ทะเบียน archetype ต่อบริการ, pilot + exit criteria, ข้อยกเว้นมีเจ้าของและวันหมดอายุ |
| Platform ล่มกลางการเปลี่ยนผ่าน | Break-glass + platform DR (F-09) ต้องพร้อมก่อน Wave 2 |
