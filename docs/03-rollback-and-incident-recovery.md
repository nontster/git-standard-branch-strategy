# 03 — Rollback & Incident Recovery Playbook

[← กลับไปที่หน้าหลัก (README.md)](../README.md)

เอกสารนี้กำหนดกลยุทธ์การลดผลกระทบเมื่อ deploy ขึ้น Production (Progressive Delivery), เกณฑ์ตัดสินใจ **Rollback vs Roll-Forward**, Playbook การทำ **Artifact-First Rollback (In-Bake)**, **Post-Bake Rollback**, มาตรฐาน **Expand-and-Contract** สำหรับ Database/API และขั้นตอน **P1 Emergency Hotfix**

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

## 3. Standard Artifact-First Rollback Playbook (In-Bake Window)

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

## 4. Post-Bake Rollback Playbook (กรณีพังหลัง Finalize เข้า `main` แล้ว)

**Post-Bake Rollback** คือการย้อนกลับเวอร์ชันบน Production **หลังจากที่ผ่านช่วง Bake/Soak Window และได้ merge `release/x.y.z → main` + ติด Signed Tag `vX.Y.Z` ไปเรียบร้อยแล้ว** (เช่น พบบั๊กในวันที่ 3–5 หลังปล่อย, ตอนรัน End-of-Month batch, ช่วง load สูง หรือหลัง T+2 financial reconciliation กับคู่สัญญา)

| ประเด็น | In-Bake Rollback *(ยังไม่ merge เข้า `main`)* | Post-Bake Rollback *(merge `release/1.4.0 → main` ไปแล้ว)* |
| :--- | :--- | :--- |
| **สถานะของ `main`** | ยังอยู่ที่ `v1.3.0` ตรงกับ Prod อัตโนมัติ | `main` ล้ำหน้าไปที่ `v1.4.0` แล้ว — ถ้าถอยแค่ Prod จะทำให้ **`main ≠ Prod`** |
| **Git Tag & History** | ยังไม่มี tag `v1.4.0` บน `main` | มี Signed Tag `v1.4.0` แล้ว **ห้ามลบ/ย้าย tag หรือ `git reset` / force-push `main`** |
| **ข้อมูลธุรกรรมสะสม** | น้อย (ไม่กี่นาที–ชั่วโมง) | สะสมมาหลายวันแล้ว ต้องตรวจว่า `v1.3.0` อ่าน/ประมวลผลข้อมูลที่ `v1.4.0` เขียนไว้ได้จริง |
| **ผลกระทบต่อทีมอื่น** | ไม่มีใครดึงโค้ด `v1.4.0` จาก `main` ไปใช้ | `release/1.5.0` หรือ `feature/*` อื่นอาจ sync `v1.4.0` จาก `main` เข้าไปแล้ว |

### 4.1 Decision Gate (3 เงื่อนไขบังคับก่อนทำ Post-Bake Rollback)

ยิ่งเลย Bake Window ไปนาน **Roll-Forward (P1 Hotfix `v1.4.1`)** มักปลอดภัยกว่า จะอนุญาตให้ทำ Post-Bake Rollback ได้เฉพาะเมื่อ **ผ่านครบทั้ง 3 ข้อนี้**:

1. **Artifact `N-1` (`v1.3.0`) ยังปลอดภัย:** immutable digest เดิมยังอยู่ใน `prod-registry` และไม่มี Zero-day CVE ร้ายแรงที่เพิ่งถูกอุดไปใน `v1.4.0`
2. **State / Data Compatibility 100%:** DB schema ของ `v1.4.0` เป็น **Expand-only** (ยังไม่เข้า Contract phase) และข้อมูลที่ `v1.4.0` เขียนลง DB/Queue/Cache ตลอดหลายวันที่ผ่านมาถูก dual-write ให้ `v1.3.0` อ่านต่อได้โดยไม่พัง
3. **Client / Downstream ไม่ติด Contract ใหม่:** ไม่มี Mobile App, Service อื่น หรือ Partner ที่เปลี่ยนไปพึ่งพา API/Event contract ใหม่ของ `v1.4.0` แล้ว

*(หากไม่ผ่านข้อใดข้อหนึ่ง → **ห้าม Rollback** ให้ใช้ **P1 Emergency Hotfix Roll-Forward** ตามหัวข้อ 6 แทน)*

