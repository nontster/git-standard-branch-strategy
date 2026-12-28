# 02 — Release & Artifact Promotion Workflow

[← กลับไปที่หน้าหลัก (README.md)](../README.md)

เอกสารนี้กำหนดมาตรฐาน **Build-Once, Promote-Many** ตั้งแต่การ build artifact จาก `release/<x.y.z>` จนถึงการ promote ผ่าน `SIT → UAT → Staging → Prod` ด้วย **GitOps-first + Immutable Digest Promotion** พร้อมแนวทางเทียบเคียงสำหรับระบบที่ยังใช้ Push-based CI/CD

---

## 1. กฎเหล็ก Build-Once, Promote-Many

1. **Build Once:** Container image และ executable artifact จะถูก compile/build จาก `release/<x.y.z>` (หรือ `hotfix/<x.y.z>`) **เพียงครั้งเดียว** สำหรับแต่ละ RC/HF version
2. **Promote by Immutable Digest:** ในทุก GitOps manifest (ตั้งแต่ SIT จนถึง Prod) ต้องระบุ **`image@sha256:<digest>`** เท่านั้น **ห้ามใช้ mutable tag** เช่น `:latest`, `:sit`, `:uat`, `:prod` หรือแม้แต่ `:v1.4.0-rc.1` เพียงอย่างเดียวในการ deploy
3. **Strict No-Rebuild Across Environments:** หากพบ defect ระหว่างทดสอบแล้วต้องแก้โค้ด ต้องสร้าง RC version ใหม่ (เช่น `rc.2`) พร้อม digest ใหม่เสมอ ห้ามนำ digest เดิมไปเขียนทับ
4. **Externalized Configuration & Secrets (12-Factor):** ค่าที่ต่างกันตาม environment (URL, timeout, queue name, certificate, DB credentials) ต้องฉีดผ่าน Runtime ConfigMap / Environment Variables / Secret Manager (Vault / External Secrets Operator) เท่านั้น ห้าม bake ลงไปใน container image

---

## 2. Versioning, Tagging & Artifact Metadata Standard

| Stage / Branch | Git Tag / Ref | Image Tag (Human-readable) | Deployment Ref (Mandatory) | Allowed Environments |
| :--- | :--- | :--- | :--- | :--- |
| `feature/*` หรือ `dev` | ไม่มี release tag | `0.0.0-dev.<ticket>.<shortsha>` | `@sha256:...` | **DEV เท่านั้น** *(Policy block ที่ SIT+)* |
| `release/<x.y.z>` | `vX.Y.Z-rc.N` | `vX.Y.Z-rc.N` | `@sha256:...` | SIT → UAT → Staging → Prod |
| `hotfix/<x.y.z>` | `vX.Y.Z-hf.N` | `vX.Y.Z-hf.N` | `@sha256:...` | Staging → Prod *(Emergency Fast-Track)* |
| `main` *(หลัง Prod verified)* | **`vX.Y.Z`** *(Signed)* | Alias/Label อ้างอิง digest เดิมของ `rc.N`/`hf.N` | Digest เดิมที่รันบน Prod | Production Record / Audit |

**OCI Metadata / Labels ที่ CI ต้องฝังในทุก Artifact:**
- `org.opencontainers.image.source` (Git repo URL)
- `org.opencontainers.image.revision` (Full Git commit SHA)
- `org.opencontainers.image.version` (`vX.Y.Z-rc.N`)
- `com.bank.release.ticket` (Change / Release Ticket ID)
- `com.bank.build.pipeline_run` (CI Run URL สำหรับ Audit Trail)

---

## 3. Two-Repository GitOps Architecture & Registry Isolation

เพื่อบังคับใช้ **Segregation of Duties (SoD)** ทางเทคนิคให้ชัดเจน ระบบแยกออกเป็น 2 repository และ 2 container registry ที่แยกสิทธิ์ขาดจากกัน:

### 3.1 โครงสร้าง Repository

