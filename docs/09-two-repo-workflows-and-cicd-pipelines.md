# 09 — Two-Repo Workflows & CI/CD Pipeline Blueprint

[← กลับไปที่หน้าหลัก (README.md)](../README.md)

เอกสารนี้ขยายรายละเอียดเชิงปฏิบัติจากโครงสร้าง Two-Repository GitOps Architecture ใน [02-release-and-artifact-promotion.md](02-release-and-artifact-promotion.md) และมาตรการ SoD ใน [04-governance-and-compliance-gates.md](04-governance-and-compliance-gates.md) เพื่อให้ทุกบทบาทและทีม Platform สามารถนำไป **implement จริงได้ทันที** โดยครอบคลุม:

1. Branching model และรูปแบบการจับคู่ **App Repo กับ GitOps Repo**
2. **Role × Repo Workflow Matrix** และกติกา **4-Eyes PR Creator vs Approver**
3. **Day-to-Day Developer Journey** และวิธีจัดการ **Code-Config Coupling**
4. **CI/CD Pipeline Blueprint 4 สาย** พร้อม **Cross-Repo Credential & Trust Boundaries**

---

## 1. App Repo vs GitOps Repo: Branching Model & Repo Topology

### 1.1 เปรียบเทียบโครงสร้างและ Branching Model ของ 2 Repo

ข้อสำคัญที่มักเข้าใจสับสนคือ **GitOps Config Repo ไม่ใช้ `release/*` หรือ environment branches** แต่ใช้ **`main` branch เดียว** ร่วมกับ **environment directories (`envs/*`)** เพื่อคงความเรียบง่ายและรองรับ Continuous Reconciliation ตามหลัก CNCF OpenGitOps

| มิติเปรียบเทียบ | App Repo *(Source Code)* | GitOps / Config Repo *(Deployment State)* |
| :--- | :--- | :--- |
| **Owner หลัก** | Dev Team *(ยกเว้น `.ci/` ที่ Platform ล็อคสิทธิ์)* | Ops / Platform / Release Management |
| **Long-Lived Branches** | `main` *(Production-Aligned)* | **`main` เท่านั้น** *(Single Source of Truth ของทุก env)* |
| **Working / Short-Lived Branches** | `feature/<ticket>-<slug>`, `release/<x.y.z>`, `bugfix/<x.y.z>-<ticket>-<slug>`, `hotfix/<x.y.z>`, `dev` *(optional)* | `promote/<env>-<service>-<ver>`, `config/<env>-<ticket>-<slug>`, `rollback/<env>-<ticket>-<slug>` |
| **Environment Representation** | **ไม่มี** env branches ใน App Repo | Directories: `envs/{dev,sit,uat,staging,prod}/` |
| **Release / Tagging** | Signed tags `vX.Y.Z-rc.N`, `vX.Y.Z-hf.N`, `vX.Y.Z` และ read-only ref `prod-live` | Git commit SHA ใน `main` = desired state ของทุก cluster |
| **Merge Strategy** | Atomic Squash/Merge เข้า `release/*`; `--no-ff` เข้า `main` | Squash หรือ `--no-ff` PR เข้า `main` *(ห้าม push ตรง)* |
| **Output หลัก** | Immutable artifact (`image@sha256:...`) + SBOM + Signature | K8s/Argo Rollouts/ConfigMap/ExternalSecret manifests |

### 1.2 การเลือก GitOps Repo Mapping Topology (3 รูปแบบ)

