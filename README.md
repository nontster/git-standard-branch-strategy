# Enterprise Branching & CI/CD Standard (Financial Institution)

มาตรฐานกลางสำหรับ **Branching Strategy**, **Release & Artifact Promotion Workflow**, **Rollback & Incident Recovery** และ **Governance / Compliance Gates** สำหรับสถาบันการเงินที่มีการกำกับดูแลอย่างเข้มงวด (เช่น ธปท. / BOT, PCI-DSS, ISO/IEC 27001) โดยออกแบบภายใต้ข้อจำกัดจริงที่องค์กร **ยังไม่มี Feature Flag Platform** และมีการพัฒนาหลาย feature พร้อมกันโดยไม่ใช่ทุก feature จะถูก release

> **Core Scope (2 Golden Paths / Paved Roads):** ยึดหลัก **"Simple by Default, Specialized by Exception"** โดยทุก path ต้องปฏิบัติตาม **Core Enterprise Invariants** ชุดเดียวกัน 100% — ใช้ **Golden Path 1 (Standard / Default)** สำหรับ Polyrepo Microservices, Web/Mobile, Modular Monolith และ Domain Monorepo (Lockstep Release) ดูใน [05-application-adaptations.md](docs/05-application-adaptations.md) และแยก **Golden Path 2 (Specialized / Opt-In Paved Road)** สำหรับ Independent Multi-Service Monorepo ไว้ใน [06-monorepo-paved-road.md](docs/06-monorepo-paved-road.md)

---

## 1. วัตถุประสงค์และกลุ่มเป้าหมาย (Purpose & Audience)

เอกสารชุดนี้กำหนด "กติกาที่บังคับใช้ร่วมกันได้จริงและตรวจสอบได้ (Auditable Standard)" สำหรับทุกบทบาทในวงจร Software Delivery Life Cycle (SDLC):

| กลุ่มเป้าหมาย | สิ่งที่ต้องใช้จากมาตรฐานนี้ |
| :--- | :--- |
| **Platform / Enterprise Architect** | สถาปัตยกรรม Repo, Registry Isolation, GitOps Promotion และ Roadmap สู่ Feature Flags |
| **Software Engineer (Dev)** | กติกาการแตก branch, Atomic Feature Merge, Versioning และ Backward-Compatible DB/API (Expand-Contract) |
| **QA Engineer / Test Lead** | เส้นทางการทดสอบ Release Candidate (SIT → UAT → Staging), Bugfix Re-promotion และหลักฐานการทดสอบ |
| **Release Manager / Change Manager** | การตัดรอบ `release/x.y.z`, การถอด feature กลางคัน, Concurrent Releases และเงื่อนไข CAB / ECAB |
| **SRE / Platform Operations** | GitOps Deployment, Canary/Blue-Green Rollout, Artifact-First Rollback และ P1 Hotfix Recovery |
| **AppSec / Audit & Compliance** | Segregation of Duties (SoD), Compliance-as-Code Gates, SBOM/Signing และ Audit Evidence Package |

---

## 2. Golden Path / Paved Road Selection Matrix

เลือกรูปแบบมาตรฐานให้ตรงกับโครงสร้าง repository และลักษณะการปล่อยระบบ (ทุก path บังคับใช้ Core Invariants เหมือนกัน):

