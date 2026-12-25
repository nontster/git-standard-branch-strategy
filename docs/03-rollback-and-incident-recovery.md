# 03 — Rollback & Incident Recovery Playbook

[← กลับไปที่หน้าหลัก (README.md)](../README.md)

เอกสารนี้กำหนดกลยุทธ์การลดผลกระทบเมื่อ deploy ขึ้น Production (Progressive Delivery), เกณฑ์ตัดสินใจ **Rollback vs Roll-Forward**, Playbook การทำ **Artifact-First Rollback**, มาตรฐาน **Expand-and-Contract** สำหรับ Database/API และขั้นตอน **P1 Emergency Hotfix**

---

## 1. Progressive Delivery & Blast Radius Minimization

ก่อน traffic 100% จะไหลเข้าสู่ artifact ใหม่บน Production ทุก release ต้องใช้กลยุทธ์ปล่อยแบบค่อยเป็นค่อยไป:

- **Canary Rollout (แนะนำสำหรับ Microservices/APIs):**
  - ขั้นที่ 1: `5%` traffic → bake 5–10 นาที (ตรวจ error rate, p99 latency, business KPI)
  - ขั้นที่ 2: `25%` traffic → bake 10–15 นาที
  - ขั้นที่ 3: `50%` traffic → bake 15 นาที
  - ขั้นที่ 4: `100%` traffic → เข้าสู่ Post-Deploy Verification / Soak window
  - ตั้ง **Automated Rollback Trigger** (เช่น Argo Rollouts + Prometheus AnalysisTemplate) ให้ดึง traffic กลับ 100% ไปยัง Stable ReplicaSet ทันทีเมื่อ `5xx error rate > threshold` หรือ `p99 latency > SLA`
- **Blue-Green Deployment (เหมาะกับระบบ Batch/Stateful boundary หรือ Legacy cutoff):**
  - Deploy artifact ใหม่ไปยัง Green environment → รัน smoke test โดยยังไม่รับ public traffic → สลับ router/LB ไป Green → เก็บ Blue (`N-1`) warm ไว้ตลอด bake window เพื่อให้ switch กลับได้ภายในไม่กี่วินาที

---

## 2. Incident Triage & Rollback vs Roll-Forward Decision Matrix

```mermaid
flowchart TD
  INC["Production Deployment Issue Detected"] --> SEV{"Impacts SLO or Financial Integrity?"}
  SEV -->|"No (Minor/Cosmetic)"| TKT["Log Defect -> Normal Fix in Next Patch"]
  SEV -->|"Yes"| MIT["Phase 1: Pause Rollout / Shift Traffic to Stable N-1"]
  MIT --> CHK{"Is Previous Artifact N-1 Compatible with Current DB/State?"}
  CHK -->|"Yes (Standard Expand-Contract)"| RB["Execute Artifact-First Rollback (Revert GitOps Digest)"]
  CHK -->|"No (Irreversible Data/Contract Break)"| RF["Execute P1 Emergency Hotfix (Roll-Forward + ECAB)"]
  RB --> VER["Verify Health + Financial Reconciliation"]
  RF --> VER
  VER --> POST["Quarantine Bad RC / Back-merge & PIR"]
```

### ตารางตัดสินใจตามประเภทปัญหา

| ประเภทปัญหา | กลยุทธ์หลัก | เหตุผล / ข้อควรปฏิบัติ |
| :--- | :--- | :--- |
| **App Logic Bug / CrashLoop / Latency Spike** | **Rollback** | เร็วที่สุด (MTTR ต่ำสุด) ด้วยการ revert digest กลับเป็น `N-1` |
| **ConfigMap / Env Var / Feature Wiring ผิด** | **Rollback Config** *(ใน GitOps Repo)* | Revert PR เฉพาะ config กลับเป็น revision ก่อนหน้าโดยไม่ต้องเปลี่ยน image |
| **P1 Security Vulnerability (Zero-day ที่ถูกเปิดเผยหลังปล่อย)** | **Roll-Forward (Hotfix)** | การถอยกลับ `N-1` ก็ยังมีช่องโหว่เดียวกัน ต้องออก `hf.N` ใหม่ผ่าน ECAB |
| **Database Schema Breaking / Destructive Data Change** | **Roll-Forward + Data Repair** | Artifact `N-1` ไม่สามารถอ่าน/เขียน schema ใหม่ได้ *(ป้องกันด้วยมาตรฐาน Expand-Contract)* |
| **External Partner / Core Banking Protocol Cutover** | **ตาม Cutover Runbook** | ต้องประสานคู่สัญญาและเลือก rollback พร้อมกันทั้งสองฝั่ง หรือ roll-forward ตามจุด No-Return |
| **Partial Financial Transaction Corruption** | **Freeze / Traffic Stop + Reconcile** | หยุด traffic ที่มีปัญหาทันทีเพื่อกันความเสียหายลุกลาม จากนั้น rollback app + รัน reconciliation/compensation script |

---

## 3. Standard Artifact-First Rollback Playbook