```mermaid
flowchart TD
  INC["Defect Found After Bake (v1.4.0 on main)"] --> GATE{"Pass 3 Compatibility Gates?"}
  GATE -->|"No"| RF["Use P1 Hotfix Roll-Forward (v1.4.1)"]
  GATE -->|"Yes"| P1["Phase 1: GitOps Prod Revert to v1.3.0 Digest (3-5 min)"]
  P1 --> P2["Phase 2: Quarantine v1.4.0 + Lock New Releases"]
  P2 --> P3["Phase 3: Revert Merge Commit on main (Keep Expand DB Scripts)"]
  P3 --> P4["Phase 4: Sync Active release/* + Handle Revert-of-Revert"]
  P4 --> P5["Phase 5: Reconcile Data + PIR & Audit Evidence"]
```

### 4.2 ขั้นตอนดำเนินการ 5 Phases

#### Phase 1: Immediate Artifact-First Rollback (เป้าหมาย 3–5 นาที)
- **ห้ามรอแก้ `main` ก่อนค่อยกู้ Production** — เปิด Emergency Revert PR บน **GitOps Repo** (`/envs/prod`) ชี้กลับไปที่ `prod-registry/...@sha256:<v1.3.0-digest>` ตัวเดิม (**ห้าม rebuild**)
- SRE Prod Operator อนุมัติตาม Incident/ECAB Ticket → GitOps sync Prod กลับสู่ `v1.3.0` และอัปเดต read-only ref `prod-live` กลับไปชี้ commit ของ `v1.3.0`
- **ห้ามรัน `liquibase rollback` อัตโนมัติบน Production** ([07-database-migration-liquibase.md](07-database-migration-liquibase.md))
- ตรวจ Health Check, DLQ และทำ **Financial Reconciliation** สำหรับธุรกรรมที่เกิดขึ้นช่วงที่ `v1.4.0` ทำงาน

#### Phase 2: Artifact Quarantine & Release Lock
- เปลี่ยนสถานะ metadata ของ `v1.4.0` / `v1.4.0-rc.N` ใน Registry เป็น **`ROLLED_BACK` / `BLOCKED`** เพื่อกันใครเผลอนำกลับมา deploy ซ้ำ
- คง **`Prod-vs-main Reconciliation Lock`** ([08-platform-automation-and-ai-guardrails.md](08-platform-automation-and-ai-guardrails.md)) ให้บล็อกการตัด `release/*` ใหม่และการ promote รอบถัดไปไว้ชั่วคราวจนกว่า `main` จะกลับมาตรงกับ Production

#### Phase 3: Re-Align `main` โดยไม่ทำลาย Git History (ห้าม `git reset` / Force-Push)
- **แนวทางหลัก (แนะนำ): Revert `--no-ff` Merge Commit บน `main`**
  ```bash
  # 1. แตก branch จาก main (ห้าม push ตรงเข้า main)
  git checkout -b rollback/revert-1.4.0 origin/main

  # 2. Revert merge commit ของ v1.4.0 (-m 1 ยึดฝั่ง parent 1 ซึ่งเป็น main เดิมก่อน merge)
  git revert -m 1 --no-commit <merge-commit-sha-of-v1.4.0>

  # 3. คืนไฟล์ Liquibase Expand changesets ที่รันขึ้น Prod ไปแล้วกลับมา (ดู Phase 4)
  git checkout origin/main -- db/changelog/

  # 4. Commit, Push และเปิด PR เข้า main (แนบ Incident/ECAB Ticket + 4-eyes review)
  git commit -m "revert(INC-9921): post-bake rollback v1.4.0 app code to v1.3.0"
  git push origin rollback/revert-1.4.0
  ```
  - **ไม่ลบ Signed Tag `v1.4.0`** (เก็บไว้เป็นหลักฐาน Audit ว่าเคยขึ้น Production จริง)
  - ติด Signed Tag ใหม่บน revert commit เช่น **`v1.4.1-rollback`** ผูก metadata กับ `image@sha256:<v1.3.0-digest>` ที่รันจริงบน Production (ไม่ต้อง rebuild image)
  - ตรวจสอบ **`git diff v1.3.0 main -- ':!db/changelog/'`** ต้องเป็น **0 diff** เพื่อให้มั่นใจว่า App code บน `main` ตรงกับ `v1.3.0` 100%