| รูปแบบ Application / Repo | ลักษณะการปล่อย (Release Unit) | Golden Path | สถานะการใช้งาน | เอกสารอ้างอิง |
| :--- | :--- | :--- | :--- | :--- |
| **Polyrepo Microservices / APIs** *(1 repo/service)* | 1 artifact ต่อ 1 repo | **Golden Path 1** *(Standard)* | Default | เอกสาร `01`–`04` |
| **Web Frontend (SPA/SSR) / Mobile App** | 1 artifact ต่อ 1 repo *(ปรับ runtime config / store rollout)* | **Golden Path 1** *(Standard)* | Default | [05-application-adaptations.md](docs/05-application-adaptations.md) |
| **Modular Monolith** | 1 repo = 1 deployable artifact | **Golden Path 1** *(Standard)* | Default | [05-application-adaptations.md](docs/05-application-adaptations.md) |
| **Domain Monorepo (Lockstep Release)** | 2–5 services ในโดเมนเดียวกัน ปล่อยพร้อมกันเป็นชุดเดียว | **Golden Path 1** *(Multi-Artifact Variant)* | Default | [05-application-adaptations.md](docs/05-application-adaptations.md) |
| **Independent Multi-Service Monorepo** | หลาย microservices + `libs/*` ปล่อยแยกอิสระ | **Golden Path 2** *(Specialized)* | **Opt-In (ต้องผ่าน ARB Gate)** | [06-monorepo-paved-road.md](docs/06-monorepo-paved-road.md) |
| **Coupled Multi-Repo (Distributed Monolith)** | 3–10 repos ต้องปล่อยร่วมกันเป็นชุดเดียว | **Golden Path 1** *(Cross-Repo Release Manifest)* | Default | [02-release-and-artifact-promotion.md](docs/02-release-and-artifact-promotion.md) |
| **Non-Container / Hybrid Runtime (VM, Batch, API Gateway)** | Immutable versioned package bundle + SHA-256 | **Golden Path 1** *(Immutable Package Bundle Variant)* | Default | [05-application-adaptations.md](docs/05-application-adaptations.md) |
| **Outsource / Vendor-Delivered (Source / Binary)** | Isolated rebuild หรือ quarantine intake & re-sign | **Golden Path 1** *(Vendor Intake & Re-Sign Variant)* | Default | [05-application-adaptations.md](docs/05-application-adaptations.md) |

---

## 3. สรุปข้อจำกัดและแนวทางออกแบบ (Constraints & Architectural Solutions)

### 3.1 ข้อจำกัดหลักเชิงสถาปัตยกรรม (Core Constraints)

| ข้อจำกัดทางธุรกิจ/เทคนิค | แนวทางแก้ปัญหาเชิงสถาปัตยกรรม | อ้างอิง |
| :--- | :--- | :--- |
| พัฒนาหลาย feature พร้อมกัน แต่ไม่ใช่ทุก feature จะถูก release | ใช้ **Production-Aligned `main` + Selective Release Branch (`release/<x.y.z>`)** เลือก merge เฉพาะ feature ที่อนุมัติเข้า release branch | [01-branching-strategy.md](docs/01-branching-strategy.md) |
| **ไม่มี Feature Flags** และอาจถูกสั่ง drop/defer กลางคันหลังเข้า SIT/UAT | บังคับ **Atomic Feature Merge** (1 feature = 1 squash/merge commit) เพื่อรองรับการ `git revert` หรือ Clean Re-cut โดยไม่ปนเปื้อน `main` | [01-branching-strategy.md](docs/01-branching-strategy.md) |
| ต้องรันหลาย Release ซ้อนกันข้าม Environment ได้ | แยก **DEV** (อิสระ/disposable) ออกจาก Release Candidate (`SIT → UAT → Staging → Prod`) พร้อม **`main`-ancestry sync gate** | [01-branching-strategy.md](docs/01-branching-strategy.md) |
| **Build-Once, Promote-Many** ข้าม SIT → UAT → Staging → Prod | ใช้ **GitOps-first + Immutable Digest Promotion (`image@sha256:...`)** แยก App Repo กับ Config Repo และแยก Non-Prod/Prod Registry พร้อม Promotion Gate | [02-release-and-artifact-promotion.md](docs/02-release-and-artifact-promotion.md) |
| ต้อง rollback ได้เร็วและปลอดภัยเมื่อ Prod deployment พัง | **Artifact-First Rollback** (Traffic shift-back + GitOps revert สู่ digest เดิม) ร่วมกับ **Expand-and-Contract DB/API Policy** | [03-rollback-and-incident-recovery.md](docs/03-rollback-and-incident-recovery.md) |
| ต้องผ่านการกำกับดูแลระดับธนาคาร (Full SoD & Auditability) | บังคับ 4-eyes Review, Ticket Traceability, SAST/SCA/SBOM/Cosign Signing, Admission Control, UAT Sign-off และ CAB/ECAB | [04-governance-and-compliance-gates.md](docs/04-governance-and-compliance-gates.md) |

### 3.2 ข้อจำกัดเชิงปฏิบัติการด้าน Dev Workflow, Branching & CI/CD (Operational Constraints)

