# 07 — Database Migration & Liquibase Branching Standard

[← กลับไปที่หน้าหลัก (README.md)](../README.md)

เอกสารนี้กำหนด **Branching Strategy**, **Naming & Immutable Changeset Policy**, **Build-Once Promotion Pattern**, **การจัดการ DB Drift** และ **Audit/DBA Gates** สำหรับ Database Migration โดยเฉพาะ **Liquibase** ในสถาบันการเงินที่ยังไม่มี Feature Flags

> **ความเชื่อมโยงกับมาตรฐานหลัก:** กฎนี้ต่อยอดจากหลัก **Expand-and-Contract** ใน [03-rollback-and-incident-recovery.md](03-rollback-and-incident-recovery.md) และ **Build-Once, Promote-Many** ใน [02-release-and-artifact-promotion.md](02-release-and-artifact-promotion.md)

---

## 1. เลือก Branch Strategy ตามสถาปัตยกรรม Database (2 รูปแบบ)

Database แตกต่างจาก Application Code เพราะมี **State (Stateful)** และ Liquibase ตรวจสอบประวัติแบบ **Append-Only + MD5 Checksum** ในตาราง `DATABASECHANGELOG` ดังนั้นการเลือก Branch Strategy จึงขึ้นอยู่กับความเป็นเจ้าของ Database:

| รูปแบบสถาปัตยกรรม DB | ที่เก็บ Liquibase Scripts | Branch Strategy ที่แนะนำ | รูปแบบการปล่อย (Release Flow) |
| :--- | :--- | :--- | :--- |
| **Pattern A: Database-per-Service** *(Microservice 1 ตัว = 1 DB/Schema)* | **Co-located ใน App Repo** (`db/changelog/`) | **Production-Aligned `main` + Selective `release/<x.y.z>`** *(ตาม Golden Path 1)* | Build Migration Image คู่กับ App Image ภายใต้ tag `vX.Y.Z-rc.N` เดียวกัน แล้วปล่อยผ่าน GitOps PreSync Job |
| **Pattern B: Shared / Legacy Core DB** *(หลาย Apps แชร์ DB ก้อนเดียวกัน)* | **แยก Dedicated DB Migration Repo** *(DBA / Data Platform เป็น Owner)* | **Forward-Only Linear (`feature/*` → `release/*` สั้นๆ → `main`) แบบ Schema-First** | ปล่อยเฉพาะ **Expand changes** ขึ้น Prod นำหน้า App เสมอ (Decoupled Schema Release) เพื่อไม่ให้หลาย App release ชนกัน |

> **ข้อกำหนดสำหรับ Golden Path 2 (Independent Multi-Service Monorepo):** หากแต่ละ service มี DB ของตนเองให้เก็บ `services/<service>/db/changelog/` ไว้ภายใต้ folder ของ service นั้น เพื่อให้ Path-Restriction PR Gate และ Affected-Path Ancestry Gate ทำงานได้ถูกต้อง (ดู [06-monorepo-paved-road.md](06-monorepo-paved-road.md))

### แผนภาพเลือก Branch Strategy สำหรับ Database

```mermaid
flowchart LR
  START["Database Architecture?"] --> Q1{"1 Service = 1 Dedicated DB/Schema?"}
  Q1 -->|"Yes (Pattern A)"| PA["Co-located in App Repo (release/x.y.z)"]
  Q1 -->|"No (Shared / Core DB - Pattern B)"| PB["Dedicated DB Repo (Schema-First Linear)"]
  PA --> IMG["Build-Once Migration Image (@sha256)"]
  PB --> IMG
  IMG --> PROMO["PreSync Job: SIT -> UAT -> Staging -> Prod"]
```

---

## 2. โครงสร้างไฟล์, Naming Convention และ Immutable Changesets

### 2.1 โครงสร้าง Directory แนะนำ

