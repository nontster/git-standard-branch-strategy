# 06 — Golden Path 2: Independent Multi-Service Monorepo (Paved Road)

[← กลับไปที่หน้าหลัก (README.md)](../README.md)

เอกสารนี้กำหนด **Golden Path 2 (Specialized / Opt-In Paved Road)** สำหรับ **Independent Multi-Service Monorepo** ที่มีหลาย microservices และ `libs/*` อยู่ร่วมกันใน repository เดียวแต่ต้อง **build, test, approve และ release แยกอิสระออกจากกัน**

> **ตำแหน่งของเอกสารนี้:** สำหรับ **Polyrepo**, **Modular Monolith** (1 repo = 1 deployable artifact) และ **Domain Monorepo — Lockstep Release** (2–5 services ที่ปล่อยพร้อมกันเป็นชุด) ให้ใช้ **Golden Path 1 (Standard / Default)** และดูแนวทางปรับใช้ใน [05-application-adaptations.md](05-application-adaptations.md)

---

## 1. เหตุผลในการแยกเป็น Golden Path พิเศษ ("Simple by Default, Specialized by Exception")

การแยก Independent Multi-Service Monorepo ออกมาเป็น Paved Road เฉพาะช่วยให้:

1. **ลด Cognitive Load ของทีมส่วนใหญ่:** ทีมที่ใช้ Polyrepo หรือ Domain Lockstep ไม่ต้องแบกรับความซับซ้อนของ service-scoped branching, path-restriction gate หรือ dependency-graph ancestry check
2. **รักษาความชัดเจนด้าน Audit & Compliance:** ทุก Golden Path ต้องยึด **Core Enterprise Invariants** ชุดเดียวกัน 100% ต่างกันเฉพาะกลไก Git/CI Execution ทำให้ Auditor ตรวจตามประเภทของระบบได้ตรงจุด
3. **ป้องกัน "Fake Monorepo":** ทีมที่ต้องการรวมหลาย independent services ใน repo เดียวต้องผ่าน **Entry Criteria / ARB Gate** และมี tooling + guardrails ครบตั้งแต่วันแรก

### 1.1 Core Enterprise Invariants (บังคับเหมือน Golden Path 1 ทุกข้อ)

- **Build-Once, Promote-Many** ด้วย immutable digest (`image@sha256:...`)
- **Two-Repository GitOps Architecture** แยก App Repo กับ Deployment/Config Repo
- **Registry Isolation & Automated Promotion Gate** (Non-Prod Registry → Gate → Prod Registry)
- **Full Segregation of Duties (SoD)**, 4-eyes Code Review, Ticket Traceability, UAT Sign-off และ CAB/ECAB
- **Supply Chain Security** (SAST, SCA, Secret Scan, Container Scan, SBOM, Cosign Signing, Kyverno/OPA Admission Control)
- **Expand-and-Contract** สำหรับ Database Schema และ API/Event Contract
- **Artifact-First Rollback** และ `main` สะท้อน Production เสมอ *(เฉพาะของแต่ละ service ที่ถูก merge หลัง Prod verified)*

### 1.2 ตารางจำแนก Monorepo 3 ประเภทและ Golden Path Routing

| ประเภท Monorepo | ลักษณะโครงสร้าง | Golden Path | กลไก Release & Branching | เอกสารอ้างอิง |
| :--- | :--- | :--- | :--- | :--- |
| **Modular Monolith** | 1 repo = 1 deployable artifact (หลายโมดูลธุรกิจในโค้ดเบสเดียว) | **Golden Path 1** *(Standard / Default)* | `release/<x.y.z>` เดียว, `vX.Y.Z-rc.N` เดียว, Release Train + Module `CODEOWNERS` | [05-application-adaptations.md](05-application-adaptations.md) |
| **Domain Monorepo (Lockstep Release)** | 2–5 services ในโดเมนเดียวกันที่ปล่อยพร้อมกันเป็นชุด (bounded context เดียว) | **Golden Path 1** *(Multi-Artifact Variant)* | `release/<x.y.z>` เดียว, หลาย image digests ภายใต้ Release Bundle Manifest เดียว, Promote/Rollback พร้อมกัน | [05-application-adaptations.md](05-application-adaptations.md) |
| **Independent Multi-Service Monorepo** | หลาย microservices + `libs/*` ที่ปล่อยแยกอิสระข้ามทีม/ข้ามรอบ release | **Golden Path 2** *(Specialized / Opt-In)* | Service-scoped `release/<service>/<x.y.z>`, Path-Restriction Gate, Affected-Path Ancestry Gate, Shared Lib Policy | **เอกสารนี้** |