| ข้อจำกัดเชิงปฏิบัติการที่พบบ่อย | แนวทางแก้ปัญหาเชิงสถาปัตยกรรม | อ้างอิง |
| :--- | :--- | :--- |
| **SIT / UAT มีชุดเดียว** (Environment Contention / แย่งคิว) | บังคับ **Environment Lock & Slot Reservation**, Serialized Release Queue, Service Virtualization ใน DEV และกติกา P1 Slot Preemption | [01-branching-strategy.md](docs/01-branching-strategy.md) |
| **Coupled Multi-Repo Release** (Distributed Monolith 3–10 repos) | ใช้ **Cross-Repo Release Manifest**, Consumer-Driven Contract Test, Ordered Deploy Waves / Reverse-Order Rollback และ Parent CR เดียว | [02-release-and-artifact-promotion.md](docs/02-release-and-artifact-promotion.md) |
| **Manual / Slow QA Regression** ช้ากว่ารอบ `rc.(N+1)` Re-promotion | ใช้ **Defect Batching Window** + **Tiered Verification** (Automated SIT Suite 100% + Targeted Manual Regression พร้อม Dual Sign-off) | [02-release-and-artifact-promotion.md](docs/02-release-and-artifact-promotion.md) |
| **Change Freeze & รอบ CAB ช้า** (เกิด Branch Drift / Large Batch) | รัน **Scheduled CI Drift/Conflict Check**, บังคับ **Automated Freeze Window Gate** (override เฉพาะ ECAB) และเปิดช่อง **Standard Change** (Pre-Approved) | [01-branching-strategy.md](docs/01-branching-strategy.md), [04-governance-and-compliance-gates.md](docs/04-governance-and-compliance-gates.md) |
| **Unfixable / False-Positive CVE** บล็อก CI/CD และ P1 Hotfix | ใช้ **CVE Exception / VEX-as-Code** (`.security/cve-waivers.yaml`), AppSec `CODEOWNERS` approval, Mandatory TTL และ P1 Temporary Waiver | [04-governance-and-compliance-gates.md](docs/04-governance-and-compliance-gates.md) |
| **Non-Container / Hybrid Runtime** (VM, Batch, API Gateway) | ขยาย Build-Once สู่ **Immutable Versioned Package Bundle** + SHA-256 Checksum Manifest, SBOM, Signing และ Checksum-Pinned Rollback | [05-application-adaptations.md](docs/05-application-adaptations.md) |
| **Outsource / Vendor Code & Binary Boundary** | แยก Repo boundary + Internal Rebuild สำหรับ Source-Delivered และ **Quarantine Intake Pipeline** (Malware/SCA/SBOM + Internal KMS Re-sign) สำหรับ Binary | [05-application-adaptations.md](docs/05-application-adaptations.md) |
| **ลืม Merge `release/* → main` หลัง Bake หรือแตก Branch จาก `main` เก่า** (Prod-to-`main` State Drift) | ใช้ **Deterministic Platform Automation** (Auto-Draft PR, Bake Timer, Prod-vs-`main` Lock, `prod-live` ref, Stale-Base CI) เสริมด้วย **AI Agent ภายใต้ SoD Guardrails** (Advisory/Draft Only) | [08-platform-automation-and-ai-guardrails.md](docs/08-platform-automation-and-ai-guardrails.md) |

---

## 4. ภาพรวมสถาปัตยกรรม End-to-End (Architecture Overview)

```mermaid
flowchart LR
  subgraph APP["App Repo (Source Code)"]
    MAIN["main (Matches Prod)"]
    FEAT["feature/TICKET-slug"]
    REL["release/x.y.z"]
    MAIN --> FEAT
    MAIN --> REL
    FEAT -->|"Atomic PR Merge"| REL
  end

  subgraph CI["CI Build & Supply Chain"]
    BUILD["Build Once + Test + SAST/SCA + SBOM + Sign"]
    REL --> BUILD
  end

  subgraph REG["Container Registries"]
    NPREG["Non-Prod Registry"]
    GATE["Registry Promotion Gate (Verify Sig/CVE/SBOM/CAB)"]
    PREG["Prod Registry"]
    BUILD -->|"Push image@sha256"| NPREG
    NPREG --> GATE
    GATE -->|"Copy exact digest"| PREG
  end

  subgraph GITOPS["GitOps Deployment/Config Repo"]
    SITENV["envs/sit"]
    UATENV["envs/uat"]
    STGENV["envs/staging"]
    PRDENV["envs/prod"]
    SITENV --> UATENV --> STGENV --> PRDENV
  end

  subgraph CLUSTERS["Runtime Environments"]
    SIT["SIT"]
    UAT["UAT"]
    STG["Staging"]
    PRD["Production (Canary/Blue-Green)"]
  end

  NPREG -.->|"PR Digest Pin"| SITENV
  SITENV --> SIT
  UATENV --> UAT
  STGENV --> STG
  PREG -.->|"PR Digest Pin + CR"| PRDENV
  PRDENV --> PRD
  PRD -->|"Post-Verify Merge & Tag vX.Y.Z"| MAIN
```