```text
db/
└── changelog/
    ├── db.changelog-master.yaml               # ใช้ explicit include เท่านั้น
    └── changesets/
        ├── 20261225-01-PAY1042-add-account-ref-id.yaml
        ├── 20261226-01-PAY1042-idx-account-ref-id.yaml
        └── 20261228-01-PAY1099-add-retry-count.yaml
```

### 2.2 กติกาการตั้งชื่อและลำดับ Execution
1. **Timestamp + Sequence + Ticket ID + Slug:** เช่น `YYYYMMDD-NN-<TICKET>-<slug>.yaml`
   - **ห้ามใช้เลขเรียงสั้นๆ เช่น `001.yaml`, `002.yaml`** เพราะจะเกิด conflict เมื่อหลาย `feature/*` พัฒนาพร้อมกัน
   - การฝัง `<TICKET>` ช่วยให้ระบุได้ทันทีว่า changeset ไหนเป็นของ feature ใดเมื่อต้อง **drop feature กลาง SIT/UAT**
2. **Explicit `include` ใน `db.changelog-master.yaml` (หลีกเลี่ยง `includeAll`):**
   - เพื่อให้ควบคุมลำดับ execution ได้ 100% และเห็น diff ชัดเจนเวลาทำ code review / DBA review / revert feature

```yaml
databaseChangeLog:
  - include:
      file: changesets/20261225-01-PAY1042-add-account-ref-id.yaml
      relativeToChangelogFile: true
  - include:
      file: changesets/20261226-01-PAY1042-idx-account-ref-id.yaml
      relativeToChangelogFile: true
```

### 2.3 Immutable Changesets (Forward-Only Rule)
- **ห้ามแก้ไขไฟล์ changeset ที่เคยรันบน SIT/UAT/Staging/Prod ไปแล้ว** เพราะ Liquibase จะตรวจ MD5 checksum ใน `DATABASECHANGELOG` และ error (`ValidationFailedException`)
- หากพบ bug หรือต้องปรับ column/index หลังรันไปแล้ว ให้ **เพิ่ม changeset ใหม่ต่อท้ายเสมอ** (ห้ามแก้ย้อนหลัง และห้ามใช้ `validCheckSum: ANY` ใน Production)
- ตัวอย่าง changeset มาตรฐาน (Expand phase):

```yaml
databaseChangeLog:
  - changeSet:
      id: 20261225-01-PAY1042-add-account-ref-id
      author: payment-team
      comment: "Expand phase: add nullable account_ref_id for PAY-1042"
      preConditions:
        - onFail: MARK_RAN
        - not:
            - columnExists:
                tableName: transfers
                columnName: account_ref_id
      changes:
        - addColumn:
            tableName: transfers
            columns:
              - column:
                  name: account_ref_id
                  type: VARCHAR(64)
                  constraints:
                    nullable: true
```

---

## 3. Build-Once, Promote-Many สำหรับ Liquibase

### 3.1 Immutable Migration Container Image
เพื่อให้การเปลี่ยน schema มีระดับ Auditability และ Integrity เท่าเทียมกับ Application:
1. บรรจุ **Liquibase CLI + JDBC Driver + `db/changelog/`** เป็น **Immutable Migration Image** คู่กับ App Image:
   - App Image: `<registry>/<service>:vX.Y.Z-rc.N@sha256:<app-digest>`
   - Migration Image: `<registry>/<service>-db-migrate:vX.Y.Z-rc.N@sha256:<db-digest>`
2. ผ่าน **Security Scan, SBOM, Cosign Signing และ Registry Promotion Gate** เดียวกัน (ห้าม Dev หรือ DBA รัน `liquibase update` จากเครื่อง laptop เข้า Staging/Prod ตรงๆ)
3. **Least-Privilege DB Roles (SoD):**
   - `db_migrator_role`: มีสิทธิ์ DDL (`CREATE`, `ALTER`, `INDEX`) **ผูกกับ PreSync Job เท่านั้น**
   - `db_app_role`: มีสิทธิ์ DML เท่านั้น (`SELECT`, `INSERT`, `UPDATE`, `DELETE`) — **App container ห้ามมีสิทธิ์ DDL โดยเด็ดขาด**

