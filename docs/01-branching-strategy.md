# 01 — Branching Strategy

[← กลับไปที่หน้าหลัก (README.md)](../README.md)

เอกสารนี้กำหนดโครงสร้าง Branch, กติกาการ merge, การคัดเลือก feature เข้า release, การถอด feature กลางคัน และการจัดการ release ที่ทำงานซ้อนกันหลายรอบ ภายใต้ข้อจำกัดว่า **ยังไม่มี Feature Flags**

---

## 1. เหตุผลเชิงสถาปัตยกรรม: ทำไมต้อง Production-Aligned `main` + Selective Release Branch

ในบริบทที่ (1) พัฒนาหลาย feature พร้อมกัน, (2) ไม่ใช่ทุก feature จะถูก release และอาจถูก drop กลาง SIT/UAT, และ (3) ไม่มี Feature Flags โมเดลทั่วไปจะเกิดปัญหาเชิงโครงสร้างดังนี้:

| เกณฑ์เปรียบเทียบ | Classic GitFlow (`develop` + `release/*`) | GitLab Flow (Environment Branches Variant: `main` → `pre-prod` → `prod`) | Trunk-Based (`main` + `release/*`) | **Production-Aligned `main` + Selective `release/*` (มาตรฐานนี้)** |
| :--- | :--- | :--- | :--- | :--- |
| ไม่ต้องใช้ Feature Flags | พอทำได้ แต่ต้อง cherry-pick/revert จาก `develop` | **เสี่ยงสูง** ทุกคน merge `feature/*` เข้า `main` แล้วไหลลง downstream พร้อมกัน คัดเลือกปล่อยเฉพาะบาง feature ได้ยากหากไม่มี Feature Flags | **เสี่ยงสูง** โค้ดที่ยังไม่พร้อมปนอยู่ใน `main` | **เหมาะสมที่สุด** เลือกเฉพาะ feature ที่พร้อมเข้า `release/*` |
| ถอด feature กลาง SIT/UAT | ยุ่งยาก เสี่ยง conflict และโค้ดหลงเหลือใน `develop` | **ยากและเสี่ยง** เมื่อหลาย feature รวมอยู่ใน `main` แล้ว การถอดต้อง `git revert` บน `main` (ตามหลัก Upstream-First) และส่งต่อลง downstream branches | ต้อง `git revert` ทั้งบน `release/*` และ `main` | **สะอาดและปลอดภัย** revert หรือ re-cut แค่บน `release/*` |
| `main` ตรงกับ Production เสมอ | ตรงเมื่อ merge หลังปล่อย แต่ `develop` สกปรกง่าย | **ไม่ตรง** `main` เป็น upstream integration branch (มัก deploy ลง env แรก) ส่วน `production` branch เป็นตัวแทน Prod | ไม่ตรง (มี unreleased commits ปะปน) | **ตรง 100%** merge เข้า `main` หลัง Prod verified เท่านั้น |
| รองรับ Concurrent Releases (N และ N+1) | ซับซ้อน ต้องคอย sync หลายทางกับ `develop` | **ทำได้ยาก** 1 environment ผูกกับ 1 branch ถาวร แยกสายทดสอบ Release N และ N+1 ขนานกันได้ยาก | ทำได้ยากหากไม่ใช้ Feature Flags | **รองรับชัดเจน** แตกหลาย `release/*` จาก `main` ได้อิสระ |
| **Build-Once, Promote-Many** *(ไม่ Rebuild ข้าม Env)* | ทำได้บน `release/*` แต่ต้องคุมไม่ให้ rebuild ซ้ำหลัง merge `release/* → main` | **ทำได้แบบมีเงื่อนไข** ต้อง build ครั้งเดียวบน `main` (ผูก commit SHA/digest) แล้ว promote ด้วย Fast-Forward (`--ff-only`) + deploy-only job โดยไม่ rebuild แต่เปราะบางหากใช้ default merge commit (`--no-ff`) หรือเกิด branch divergence จากการ cherry-pick hotfix เข้า `production` จนต้องทำ 3-way merge (SHA ใหม่) | ทำได้เมื่อ build ครั้งเดียวจาก `main`/tag แล้ว promote ด้วย digest | **รองรับ 100%** build ครั้งเดียวบน `release/*` แล้ว promote `@sha256:...` ผ่าน GitOps Config Repo |
| ต้นทุน Audit / Traceability | ปานกลาง-สูง | **ปานกลาง-สูง** แม้มีหลัก Upstream-First แต่เมื่อต้อง cherry-pick/revert หลาย feature โดยไม่มี Feature Flags ประวัติข้ามหลาย env branch จะซับซ้อนขึ้น | สูงเมื่อต้องพิสูจน์ว่าโค้ดใดถูกปิดอยู่ | **ชัดเจนสูงสุด** diff ระหว่าง `main` กับ `release/x.y.z` คือ scope ของ release ทั้งหมด |