```text
payment-transfer-service/              # Application Repo (Dev เป็น Owner)
├── src/
├── tests/
├── db/migrations/                     # Expand-and-Contract SQL/Flyway/Liquibase
├── Dockerfile                         # Deterministic, minimal/distroless base image
└── .ci/                               # Pipeline definitions (managed/locked by Platform)

payment-transfer-service-gitops/       # Deployment/Config Repo (Ops/Platform/RM เป็น Owner)
├── base/
│   ├── deployment.yaml
│   ├── service.yaml
│   └── rollout.yaml                   # Argo Rollouts / Canary spec
├── envs/
│   ├── dev/kustomization.yaml         # Auto-PR หรือ CI bot (Dev image เท่านั้น)
│   ├── sit/kustomization.yaml         # RC image@sha256 จาก Non-Prod Registry
│   ├── uat/kustomization.yaml         # Promote digest จาก SIT
│   ├── staging/kustomization.yaml     # Promote digest จาก UAT (หรือ HF)
│   └── prod/kustomization.yaml        # Promote digest เดิมจาก Prod Registry
└── CODEOWNERS                         # บังคับสิทธิ์อนุมัติแยกตามแต่ละ environment
```

### 3.2 ตัวอย่าง `CODEOWNERS` ใน GitOps Repo

```text
/envs/dev/       @payment-dev-team
/envs/sit/       @payment-tech-leads @payment-qa-team
/envs/uat/       @payment-qa-leads
/envs/staging/   @release-managers @payment-qa-leads
/envs/prod/      @release-managers @sre-prod-operators
/base/           @platform-sre @appsec-team
```
*(สังเกตว่า `@payment-dev-team` **ไม่มีสิทธิ์ approve** ใน `/envs/uat/`, `/envs/staging/` และ `/envs/prod/`)*

> **รายละเอียดการนำไป implement จริง:** ดู **GitOps Branching Model & Repo Topology**, **Role × Repo Workflow Matrix ครบทุกบทบาท**, **4-Eyes PR Creator vs Approver**, **Developer Code-Config Coupling** และ **CI/CD Pipeline Blueprint 4 สาย + Cross-Repo Trust Boundaries** ได้ที่ [09-two-repo-workflows-and-cicd-pipelines.md](09-two-repo-workflows-and-cicd-pipelines.md)

### 3.3 Registry Isolation & Automated Promotion Gate

- **Non-Prod Registry (`nonprod-registry`):** CI pipeline มีสิทธิ์ push เฉพาะ artifact ที่ build จาก pipeline และ pull ได้จากคลัสเตอร์ DEV, SIT, UAT, Staging เท่านั้น
- **Prod Registry (`prod-registry`):** **ไม่มีใคร (ทั้ง Dev และ CI build job) สามารถ push เข้าตรงได้** มีเพียง **Registry Promotion Gate Job** (เช่น Skopeo/Crane copy โดยไม่ rebuild) ที่ทำงานเมื่อผ่านเงื่อนไขครบ:
  1. ตรวจสอบ **Cosign Signature** และ Keyless/KMS attestation ของ image digest
  2. ตรวจสอบ **SBOM (SPDX / CycloneDX)** ถูกแนบอยู่กับ digest เดียวกัน
  3. ตรวจสอบ **Container Vulnerability Scan** (ไม่มี Critical/High CVE ที่ไม่มี Approved Security Exception)
  4. ตรวจสอบ **Test Attestation** (SIT, UAT, Staging pass และ Signed UAT Business Sign-off)
  5. ตรวจสอบ **Approved Change Ticket (CAB)** จาก ITSM (เช่น ServiceNow/Jira Service Management)
  6. ตรวจสอบ **Prod Descendant Gate (Fail-Closed):** อ่าน source commit SHA ของ candidate artifact จาก **signed SLSA provenance** ของ digest `@sha256:...` (ห้ามรับจาก input ของผู้ใช้/PR) และตรวจว่าเป็นลูกหลานของ `prod-live` (`git merge-base --is-ancestor <prod-live> <candidate-commit>`) — ใช้บังคับทั้ง `release/*` และ `hotfix/*` เพื่อกัน Regression Ghost / unauthorized functional rollback ทุกกรณี *(ข้อยกเว้นเดียว: Rollback ที่ประกาศชัดใน Incident/Change Ticket ที่อนุมัติแล้ว เช่น ถอยกลับ digest เดิม `v1.3.0` โดยบันทึก ticket ID และผู้อนุมัติใน Audit Evidence Package — ดู [04-governance-and-compliance-gates.md](04-governance-and-compliance-gates.md) และ [09-two-repo-workflows-and-cicd-pipelines.md](09-two-repo-workflows-and-cicd-pipelines.md))*
  7. คัดลอก **Exact Byte-for-Byte Manifest & Digest (`@sha256:...`)** จาก `nonprod-registry` → `prod-registry` พร้อม re-sign หรือแนบ promotion attestation