### 1.3 แผนภาพเลือก Golden Path

```mermaid
flowchart LR
  START["Repository Structure?"] --> Q1{"1 Repo = 1 Deployable?"}
  Q1 -->|"Yes (Polyrepo / Modular Monolith)"| GP1A["Golden Path 1: Standard (Default)"]
  Q1 -->|"No (Multiple Services)"| Q2{"2-5 Services Released Together (Lockstep)?"}
  Q2 -->|"Yes (Domain Monorepo)"| GP1B["Golden Path 1: Multi-Artifact Variant"]
  Q2 -->|"No (Independent Release Cycles)"| ARB{"ARB Approved + Graph Tooling Ready?"}
  ARB -->|"Yes"| GP2["Golden Path 2: Independent Multi-Service Monorepo"]
  ARB -->|"No"| SPLIT["Use Polyrepo or Domain Lockstep Instead"]
```

---

## 2. Entry Criteria & ARB Approval Gate

ก่อนทีมจะได้รับอนุมัติให้นำระบบเข้าสู่ **Golden Path 2** ต้องผ่านการอนุมัติจาก **Architecture Review Board (ARB)** และ Platform Engineering โดยแสดงหลักฐานครบ 3 ด้าน:

| เกณฑ์อนุมัติ | รายละเอียดที่ต้องพิสูจน์ |
| :--- | :--- |
| **1. Architectural Justification** | เหตุผลชัดเจนว่าทำไม Polyrepo (1 repo/service) หรือ Domain Monorepo (Lockstep Release) ไม่ตอบโจทย์ (เช่น ข้อจำกัดเชิงการทดสอบข้าม service, build cache หรือ governance ระดับแพลตฟอร์ม) |
| **2. Supported Graph Tooling** | ใช้ build/dependency graph tool ที่ Platform รองรับอย่างเป็นทางการ (เช่น Bazel, Nx, Turborepo, Pants หรือ deterministic dependency manifest) ที่สามารถคำนวณ **affected services และ transitive `libs/*` dependencies** ได้แม่นยำ |
| **3. Day-1 Guardrails Ready** | เปิดใช้งานครบทั้ง 4 กลไกบังคับในหัวข้อที่ 3 (Service-scoped naming & tagging, Path-Restriction PR Gate, Affected-Path `main`-Ancestry Gate, และ Shared Library Policy) + Folder-level `CODEOWNERS` **ก่อนรับ Production workload** |

> **หมายเหตุ:** หากทีมยังไม่มี Feature Flag Platform และไม่ได้ลงทุนใน graph tooling เต็มรูปแบบ ทางเลือกที่ลดความเสี่ยงและต้นทุน Audit ได้ดีกว่าคือ **Polyrepo** หรือ **Domain Monorepo (Lockstep Release)**

---

## 3. กลไกบังคับเฉพาะ 4 ข้อ (Mandatory Multi-Service Controls)

### 3.1 Service-Scoped Branching, Versioning & Tagging

ในเมื่อหลาย service แชร์ `main` เดียวกัน การใช้ชื่อ `release/1.4.0` หรือ tag `v1.4.0` ระดับ repo จะชนกันทันที จึงต้องระบุ `<service>` กำกับเสมอ:

| ประเภท | Golden Path 1 (Default) | Golden Path 2 (Multi-Service Monorepo) |
| :--- | :--- | :--- |
| **Feature Branch** | `feature/<ticket>-<slug>` | `feature/<ticket>-<slug>` *(แยก 1 service/PR เข้า release)* |
| **Release Branch** | `release/<x.y.z>` | **`release/<service>/<x.y.z>`** |
| **Bugfix Branch** | `bugfix/<x.y.z>-<ticket>-<slug>` | **`bugfix/<service>/<x.y.z>-<ticket>-<slug>`** |
| **Hotfix Branch** | `hotfix/<x.y.z>` | **`hotfix/<service>/<x.y.z>`** |
| **DEV Image Tag** | `0.0.0-dev.<ticket>.<sha>` | `0.0.0-dev.<ticket>.<sha>` *(บล็อกไม่ให้เข้า SIT+)* |
| **RC Git Tag** | `vX.Y.Z-rc.N` | **`<service>/vX.Y.Z-rc.N`** |
| **Hotfix Git Tag** | `vX.Y.Z-hf.N` | **`<service>/vX.Y.Z-hf.N`** |
| **Final Prod Tag** | `vX.Y.Z` *(Signed)* | **`<service>/vX.Y.Z`** *(Signed บน `main` หลัง Prod verify)* |
| **Live Prod Ref** *(Read-Only)* | `prod-live` | **`<service>/prod-live`** *(ชี้ commit ที่รันบน Prod จริงของ service นั้น)* |
| **Image Reference** | `<registry>/<repo>:vX.Y.Z-rc.N@sha256:...` | **`<registry>/<service>:vX.Y.Z-rc.N@sha256:...`** |