> **Environment Branches (App Repo) vs Environment Directories (GitOps Repo):** GitLab Flow รองรับทั้งแบบ release/tag-based และแบบ environment branches (`main → pre-production → production`) ซึ่ง **สามารถทำ Build-Once, Promote-Many ได้จริง** หากออกแบบให้ CI build artifact ครั้งเดียวเมื่อ merge เข้า `main` (ผูกกับ commit SHA / immutable digest) แล้ว promote ลง downstream ด้วย **Fast-Forward Merge (`--ff-only`)** โดยให้ downstream pipeline รันเฉพาะ deploy job ที่อ้างอิง revision/digest เดิมโดยไม่ rebuild — อย่างไรก็ตาม ความเสี่ยงจริงใน App Repo ไม่ได้อยู่ที่ "ทุก merge ต้อง rebuild" แต่เกิดจาก (1) หากใช้ default MR merge commit (`--no-ff`) จะได้ commit SHA ใหม่ต่างจากที่ build บน `main` (จึงต้องบังคับ `--ff-only` ระหว่าง protected env branches และแยก build กับ deploy job อย่างเคร่งครัด) และ (2) เมื่อมี **Hotfix** ที่ต้อง cherry-pick เข้า `production` โดยไม่ดึงงานค้างจาก `main` ลงมาด้วย จะเกิด **branch divergence** ทำให้รอบถัดไปไม่สามารถทำ `--ff-only` ได้และต้องเกิด 3-way merge commit (SHA ใหม่)
>
> แม้จะทำ `--ff-only` + Build-Once สำเร็จแล้ว มาตรฐานนี้ยังคงเลือกแยก `envs/{dev,sit,uat,staging,prod}` เป็น directories ใน **GitOps Config Repo** แยกจาก App Repo และ promote ด้วย `image@sha256:...` แทน (ดู [02-release-and-artifact-promotion.md](02-release-and-artifact-promotion.md)) เพราะได้เปรียบเชิงโครงสร้างในบริบทสถาบันการเงิน 4 ด้าน: **(ก) Segregation of Duties (SoD)** แยกสิทธิ์ระดับ repository ชัดเจน, **(ข) Config-Only Changes** ปรับค่าเฉพาะ environment ได้โดยไม่แตะ App Repo, **(ค) Concurrent Releases & Hotfix** โดยไม่ติดข้อจำกัด `--ff-only` / branch divergence และ **(ง) Continuous Reconciliation** ตามหลัก **CNCF OpenGitOps**

---

## 2. Branch Taxonomy & Protection Matrix