- **ข้อยกเว้น (Short-Window Roll-Forward):** หากมั่นใจว่าจะออก P1 Hotfix `v1.4.1` ขึ้น Production แทนได้ภายใน **≤ 24 ชม.** อาจคง `Prod-vs-main Lock` ไว้ชั่วคราวโดยยังไม่ revert `main` — แต่ **หากเกิน SLA ต้องบังคับกลับมาทำ `git revert -m 1` ทันที**

#### Phase 4: Liquibase Continuity & กับดัก "Revert-of-Revert" ของ Git
1. **คงไฟล์ Expand Liquibase Changesets ไว้บน `main`:** ใน Prod DB มีแถวใน `DATABASECHANGELOG` และ schema ของ `v1.4.0` อยู่แล้ว **ห้ามลบแถวใน `DATABASECHANGELOG` และห้ามแก้ไขไฟล์ changeset เดิม** ให้ revert เฉพาะ App code และเก็บ `db/changelog/` ไว้ เพื่อให้ `main` สะท้อนโครงสร้าง DB จริง (จำเป็นต่อการสร้าง Ephemeral DB และ DR rebuild) — หากภายหลังยกเลิกฟีเจอร์ถาวร ค่อยออก **Contract phase changeset** ใหม่ต่อท้าย
2. **Active `release/*` Back-Propagation:** เมื่อ `main` มี revert commit ใหม่ **`main`-ancestry gate** จะบังคับให้ active `release/1.5.0` sync `main` เข้ามา → โค้ดที่มีปัญหาของ `v1.4.0` จะถูกถอดออกอัตโนมัติ
3. **การนำ `v1.4.0` (ที่แก้บั๊กแล้ว) กลับขึ้น Prod ภายหลัง:**
   - **ห้าม merge branch `release/1.4.0` เดิมเข้า `main` ตรงๆ** เพราะ Git จะเห็นว่า commit เดิมถูก merge ไปแล้วและ revert commit ใหม่กว่า ทำให้โค้ดของ `v1.4.0` หายหมด
   - **วิธีที่ถูกต้อง:** แตก `release/1.4.2` จาก `main` ล่าสุด → รัน **`git revert <revert-commit-sha>`** (*Revert-of-Revert*) → merge `bugfix/*` ที่แก้ต้นเหตุ → build `v1.4.2-rc.1` และผ่าน `SIT → UAT → Staging → CAB → Prod` เต็มรอบ

#### Phase 5: Audit Evidence & Post-Implementation Review (ภายใน 24–48 ชม.)
แนบหลักฐานเพิ่มเติมลงใน Audit Evidence Package ([04-governance-and-compliance-gates.md](04-governance-and-compliance-gates.md)):
- GitOps Prod Revert PR (`v1.4.0 → v1.3.0` digest), `main` Revert PR (`git revert -m 1`) และผลตรวจ `git diff v1.3.0 main -- ':!db/changelog/'`
- Financial Reconciliation Report ยืนยันความถูกต้องของยอดธุรกรรมช่วงที่ `v1.4.0` ทำงาน
- RCA อธิบายว่าทำไม defect ถึงหลุดรอด Staging และ Bake Window พร้อม Action Items (เช่น ปรับระยะเวลา Bake Window หรือเพิ่ม EOM/batch test case ใน Staging)

---

## 5. Database & API Backward-Compatibility Standard (Expand-and-Contract)

การ Rollback ระดับ Artifact จะใช้งานได้จริง **ก็ต่อเมื่อ Application รุ่น `N-1` และ `N` สามารถทำงานกับ Database Schema และ API/Event เดียวกันได้พร้อมกัน**

### 5.1 ข้อห้ามเด็ดขาดใน 1 Release
ห้ามทำ breaking schema change ต่อไปนี้ภายใน release เดียวกับ code ที่เปลี่ยนการใช้งาน:
- `DROP TABLE`, `DROP COLUMN`
- `RENAME COLUMN`, `RENAME TABLE`
- เปลี่ยน Data Type แบบทำลายข้อมูลเดิม หรือเพิ่ม `NOT NULL` โดยไม่มี `DEFAULT` บนตารางที่มีข้อมูลอยู่แล้ว
- ลบ/เปลี่ยนชื่อ required field หรือเปลี่ยน semantics ของ REST/gRPC API หรือ Kafka/MQ Event schema

### 5.2 ตัวอย่าง 3-Phase Lifecycle (Expand-and-Contract)

สมมติต้องเปลี่ยนชื่อ/รูปแบบ column จาก `account_no` เป็น `account_ref_id`:

| Release | Phase | การเปลี่ยนแปลง Database | การเปลี่ยนแปลง Application | ความปลอดภัยเมื่อ Rollback |
| :--- | :--- | :--- | :--- | :--- |
| **Release N** (`1.4.0`) | **Expand** | เพิ่ม column `account_ref_id` (nullable) | Dual-write ทั้ง `account_no` และ `account_ref_id`; อ่านจาก `account_ref_id` (fallback `account_no`) | Rollback กลับ `1.3.0` ได้ 100% เพราะ `1.3.0` ยังใช้ `account_no` ได้ตามปกติ |
| **Release N+1** (`1.5.0`) | **Migrate & Switch** | รัน background backfill เติม `account_ref_id` ย้อนหลัง (batch/idempotent) | อ่านจาก `account_ref_id` เท่านั้น (ยังเขียนคู่กันหรือเขียนแค่ใหม่ตามจุดปลอดภัย) | Rollback กลับ `1.4.0` ได้ 100% |
| **Release N+2** (`1.6.0`) | **Contract** | Drop column `account_no` (เมื่อมั่นใจว่าไม่มี service/batch ใดใช้งานแล้ว) | ลบโค้ด fallback ของ `account_no` | จบวงจรอย่างสะอาด ไม่มี down-migration ที่เสี่ยงข้อมูลหาย |

### 5.3 มาตรฐานเพิ่มเติมสำหรับระบบการเงิน
- **Migration Tool:** ใช้ versioned migration (Flyway / Liquibase) และรันแยกจาก application startup container (เช่น PreSync Hook Job ใน GitOps) — ดูรายละเอียด **Branch Strategy, Naming, PreSync Job, DBA `update-sql` Review และการจัดการ DB Drift สำหรับ Liquibase** ใน [07-database-migration-liquibase.md](07-database-migration-liquibase.md)
- **Idempotency & Outbox Pattern:** ทุกธุรกรรมที่มีการเขียนข้าม service ต้องมี idempotency key และรองรับการ retry/reconcile เมื่อเกิด rollback กลางคัน
- **ห้ามใช้ Automated Down-Migration on Prod:** ใน Production ห้ามรันสคริปต์ `DROP` ย้อนกลับอัตโนมัติ เพราะอาจทำลายข้อมูลธุรกรรมที่เกิดขึ้นจริงระหว่างที่ `N` เปิดรับ traffic

---

## 6. P1 Emergency Hotfix Workflow (Fast-Track)

ใช้เฉพาะเมื่อเกิด **P1 / P0 Incident** ที่ไม่สามารถแก้ด้วยการ Rollback ไปยัง `N-1` ได้ (เช่น Zero-day security issue, บั๊กที่อยู่ใน `N-1` อยู่แล้ว หรือ data-integrity fix ที่ต้อง roll-forward)

### 6.1 Decision Flow เมื่อเกิด P1 ระหว่าง Rollout หรือ Bake Window

เพื่อป้องกัน **unauthorized functional rollback** (เช่น Prod กำลัง bake `v1.4.0` แต่ทีมแตก hotfix จาก `main` ที่ยังอยู่ที่ `v1.3.0` ทำให้ฟีเจอร์ของ `1.4.0` หายจาก Prod) ให้ประเมินตามลำดับ 3 ข้อนี้ก่อนเสมอ:

1. **อยู่ระหว่าง Canary / Progressive Rollout (ยังไม่ถึง 100%):** สั่ง **abort rollout** ตามหัวข้อ 1 และ 3 ก่อนเสมอ *(เนื่องจาก `prod-live` จะถูกอัปเดตเมื่อ rollout Healthy 100% เท่านั้น ตาม [09-two-repo-workflows-and-cicd-pipelines.md](09-two-repo-workflows-and-cicd-pipelines.md))* แล้วจึงประเมินข้อ 2 หรือข้อ 3
2. **อยู่ใน Bake Window (traffic 100%) และ P1 เกิดจาก release ที่กำลัง bake:** ใช้ **In-Bake Rollback** (หัวข้อ 3) ก่อนเสมอ — **ไม่ใช่ hotfix**
3. **อยู่ใน Bake Window และ P1 *ไม่เกี่ยวกับ* release ที่กำลัง bake** *(หรือไม่อยู่ใน Bake Window โดย `prod-live == origin/main`)*:
   - แตก `hotfix/<x.y.(z+1)>` จาก **`prod-live`** (commit ที่รันบน Production จริง) — เมื่อไม่อยู่ใน Bake Window `prod-live == origin/main` ผลลัพธ์เท่ากับกติกาเดิม; เมื่อกำลัง bake `v1.4.0` ให้แตก `hotfix/1.4.1` จาก commit ของ `release/1.4.0`
   - **กรณีอยู่ใน Bake Window:** Back-merge ไปที่ **`release/1.4.0` (release ที่กำลัง bake) ไม่ใช่ `main`** — เพราะการ merge เข้า `main` ตอนนี้จะดึงโค้ด `1.4.0` ที่ยังไม่ผ่าน bake เข้า `main` ก่อนเวลา จากนั้น **Post-Deployment Finalization** จะนำทั้ง `1.4.0` และ `1.4.1` เข้า `main` พร้อมกัน แล้ว `main`-ancestry gate จะพาไปยัง active `release/*` อื่น
   - **Bake Timer Policy *(Design Decision — Default)*:** ให้ **เริ่มนับ Bake Window ใหม่ (Reset Bake Timer)** สำหรับ commit ของ hotfix เพราะ `prod-live` เปลี่ยนเป็น artifact ใหม่ *(ให้ Release Process Owner / SRE Lead ยืนยันนโยบายนี้ก่อนบังคับใช้จริง)*

```mermaid
flowchart TD
  P1["P1/P0 Incident Detected on Production"] --> CAN{"Canary / Rollout < 100%?"}
  CAN -->|"Yes"| ABT["Abort Rollout First (Section 1 & 3; prod-live unchanged)"]
  ABT --> BAK
  CAN -->|"No (100% Traffic)"| BAK{"In Active Bake Window? (prod-live != main)"}
  BAK -->|"No (prod-live == main)"| HF_N["Branch hotfix/x.y.z+1 from prod-live (= main)"]
  HF_N --> PR_N["Build + Security/SBOM/SLSA + Staging + ECAB + Prod Descendant Gate"]
  PR_N --> BM_N["Deploy Prod -> Update prod-live -> Back-merge main + Tag + Sync active release/*"]
  BAK -->|"Yes (Baking release/x.y.z)"| CAUSE{"Caused by Baking Release?"}
  CAUSE -->|"Yes"| RB["Execute In-Bake Rollback (Section 3, Not Hotfix)"]
  CAUSE -->|"No (Unrelated P1)"| HF_B["Branch hotfix/x.y.z+1 from prod-live (baking release commit)"]
  HF_B --> PR_B["Build + Security/SBOM/SLSA + Staging + ECAB + Prod Descendant Gate"]
  PR_B --> BM_B["Deploy Prod -> Update prod-live & Reset Bake Timer -> Back-merge baking release/* (NOT main)"]
  BM_B --> FIN["Post-Bake Finalization Merges Release + Hotfix into main & Syncs active release/*"]
```