> **Design Decision (`<service>/prod-live`):** กำหนด read-only ref ต่อ service ให้สอดคล้องกับรูปแบบ `<service>/vX.Y.Z` เพื่อให้แต่ละ service แตก `hotfix/<service>/<x.y.z>` จาก commit ที่รันบน Prod จริงของตนเองและตรวจ **Prod Descendant Gate** ([04-governance-and-compliance-gates.md](04-governance-and-compliance-gates.md)) ได้อิสระโดยไม่กระทบ service อื่นใน monorepo *(ให้ Release Process Owner / SRE Lead ยืนยันรูปแบบชื่อ ref ก่อนบังคับใช้จริง)*
>
> **กติกาเพิ่มเติม:** หาก feature หนึ่งต้องแก้ทั้ง `payment-svc` และ `ledger-svc` ให้แยกปล่อยผ่าน `release/payment-svc/<x.y.z>` และ `release/ledger-svc/<x.y.z>` โดยมี **API/Event Contract แบบ Backward-Compatible (Expand-and-Contract)** เชื่อมกัน เพื่อให้แต่ละ service ปล่อยและ rollback อิสระต่อกันได้จริง

### 3.2 Path-Restriction PR Gate & Folder-Level SoD (`CODEOWNERS`)

ตัวอย่างโครงสร้าง Directory ที่บังคับใช้:

```text
banking-core-monorepo/                 # App Repo (Golden Path 2)
├── services/
│   ├── payment-svc/
│   ├── ledger-svc/
│   └── notification-svc/
├── libs/
│   └── common-auth/                   # ควบคุมตาม Shared Library Policy (หัวข้อ 3.4)
├── tools/ci/
│   ├── affected-check.sh              # Dependency-graph ancestry check
│   └── path-restriction.sh            # Scope guard สำหรับ release/<service>/*
└── CODEOWNERS                         # แยก Owner และ SoD ราย service/lib

banking-core-gitops/                   # GitOps Repo (แยกโครงสร้างราย service)
├── services/
│   ├── payment-svc/
│   │   ├── base/
│   │   └── envs/{dev,sit,uat,staging,prod}/
│   └── ledger-svc/
│       ├── base/
│       └── envs/{dev,sit,uat,staging,prod}/
└── CODEOWNERS                         # SoD ราย service x environment
```

ตัวอย่างกฎ `CODEOWNERS` ใน App Repo:

```text
/services/payment-svc/   @payment-tech-leads
/services/ledger-svc/    @ledger-tech-leads
/libs/common-auth/       @platform-architecture @appsec-team
/tools/ci/               @platform-sre @appsec-team
```

**กฎ Path-Restriction PR Gate (CI Blocking):**
- ทุก PR ที่ target **`release/<service>/*`** หรือ **`hotfix/<service>/*`** ต้องแก้ไขเฉพาะไฟล์ภายใต้ **`services/<service>/**`** เท่านั้น
- หากมี diff หลุดออกไปแก้ `services/<other-svc>/**` หรือ `libs/**` โดยไม่ผ่านขั้นตอนที่อนุญาต **CI ต้อง reject PR ทันที** เพื่อป้องกันการแอบปล่อยโค้ดของ service อื่นโดยไม่ผ่าน UAT/CAB ของ service นั้น
- กรณี PR merge `release/<service>/*` → `main` (Post-Deploy Finalization) ต้องอนุญาตเฉพาะการอัปเดตของ `services/<service>/**` ที่ผ่าน Prod verify แล้วเท่านั้น

### 3.3 Affected-Path `main`-Ancestry Sync Gate (ป้องกัน Rebuild Storm)