### 3.2 ตัวอย่าง Kubernetes / ArgoCD PreSync Hook Job

```yaml
apiVersion: batch/v1
kind: Job
metadata:
  name: payment-transfer-db-migrate
  annotations:
    argocd.argoproj.io/hook: PreSync
    argocd.argoproj.io/hook-delete-policy: BeforeHookCreation
    argocd.argoproj.io/sync-wave: "-1"
spec:
  backoffLimit: 0
  activeDeadlineSeconds: 600
  template:
    spec:
      restartPolicy: Never
      containers:
        - name: liquibase
          image: prod-registry.internal/payment-transfer-db-migrate@sha256:<verified-db-digest>
          args:
            - "--changelog-file=db/changelog/db.changelog-master.yaml"
            - "--log-level=info"
            - "update"
          env:
            - name: LIQUIBASE_COMMAND_URL
              valueFrom:
                configMapKeyRef:
                  name: payment-transfer-db-config
                  key: jdbc-url
            - name: LIQUIBASE_COMMAND_USERNAME
              valueFrom:
                secretKeyRef:
                  name: payment-transfer-db-migrator-secret
                  key: username
            - name: LIQUIBASE_COMMAND_PASSWORD
              valueFrom:
                secretKeyRef:
                  name: payment-transfer-db-migrator-secret
                  key: password
```

*(ใช้ `backoffLimit: 0` เพื่อป้องกัน retry ซ้อนอัตโนมัติหาก DDL ล้มเหลวกลางคัน และให้ ArgoCD หยุด Sync ไม่ปล่อย App version ใหม่จนกว่า migration จะผ่าน 100%)*

---

## 4. การจัดการ DB Drift ตอน Mid-Cycle Feature Drop & Overlapping Releases

**ปัญหาที่พบบ่อย:** Feature C มี DB changeset และถูก deploy ขึ้น SIT/UAT ไปแล้ว ต่อมา Business สั่ง **drop Feature C** (`v1.4.0-rc.2` ไม่มีไฟล์ changeset ของ C แล้ว) แต่ในฐานข้อมูล SIT/UAT **schema ของ C และแถวใน `DATABASECHANGELOG` ยังคงค้างอยู่**

| Environment | มาตรการจัดการ DB Drift & Overlapping Releases |
| :--- | :--- |
| **DEV** | ใช้ **Ephemeral DB / Containerized DB** ต่อ feature PR (สร้างใหม่จาก baseline และลบทิ้งเมื่อปิด PR) |
| **SIT / UAT** | **ทางเลือกหลัก (แนะนำ):** ใช้ **Snapshot Restore / Thin-Clone DB** จาก Prod-masked baseline ทุกครั้งที่มีการ drop feature ที่มี DB change และแยก DB schema/instance slot เมื่อมี Concurrent Releases (`Release N` vs `Release N+1`) |
| **Staging** | **บังคับสะอาดเสมอ:** Refresh จาก Prod-masked snapshot เป็นรอบๆ และรันเฉพาะ RC ที่ผ่าน UAT แล้ว เพื่อวัดระยะเวลา migration จริง, table lock และ query execution plan ใกล้เคียง Production |
| **Production** | ไม่เคยมี unreleased changeset หลุดเข้ามา เพราะรับเฉพาะ Migration Image digest ของ RC ที่ผ่าน Staging + CAB แล้วเท่านั้น |

---

## 5. Automated SQL Policy Checks, `update-sql` Dry-Run & DBA/CAB Audit Gates