### 6.2 Sequence Diagram: กรณีปกติ (ไม่อยู่ใน Bake Window: `prod-live == main`)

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
  Dev->>App: Branch hotfix/1.3.1 from prod-live (= main / v1.3.0)
  Dev->>App: Minimal Fix + Regression Test (4-eyes PR)
  App->>CI: Build v1.3.1-hf.1 + Mandatory Security/SBOM/SLSA/Sign
  CI->>Stg: Promote digest to Staging (Smoke + Targeted Regression)
  ECAB->>PGate: Approve Emergency Change Ticket (ECAB)
  PGate->>PGate: Verify Sig/SBOM/CVE/ECAB + Prod Descendant Gate (SLSA vs prod-live)
  PGate->>Prod: Copy exact digest -> prod-registry & Deploy Prod
  SRE->>SRE: Verify Prod Health & Reconciliation
  Prod->>App: Update read-only ref prod-live (when 100% Healthy)
  Dev->>App: Back-merge hotfix/1.3.1 -> main + Tag v1.3.1
  Dev->>Rel: Mandatory Back-merge main -> all active release/*
  Note over ECAB,SRE: Complete Post-Implementation Review (PIR) within 24-48h
```

### 6.3 Sequence Diagram: กรณีอยู่ใน Bake Window (`prod-live != main`)

ตัวอย่าง: Production กำลัง bake `release/1.4.0` (`prod-live` ชี้ commit ของ `1.4.0`) ขณะที่ `main` ยังอยู่ที่ `v1.3.0` และเกิด P1 ที่ไม่เกี่ยวกับ `1.4.0`:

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
  participant Bake as Baking release/1.4.0
  participant Rel as Other active release/* (e.g. 1.5.0)

  SRE->>Dev: P1 unrelated to 1.4.0 (Not In-Bake Rollback)
  Dev->>App: Branch hotfix/1.4.1 from prod-live (release/1.4.0 commit)
  Dev->>App: Minimal Fix + Regression Test (4-eyes PR)
  App->>CI: Build v1.4.1-hf.1 + Mandatory Security/SBOM/SLSA/Sign
  CI->>Stg: Promote digest to Staging (Smoke + Targeted Regression)
  ECAB->>PGate: Approve Emergency Change Ticket (ECAB)
  PGate->>PGate: Verify Sig/SBOM/CVE/ECAB + Prod Descendant Gate (SLSA vs prod-live)
  PGate->>Prod: Copy exact digest -> prod-registry & Deploy Prod (1.4.0 kept intact)
  SRE->>SRE: Verify Prod Health & Reconciliation
  Prod->>App: Update prod-live -> 1.4.1 commit & Reset Bake Timer
  Dev->>Bake: Back-merge hotfix/1.4.1 -> release/1.4.0 (NOT main)
  Note over Bake,App: After Bake passes -> Finalization merges 1.4.0 + 1.4.1 into main together
  App->>Rel: main-ancestry sync brings 1.4.0 + 1.4.1 into active release/*
  Note over ECAB,SRE: Complete Post-Implementation Review (PIR) within 24-48h
```

### 6.4 กติกาสำคัญของ P1 Hotfix
1. **Mandatory Base = `prod-live`:** `hotfix/*` **ต้องแตกจาก `prod-live`** (commit ที่รันบน Production จริง) เสมอ — เมื่อไม่อยู่ใน Bake Window `prod-live == origin/main` ผลลัพธ์เท่ากับกติกาเดิม *(สำหรับ Golden Path 2 Monorepo ใช้ `<service>/prod-live` ตาม [06-monorepo-paved-road.md](06-monorepo-paved-road.md))*
2. **Minimal Scope Only:** ห้ามแอบแฝง feature หรือ refactor อื่นที่ไม่เกี่ยวกับ P1 เข้ามาใน `hotfix/<x.y.z>`
3. **ห้ามข้าม Mandatory Gates:** แม้จะเป็น P1 ก็ **ห้ามข้าม** 4-eyes Code Review, SAST/SCA/Container Scan, SBOM, Image Signing, SLSA Provenance, **Prod Descendant Gate** ([04-governance-and-compliance-gates.md](04-governance-and-compliance-gates.md)) และ **Staging Verification** (prod-like smoke + targeted regression)
4. **Mandatory Back-Propagation (ภายในวันเดียวกัน):**
   - **กรณีไม่อยู่ใน Bake Window (`prod-live == main`):**
     - Merge `hotfix/1.3.1` → `main` และติด signed tag `v1.3.1`
     - Merge `main` → ทุก active `release/*` (เช่น `release/1.4.0`, `release/1.5.0`) ทันที
     - หากมี `release/*` ที่ยังไม่ sync `main` ล่าสุด **`main`-ancestry gate** ใน CI จะบล็อกไม่ให้ release นั้นขึ้น Staging/Prod
   - **กรณีอยู่ใน Bake Window (`prod-live != main`):**
     - Merge `hotfix/1.4.1` → **`release/1.4.0` (release ที่กำลัง bake) ไม่ใช่ `main`** และ **Reset Bake Timer** สำหรับ commit ของ hotfix
     - เมื่อ Bake Window ผ่าน → Post-Deployment Finalization นำทั้ง `1.4.0` และ `1.4.1` เข้า `main` พร้อมกัน แล้ว `main`-ancestry gate จะบังคับให้ active `release/*` อื่น sync ตามปกติ *(ระหว่างที่ยังไม่เข้า `main`, **Prod Descendant Gate** จะบล็อก active `release/*` อื่นไม่ให้เผลอ promote ทับ `1.4.1` บน Production)*
5. **Post-Implementation Review (PIR):** บันทึก RCA, หลักฐานการทดสอบ, การอนุมัติย้อนหลัง และ action items เพื่อป้องกันการเกิดซ้ำภายใน **24–48 ชั่วโมง** (ต้องพร้อมให้ Auditor ตรวจสอบ)