| Branch Pattern | Base | Merge Target | Merge Strategy | Lifetime | Protection Rules |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `main` | — | — | PR จาก `release/*` หรือ `hotfix/*` (`--no-ff` merge commit) | ถาวร | ห้าม push ตรง, ห้าม force-push/delete, ต้องผ่าน 4-eyes review + CODEOWNERS + CI checks + Signed commits |
| `feature/<ticket>-<slug>` | `main` | `release/<x.y.z>` *(และ `dev` เพื่อทดสอบ)* | **Squash-and-Merge** หรือ single `--no-ff` commit เข้า `release/*` | จนกว่า feature จะขึ้น Prod | ต้องมี ticket ID, ผ่าน Unit Test + SAST/SCA + 2 reviewers (หรือ Tech Lead) |
| `release/<x.y.z>` | `main` | `main` *(หลัง Prod verify)* | Merge commit (`--no-ff`) เข้า `main` และติด signed tag `vX.Y.Z` | ช่วงรอบ release นั้นๆ (ปิดหลัง finalize) | ห้าม push ตรง, บังคับ Release Manager approval เมื่อเข้า freeze, บังคับ `main`-ancestry check |
| `bugfix/<x.y.z>-<ticket>-<slug>` | `release/<x.y.z>` | `release/<x.y.z>` | Squash-and-Merge | สั้น (1-3 วัน) | อ้างอิง defect ticket, ผ่าน 4-eyes review + CI gates |
| `hotfix/<x.y.z>` | **`prod-live`** *(commit ที่รันบน Prod จริง — เท่ากับ `main` เมื่อไม่อยู่ใน Bake Window)* | `main` **และ** active `release/*` ทั้งหมด *(กรณีอยู่ใน Bake Window: merge เข้า `release/*` ที่กำลัง bake แล้วรอ Finalization)* | Merge commit (`--no-ff`) | สั้นที่สุด (ชั่วโมง-วัน) | ต้องมี Incident/ECAB ticket, 4-eyes review, Security + Staging gates, **Prod Descendant Gate** |
| `dev` *(optional / disposable)* | `main` | **ห้าม merge ขึ้นข้างบนเด็ดขาด** | Reset/recreate ได้ตลอด | ชั่วคราว | ป้องกันไม่ให้สร้าง PR จาก `dev` ไปยัง `release/*` หรือ `main` ด้วย branch policy |

> **หมายเหตุเรื่อง `DEV` Environment:** แนะนำให้ใช้ **Ephemeral Preview Environment** ต่อ `feature/*` PR เป็นทางเลือกหลัก หากจำเป็นต้องใช้ Shared `DEV` cluster สามารถสร้าง branch `dev` แบบ disposable ที่ reset จาก `main` เป็นรอบๆ ได้ แต่ **ห้าม merge `dev` กลับเข้า `release/*` หรือ `main` โดยเด็ดขาด** และ CI ต้องบล็อก artifact tag `0.0.0-dev.*` ไม่ให้ถูก promote เข้า SIT ขึ้นไป

---

## 3. กติกา Atomic Feature Merge (หัวใจของการถอด Feature โดยไม่มี Feature Flags)

เมื่อรวม `feature/<ticket>-<slug>` เข้า `release/<x.y.z>` **ต้องทำให้ 1 feature กลายเป็น 1 commit หลักบน `release/<x.y.z>`** เสมอ โดยเลือกแนวทางใดแนวทางหนึ่งต่อทั้ง repository (แนะนำ **Squash-and-Merge** เป็นค่าเริ่มต้น):

- **Option A (แนะนำ): Squash-and-Merge** — รวมทุก commit ย่อยของ feature เป็น 1 commit พร้อมมาตรฐานข้อความ เช่น:
  `feat(PAY-1042): support promptpay qr timeout retry (#184)`
- **Option B: Merge Commit (`--no-ff`)** — ใช้เมื่อทีมต้องการเก็บประวัติ commit ย่อยภายใน feature โดยตอน revert ต้องระบุ `-m 1`

**ข้อห้ามเด็ดขาด:**
1. ห้าม merge หลาย feature รวมกันใน PR เดียว
2. ห้ามทำ Rebase-and-Merge ที่ปล่อยหลาย commit ย่อยกระจายบน `release/<x.y.z>` เพราะจะทำให้การ `git revert` กลางคันตกหล่นหรือผิดพลาด
3. ห้ามลบ `feature/<ticket>-<slug>` จนกว่า release ที่มี feature นั้นจะผ่านการ **Post-Deployment Finalization** เข้า `main` สำเร็จแล้ว (หาก feature ถูก drop กลางทาง branch ต้นทางจะยังคงอยู่ครบสำหรับนำไปเข้ารอบถัดไป)

---

## 4. Workflow การตัดรอบ Release แบบเลือกเฉพาะ Feature (Selective Release Composition)