| รูปแบบ Topology | โครงสร้าง Repo | ข้อดี | ข้อจำกัด / Trade-off | คำแนะนำการใช้งาน |
| :--- | :--- | :--- | :--- | :--- |
| **1. 1-to-1 Repo** | 1 App Repo ↔ 1 `<svc>-gitops` Repo | SoD แยกขาดที่สุด, blast radius ต่ำ, ไม่มี PR contention ข้ามทีม | จัดการ repo จำนวนมาก (overhead ด้าน Branch Protection / `CODEOWNERS` / ArgoCD Application) | **Tier 1 / Core Financial** ที่แยกความรับผิดชอบและ Audit เข้มงวดสูงสุด |
| **2. Domain / Squad Repo** | หลาย App Repos ในโดเมนเดียวกัน ↔ 1 `<domain>-gitops` (`services/<svc>/{base,envs/*}`) | สมดุลดีที่สุดระหว่าง SoD, การจัดการ `CODEOWNERS` ราย `service × env` และรองรับ Cross-Repo / Lockstep Manifest | ต้องเปิด Path-based CI validation เพื่อไม่ให้ PR หนึ่งไปแก้ service อื่น | **แนะนำเป็นค่าเริ่มต้นขององค์กร (Enterprise Default)** |
| **3. Central Platform Repo** | ทุก App Repo ในองค์กร ↔ 1 `enterprise-gitops` Repo | มองภาพรวม cluster จุดเดียว | **PR contention สูงมาก**, blast radius ระดับทั้งองค์กร และตั้ง RBAC/SoD ซับซ้อน | **ไม่แนะนำเมื่อเกิน 15–20 services** |

---

## 2. Role × Repo Workflow Matrix (ผู้มีส่วนร่วมทั้งหมดทำอะไรใน Repo ไหน)

### 2.1 ตารางบทบาทและขอบเขตงานแยกตาม Repo

| บทบาท (Role) | งานใน App Repo | งานใน GitOps Repo | งานใน Registry / ITSM / Cluster |
| :--- | :--- | :--- | :--- |
| **Developer** | แตก `feature/*` และ `bugfix/*`, เขียนโค้ด/Unit Test/Expand Liquibase, เปิด PR เข้า `release/*` *(ห้าม approve ตัวเอง)* | เปิด PR ใน `envs/dev/` ได้; เสนอ **Draft/Proposal PR** สำหรับ `base/` เมื่อโค้ดใหม่ต้องการ config key/port ใหม่ *(ห้าม approve `uat+`)* | ดู log/metrics ใน DEV/SIT (และ masked logs ใน Non-Prod); **ไม่มีสิทธิ์เข้า Prod Registry หรือ Prod Cluster** |
| **Tech Lead / Peer Reviewer** | ทำ 4-eyes review PR เข้า `release/*` และ `bugfix/*`; จัดการ conflict ระหว่าง feature | Approve PR `envs/sit/` ร่วมกับ QA | ตรวจผลการ build, Contract Test และ SAST/SCA ก่อนเข้า SIT |
| **QA Engineer / QA Lead** | เปิด defect ticket จากผลทดสอบ (ไม่อนุญาตให้แก้โค้ดเองบน `release/*`) | **QA Lead** approve PR promote digest เข้า `envs/uat/` (และร่วม approve `envs/staging/`) | รัน SIT/UAT/Staging tests, บันทึกผลทดสอบผูกกับ digest เดียวกัน และตรวจ Impact Assessment กรณี Tiered Verification |
| **Business Owner** | — *(consulted ตอนตัด scope / drop feature)* | — | อนุมัติ **UAT Business Sign-off**, อนุมัติการ drop/defer feature กลางคัน และร่วมอนุมัติ Risk Acceptance |
| **Release Manager** | ยืนยัน Release Scope Manifest, คุม Code Freeze, approve การ merge `release/* → main` *(Post-Bake Finalization)* | Approve PR promote เข้า `envs/staging/` และร่วม approve `envs/prod/`; คุม `env-lock.yaml` และ `release-manifest.yaml` | ประสานงาน CAB/ECAB, ออก Change Request (`CHG-...`), คุมคิว Single-Slot SIT/UAT และ freeze calendar |
| **AppSec & DBA** | **AppSec:** approve `.security/cve-waivers.yaml` (VEX)<br>**DBA:** 4-eyes review `db/changelog/` และ `liquibase update-sql` | Approve `/base/` template, security/network policy และ IaC exceptions | AppSec คุม CVE/Signing policy และ KMS; DBA ตรวจ Staging lock metrics/migration plan และดูแล Pre-traffic DB runbook |
| **CAB / ECAB** | — | — | อนุมัติ **Normal Change (CAB)**, **P1 Hotfix / Freeze Override (ECAB)** และทบทวน PIR/RCA |
| **SRE / Platform Ops** | ล็อค/ดูแล `.ci/`, ร่วม approve Post-Bake Finalization PR (`release/* → main`) | **Owner หลัก:** approve `/base/` และ `envs/prod/`, merge **Emergency Revert PR** (Rollback) และดูแล Config-Only changes | ดูแล Non-Prod/Prod Registry, KMS/Admission Control (Kyverno/OPA), ArgoCD/Rollouts และทำ Financial Reconciliation Verification |
| **CI / Promotion Bots** | `ci-build-bot`: build, test, scan, SBOM, sign และสร้าง signed tag บน `main` *(ห้าม merge)* | `gitops-promote-bot`: **เปิด Promotion PR เท่านั้น** *(ห้าม approve หรือ merge)* | `registry-promote-gate`: ตรวจ attestation + copy exact digest จาก `nonprod-registry` → `prod-registry` |