เมื่อต้อง Rollback จาก `v1.4.0-rc.1` กลับไปยัง `v1.3.0` (`image@sha256:<prev-digest>`):

### Phase 1: Traffic Mitigation (เป้าหมาย: ภายใน < 1 นาที)
- สั่ง **Abort / Pause** บน Canary Rollout (Argo Rollouts) หรือสลับ Load Balancer / VirtualService กลับไปยัง Stable Version (`N-1`) 100%
- แจ้ง Incident Channel (SRE, Release Manager, Business Owner, Customer Support ตาม Severity)

### Phase 2: Declarative GitOps Revert (เป้าหมาย: ภายใน 3–5 นาที)
1. **ห้าม rebuild artifact `v1.3.0` ใหม่เด็ดขาด** — ใช้ immutable `image@sha256:<prev-digest>` ที่มีอยู่เดิมใน `prod-registry`
2. เปิด Emergency Revert PR ใน **GitOps Repo** (`/envs/prod/kustomization.yaml`) โดย revert commit ที่อัปเกรด digest เป็น `v1.4.0-rc.1`:
   ```bash
   git checkout -b rollback/prod-revert-1.4.0 main
   git revert <prod-promote-commit-sha>
   git push origin rollback/prod-revert-1.4.0
   ```
3. SRE Prod Operator อนุมัติ (Emergency fast-track PR ตาม CR/Incident ticket) → Merge → GitOps Controller sync cluster กลับสู่ `N-1` อย่างสมบูรณ์และไม่มี configuration drift

### Phase 3: Health & Financial Reconciliation Verification
1. ตรวจสอบ Pod health, HTTP status codes, Queue lag, Dead-letter queue (DLQ) และ DB connection pool
2. ตรวจสอบ **Financial Integrity:** จำนวน/ยอดธุรกรรมค้าง (in-flight transactions), idempotency ledger และ reconciliation report เทียบกับ Core Banking / Payment Gateway
3. บันทึกเวลาจริงที่ระบบกลับสู่ปกติ (MTTR) ใน Incident Ticket

### Phase 4: Git State & Artifact Quarantine (ข้อได้เปรียบสำคัญของมาตรฐานนี้)
- **สภาพของ `main`:** เนื่องจากมาตรฐานนี้กำหนดให้ merge `release/1.4.0` → `main` **หลังจาก Prod verified เท่านั้น** ดังนั้นเมื่อ rollback ระหว่างหรือหลัง rollout ช่วง bake window **`main` จะยังคงอยู่ที่ `v1.3.0` ตรงกับ Production จริงโดยไม่ต้องทำ `git revert` บน `main` เลย**
- **Quarantine Artifact:** เปลี่ยนสถานะ metadata ของ `v1.4.0-rc.1` ใน Registry/Release tool เป็น **`ROLLED_BACK` / `BLOCKED`** เพื่อป้องกันใครเผลอนำกลับมา deploy ซ้ำ
- **การแก้ไขเพื่อปล่อยใหม่:** แก้ไขปัญหาบน `release/1.4.0` ผ่าน `bugfix/1.4.0-...` → build **`v1.4.0-rc.2`** → เริ่มทดสอบใหม่ตาม Re-promotion Policy ใน [02-release-and-artifact-promotion.md](02-release-and-artifact-promotion.md)

---

## 4. Database & API Backward-Compatibility Standard (Expand-and-Contract)

การ Rollback ระดับ Artifact จะใช้งานได้จริง **ก็ต่อเมื่อ Application รุ่น `N-1` และ `N` สามารถทำงานกับ Database Schema และ API/Event เดียวกันได้พร้อมกัน**

### 4.1 ข้อห้ามเด็ดขาดใน 1 Release
ห้ามทำ breaking schema change ต่อไปนี้ภายใน release เดียวกับ code ที่เปลี่ยนการใช้งาน:
- `DROP TABLE`, `DROP COLUMN`
- `RENAME COLUMN`, `RENAME TABLE`
- เปลี่ยน Data Type แบบทำลายข้อมูลเดิม หรือเพิ่ม `NOT NULL` โดยไม่มี `DEFAULT` บนตารางที่มีข้อมูลอยู่แล้ว
- ลบ/เปลี่ยนชื่อ required field หรือเปลี่ยน semantics ของ REST/gRPC API หรือ Kafka/MQ Event schema

### 4.2 ตัวอย่าง 3-Phase Lifecycle (Expand-and-Contract)

สมมติต้องเปลี่ยนชื่อ/รูปแบบ column จาก `account_no` เป็น `account_ref_id`:

| Release | Phase | การเปลี่ยนแปลง Database | การเปลี่ยนแปลง Application | ความปลอดภัยเมื่อ Rollback |
| :--- | :--- | :--- | :--- | :--- |
| **Release N** (`1.4.0`) | **Expand** | เพิ่ม column `account_ref_id` (nullable) | Dual-write ทั้ง `account_no` และ `account_ref_id`; อ่านจาก `account_ref_id` (fallback `account_no`) | Rollback กลับ `1.3.0` ได้ 100% เพราะ `1.3.0` ยังใช้ `account_no` ได้ตามปกติ |
| **Release N+1** (`1.5.0`) | **Migrate & Switch** | รัน background backfill เติม `account_ref_id` ย้อนหลัง (batch/idempotent) | อ่านจาก `account_ref_id` เท่านั้น (ยังเขียนคู่กันหรือเขียนแค่ใหม่ตามจุดปลอดภัย) | Rollback กลับ `1.4.0` ได้ 100% |
| **Release N+2** (`1.6.0`) | **Contract** | Drop column `account_no` (เมื่อมั่นใจว่าไม่มี service/batch ใดใช้งานแล้ว) | ลบโค้ด fallback ของ `account_no` | จบวงจรอย่างสะอาด ไม่มี down-migration ที่เสี่ยงข้อมูลหาย |

### 4.3 มาตรฐานเพิ่มเติมสำหรับระบบการเงิน
- **Migration Tool:** ใช้ versioned migration (Flyway / Liquibase) และรันแยกจาก application startup container (เช่น PreSync Hook Job ใน GitOps) — ดูรายละเอียด **Branch Strategy, Naming, PreSync Job, DBA `update-sql` Review และการจัดการ DB Drift สำหรับ Liquibase** ใน [07-database-migration-liquibase.md](07-database-migration-liquibase.md)
- **Idempotency & Outbox Pattern:** ทุกธุรกรรมที่มีการเขียนข้าม service ต้องมี idempotency key และรองรับการ retry/reconcile เมื่อเกิด rollback กลางคัน
- **ห้ามใช้ Automated Down-Migration on Prod:** ใน Production ห้ามรันสคริปต์ `DROP` ย้อนกลับอัตโนมัติ เพราะอาจทำลายข้อมูลธุรกรรมที่เกิดขึ้นจริงระหว่างที่ `N` เปิดรับ traffic

---

## 5. P1 Emergency Hotfix Workflow (Fast-Track)

ใช้เฉพาะเมื่อเกิด **P1 / P0 Incident** ที่ไม่สามารถแก้ด้วยการ Rollback ไปยัง `N-1` ได้ (เช่น Zero-day security issue, บั๊กที่อยู่ใน `N-1` อยู่แล้ว หรือ data-integrity fix ที่ต้อง roll-forward)

```mermaid
sequenceDiagram
  autonumber
  actor SRE as SRE / Incident Commander
  actor Dev as Dev / Tech Lead
  participant App as App Repo
  participant CI as CI & Security Pipeline
  participant Stg as Staging (Prod-like)
  actor ECAB as Emergency CAB (ECAB)
  participant PGate as Registry Promotion Gate
  participant Prod as Production (GitOps)
  participant Rel as Active release/* (e.g. 1.5.0)

  SRE->>Dev: Open P1 Incident & Authorize Hotfix
  Dev->>App: Branch hotfix/1.3.1 from main (v1.3.0)
  Dev->>App: Minimal Fix + Regression Test (4-eyes PR)
  App->>CI: Build v1.3.1-hf.1 + Mandatory Security/SBOM/Sign
  CI->>Stg: Promote digest to Staging (Smoke + Targeted Regression)
  ECAB->>PGate: Approve Emergency Change Ticket (ECAB)
  PGate->>Prod: Copy exact digest -> prod-registry & Deploy Prod
  SRE->>SRE: Verify Prod Health & Reconciliation
  Dev->>App: Back-merge hotfix/1.3.1 -> main + Tag v1.3.1
  Dev->>Rel: Mandatory Back-merge main -> all active release/*
  Note over ECAB,SRE: Complete Post-Implementation Review (PIR) within 24-48h
```

### กติกาสำคัญของ P1 Hotfix
1. **Minimal Scope Only:** ห้ามแอบแฝง feature หรือ refactor อื่นที่ไม่เกี่ยวกับ P1 เข้ามาใน `hotfix/<x.y.z>`
2. **ห้ามข้าม Mandatory Gates:** แม้จะเป็น P1 ก็ **ห้ามข้าม** 4-eyes Code Review, SAST/SCA/Container Scan, SBOM, Image Signing และ **Staging Verification** (prod-like smoke + targeted regression)
3. **Mandatory Back-Propagation (ภายในวันเดียวกัน):**
   - Merge `hotfix/1.3.1` → `main` และติด signed tag `v1.3.1`
   - Merge `main` → ทุก active `release/*` (เช่น `release/1.4.0`, `release/1.5.0`) ทันที
   - หากมี `release/*` ที่ยังไม่ sync `main` ล่าสุด **`main`-ancestry gate** ใน CI จะบล็อกไม่ให้ release นั้นขึ้น Staging/Prod
4. **Post-Implementation Review (PIR):** บันทึก RCA, หลักฐานการทดสอบ, การอนุมัติย้อนหลัง และ action items เพื่อป้องกันการเกิดซ้ำภายใน **24–48 ชั่วโมง** (ต้องพร้อมให้ Auditor ตรวจสอบ)