ตัวอย่างสถานการณ์: ทีมพัฒนา Feature A (`PAY-101`), Feature B (`PAY-102`) และ Feature C (`PAY-103`) พร้อมกันจาก `main` (`v1.3.0`) แต่ในรอบ `release/1.4.0` อนุมัติปล่อยเฉพาะ **A และ C** ส่วน **B ยังไม่พร้อม**

```mermaid
flowchart LR
  M1["main (v1.3.0)"] --> FA["feature/PAY-101-A"]
  M1 --> FB["feature/PAY-102-B (Deferred)"]
  M1 --> FC["feature/PAY-103-C"]
  M1 --> R14["release/1.4.0 (Cut from main)"]

  FA -->|"Atomic PR 1"| R14
  FC -->|"Atomic PR 2"| R14
  R14 --> RC1["Build v1.4.0-rc.1"]
  RC1 --> PROMO["SIT -> UAT -> Staging -> Prod"]
  PROMO -->|"Prod Verified"| M2["main (v1.4.0)"]

  M2 -.->|"Sync / Rebase"| FB
  M2 --> R15["release/1.5.0"]
  FB -.->|"Next Release PR"| R15
```

### ขั้นตอนการตัดรอบ Release
1. Release Manager ยืนยัน **Release Scope Manifest** (รายการ Jira tickets ที่เข้า `release/1.4.0`)
2. สร้าง `release/1.4.0` จาก `main` ณ commit ล่าสุดที่ตรงกับ Production (`v1.3.0`)
3. เปิด PR จากแต่ละ `feature/*` ที่อยู่ใน Scope เข้า `release/1.4.0` แบบ **Atomic Merge** (1 PR = 1 feature)
   - หากมี **merge conflict** ระหว่าง feature A กับ C ให้แก้ใน branch ชั่วคราวหรือแก้ใน PR ของ feature หลัง (เช่น แก้ใน `feature/PAY-103-C` หลังจาก rebase/adapt เฉพาะจุด) ห้ามดึงโค้ดจาก feature B ที่ไม่ได้รับอนุมัติเข้ามาปน
4. เมื่อรวมครบตาม Scope และ CI ผ่าน → Trigger build **immutable RC artifact** `v1.4.0-rc.1` และเข้าสู่ Code Freeze สำหรับ `release/1.4.0`
5. Feature B (`feature/PAY-102-B`) ยังคงอยู่ที่ branch เดิม ไม่ถูกแตะต้องใน `release/1.4.0` และไม่ปนเปื้อน `main`

---

## 5. Workflow การถอด Feature กลางคัน (Mid-Cycle Feature Drop / Deferral)

เมื่อ `release/1.4.0` อยู่ใน SIT หรือ UAT แล้ว และ Business สั่ง **drop / defer Feature C (`PAY-103`)** ออก แต่ต้องการปล่อย Feature A (`PAY-101`) ขึ้น Production ตามกำหนด

### 5.1 เปรียบเทียบ 2 วิธีในการถอด Feature

| วิธี | เหมาะกับสถานการณ์ | ข้อดี | ข้อควรระวัง |
| :--- | :--- | :--- | :--- |
| **วิธีที่ 1: Atomic `git revert`** บน `release/1.4.0` | Feature C ไม่มี bugfix ต่อเนื่องหลาย commit และไม่พันกับ Feature A | เร็ว, เก็บ audit history ว่าเคยเข้าแล้วถูกถอด, ไม่กระทบ PR ค้างอื่นๆ | ต้องทดสอบ regression เต็มรูปแบบ และระวัง Database migration ของ C ที่อาจรันไปแล้วใน SIT/UAT |
| **วิธีที่ 2: Clean Re-cut** `release/1.4.0` ใหม่จาก `main` | มี defect/bugfix พันกันหลาย commit หรือมีการ drop หลาย feature พร้อมกัน | History สะอาดที่สุด 100% ปราศจากโค้ดตกค้างของ C | ต้อง re-merge เฉพาะ feature ที่เหลือ (A) และ bugfix ของ A ที่จำเป็นใหม่ทั้งหมด |

### 5.2 ตัวอย่างขั้นตอนวิธีที่ 1: Atomic `git revert`