### 2.2 กติกา 4-Eyes Separation ใน GitOps Repo (ใครเปิด PR vs ใคร Approve & Merge)

เพื่อป้องกัน **Self-Approval** ใน GitOps Repo (เช่น QA หรือ SRE เปิด PR เองแล้วกด approve เอง) ให้แยก **ผู้เปิด PR (PR Creator)** ออกจาก **ผู้อนุมัติ (Approver)** อย่างเคร่งครัด:

| Target Path ใน GitOps Repo | PR Creator *(ผู้เปิด PR)* | Required Approver (`CODEOWNERS`) | Trigger ที่เปิด PR |
| :--- | :--- | :--- | :--- |
| `/envs/dev/` | `ci-build-bot` หรือ Developer | Dev peer (หรือ auto-merge เฉพาะ DEV policy) | Push/PR บน `feature/*` หรือ `dev` |
| `/envs/sit/` | **`ci-build-bot`** *(Auto-PR หลัง build RC)* | `@tech-leads` (หรือ `@qa-team` ตาม policy) | Build `vX.Y.Z-rc.N` ผ่าน Security Gates ครบ |
| `/envs/uat/` | **`gitops-promote-bot`** *(หรือ Release Manager)* | **`@qa-leads`** *(4-eyes: คนละบัญชีกับผู้เปิด)* | SIT test attestation = `PASS` บน digest เดียวกัน |
| `/envs/staging/` | **`gitops-promote-bot`** | **`@release-managers` + `@qa-leads`** | UAT sign-off + `main`-ancestry check = `PASS` |
| `/envs/prod/` | **`registry-promote-gate` bot** *(หลัง copy digest)* | **`@release-managers` + `@sre-prod-operators`** | Staging `PASS` + CAB/ECAB CR `APPROVED` + Digest อยู่ใน `prod-registry` |
| `/base/` *(template/policy)* | Developer *(Proposal)* หรือ Platform SRE | **`@platform-sre` + `@appsec-team`** | Feature ต้องการ port/volume/policy/resource ใหม่ |
| `/envs/prod/` *(Emergency Rollback)* | SRE On-Call *(หรือ Automation Bot)* | **อีกหนึ่ง `@sre-prod-operators`** *(ห้าม self-approve)* | P1/P0 Incident Ticket *(Fast-Track 4-eyes)* |

> **ข้อควรระวัง:** แม้ในกรณี `gitops-promote-bot` เปิด PR ให้ **ห้ามเปิดสิทธิ์ auto-merge บน `/envs/uat/`, `/envs/staging/` และ `/envs/prod/`** — บอทมีหน้าที่เพียงลดงานพิมพ์ digest ผิดพลาดและแนบ attestation metadata เท่านั้น

---

## 3. Day-to-Day Developer Journey & Code-Config Coupling Workflow

### 3.1 เส้นทางทำงานของ Developer ตั้งแต่เริ่มจนจบ Release (Step 1–7)