### 5.1 Automated CI Policy Checks
ก่อน build `vX.Y.Z-rc.N` ให้ CI ตรวจสอบไฟล์ changeset และ SQL ที่ generate อัตโนมัติ:
- **ห้าม Breaking DDL ใน 1 Release:** บล็อก `DROP TABLE`, `DROP COLUMN`, `RENAME COLUMN/TABLE`, `TRUNCATE`, และ `ALTER ... SET NOT NULL` ที่ไม่มี `DEFAULT` (ยกเว้น PR ใน **Contract phase** ที่มี Exception/CR อนุมัติแยก)
- **Lock-Safety Check:** บังคับใช้ online/concurrent DDL (เช่น `CREATE INDEX CONCURRENTLY` ใน PostgreSQL หรือ online DDL option ของ DB engine นั้นๆ) และกำหนด `lock_timeout` / `statement_timeout`
- **Checksum / Immutability Check:** เปรียบเทียบ git diff กับ `main` เพื่อปฏิเสธการแก้ไขไฟล์ changeset เดิมที่มีอยู่แล้วบน `main`

### 5.2 `liquibase update-sql` Dry-Run & Rollback Policy
- ให้ CI / Staging รัน **`liquibase update-sql`** เพื่อสร้าง **Exact SQL Execution Plan** และแนบเป็นหลักฐานใน **Change Ticket (CR)** สำหรับให้ **DBA ทำ 4-eyes Review** และ **CAB Audit** ก่อนอนุมัติขึ้น Production
- **Production Rollback Policy:** **ห้ามรัน `liquibase rollback` อัตโนมัติบน Production** เนื่องจากเสี่ยงทำลายข้อมูลธุรกรรมที่เกิดขึ้นหลังเปิดรับ traffic ให้ยึด **Expand-and-Contract** ([03-rollback-and-incident-recovery.md](03-rollback-and-incident-recovery.md)) เพื่อ Rollback เฉพาะ App Image กลับ `N-1` อย่างปลอดภัย
  - อนุญาตให้ใช้ `liquibase rollback` เฉพาะ **(1) ทดสอบใน Non-Prod/DEV** หรือ **(2) กรณี pre-traffic failure ตาม Runbook ที่มี DBA อนุมัติเท่านั้น**
- **Post-Bake Rollback Continuity:** หากต้อง rollback หลัง merge `release/*` เข้า `main` แล้ว (`git revert -m 1`) ให้ **revert เฉพาะ Application Code และคงไฟล์ Expand changesets (`db/changelog/`) ไว้บน `main`** เพื่อไม่ให้ประวัติ `main` ขัดกับแถวใน `DATABASECHANGELOG` และ schema จริงบน Production (ดู **Post-Bake Rollback Playbook** ใน [03-rollback-and-incident-recovery.md](03-rollback-and-incident-recovery.md))

### 5.3 End-to-End Liquibase Release & Audit Sequence

```mermaid
sequenceDiagram
  autonumber
  actor Dev as Dev / Tech Lead
  participant App as App Repo / DB Repo
  participant CI as CI & SQL Policy Gate
  participant Reg as Registries (NP -> Prod)
  actor DBA as DBA / CAB
  participant Argo as GitOps PreSync Job
  participant DB as Target DB (DATABASECHANGELOG)

  Dev->>App: PR add timestamped immutable changeset (Expand)
  App->>CI: Trigger build vX.Y.Z-rc.1 + SQL Lint (Block Breaking DDL)
  CI->>CI: Generate liquibase update-sql dry-run + Scan/SBOM/Sign
  CI->>Reg: Push immutable db-migrate image@sha256
  Reg->>Argo: Promote digest -> SIT -> UAT -> Staging (PreSync)
  Argo->>DB: Apply changeset using db_migrator_role
  CI->>DBA: Attach update-sql + Staging duration/lock metrics to CR
  DBA->>Reg: Approve 4-eyes Review + CAB CR -> Copy digest to Prod Registry
  Reg->>Argo: Deploy Prod PreSync (db-migrate@sha256) before App Pod
  Argo->>DB: Update schema & record checksum in DATABASECHANGELOG
  Note over Argo,DB: If App fails post-deploy, rollback App image only (Expand-Contract safe)
```