**ปัญหาของ Repo-Wide Check:** ใน Golden Path 1 เมื่อมี release หรือ hotfix merge เข้า `main` ทุก active `release/*` ต้อง sync `main` และ rebuild RC ใหม่ แต่ใน Monorepo หาก `ledger-svc` ขึ้น Prod แล้วบังคับให้ `release/payment-svc/1.4.0` ต้อง rebuild ทั้งที่โค้ดและ dependency ของ `payment-svc` ไม่ได้เปลี่ยนเลย จะเกิด **rebuild storm และเสียรอบ UAT/Staging โดยไม่จำเป็น**

**แนวทางปรับแก้ (Affected-Path Check):** เปลี่ยน CI gate ก่อน Promote ขึ้น Staging/Prod ให้ตรวจเฉพาะไฟล์ที่เปลี่ยนบน `main` ตั้งแต่จุด merge-base เทียบกับ **affected paths ของ service นั้น** (ตัว service เอง + transitive `libs/*` dependencies จาก graph tool):

```bash
# ตัวอย่างแนวคิด Affected-Path main-Ancestry Gate สำหรับ release/<service>/<x.y.z>
SERVICE="payment-svc"
git fetch origin main
MERGE_BASE=$(git merge-base origin/main HEAD)

# ดึงรายชื่อไฟล์ที่เปลี่ยนแปลงบน main นับจากจุดที่ release branch แตกหรือ sync ครั้งล่าสุด
CHANGED_ON_MAIN=$(git diff --name-only "$MERGE_BASE"..origin/main)

# ดึง dependency paths ของ SERVICE จาก build graph tool (เช่น Bazel / Nx / Pants)
# ตัวอย่างผลลัพธ์: services/payment-svc/ และ libs/common-auth/
AFFECTED_PATHS=$(./tools/ci/list-dep-paths.sh "$SERVICE")

# หากมีไฟล์ใน AFFECTED_PATHS เปลี่ยนแปลงบน main -> บังคับ sync & rebuild RC ใหม่
if echo "$CHANGED_ON_MAIN" | grep -E -f <(echo "$AFFECTED_PATHS") > /dev/null; then
  echo "BLOCKED: Relevant changes for $SERVICE exist on main. Merge main and re-test."
  exit 1
fi
echo "PASS: No changes affecting $SERVICE on main since merge-base."
```

> **ข้อกำหนด Audit:** ผลลัพธ์จาก `list-dep-paths.sh` และรายการ `CHANGED_ON_MAIN` ต้องถูกบันทึกลงใน build log / Audit Evidence Package ของทุก RC เพื่อพิสูจน์ย้อนหลังได้ว่าเหตุใด release จึงไม่ต้อง sync commit ของ service อื่น

### 3.4 Shared Libraries (`libs/*`) Governance (จุดเสี่ยงสูงสุดเมื่อไม่มี Feature Flags)

การแก้ shared library (`libs/common-auth`) โดยไม่ควบคุม อาจทำให้ service อื่นพังหรือดึงโค้ดที่ยังไม่ผ่าน UAT เข้าไปปะปนโดยไม่ตั้งใจ จึงบังคับให้เลือกใช้ 1 ใน 2 รูปแบบต่อไปนี้ (แนะนำ Pattern A):

| รูปแบบ | กลไกการทำงาน | ข้อดี | ข้อจำกัด / เงื่อนไข |
| :--- | :--- | :--- | :--- |
| **Pattern A (แนะนำ): Versioned Internal Packages** | Publish `libs/*` เป็น immutable versioned package (Maven / npm / Go module / PyPI) ลง Private Artifact Registry; แต่ละ service **pin version** ใน dependency lockfile ของตนเอง | ตัด source-level coupling ขาด 100%, upgrade ราย service ได้ตามรอบ UAT/CAB ของแต่ละทีม, Audit ชัดเจนว่า image ใดใช้ lib เวอร์ชันไหน | ต้องมี package release workflow และ vulnerability scanning สำหรับ internal packages |
| **Pattern B: Source-Level Shared Libs + Strict Expand-Contract** | Service อ้างอิง `libs/*` ตรงๆ จาก monorepo tree แต่บังคับ **(1)** Backward-Compatible API เท่านั้น (Expand-and-Contract), **(2)** Owner (`@platform-architecture` + `@appsec-team`) อนุมัติ, **(3)** รัน **cross-consumer CI tests** ของทุก service ที่พึ่งพา `libs/*` นั้นก่อน merge เข้า `main` | ไม่ต้องรอ bump package version หลายรอบ, แก้ security patch ได้รวมศูนย์จุดเดียว | ห้ามเปลี่ยน behavior ที่ทำให้ consumer เก่าพังเมื่อไม่มี feature flags; ทุก service ที่พึ่งพา lib นั้นจะติด affected-path ancestry gate เมื่อ lib เปลี่ยน |