1. **เตรียม Branch จากฐานล่าสุด:** ใช้ Internal CLI / Backstage (หรือ `git fetch` เทียบ `origin/main` และ `prod-live` ref ตาม [08-platform-automation-and-ai-guardrails.md](08-platform-automation-and-ai-guardrails.md)) แล้วแตก `feature/<ticket>-<slug>` จาก `main`
2. **พัฒนาและทดสอบใน Local / DEV:** เขียนโค้ด, Unit/Contract Tests และ Expand-only Liquibase changeset (ถ้ามี) — เมื่อ push จะได้ Ephemeral Preview หรือ Auto-PR อัปเดต `/envs/dev/` ด้วย tag `0.0.0-dev.*`
3. **จัดการ Config ใหม่ล่วงหน้า (ถ้ามี):** หากฟีเจอร์ต้องใช้ ConfigMap key, Secret path หรือ resource limit ใหม่ ให้ทำตามหัวข้อ **3.2 (Expand-First Config)**
4. **ส่งโค้ดเข้า Release:** เปิด PR แบบ **Atomic Feature Merge** จาก `feature/*` → `release/<x.y.z>` ให้ Tech Lead/Peer ทำ 4-eyes review (Dev ห้าม approve PR ตัวเอง)
5. **Handoff Boundary สู่ CI/CD & GitOps:** หลัง PR merge เข้า `release/<x.y.z>` — **งานฝั่ง App Repo ของ Dev จบตรงนี้สำหรับ RC นั้น**; `app-ci` จะ build ครั้งเดียว, sign, push เข้า `nonprod-registry` และเปิด PR อัปเดต digest ใน GitOps `/envs/sit/` ให้อัตโนมัติ
6. **แก้ไขเมื่อ QA พบ Defect:** Dev **ไม่แตะ `envs/uat+` เอง** แต่แตก `bugfix/<x.y.z>-<ticket>-<slug>` จาก `release/<x.y.z>` → ส่ง PR เข้า batch เพื่อตัด `rc.(N+1)` ตามนโยบาย Defect Batching ใน [02-release-and-artifact-promotion.md](02-release-and-artifact-promotion.md)
7. **ปิดงานหลัง Prod Finalize:** คง `feature/*` ไว้จนกว่า `release/*` จะผ่าน Bake Window และ merge เข้า `main` เรียบร้อยแล้ว จึงค่อยลบ branch ที่จบงาน (และหาก feature ถูก drop กลางทาง branch ต้นทางจะยังคงอยู่พร้อมเข้ารอบถัดไป)

### 3.2 กติกาจัดการ Code-Config Coupling (Expand-First Config)

เมื่อฟีเจอร์ใหม่ใน App Repo ต้องเพิ่ม ConfigMap key, Environment Variable, Secret reference หรือเปลี่ยน K8s port/resources **ห้ามทำให้โค้ด `N` และ `N-1` พังเมื่อ config เปลี่ยน** โดยยึด 3 กติกา:

1. **Backward-Compatible / Expand-First Config:**
   - เพิ่ม config key ใหม่ใน GitOps Repo **โดยห้ามลบหรือเปลี่ยนชื่อ key เดิมที่เวอร์ชัน `N-1` ใช้อยู่**
   - ใน App Code เวอร์ชัน `N` ควรมี **safe default / fallback** (กรณีเป็น non-secret config) เพื่อป้องกัน CrashLoop หาก config มาช้ากว่ารอบ deploy
   - **ลำดับการ merge:** สำหรับการเพิ่ม key ใหม่ที่ปลอดภัย ให้ merge **Config PR ใน GitOps Repo ก่อน (หรือพร้อม) Promotion PR** และเมื่อทุก env เปลี่ยนผ่านครบและพ้น Bake Window แล้ว จึงค่อยลบ key เก่าในรอบ Contract ถัดไป
2. **แยกสิทธิ์การเสนอ vs อนุมัติ Config:**
   - Dev เปิด PR แก้ไขได้เฉพาะ `/envs/dev/` (ทดลองค่าได้ทันที)
   - สำหรับ `/base/` หรือ template ที่ส่งผลถึง `sit/uat/staging/prod` Dev เปิดเป็น **Config Proposal PR** ให้ `@platform-sre` (+ `@appsec-team` หากเกี่ยวกับ security/network) เป็นผู้ review และ merge