> **หลักการสำคัญ:** โค้ดที่อยู่บน `release/x.y.z` จะถูก merge กลับเข้า `main` และติด tag `vX.Y.Z` **หลังจาก Production deployment และช่วง verification/bake window ผ่านแล้วเท่านั้น** เพื่อให้ `main` เป็นตัวแทนของ Production จริง 100% ตลอดเวลา แม้ในกรณีที่ต้อง rollback

---

## 5. Quick Reference Cheat Sheet

### 5.1 Branch Types Summary

| Branch Pattern | Base | Target | วัตถุประสงค์ |
| :--- | :--- | :--- | :--- |
| `main` | — | — | Production Source of Truth เท่านั้น (Protected) |
| `feature/<ticket>-<slug>` | `main` | `release/<x.y.z>` (และ `dev` เพื่อเทสอิสระ) | พัฒนา feature ใหม่ 1 งานต่อ 1 branch |
| `release/<x.y.z>` | `main` | `main` (หลัง Prod verified) | ประกอบเฉพาะ feature ที่เลือกสำหรับ Release `x.y.z` |
| `bugfix/<x.y.z>-<ticket>-<slug>` | `release/<x.y.z>` | `release/<x.y.z>` | แก้ไข defect ที่พบระหว่าง SIT/UAT/Staging |
| `hotfix/<x.y.z>` | **`prod-live`** *(เท่ากับ `main` เมื่อไม่อยู่ใน Bake Window)* | `main` + active `release/*` *(หรือเข้า `release/*` ที่กำลัง bake แล้วรอ Finalize)* | แก้ไขเหตุฉุกเฉินระดับ P1/P0 บน Production *(ผ่าน **Prod Descendant Gate**)* |
| `dev` *(optional / disposable)* | `main` | **ห้าม merge ขึ้นข้างบน** | Integration sandbox ชั่วคราวสำหรับทดสอบใน DEV |

### 5.2 Environment & Artifact Matrix

| Environment | แหล่ง Artifact | Tag / Digest Policy | วัตถุประสงค์ | การอนุมัติหลัก |
| :--- | :--- | :--- | :--- | :--- |
| **DEV** | `feature/*` หรือ `dev` | `0.0.0-dev.<ticket>.<sha>` *(บล็อกไม่ให้เข้า SIT+)* | Unit / Dev integration / Ephemeral preview | Auto (CI) |
| **SIT** | `release/*` | `vX.Y.Z-rc.N` (`@sha256:...`) | System Integration Testing | Tech Lead / CI Gate |
| **UAT** | Promote digest จาก SIT | Digest เดิมจาก Non-Prod Registry | Business / User Acceptance Testing | QA Lead |
| **Staging** | Promote digest จาก UAT | Digest เดิม (หรือ `hf.N` สำหรับ P1) | Prod-like performance, DR, smoke, regression | QA Lead + Release Manager |
| **Prod** | Copy digest เข้า Prod Registry | Digest เดิมผ่าน Promotion Gate | Live Production (Canary / Blue-Green) | Business UAT + CAB + SRE/Ops |

### 5.3 Golden Rules 5 ข้อ (Non-Negotiable)

1. **`main` = Production เสมอ:** ห้าม merge feature ที่ยังไม่ขึ้น Production เข้า `main` และห้าม merge `dev` เข้า `release/*` หรือ `main`
2. **Build Once, Promote by Digest:** Build image จาก `release/*` หรือ `hotfix/*` เพียงครั้งเดียว แล้ว promote ด้วย `image@sha256:...` เท่านั้น ห้าม rebuild ข้าม environment
3. **1 Feature = 1 Atomic Commit on `release/*`:** เพื่อให้ถอด feature กลาง SIT/UAT ได้อย่างสะอาดโดยไม่กระทบงานอื่น
4. **Full Segregation of Duties (SoD):** ผู้เขียนโค้ด (Dev) ห้าม approve PR ตัวเอง ห้าม push เข้า Prod Registry และห้าม approve/deploy ขึ้น Staging หรือ Production
5. **Expand-and-Contract for State Changes:** การเปลี่ยน Database Schema / API Contract ต้อง backward-compatible เพื่อให้ rollback กลับไปใช้ artifact รุ่นก่อนหน้า (`N-1`) ได้ทันที