---

## 4. End-to-End Release & Promotion Workflow (Stage 0–7)

```mermaid
sequenceDiagram
  autonumber
  actor Dev as Dev / Tech Lead
  participant App as App Repo (release/x.y.z)
  participant CI as CI & Security Pipeline
  participant NPReg as Non-Prod Registry
  participant GO as GitOps Repo
  participant Argo as GitOps Controller
  actor QA as QA / Business Owner
  actor CAB as Release Mgr / CAB
  participant PGate as Registry Promotion Gate
  participant PReg as Prod Registry
  actor Ops as SRE / Prod Ops

  Dev->>App: Merge approved features (Atomic PR)
  App->>CI: Trigger build vX.Y.Z-rc.1
  CI->>CI: Unit Test + SAST/SCA/Secret + SBOM + Image Scan + Sign
  CI->>NPReg: Push immutable image@sha256
  CI->>GO: Open PR update envs/sit (digest pin)
  GO->>Argo: Merge PR -> Sync SIT
  QA->>QA: Run SIT Integration Tests
  QA->>GO: Approve & Merge PR promote digest to envs/uat
  GO->>Argo: Sync UAT
  QA->>QA: Run UAT + Business Sign-off
  CAB->>GO: Approve & Merge PR promote digest to envs/staging
  GO->>Argo: Sync Staging (Perf / DR / Smoke / Regression)
  CAB->>CAB: CAB Approval + Issue Change Ticket (CR)
  PGate->>NPReg: Verify Sig + SBOM + CVE + UAT + CR
  PGate->>PReg: Copy exact digest (no rebuild)
  Ops->>GO: Approve & Merge PR envs/prod (prod-registry@sha256)
  GO->>Argo: Sync Prod (Canary 5%->25%->50%->100%)
  Ops->>App: Post-Verify PR merge release/x.y.z -> main + Tag vX.Y.Z
```

### สรุปรายละเอียดแต่ละ Stage

| Stage | Trigger / Action | Artifact Reference | Output / Exit Criteria |
| :--- | :--- | :--- | :--- |
| **0. Release Cut** | สร้าง `release/x.y.z` จาก `main` และรวมเฉพาะ feature ที่เลือก | Source commits | Release Scope Manifest + `main`-ancestry pass |
| **1. Build & Sign** | CI build จาก `release/x.y.z` ครั้งเดียว | `nonprod-registry/...:vX.Y.Z-rc.1@sha256:...` | Tests, SAST/SCA, Container Scan, SBOM, Cosign Signature ผ่านครบ |
| **2. SIT Deploy** | PR อัปเดต `envs/sit` → GitOps sync | Digest เดิม | System Integration Tests + Contract Tests ผ่าน |
| **3. UAT Promote** | PR promote Digest เดิมเข้า `envs/uat` | Digest เดิม | UAT Test Report + Business Owner Sign-off |
| **4. Staging Promote** | PR promote Digest เดิมเข้า `envs/staging` | Digest เดิม | Prod-like Smoke, Regression, Performance/Load, Failover & DAST ผ่าน |
| **5. Registry Promote** | Automated Promotion Gate ทำงานหลัง CR อนุมัติ | Copy digest → `prod-registry/...@sha256:...` | Digest ตรงกัน 100% + **Prod Descendant Gate pass** + Promotion Attestation |
| **6. Prod Deploy** | Ops merge PR `envs/prod` → Canary / Blue-Green Rollout | `prod-registry/...@sha256:...` | Traffic 100%, SLO/Error Budget ปกติ, Business & Reconciliation OK |
| **7. Finalize** | Merge `release/x.y.z` → `main` + Signed Tag `vX.Y.Z` | Tag `vX.Y.Z` ผูกกับ digest ที่รันจริง | `main` ตรงกับ Production + Lock `release/x.y.z` |

---

## 5. Bugfix Re-Promotion Policy (Strict with Risk-based Fast-Track)

เมื่อพบ defect ระหว่างทดสอบใน **UAT** หรือ **Staging** และแก้ผ่าน `bugfix/<x.y.z>-<ticket>-<slug>` → merge เข้า `release/<x.y.z>` จะได้ artifact ใหม่ **`vX.Y.Z-rc.(N+1)`** (digest ใหม่) โดยยึดกติกาดังนี้:

| ประเภทการแก้ไขใน `rc.(N+1)` | เส้นทางการ Promote | เงื่อนไข / ข้อยกเว้น |
| :--- | :--- | :--- |
| **Standard / Functional / DB / Security / Dependency** *(Default)* | **SIT → UAT → Staging → Prod** | **บังคับเริ่มใหม่ที่ SIT เสมอ** ห้ามข้าม environment; RC เดิมถูก mark `SUPERSEDED` |
| **Minor / Non-Functional** *(เช่น log message, typo UI copy, timeout tuning ไม่กระทบ logic/DB/API)* | ข้าม SIT ได้ → **UAT → Staging → Prod** | ต้องมี **(1) Impact Assessment** + **(2) Dual Sign-off จาก QA Lead & Release Manager** พร้อมบันทึก Exception ID ใน Change Ticket |
| **P1 Emergency Hotfix (`hf.N`)** | **Staging → Prod** *(ห้ามข้าม Staging & Security Gates)* | ต้องมี Incident Ticket + **Emergency CAB (ECAB)** + Post-Implementation Review ภายใน 24–48 ชม. (ดู [03-rollback-and-incident-recovery.md](03-rollback-and-incident-recovery.md)) |

> **ข้อห้ามเด็ดขาด:** ไม่มีข้อยกเว้นใดๆ ให้ข้าม **Automated Security/SBOM/Signing Gates** หรือ **Staging Verification** ก่อนขึ้น Production

### 5.1 แนวทางรองรับข้อจำกัด Manual / Slow QA Regression (Defect Batching & Tiered Verification)

เมื่อองค์กรยังพึ่งพา Manual Regression ที่ใช้เวลา 3–5 วันต่อรอบ การตัด RC ใหม่และบังคับวน SIT ใหม่ทุก 1 bugfix จะทำให้ release ติดคอขวดและสร้างแรงกดดันให้ทีมขอ bypass gate จึงกำหนดแนวทางควบคุมดังนี้:

1. **Defect Batching Window (Stabilization Cut):** รวบ non-blocker `bugfix/*` ที่ผ่าน triage ของ QA Lead และ Release Manager เป็นรอบ (เช่น วันละ 1 รอบหรือตาม milestone ที่กำหนด) ก่อนตัด `vX.Y.Z-rc.(N+1)` ครั้งเดียว ลดจำนวนรอบ rebuild/re-promote ที่ไม่จำเป็น
2. **Tiered Verification (Automated SIT Gate + Risk-Based Regression):** แยก **Automated Smoke + Contract + Critical Path Suite** (บังคับรันอัตโนมัติครบ 100% ทุก RC บน SIT) ออกจาก **Full Manual Regression** — หาก defect ถูกจำกัดขอบเขตชัดเจนและไม่กระทบ core financial flow/DB schema/shared library ให้รัน **Automated Suite 100% + Targeted Manual Regression** ตาม Impact Analysis โดยแนบ Test Scope และผลทดสอบเป็น Audit Evidence
3. **No Silent Gate Bypass:** ห้ามข้าม Automated Security/SBOM/Signing Gates หรือ Staging Smoke; ทุกการลดขอบเขต Manual Regression ต้องบันทึก **(1) Impact Assessment** และ **(2) Dual Sign-off (QA Lead & Release Manager)** ลงใน Change Ticket อย่างชัดเจน

---

## 6. Coupled Multi-Repo Release Orchestration (Distributed Monolith)

ในกรณีที่องค์กรแยก repository เป็น Polyrepo แต่ 1 business feature ยังต้องปล่อยพร้อมกัน **3–10 repositories** (เช่น `backend`, `bff`, `web`, `gateway`, `batch`) ให้ใช้ **Cross-Repo Release Manifest** ใน GitOps/Release Orchestration Repo เพื่อคุมการ promote และ rollback แบบประสานกัน:

```yaml
release_train_id: rel-2026-12-pay-1042
change_ticket: CHG-44102
uat_signoff_ref: UAT-2026-12-088
components:
  - repo: payment-core-svc
    artifact_ref: prod-registry.internal/payment-core-svc@sha256:<core-digest>
    deploy_wave: 1
    rollback_wave: 3
  - repo: payment-bff
    artifact_ref: prod-registry.internal/payment-bff@sha256:<bff-digest>
    deploy_wave: 2
    rollback_wave: 2
  - repo: payment-gateway-config
    artifact_ref: prod-registry.internal/payment-gateway-config@sha256:<gw-digest>
    deploy_wave: 2
    rollback_wave: 2
  - repo: retail-web-spa
    artifact_ref: prod-registry.internal/retail-web-spa@sha256:<web-digest>
    deploy_wave: 3
    rollback_wave: 1
```