3. **Zero Plain-Text Secrets ใน GitOps Repo:**
   - ห้าม commit ค่า secret จริง (password, API key, certificate) ลง GitOps Repo โดยเด็ดขาด
   - เก็บเฉพาะ **key path reference** (เช่น `ExternalSecret` / Vault path) ใน GitOps Repo ส่วนค่าจริงของแต่ละ environment ให้ Platform/Ops/AppSec จัดการใน Secret Manager (Vault / Cloud KMS Secret Manager)

---

## 4. CI/CD Pipeline Architecture Blueprint (4 Pipelines ทำงานร่วมกัน)

สถาปัตยกรรมแยกการทำงานออกเป็น **4 Pipelines ที่ไม่ถือสิทธิ์ข้ามขอบเขตกัน** เพื่อรักษา SoD และหลัก Zero Trust:

```mermaid
flowchart LR
  subgraph APP["App Repo"]
    APPR["PR / release/* / main"]
  end

  subgraph P1["Pipeline 1: App Repo CI"]
    APPCI["Test + Scan + Build Once + Sign (No Prod Creds)"]
  end

  subgraph REG["Isolated Registries"]
    NPREG["Non-Prod Registry"]
    P3["Pipeline 3: Registry Promotion Gate"]
    PREG["Prod Registry"]
  end

  subgraph GO["GitOps Config Repo (main only)"]
    GOPR["PRs: envs/{dev,sit,uat,staging,prod}"]
    P2["Pipeline 2: GitOps PR CI"]
  end

  subgraph P4["Pipeline 4: Pull-Based CD"]
    ARGO["ArgoCD / Flux + Argo Rollouts"]
    CLUST["DEV / SIT / UAT / Staging / Prod"]
  end

  APPR --> APPCI
  APPCI -->|"Push @sha256"| NPREG
  APPCI -->|"Auto-PR envs/sit"| GOPR
  NPREG --> P3
  P3 -->|"Verify Sig/SBOM/CVE/UAT/CR/Prod-Descendant + Copy Digest"| PREG
  P3 -->|"Auto-PR envs/prod"| GOPR
  GOPR --> P2
  P2 -->|"Merge main"| ARGO
  PREG -.->|"Pull Verified Digest"| ARGO
  NPREG -.->|"Pull Non-Prod Digest"| ARGO
  ARGO -->|"PreSync + Canary + Verify"| CLUST
  ARGO -.->|"Update prod-live + Draft Finalize PR"| APPR
```

### 4.1 Pipeline 1 — App Repo CI (`app-ci`)

| Event / Trigger | งานที่ Pipeline รันอัตโนมัติ | Output / Artifact | ข้อห้ามเด็ดขาด |
| :--- | :--- | :--- | :--- |
| **PR → `feature/*` หรือ `release/*`** | Unit/Contract Test, Coverage ≥ 80%, Secret Scan, SAST, SCA, `main`-ancestry / Stale-Base check, Ticket Traceability, Liquibase SQL lint (ถ้ามี) | PR Status Check *(ไม่ push release image)* | ห้าม build หรือ push tag `vX.Y.Z-rc.*` จาก unmerged PR |
| **Merge → `release/*` หรือ `hotfix/*`** | Build **ครั้งเดียว** (App + `db-migrate` image), Container Scan, สร้าง SBOM (SPDX/CycloneDX), Cosign Sign, Push `nonprod-registry` | `image@sha256:...` + Git tag `rc.N`/`hf.N` + **Auto-PR ไป `envs/sit`** *(หรือ `envs/staging` สำหรับ P1 `hf.N`)* | ห้ามถือ `prod-registry` push cred หรือ cluster kubeconfig |
| **Merge → `main`** *(Post-Bake Finalize)* | ตรวจ mapping กับ digest ที่รันจริงบน Prod, สร้าง **Signed Tag `vX.Y.Z`**, เก็บ Audit Evidence Package ลง WORM Storage, trigger แจ้ง active `release/*` ให้ sync | Finalized tag `vX.Y.Z` + WORM Archive | **ห้าม rebuild container image ใหม่บน `main`** |

### 4.2 Pipeline 2 — GitOps Repo CI (`gitops-pr-ci`)

ทุก PR ที่เปิดเข้า GitOps Repo `main` ต้องผ่าน **7 Blocking Checks** อัตโนมัติก่อนปุ่ม Merge เปิดใช้งาน:

1. **Manifest Render & Schema Validation:** รัน `kustomize build` (หรือ `helm template`) + `kubeconform` ตรวจสอบ syntax ของ Kubernetes และ Argo Rollouts CRDs
2. **IaC & Security Policy Scan:** รัน Checkov / KubeLinter / Trivy Config (ต้องมี **0** Critical misconfigurations เช่น privileged container, root user, missing resource limits)
3. **Digest-Only Enforcement:** Regex/OPA check ปฏิเสธทุก image reference ที่ไม่มี `@sha256:...` หรือยังใช้ mutable tag (`:latest`, `:uat`, `:prod`)
4. **Registry Boundary & Signature Verification:** ตรวจว่า `envs/sit|uat|staging` ชี้เฉพาะ `nonprod-registry` (และบล็อก `0.0.0-dev.*`), ส่วน **`envs/prod` ชี้ได้เฉพาะ digest ที่มีอยู่จริงใน `prod-registry` และมี Cosign signature ถูกต้อง**
5. **Sequential Stage Lock:** ตรวจ metadata ว่า digest ที่จะ promote เข้า `envs/uat` มีสถานะ `SIT = PASS`, เข้า `envs/staging` มี `UAT = PASS + Business Sign-off` และเข้า `envs/prod` มี `Staging = PASS + CR APPROVED`
6. **Environment Lock & Change Freeze Gate:** ตรวจ `env-lock.yaml` (กรณี Single-Slot SIT/UAT) และปฏิทิน **Change Freeze Window** (บล็อก `envs/prod` เว้นแต่มี Approved ECAB Ticket)
7. **Secret Scanning:** รัน Gitleaks / TruffleHog ป้องกัน plain-text secret หลุดเข้า YAML

### 4.3 Pipeline 3 — Out-of-Band Registry Promotion Gate (`registry-promote-gate`)

ทำงานบน **isolated runner / project ที่แยกจาก App Repo CI โดยสิ้นเชิง** (ไม่มี Dev คนใดแก้ไขโค้ดของ pipeline นี้ได้):

1. **Trigger:** Manual approval โดย Release Manager หรือ webhook จาก ITSM เมื่อสถานะ `Staging = PASS` และ `Change Ticket (CHG-...) = APPROVED`
2. **Verification (Fail-Closed):** ตรวจสอบครบทั้ง 6 รายการบน **exact digest เดียวกัน**: (1) Cosign Signature & SLSA provenance, (2) SBOM attached, (3) Zero Critical/High CVE (หรือมี valid `.security/cve-waivers.yaml` VEX ที่ยังไม่หมดอายุ), (4) SIT/UAT/Staging Test Attestations + Business UAT Sign-off, (5) Valid Change Ticket & Freeze Check, **(6) Prod Descendant Gate** *(อ่าน source commit SHA จาก signed SLSA provenance ของ digest และตรวจ `git merge-base --is-ancestor <prod-live> <candidate>`; fail-closed ยกเว้น Declared Rollback Ticket ที่อนุมัติแล้ว — ดู [04-governance-and-compliance-gates.md](04-governance-and-compliance-gates.md))*
3. **Byte-for-Byte Promotion (No Rebuild):** รัน `crane copy` หรือ `skopeo copy` คัดลอก image manifest & digest จาก `nonprod-registry` → `prod-registry` พร้อมแนบ promotion attestation
4. **Handoff:** เรียก `gitops-promote-bot` เปิด PR อัปเดต `/envs/prod/kustomization.yaml` (ระบุ `prod-registry.internal/...@sha256:...` + CR ID + Promotion Attestation link) เพื่อรอ `@release-managers` + `@sre-prod-operators` approve

### 4.4 Pipeline 4 — Pull-Based CD Controller (`ArgoCD` / `Flux` + `Argo Rollouts`)