---

## 6. สารบัญเอกสาร (Documentation Index)

1. **[01-branching-strategy.md](docs/01-branching-strategy.md)** — โครงสร้าง Branch, การเปรียบเทียบโมเดล, Selective Release Composition, การถอด Feature กลางคัน, Concurrent Releases, Single-Slot SIT/UAT Queue, การควบคุม Branch Drift ช่วง Change Freeze และ Post-Deploy Finalization
2. **[02-release-and-artifact-promotion.md](docs/02-release-and-artifact-promotion.md)** — กติกา Build-Once Promote-Many, Versioning/Tagging, GitOps Two-Repo Architecture, Registry Isolation, End-to-End Promotion Sequence, Bugfix Re-promotion / Defect Batching & Tiered Verification, Coupled Multi-Repo Release Manifest และ Push-based Alternative
3. **[03-rollback-and-incident-recovery.md](docs/03-rollback-and-incident-recovery.md)** — Progressive Delivery, Decision Matrix (Rollback vs Roll-Forward), Artifact-First Rollback Playbook (In-Bake), **Post-Bake Rollback Playbook**, Expand-and-Contract DB/API Standard และ P1 Emergency Hotfix Workflow
4. **[04-governance-and-compliance-gates.md](docs/04-governance-and-compliance-gates.md)** — SoD RACI Matrix, Compliance-as-Code Enforcement (Branch Protection, Security/SBOM/Signing, CVE Waiver/VEX-as-Code, Kyverno/OPA Admission Control, `main`-ancestry Gate, Automated Change Freeze Gate & Standard Change), Gate Checklists และ Audit Evidence Package
5. **[05-application-adaptations.md](docs/05-application-adaptations.md)** — แนวทางปรับใช้สำหรับ Web Frontend (SPA/SSR), Mobile Apps (iOS/Android), การจำแนก Monolith/Monorepo 3 รูปแบบ, Non-Container/Hybrid Runtime (VM/Batch/Gateway), Outsource & Vendor Intake (Source/Binary) และ Roadmap สู่ Feature Flags
6. **[06-monorepo-paved-road.md](docs/06-monorepo-paved-road.md)** — **Golden Path 2 (Specialized / Opt-In Paved Road)** สำหรับ Independent Multi-Service Monorepo (ARB Entry Criteria, Service-Scoped Naming, Path-Restriction Gate, Affected-Path `main`-Ancestry Gate และ Shared Library Governance)
7. **[07-database-migration-liquibase.md](docs/07-database-migration-liquibase.md)** — **Database Migration & Liquibase Branching Standard** (DB-per-Service vs Shared Core DB, Timestamp/Ticket Naming, Immutable Changesets, Build-Once Migration Image & PreSync Job, การจัดการ SIT/UAT DB Drift และ `update-sql` / DBA / CAB Gates)
8. **[08-platform-automation-and-ai-guardrails.md](docs/08-platform-automation-and-ai-guardrails.md)** — **Platform Automation & AI-Agent Guardrails** (ป้องกันลืม Finalize เข้า `main` และ Stale-Base Branching ด้วย Auto-Draft PR, Bake Timer, `prod-live` Ref, Reconciliation Lock, บทบาท AI Agent 3 ด้าน, Strict SoD/Security Guardrails และ Phased Adoption Roadmap)
9. **[09-two-repo-workflows-and-cicd-pipelines.md](docs/09-two-repo-workflows-and-cicd-pipelines.md)** — **Two-Repo Workflows & CI/CD Pipeline Blueprint** (GitOps Branching & Topology, Role × Repo Matrix ครบทุกบทบาท, 4-Eyes PR Creator vs Approver, Developer Code-Config Coupling และ Blueprint 4 Pipelines + Cross-Repo Trust Boundary)
10. **[10-glossary.md](docs/10-glossary.md)** — **Glossary (อภิธานศัพท์และคำย่อมาตรฐาน)** รวบรวมคำศัพท์เฉพาะ ตัวย่อ และแนวคิดหลักทั้งหมดที่ใช้ในเอกสารชุดนี้ แบ่งตาม 8 หมวดหมู่