**กติกาบังคับ 4 ข้อสำหรับ Coupled Multi-Repo Releases:**
1. **Contract Testing & Decouple-First:** บังคับใช้ Consumer-Driven Contract Test (เช่น OpenAPI / Protobuf / Pact) ใน CI ร่วมกับ Expand-and-Contract เพื่อลดจำนวน coupled release ให้เหลือน้อยที่สุด (ปล่อยแยกกันได้ก่อนเป็นทางเลือกแรก)
2. **Atomic Cross-Repo Release Manifest:** เมื่อจำเป็นต้องปล่อยร่วมกัน ให้ promote `SIT → UAT → Staging → Prod` จาก **Release Manifest ชุดเดียวกัน** ที่ pin immutable `@sha256:...` ของทุก component — ห้าม promote แยกบาง repo ออกไปก่อนโดยไม่ผ่านการทดสอบร่วมกัน
3. **Ordered Deploy Waves & Reverse-Order Rollback:** กำหนดลำดับ deploy ชัดเจนใน CD (เช่น `Wave 1`: DB/Core Backend → `Wave 2`: BFF/Gateway → `Wave 3`: Frontend) และกำหนดลำดับ rollback ย้อนกลับ (`rollback_wave` แบบ Reverse Wave หรือ Atomic Bundle Revert) เพื่อป้องกัน version mismatch ระหว่าง rollback กลางคัน
4. **Single Parent Change / UAT Traceability:** ผูกทุก repo ภายใต้ Parent Change Ticket (`CHG-...`) และ UAT Sign-off เดียวกัน เพื่อรักษาความชัดเจนด้าน Audit และป้องกัน Partial Release บน Production

---

## 7. แนวทางเทียบเคียงสำหรับ Push-Based CI/CD (Transition / Legacy Alternative)

สำหรับทีมที่ยังไม่พร้อมใช้ GitOps Controller (เช่น ArgoCD/Flux) และยังใช้ Jenkins, GitLab CI, หรือ GitHub Actions แบบ Push-based ให้บังคับใช้กฎเทียบเคียงต่อไปนี้เพื่อคงระดับความปลอดภัยและ Build-Once ไว้เท่าเทียมกัน:

1. **แยก Build Pipeline ออกจาก Deploy Pipeline:** Build job สร้างและ sign image + เก็บ `digest.txt` / SBOM เป็น immutable release artifact แล้วจบการทำงาน (ไม่มีสิทธิ์เข้าถึง cluster credentials)
2. **Environment-Scoped Deploy Jobs & Credentials:** ใช้ Protected Environments (เช่น GitLab Protected Environments / GitHub Environments / Jenkins restricted agents) ที่ผูก RBAC/Kubeconfig แยกเฉพาะ environment นั้น และบังคับ **Required Reviewers** ตาม SoD Matrix
3. **Immutable Digest Input Parameter:** Deploy pipeline ต้องรับ `IMAGE_DIGEST` (`@sha256:...`) และ `RELEASE_VERSION` จาก metadata ของด่านก่อนหน้าเท่านั้น (ห้าม trigger deploy จาก branch name ตรงๆ)
4. **Sequential Stage Lock:** บังคับ state check ว่า `UAT` job จะรันได้ก็ต่อเมื่อ `SIT` job สำหรับ **digest เดียวกัน** มีสถานะ `SUCCESS` และ `Prod` job จะรันได้ก็ต่อเมื่อ `Staging` job + Registry Promotion Gate + CAB CR ผ่านครบ
5. **Audit Trail Export:** เก็บ log การ deploy, approver identity, timestamp และ manifest diff ลง immutable log storage (เช่น SIEM / WORM object storage)

**เส้นทางย้ายสู่ GitOps:** เริ่มจากการย้าย Deployment Manifests ออกจาก App Repo ไปไว้ใน GitOps Repo ก่อน → เปลี่ยน Deploy Job จาก `kubectl apply`/`helm upgrade` เป็นการเปิด/อัปเดต PR ใน GitOps Repo → เมื่อทีมพร้อมจึงเปิดใช้งาน ArgoCD/Flux เพื่อทำ Continuous Reconciliation และ Drift Detection