```bash
# 1. ดึงสถานะล่าสุดของ release/1.4.0 และหา commit hash ของ Feature C (PAY-103)
git fetch origin
git checkout release/1.4.0
git log --oneline origin/main..origin/release/1.4.0

# 2. สร้าง branch สำหรับถอด feature (ห้าม push ตรงเข้า release/1.4.0)
git checkout -b bugfix/1.4.0-PAY-103-revert-feature-c

# 3. Revert atomic commit ของ PAY-103 (หากใช้ Squash-and-Merge)
git revert <commit-hash-of-PAY-103>
# หมายเหตุ: หากใช้ --no-ff merge commit ให้ใช้: git revert -m 1 <merge-commit-hash>

# 4. Commit / Push แล้วเปิด PR เข้า release/1.4.0 พร้อมแนบ Drop Approval Ticket
git push origin bugfix/1.4.0-PAY-103-revert-feature-c
```

**ผลลัพธ์หลัง PR ถูก merge:**
1. CI build artifact ตัวใหม่ **`v1.4.0-rc.2`** (artifact `v1.4.0-rc.1` ถูก mark เป็น `SUPERSEDED` ใน registry metadata และห้าม promote ต่อ)
2. `v1.4.0-rc.2` **ต้องเริ่มทดสอบซ้ำตั้งแต่ SIT → UAT → Staging → Prod** ตาม [02-release-and-artifact-promotion.md](02-release-and-artifact-promotion.md)
3. **Database Cleanup ใน SIT/UAT:** หาก Feature C มีการเพิ่ม schema (ซึ่งต้องเป็นแบบ Expand ตามมาตรฐาน) ต้องยืนยันว่า Feature A ทำงานได้โดยไม่พึ่ง schema ของ C และวางแผน reset/cleanup test data ใน SIT/UAT ตามความจำเป็น
4. **คง `feature/PAY-103-C` ไว้:** เพื่อใช้ปรับปรุงและนำไปเข้ารอบ `release/1.5.0` ในอนาคต *(ข้อควรระวังของ Git: เมื่อจะนำ Feature C ที่เคยถูก revert ไปแล้วกลับเข้า release ใหม่หลังจาก `release/1.4.0` ถูก merge เข้า `main` แล้ว ต้องใช้ `git revert <revert-commit>` หรือ cherry-pick commit เดิมบน branch ใหม่ มิฉะนั้น Git อาจมองว่า commit เดิมถูก merge ไปแล้ว)*

### 5.3 ตัวอย่างขั้นตอนวิธีที่ 2: Clean Re-cut

```bash
# 1. เก็บอ้างอิง branch เดิมไว้เพื่อ Audit (tag/backup branch)
git checkout release/1.4.0
git tag archive/release-1.4.0-attempt-1
git push origin archive/release-1.4.0-attempt-1

# 2. สร้าง branch ใหม่จาก main (โดยไม่ลบประวัติเก่า) แล้วเปิด PR เฉพาะ Feature A (+ bugfix ของ A)
git checkout main
git checkout -b release/1.4.0-recut-1
# Merge เฉพาะ feature/PAY-101-A และ bugfix ที่เกี่ยวข้องกับ A เท่านั้น
```
*(หรือสร้าง PR แทนที่ หรือกำหนด `release/1.4.1` ตามนโยบายทีม Release Management หากต้องการไม่ force-update `release/1.4.0` เพื่อรักษา audit trail 100%)*

---

## 6. Workflow การจัดการ Concurrent Overlapping Releases

สถาบันการเงินมักมีหลาย release วิ่งคู่ขนานกัน เช่น **`release/1.4.0` อยู่ใน UAT/Staging** ขณะที่ **`release/1.5.0` เริ่มเข้า SIT**