1. **Continuous Pull & Drift Detection:** ดึง desired state จาก GitOps Repo `main` ทุก 3 นาที (ไม่มี CI job ใดถือ Prod Kubeconfig) — หากมีการแก้ resource ตรงบน cluster จะแจ้ง drift และ reconcile กลับ
2. **Runtime Admission Control:** Kyverno / OPA Gatekeeper ตรวจสอบซ้ำระดับ runtime ว่า image มาจาก `prod-registry`, ระบุ `@sha256:...` และ signature ถูกต้องก่อนสร้าง Pod
3. **PreSync DB Migration:** รัน Liquibase Migration Image (`db_migrator_role`) ให้ผ่าน 100% ก่อนปล่อย App Pod ใหม่ ([07-database-migration-liquibase.md](07-database-migration-liquibase.md))
4. **Progressive Rollout & Auto-Abort:** ปล่อย Canary (`5% → 25% → 50% → 100%`) ตรวจ Prometheus AnalysisTemplate หาก error rate/latency เกิน SLO จะ abort และสลับ traffic กลับ `N-1` ทันที
5. **Post-Rollout Feedback Loop:** **เฉพาะเมื่อ Prod Healthy `100%` เท่านั้น** (ห้ามอัปเดตระหว่าง canary < 100%) ส่ง event ไปยัง Platform Automation เพื่ออัปเดต `prod-live` *(หรือ `<service>/prod-live`)* และเปิด **Auto-Draft Finalization PR (`release/* → main`)** + เริ่มนับ Bake Timer *(หรือรีเซ็ต Bake Timer หากเป็น P1 hotfix ระหว่าง Bake Window ตาม [03-rollback-and-incident-recovery.md](03-rollback-and-incident-recovery.md) และ [08-platform-automation-and-ai-guardrails.md](08-platform-automation-and-ai-guardrails.md))*

### 4.5 Cross-Repo Credential & Trust Boundary Matrix

ใช้ **Short-Lived Credentials** (OIDC Workload Identity / Scoped GitHub App / GitLab Project Token) เท่านั้น — **ห้ามใช้ Personal Access Token (PAT) ถาวรของบุคคล**:

| Pipeline / Bot Identity | กลไก Auth แนะนำ | สิทธิ์ที่ได้รับ (Least Privilege) | สิทธิ์ที่ห้ามเด็ดขาด |
| :--- | :--- | :--- | :--- |
| **`app-ci` (`ci-build-bot`)** | OIDC + Scoped GitHub App *(เฉพาะ App Repo + Non-Prod Registry)* | Push `nonprod-registry`; Sign ด้วย Non-Prod/Build KMS; เปิด PR ไป GitOps **`envs/dev/` & `envs/sit/`** เท่านั้น; สร้าง tag บน App Repo `main` | Push `prod-registry`, เปิด/merge PR `envs/prod/`, approve PR, เข้าถึง Cluster credentials |
| **`gitops-pr-ci`** | Read-Only OIDC + Registry Inspect Role | อ่าน GitOps PR diff, inspect metadata/signature บน `nonprod-registry` & `prod-registry`, อ่านสถานะ ITSM/Freeze Calendar | เขียน/merge branch, copy ข้าม registry, deploy cluster |
| **`registry-promote-gate`** | Dedicated Isolated OIDC Identity *(managed by Platform/AppSec)* | Read `nonprod-registry`, **Read-Only App Repo (`refs/tags` เช่น `prod-live` / `<service>/prod-live` สำหรับ Prod Descendant Gate)**, Verify KMS PubKey & ITSM API, **Write `prod-registry`**, trigger `gitops-promote-bot` เปิด PR **`envs/prod/`** | Rebuild source code, แก้ไข App Repo, approve/merge GitOps PR, deploy cluster ตรง |
| **`gitops-promote-bot`** | Scoped GitHub App *(GitOps Repo Pull-Request-Write Only)* | เปิด Promotion PR (`envs/uat`, `staging`, `prod`) พร้อมแนบ attestation metadata | Approve PR, merge PR, push ตรงเข้า `main` |
| **`ArgoCD Prod Controller`** | In-Cluster ServiceAccount + Read-Only Deploy Key / App | **Read-Only** GitOps Repo `main`, **Pull-Only** `prod-registry`, apply manifests ใน Production Cluster | Push กลับ GitOps `main`, pull จาก `nonprod-registry` หรือ public registry |