---

## 4. Mid-Cycle Feature Drop, Concurrent Releases & P1 Hotfix

```mermaid
flowchart LR
  M1["main (Stable Prod State)"] --> RP14["release/payment-svc/1.4.0"]
  M1 --> RL21["release/ledger-svc/2.1.0"]
  PL["payment-svc/prod-live (= main if not baking)"] --> HP["hotfix/payment-svc/1.3.1"]

  RP14 -->|"Only services/payment-svc/**"| RCV1["payment-svc/v1.4.0-rc.1"]
  RL21 -->|"Only services/ledger-svc/**"| RCV2["ledger-svc/v2.1.0-rc.1"]
  HP -->|"ECAB + Staging + Prod Descendant Gate"| HFV["payment-svc/v1.3.1-hf.1"]

  HFV -->|"Prod Verified (Outside Bake)"| M2["main (+ tag payment-svc/v1.3.1)"]
  M2 -->|"Affected-Path: BLOCK (Must Sync)"| RP14
  M2 -.->|"Affected-Path: PASS (Unaffected)"| RL21
```

### สรุปการทำงานแต่ละสถานการณ์บน Golden Path 2

1. **Mid-Cycle Feature Drop / Deferral:**
   - ทำ **Atomic `git revert`** หรือ **Clean Re-cut** เฉพาะบน `release/<service>/<x.y.z>` โดยไม่กระทบ service อื่นใน monorepo
   - ออก tag ใหม่ `<service>/vX.Y.Z-rc.(N+1)` และเริ่ม re-promote ตาม [02-release-and-artifact-promotion.md](02-release-and-artifact-promotion.md)
2. **Concurrent Releases ข้าม Service:**
   - `payment-svc` สามารถอยู่ใน UAT/Staging พร้อมกับ `ledger-svc` ที่กำลังทดสอบใน SIT หรือขึ้น Prod ได้อย่างอิสระ
   - เมื่อ `payment-svc` finalize ขึ้น `main` แล้ว `ledger-svc` จะไม่ถูกบังคับ rebuild ตราบใดที่ Affected-Path Gate ยืนยันว่าไม่มีการแก้ไขใน `services/ledger-svc/**` หรือ `libs/*` ที่พึ่งพา
3. **P1 Emergency Hotfix:**
   - แตก `hotfix/<service>/<x.y.z>` จาก **`<service>/prod-live`** (commit ที่รันบน Prod จริงของ service นั้น — เท่ากับ `main` เมื่อ service นั้นไม่อยู่ใน Bake Window และไม่กระทบ service อื่นใน monorepo)
   - Build `<service>/vX.Y.Z-hf.1` → ผ่าน Mandatory Security Gates + Staging Verification + ECAB + **Prod Descendant Gate (เทียบ `<service>/prod-live`)** → Prod
   - **Mandatory Back-Propagation:**
     - *กรณีไม่อยู่ใน Bake Window:* merge `hotfix/<service>/<x.y.z>` → `main` และติด tag `<service>/vX.Y.Z` → merge `main` กลับเข้า **ทุก active `release/<service>/*`** ของ service นั้น (และหาก hotfix มีการแก้ `libs/*` แบบ Pattern B ต้องแจ้งและ sync ทุก consumer service ที่ได้รับผลกระทบ)
     - *กรณี service นั้นอยู่ใน Bake Window (`<service>/prod-live != main`):* merge `hotfix/<service>/<x.y.(z+1)>` → **`release/<service>/*` ที่กำลัง bake (ไม่ใช่ `main`)**, อัปเดต `<service>/prod-live` และรีเซ็ต Bake Timer รอ Post-Deployment Finalization นำทั้ง release และ hotfix เข้า `main` พร้อมกัน (ดู decision flow ใน [03-rollback-and-incident-recovery.md](03-rollback-and-incident-recovery.md))