### 6.1 กติกาแยก Environment & Branch
- แต่ละ release มี `release/<x.y.z>` branch ของตนเองที่แตกจาก `main`
- Environment `SIT`, `UAT`, `Staging` รองรับการสลับหรือแยก namespace/slot (เช่น `sit-r1`, `sit-r2` หรือ multi-slot test env) ตามที่ทีม Platform จัดเตรียม
- **กรณี Independent Releases** (ไม่แตะ module/schema เดียวกัน): สามารถดำเนินทดสอบขนานกันได้เต็มที่
- **กรณี Dependent Releases** (1.5.0 พึ่งพาโค้ดหรือ schema ของ 1.4.0): อนุญาตให้เลือก `feature/*` ของ 1.4.0 เข้า `release/1.5.0` ได้เฉพาะกรณีที่ Release Manager บันทึก dependency ไว้ใน Release Manifest และ **ห้ามปล่อย 1.5.0 ขึ้น Production ก่อน 1.4.0** (หรือให้ 1.5.0 รอ 1.4.0 finalize เข้า `main` แล้ว sync `main` เข้า `release/1.5.0`)

### 6.2 กติกาบังคับ: `main`-Ancestry Sync Gate
เมื่อ `release/1.4.0` หรือ `hotfix/1.3.1` ถูก merge เข้า `main` สำเร็จแล้ว:
1. **`release/1.5.0` จะถูก CI/Promotion Gate บล็อกไม่ให้ Promote ขึ้น Staging หรือ Prod** จนกว่าจะ merge `main` ล่าสุดเข้า `release/1.5.0`
2. ขั้นตอน sync:
   ```bash
   git checkout -b chore/sync-main-into-1.5.0 release/1.5.0
   git merge --no-ff origin/main
   git push origin chore/sync-main-into-1.5.0
   ```
   เปิด PR เข้า `release/1.5.0` → ผ่าน code review → CI build RC ใหม่ (เช่น `v1.5.0-rc.3`) → re-verify ตามระดับความเสี่ยง
3. การบังคับนี้ป้องกันปัญหา **"Regression Ghost"** (hotfix ที่แก้บน Prod หายไปเมื่อปล่อย release ถัดไป)

### 6.3 กรณีข้อจำกัด Environment มีชุดเดียว (Single-Slot SIT/UAT Contention & Release Queue)

หากองค์กรมี **SIT หรือ UAT เพียง 1 ชุด** (เช่น เชื่อมต่อ Core Banking, Mainframe หรือ Payment Switch ที่มีปลายทางเดียว) และไม่สามารถจัดทำ multi-slot (`sit-r1`, `sit-r2`) ตามหัวข้อ 6.1 ได้จริง ให้บังคับใช้ 4 กลไกต่อไปนี้เพื่อป้องกันการแย่งคิวและ deploy ทับกัน:

1. **Environment Lock & Slot Reservation ใน CI/CD:** ผูก active release lock (เช่น `env-lock.yaml` ใน GitOps Repo หรือ Protected Environment Lock) ให้ CD pipeline ปฏิเสธการ deploy `release/*` อื่นทับซ้อนโดยอัตโนมัติ จนกว่า Release Manager จะปลดล็อคและส่งมอบ slot
2. **Serialized Release Queue / Release Train:** `release/1.5.0` ยังสามารถพัฒนา รวม `feature/*` และ build RC ใน CI ได้อิสระ แต่ต้องเข้าคิวรอ `release/1.4.0` ออกจาก SIT/UAT ก่อน หรือรวบเข้ารอบ **Scheduled Release Train** เดียวกัน
3. **Off-load ไปยัง DEV ด้วย Ephemeral Env + Service Virtualization:** ใช้ Contract Test และ Mock/Stub แทนระบบปลายทางจริงใน DEV เพื่อดัก defect ตั้งแต่ต้นน้ำ ลดจำนวนรอบและระยะเวลาครองคิว SIT
4. **Emergency Slot Preemption (P1 Hotfix):** กรณีมี P1 Hotfix จำเป็นต้องใช้ environment เร่งด่วน ให้ pause คิวปัจจุบัน แจ้งทีมที่ครอง slot และบันทึกเหตุผล/เวลาคืน slot ลงใน Incident หรือ ECAB Ticket **ห้าม force-deploy ทับโดยไม่แจ้งเตือน**

### 6.4 การควบคุม Branch Drift ช่วง Change Freeze และรอรอบ CAB

เมื่อองค์กรติด **Change Freeze** (เช่น สิ้นเดือน, วันเงินเดือนออก, ปิดงบ, เทศกาล) หรือรอบ **CAB** นาน ทำให้ `feature/*` และ `release/*` ค้างยาวและเกิด merge conflict หนักเมื่อมี `hotfix/*` เข้า `main` จึงต้องควบคุมจากฝั่ง branching/CI ดังนี้:

1. **Scheduled CI Drift & Conflict Check (รายวัน/รายคืน):** ตั้ง CI job จำลอง dry-run merge ระหว่าง `origin/main` ล่าสุดกับ active `release/*` และ open `feature/*` PR ทุกวัน เพื่อแจ้งเตือน conflict และ file overlap ล่วงหน้าก่อนปลด Freeze
2. **Pre-Unlock Sync & Re-Verify:** ระหว่าง Freeze ยังอนุญาตให้ sync `main` ล่าสุดเข้า `release/*` และรันทดสอบใน Non-Prod ล่วงหน้าได้ เพื่อให้พร้อม promote ทันทีเมื่อเปิด window (ดูนโยบาย **Automated Change Freeze Gate & Standard Change Path** ใน [04-governance-and-compliance-gates.md](04-governance-and-compliance-gates.md))

---

## 7. Post-Deployment Finalization (หลัง Production สำเร็จ)

การนำโค้ดเข้า `main` จะเกิดขึ้น **เฉพาะเมื่อ Production Deployment ผ่านการตรวจสอบและ bake/soak window แล้วเท่านั้น** (เช่น 24 ชั่วโมง หรือจบ business batch cut-off ตามระดับความสำคัญของระบบ):

1. ยืนยันว่า Production traffic 100% อยู่บน `vX.Y.Z-rc.N` และ SLO / Error rate / Financial reconciliation ปกติ
2. เปิด PR จาก `release/x.y.z` → `main` ด้วย **`--no-ff` merge commit** (เก็บประวัติ release ทั้งก้อนเป็น 1 merge point)
3. ต้องได้รับการอนุมัติจาก Release Manager / SRE Lead (ยืนยัน Prod verification ticket)
4. CI/CD สร้าง **Signed Annotated Git Tag** `vX.Y.Z` บน merge commit นั้นของ `main` และบันทึก mapping ระหว่าง `vX.Y.Z` ↔ `vX.Y.Z-rc.N` ↔ `image@sha256:...`
5. ล็อค branch `release/x.y.z` เป็น read-only (หรือ archive/delete ตาม retention policy ขององค์กร โดยยังมี tag `vX.Y.Z` คงอยู่ถาวร)
6. แจ้งทีมที่มี active `release/*` อื่นๆ (เช่น `release/1.5.0`) ให้ดำเนินการ `main`-ancestry sync ทันที

> **การป้องกันการลืม Finalize และการแตก Branch จาก `main` เก่า:** ใช้กลไก **Platform Automation** (`prod-live` ref, Auto-Draft PR + Bake Timer, Prod-vs-`main` Reconciliation Lock, Stale-Base CI) เสริมด้วย **AI Agent Assistants** ภายใต้กรอบ Strict SoD ตามที่กำหนดใน [08-platform-automation-and-ai-guardrails.md](08-platform-automation-and-ai-guardrails.md) — และหากจำเป็นต้อง rollback **หลังจาก** merge `release/*` เข้า `main` ไปแล้ว ให้ปฏิบัติตาม **Post-Bake Rollback Playbook** ใน [03-rollback-and-incident-recovery.md](03-rollback-and-incident-recovery.md)
>
> **กรณีเกิด P1 Hotfix ระหว่าง Bake Window:** ห้ามแตก `hotfix/*` จาก `main` — ต้องแตกจาก **`prod-live`** และตัดสินใจระหว่าง In-Bake Rollback กับการ back-merge เข้า `release/*` ที่กำลัง bake (พร้อม Reset Bake Timer) ตาม decision flow ใน [03-rollback-and-incident-recovery.md](03-rollback-and-incident-recovery.md) โดยทุกการ promote ขึ้น Prod ต้องผ่าน **Prod Descendant Gate** ([02-release-and-artifact-promotion.md](02-release-and-artifact-promotion.md))
