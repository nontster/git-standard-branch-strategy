# 09 — Glossary (อภิธานศัพท์และคำย่อมาตรฐาน)

[← กลับไปที่หน้าหลัก (README.md)](../README.md)

เอกสารนี้รวบรวมคำศัพท์เฉพาะ ตัวย่อ รูปแบบสถาปัตยกรรม และกลไกควบคุมทั้งหมดที่ใช้งานในชุดเอกสารมาตรฐาน (`README.md` และ `01`–`08`) โดยแบ่งออกเป็น **8 หมวดหมู่** เพื่อใช้อ้างอิงร่วมกันระหว่างทีม Dev, QA, Release Management, SRE, Platform, AppSec และ Audit

### สารบัญหมวดหมู่
1. [Git, Branching & Release Models](#1-git-branching--release-models)
2. [Environments, Artifacts & CI/CD Promotion](#2-environments-artifacts--cicd-promotion)
3. [Rollback, Recovery & Progressive Delivery](#3-rollback-recovery--progressive-delivery)
4. [Repository Topology, Monorepo & Application Types](#4-repository-topology-monorepo--application-types)
5. [Database Migration & Liquibase](#5-database-migration--liquibase)
6. [Security, Supply Chain & Compliance Gates](#6-security-supply-chain--compliance-gates)
7. [Governance, Change Management & Compliance Frameworks](#7-governance-change-management--compliance-frameworks)
8. [Platform Automation & AI-Agent Guardrails](#8-platform-automation--ai-agent-guardrails)

---

## 1. Git, Branching & Release Models

| คำศัพท์ / ตัวย่อ | คำเต็ม / ชื่อภาษาอังกฤษ | ความหมายและบทบาทในมาตรฐานนี้ | เอกสารอ้างอิง |
| :--- | :--- | :--- | :--- |
| **Production-Aligned `main`** | Production-Aligned Main Branch | กติกาที่กำหนดให้ branch `main` ตรงกับโค้ดที่รันจริงบน Production 100% โดยจะ merge `release/*` เข้า `main` หลัง Production ผ่าน Bake Window แล้วเท่านั้น | [README.md](../README.md), [01-branching-strategy.md](01-branching-strategy.md) |
| **Selective Release Branch** | Selective Release Branch (`release/<x.y.z>`) | Branch สำหรับตัดรอบปล่อยงานแต่ละเวอร์ชัน โดยเลือก merge เฉพาะ `feature/*` ที่ได้รับอนุมัติในรอบนั้น ไม่ดึงงานที่ยังไม่พร้อมเข้าไปปน | [01-branching-strategy.md](01-branching-strategy.md) |
| **Atomic Feature Merge** | Atomic Feature Merge | การรวม 1 feature ให้กลายเป็น 1 commit หลักบน `release/*` เพื่อให้สามารถ `git revert` ถอด feature กลาง SIT/UAT ได้สะอาดโดยไม่กระทบงานอื่น | [01-branching-strategy.md](01-branching-strategy.md) |
| **Squash-and-Merge** | Squash-and-Merge Strategy | กลยุทธ์การ merge ที่ยุบทุก commit ย่อยใน PR ให้เหลือเพียง 1 commit เดียวบน branch ปลายทาง (ค่าเริ่มต้นที่แนะนำสำหรับ `feature/* → release/*`) | [01-branching-strategy.md](01-branching-strategy.md) |
| **Merge Commit (`--no-ff`)** | No-Fast-Forward Merge Commit | กลยุทธ์การ merge ที่บังคับสร้าง merge commit แยกเสมอ ใช้สำหรับ `release/* → main` และ `hotfix/* → main` เพื่อเก็บประวัติทั้งรอบเป็น 1 merge point (และรองรับ `git revert -m 1`) | [01-branching-strategy.md](01-branching-strategy.md), [03-rollback-and-incident-recovery.md](03-rollback-and-incident-recovery.md) |
| **Clean Re-cut** | Clean Release Re-cut | การสร้าง `release/<x.y.z>` ใหม่จาก `main` แล้ว merge เฉพาะ feature ที่เหลือเมื่อมี defect/bugfix พันกันหลายชั้นหรือมีการ drop หลาย feature พร้อมกัน | [01-branching-strategy.md](01-branching-strategy.md) |
| **Revert-of-Revert** | Revert of a Revert Commit | ขั้นตอน `git revert <revert-commit-sha>` เพื่อนำโค้ดที่เคยถูก revert บน `main` กลับมาใช้ใหม่บน history ใหม่อย่างถูกต้อง (ป้องกันปัญหา Git มองว่า commit เดิมเคยถูก merge ไปแล้ว) | [01-branching-strategy.md](01-branching-strategy.md), [03-rollback-and-incident-recovery.md](03-rollback-and-incident-recovery.md) |
| **Post-Deployment Finalization** | Post-Deployment Finalization | ขั้นตอนหลัง Production ผ่าน Bake Window: merge `release/* → main` (`--no-ff`), ติด Signed Tag `vX.Y.Z`, ล็อค `release/*` และแจ้ง active releases อื่นให้ sync `main` | [01-branching-strategy.md](01-branching-strategy.md) |
| **`main`-Ancestry Sync Gate** | `main`-Ancestry Synchronization Gate | CI gate (`git merge-base --is-ancestor origin/main HEAD`) ที่บล็อกไม่ให้ `release/*` ขึ้น Staging/Prod จนกว่าจะ merge commit ล่าสุดของ `main` เข้ามาครบ | [01-branching-strategy.md](01-branching-strategy.md), [04-governance-and-compliance-gates.md](04-governance-and-compliance-gates.md) |
| **Regression Ghost** | Regression Ghost Defect | บั๊กหรือ P1 hotfix ที่แก้บน Production ไปแล้ว แต่กลับมาพังซ้ำเมื่อปล่อย release ถัดไปเพราะลืม sync `main` เข้า `release/*` | [01-branching-strategy.md](01-branching-strategy.md) |
| **TBD** | Trunk-Based Development | รูปแบบ branching ที่นักพัฒนา merge งานชิ้นเล็กเข้า `main` ตลอดเวลา (ต้องอาศัย Governed Feature Flags, Automated Testing สูง และ Standard Change) | [05-application-adaptations.md](05-application-adaptations.md) |
| **GitLab Flow** | GitLab Flow | แนวทางพัฒนาแบบ feature-driven ที่ทุกคนแตก `feature/*` จาก `main` และ merge กลับ `main` เสมอ (ทดสอบทุก commit และ review ก่อน merge) ยึดหลัก **Upstream-First** (แก้บั๊กที่ `main` ก่อนแล้วค่อย cherry-pick/merge ลง downstream) และเลือกปล่อยได้ 3 รูปแบบคือ `production` branch, **Environment Branches** หรือ **Release Branches + User-set Tags** | [01-branching-strategy.md](01-branching-strategy.md) |
| **Environment Branches (GitLab Flow Variant)** | GitLab Flow with Environment Branches | รูปแบบย่อยของ GitLab Flow ที่ให้ commit ไหลลงทางเดียวตาม environment (`main → pre-production → production`) — **สามารถทำ Build-Once, Promote-Many ได้จริง** หาก build ครั้งเดียวบน `main` แล้ว promote ด้วย **Fast-Forward (`--ff-only`)** + deploy-only job ที่อ้างอิง revision/digest เดิมโดยไม่ rebuild; ข้อควรระวังคือ default merge commit (`--no-ff`) จะเปลี่ยน SHA, การ cherry-pick hotfix เข้า `production` ทำให้เกิด branch divergence จนหลุดจาก `--ff-only` (ต้องทำ 3-way merge) และการคัดเลือก/ถอด feature กลาง SIT–UAT ทำได้ยากเมื่อ*ไม่มี Feature Flags* มาตรฐานนี้จึงเลือกแยก `envs/*` directories ใน GitOps Config Repo + immutable digest เพื่อความชัดเจนด้าน **SoD**, **Config-Only changes**, **Concurrent Releases/Hotfix** และ **Continuous Reconciliation** ตามหลัก **CNCF OpenGitOps** | [01-branching-strategy.md](01-branching-strategy.md), [02-release-and-artifact-promotion.md](02-release-and-artifact-promotion.md) |
| **Feature Flags** | Feature Flags / Feature Toggles | กลไกเปิด/ปิดฟีเจอร์ใน runtime โดยไม่ต้อง deploy ใหม่ (มาตรฐานนี้ถูกออกแบบให้ปลอดภัยแม้ยังไม่มี Feature Flag Platform และมี Roadmap นำมาใช้ในอนาคต) | [README.md](../README.md), [05-application-adaptations.md](05-application-adaptations.md) |
| **Scheduled Release Train / Release Captain** | Scheduled Release Train & Release Captain | รอบการตัด release คงที่ตามกำหนดเวลา (เช่น ทุก 2 สัปดาห์) โดยมี Release Captain หมุนเวียนคุม scope, conflict และ Code Freeze (เหมาะกับ Modular Monolith) | [01-branching-strategy.md](01-branching-strategy.md), [05-application-adaptations.md](05-application-adaptations.md) |
| **Nightly Integration Dry-Run** | Nightly Integration Dry-Run | CI job รายคืนที่จำลองการ merge `feature/*` ทั้งหมดเข้ากับ disposable branch เพื่อตรวจจับ conflict และ test failure ล่วงหน้าก่อนวันตัดรอบ | [05-application-adaptations.md](05-application-adaptations.md) |
| **Branch Drift / Stale-Base** | Branch Drift / Stale-Base Branch | สภาพที่ `feature/*` หรือ `release/*` ล้าหลัง `origin/main` หรือ `prod-live` จนเสี่ยงเกิด conflict หนักและ logic mismatch เมื่อนำกลับไปรวม | [01-branching-strategy.md](01-branching-strategy.md), [08-platform-automation-and-ai-guardrails.md](08-platform-automation-and-ai-guardrails.md) |
| **`prod-live` Ref** | Read-Only `prod-live` Git Reference | Read-only tag/ref ที่ CD pipeline อัปเดตให้ชี้ไปยัง commit ที่รันจริงบน Production เสมอ แม้ยังอยู่ในช่วง Bake Window ที่ `main` ยังไม่ขยับ | [08-platform-automation-and-ai-guardrails.md](08-platform-automation-and-ai-guardrails.md) |

---

## 2. Environments, Artifacts & CI/CD Promotion

| คำศัพท์ / ตัวย่อ | คำเต็ม / ชื่อภาษาอังกฤษ | ความหมายและบทบาทในมาตรฐานนี้ | เอกสารอ้างอิง |
| :--- | :--- | :--- | :--- |
| **DEV / SIT / UAT / Staging / Prod** | Development, System Integration Testing, User Acceptance Testing, Staging, Production | 5 ระดับ environment มาตรฐาน โดย DEV แยกอิสระ (disposable) ส่วน RC ต้อง promote ตามลำดับ `SIT → UAT → Staging → Prod` | [README.md](../README.md), [02-release-and-artifact-promotion.md](02-release-and-artifact-promotion.md) |
| **Ephemeral Preview Environment** | Ephemeral Preview Environment | Environment ชั่วคราวที่สร้างอัตโนมัติต่อ 1 `feature/*` PR และลบทิ้งเมื่อปิด PR เพื่อลดการแย่งใช้ Shared DEV/SIT | [01-branching-strategy.md](01-branching-strategy.md), [07-database-migration-liquibase.md](07-database-migration-liquibase.md) |
| **Single-Slot Contention / Environment Lock** | Single-Slot Contention & Environment Lock | ข้อจำกัดเมื่อ SIT/UAT มีชุดเดียว แก้ด้วยการล็อคสิทธิ์ deploy ใน CI/CD (`env-lock.yaml`) และเข้าคิวปล่อยแบบเรียงลำดับ (Serialized Release Queue) | [01-branching-strategy.md](01-branching-strategy.md) |
| **Service Virtualization (Mock/Stub)** | Service Virtualization | การจำลองระบบปลายทาง (เช่น Core Banking / Payment Switch) ใน DEV ด้วย Mock/Stub เพื่อดัก defect ตั้งแต่ต้นน้ำและลดเวลาครองคิว SIT | [01-branching-strategy.md](01-branching-strategy.md) |
| **Build-Once, Promote-Many** | Build-Once, Promote-Many | กฎเหล็กที่ build artifact เพียงครั้งเดียวจาก `release/*` หรือ `hotfix/*` แล้ว promote artifact ตัวเดิมข้ามทุก environment (ห้าม rebuild แยก env) | [README.md](../README.md), [02-release-and-artifact-promotion.md](02-release-and-artifact-promotion.md) |
| **Immutable Digest (`@sha256:...`) / SHA-256** | Immutable Image Digest / SHA-256 Checksum | ค่าแฮชอ้างอิงเนื้อหาจริงของ container image หรือ package bundle แบบเปลี่ยนไม่ได้ ป้องกันการใช้ mutable tag เช่น `:latest` หรือ `:uat` | [02-release-and-artifact-promotion.md](02-release-and-artifact-promotion.md), [05-application-adaptations.md](05-application-adaptations.md) |
| **RC / HF** | Release Candidate (`vX.Y.Z-rc.N`) / Hotfix (`vX.Y.Z-hf.N`) | เลขเวอร์ชันสำหรับ artifact ที่กำลังทดสอบตามรอบปกติ (`rc.N`) และ artifact แก้เหตุฉุกเฉิน P1 (`hf.N`) | [02-release-and-artifact-promotion.md](02-release-and-artifact-promotion.md) |
| **`SUPERSEDED` / `ROLLED_BACK` / `BLOCKED`** | Artifact Quarantine Statuses | สถานะ metadata ใน Registry ที่ mark กับ RC รุ่นเก่าที่ถูกแทนที่หรือถูก rollback แล้ว เพื่อป้องกันการเผลอนำกลับมา deploy ซ้ำ | [01-branching-strategy.md](01-branching-strategy.md), [03-rollback-and-incident-recovery.md](03-rollback-and-incident-recovery.md) |
| **GitOps & Two-Repo Architecture** | GitOps & Two-Repository Architecture | การแยก App Repo (Source Code, Dev เป็น Owner) ออกจาก GitOps Config Repo (Deployment Manifests, Ops/RM เป็น Owner) โดยให้ GitOps Controller (ArgoCD/Flux) sync cluster อัตโนมัติ | [02-release-and-artifact-promotion.md](02-release-and-artifact-promotion.md) |
| **Registry Isolation & Promotion Gate** | Registry Isolation & Automated Promotion Gate | การแยก Non-Prod Registry กับ Prod Registry ขาดจากกัน ไม่มีคน push เข้า Prod Registry ตรงได้ ต้องผ่าน Automated Gate (Skopeo/Crane) ที่ตรวจ Sig/SBOM/CVE/UAT/CR ก่อน copy exact digest | [02-release-and-artifact-promotion.md](02-release-and-artifact-promotion.md) |
| **OCI Metadata / Labels** | Open Container Initiative Metadata Labels | ข้อมูลกำกับที่ CI ฝังไว้ใน image (source repo, commit SHA, version, ticket ID, pipeline run URL) เพื่อใช้ตรวจสอบย้อนกลับ (Traceability) | [02-release-and-artifact-promotion.md](02-release-and-artifact-promotion.md) |
| **Defect Batching Window & Tiered Verification** | Defect Batching & Tiered Verification | การรวบ non-blocker bugfix เป็นรอบก่อนตัด `rc.(N+1)` และแยก Automated SIT Suite 100% ออกจาก Targeted Manual Regression พร้อม Dual Sign-off เพื่อรับมือ Manual QA ที่ช้า | [02-release-and-artifact-promotion.md](02-release-and-artifact-promotion.md) |
| **Cross-Repo Release Manifest** | Cross-Repo Release Manifest (`release-manifest.yaml`) | ไฟล์ประกาศชุด artifact digests ของหลาย repo ที่ต้องปล่อยร่วมกัน พร้อมกำหนด `deploy_wave`, `rollback_wave` และ Parent Change Ticket เดียว | [02-release-and-artifact-promotion.md](02-release-and-artifact-promotion.md) |
| **Runtime Configuration Injection** | 12-Factor Externalized / Runtime Config Injection | การฉีดค่า config เฉพาะ environment (URL, timeout, secret) ตอน runtime ผ่าน ConfigMap/Env/Secret Manager (หรือ `/env-config.js` สำหรับ SPA) แทนการ bake ลง image หรือ JS bundle | [02-release-and-artifact-promotion.md](02-release-and-artifact-promotion.md), [05-application-adaptations.md](05-application-adaptations.md) |
| **SRI** | Subresource Integrity | ค่า checksum ที่ใช้ตรวจสอบความถูกต้องของ static bundle/asset (เช่น JS/CSS บน CDN/Object Storage) เมื่อ promote ข้าม bucket | [05-application-adaptations.md](05-application-adaptations.md) |

---

## 3. Rollback, Recovery & Progressive Delivery

| คำศัพท์ / ตัวย่อ | คำเต็ม / ชื่อภาษาอังกฤษ | ความหมายและบทบาทในมาตรฐานนี้ | เอกสารอ้างอิง |
| :--- | :--- | :--- | :--- |
| **Progressive Delivery (Canary / Blue-Green)** | Progressive Delivery | กลยุทธ์ค่อยๆ เปิดรับ traffic บน Production (Canary `5% → 25% → 50% → 100%` หรือ Blue-Green สลับ router) พร้อม automated rollback trigger | [03-rollback-and-incident-recovery.md](03-rollback-and-incident-recovery.md) |
| **Blast Radius** | Blast Radius | ขอบเขตความเสียหายที่อาจเกิดขึ้นเมื่อ release มีปัญหาบน Production (ลดลงด้วย Progressive Delivery, Polyrepo และ Expand-and-Contract) | [03-rollback-and-incident-recovery.md](03-rollback-and-incident-recovery.md) |
| **Bake Window / Soak Window** | Bake Window / Soak Window | ช่วงเวลาเฝ้าระวังหลัง Production รับ traffic 100% (เช่น 24 ชม. หรือจบ EOD batch) ก่อนอนุญาตให้ merge `release/* → main` | [01-branching-strategy.md](01-branching-strategy.md), [08-platform-automation-and-ai-guardrails.md](08-platform-automation-and-ai-guardrails.md) |
| **Artifact-First Rollback** | Artifact-First Rollback | การย้อนกลับโดยสลับ traffic และ revert GitOps manifest ไปยัง immutable digest ของรุ่น `N-1` ที่มีอยู่เดิมใน Prod Registry (ห้าม rebuild ใหม่) | [03-rollback-and-incident-recovery.md](03-rollback-and-incident-recovery.md) |
| **In-Bake vs Post-Bake Rollback** | In-Bake vs Post-Bake Rollback | **In-Bake** คือ rollback ก่อน merge `release/* → main` (`main` ยังตรง Prod); **Post-Bake** คือ rollback หลัง finalize เข้า `main` และติด tag ไปแล้ว ต้อง revert GitOps + `git revert -m 1` บน `main` โดยไม่ลบ tag | [03-rollback-and-incident-recovery.md](03-rollback-and-incident-recovery.md) |
| **Roll-Forward (P1 Hotfix)** | Roll-Forward Recovery | การออกโค้ดแก้ไขเวอร์ชันใหม่ (`vX.Y.Z-hf.N`) เพื่อแก้ปัญหาไปข้างหน้า ใช้เมื่อ rollback กลับ `N-1` ไม่ได้ (เช่น Zero-day CVE หรือ breaking data change) | [03-rollback-and-incident-recovery.md](03-rollback-and-incident-recovery.md) |
| **MTTR** | Mean Time To Recovery | ระยะเวลาเฉลี่ยตั้งแต่เกิดเหตุขัดข้องบน Production จนระบบกลับสู่สภาพปกติ (Artifact-First Rollback ช่วยให้ MTTR อยู่ในระดับ 3–5 นาที) | [03-rollback-and-incident-recovery.md](03-rollback-and-incident-recovery.md) |
| **SLO / SLA** | Service Level Objective / Service Level Agreement | ตัวชี้วัดและข้อตกลงระดับการให้บริการ (เช่น error rate, p99 latency, หรือเวลาอนุมัติ/escalation) ที่ใช้ตัดสินใจ abort Canary หรืออนุมัติปิด Bake Window | [03-rollback-and-incident-recovery.md](03-rollback-and-incident-recovery.md), [08-platform-automation-and-ai-guardrails.md](08-platform-automation-and-ai-guardrails.md) |
| **DLQ** | Dead-Letter Queue | คิวสำหรับพักข้อความ/event ที่ประมวลผลไม่สำเร็จ ใช้ตรวจสอบธุรกรรมตกค้างหลังเกิด incident หรือ rollback | [03-rollback-and-incident-recovery.md](03-rollback-and-incident-recovery.md) |
| **Idempotency & Outbox Pattern** | Idempotency Key & Transactional Outbox Pattern | รูปแบบการออกแบบระบบการเงินให้ส่งซ้ำ/retry ได้โดยไม่เกิดธุรกรรมเบิ้ล และรองรับการ reconcile เมื่อ rollback กลางคัน | [03-rollback-and-incident-recovery.md](03-rollback-and-incident-recovery.md) |
| **Financial Reconciliation / EOD & EOM Batch** | Financial Reconciliation, End-of-Day / End-of-Month Batch | การกระทบยอดธุรกรรมทางการเงินกับ Core Banking / Payment Gateway และงานประมวลผลรอบสิ้นวัน/สิ้นเดือน ใช้เป็นเกณฑ์ยืนยันความถูกต้องหลัง deploy หรือ rollback | [01-branching-strategy.md](01-branching-strategy.md), [03-rollback-and-incident-recovery.md](03-rollback-and-incident-recovery.md) |
| **RCA & PIR** | Root Cause Analysis & Post-Implementation Review | การวิเคราะห์สาเหตุรากเหง้าและการทบทวนหลังแก้ไขเหตุฉุกเฉิน (ต้องจัดทำภายใน 24–48 ชม. หลัง P1 Hotfix หรือ Post-Bake Rollback เพื่อ Audit) | [03-rollback-and-incident-recovery.md](03-rollback-and-incident-recovery.md), [04-governance-and-compliance-gates.md](04-governance-and-compliance-gates.md) |

---

## 4. Repository Topology, Monorepo & Application Types

| คำศัพท์ / ตัวย่อ | คำเต็ม / ชื่อภาษาอังกฤษ | ความหมายและบทบาทในมาตรฐานนี้ | เอกสารอ้างอิง |
| :--- | :--- | :--- | :--- |
| **Golden Path / Paved Road (GP1 & GP2)** | Golden Path / Paved Road | เส้นทางมาตรฐานที่องค์กรเตรียมเครื่องมือและ guardrails ไว้ให้: **GP1** (Standard Default) สำหรับ Polyrepo/Lockstep และ **GP2** (Opt-In + ARB Gate) สำหรับ Independent Multi-Service Monorepo | [README.md](../README.md), [06-monorepo-paved-road.md](06-monorepo-paved-road.md) |
| **Core Enterprise Invariants** | Core Enterprise Invariants | กฎเหล็กกลางที่บังคับเหมือนกัน 100% ทุก Golden Path (Build-Once by Digest, Two-Repo GitOps, Registry Isolation, SoD, Supply Chain Security, Expand-and-Contract, Artifact-First Rollback) | [README.md](../README.md), [06-monorepo-paved-road.md](06-monorepo-paved-road.md) |
| **Polyrepo** | Multi-Repository (One Repo per Service) | โครงสร้างที่ 1 repository เก็บ 1 service/artifact ซึ่งเป็นแกนหลัก (Default) ของมาตรฐานนี้ | [README.md](../README.md), [05-application-adaptations.md](05-application-adaptations.md) |
| **Modular Monolith** | Modular Monolith | 1 repository ที่มีหลายโมดูลธุรกิจแต่ build และ deploy เป็น 1 artifact เดียว (ใช้ GP1 + Release Train) | [05-application-adaptations.md](05-application-adaptations.md) |
| **Domain Monorepo (Lockstep Release)** | Domain Monorepo (Lockstep Release) | 2–5 services ใน bounded context เดียวกันที่ทดสอบและปล่อยพร้อมกันเป็น Release Bundle เดียว (ใช้ GP1 Multi-Artifact Variant) | [05-application-adaptations.md](05-application-adaptations.md) |
| **Independent Multi-Service Monorepo** | Independent Multi-Service Monorepo | Repository เดียวที่มีหลาย microservices และ `libs/*` แต่ต้อง build/approve/release แยกอิสระ (ต้องผ่าน ARB Gate เข้าสู่ GP2) | [06-monorepo-paved-road.md](06-monorepo-paved-road.md) |
| **Coupled Multi-Repo (Distributed Monolith)** | Coupled Multi-Repo / Distributed Monolith | การแยกหลาย repo แต่ฟีเจอร์ยังผูกกันจนต้องปล่อยพร้อมกัน 3–10 repos (ควบคุมด้วย Cross-Repo Release Manifest) | [02-release-and-artifact-promotion.md](02-release-and-artifact-promotion.md) |
| **Path-Restriction PR Gate** | Path-Restriction Pull Request Gate | CI gate ใน GP2 ที่บังคับให้ PR เข้า `release/<service>/*` แก้ไขได้เฉพาะไฟล์ภายใต้ `services/<service>/**` เท่านั้น | [06-monorepo-paved-road.md](06-monorepo-paved-road.md) |
| **Affected-Path `main`-Ancestry Gate** | Affected-Path Ancestry Gate | CI gate ใน GP2 ที่ใช้ build/dependency graph tool (เช่น Bazel/Nx/Pants) บังคับ sync `main` เฉพาะเมื่อ commit ใหม่กระทบ path หรือ transitive `libs/*` ของ service นั้น | [06-monorepo-paved-road.md](06-monorepo-paved-road.md) |
| **Rebuild Storm** | Rebuild Storm | ปรากฏการณ์ที่การปล่อย service หนึ่งเข้า `main` ไปบังคับให้ service อื่นทั้งหมดใน Monorepo ต้อง rebuild RC และ re-test ใหม่โดยไม่จำเป็น | [06-monorepo-paved-road.md](06-monorepo-paved-road.md) |
| **SPA / SSR** | Single-Page Application / Server-Side Rendering | รูปแบบ Web Frontend เช่น React/Angular/Vue (SPA) หรือ Next.js/Nuxt (SSR) ที่ต้องระวังการ bake env variables ลง bundle ตอน build | [05-application-adaptations.md](05-application-adaptations.md) |
| **Non-Container / Hybrid Runtime** | Non-Container / Hybrid Runtime Artifacts | ระบบที่ไม่ได้รันบน K8s/Container เช่น VM (`.jar`/`.war`/RPM/IIS), Batch Scheduler (Control-M/Autosys), API Gateway Config (ใช้ Versioned Package Bundle + SHA-256) | [05-application-adaptations.md](05-application-adaptations.md) |
| **Quarantine / Vendor Intake Pipeline** | Quarantine / Black-Box Vendor Intake Pipeline | Pipeline แยกสำหรับรับ binary/image จาก Vendor ภายนอก เพื่อสแกน Malware/SCA/SBOM/License และ Re-sign ด้วย Internal KMS Key ก่อนเข้า Non-Prod Registry | [05-application-adaptations.md](05-application-adaptations.md) |

---

## 5. Database Migration & Liquibase

| คำศัพท์ / ตัวย่อ | คำเต็ม / ชื่อภาษาอังกฤษ | ความหมายและบทบาทในมาตรฐานนี้ | เอกสารอ้างอิง |
| :--- | :--- | :--- | :--- |
| **Expand-and-Contract** | Expand-and-Contract Pattern (Parallel Change) | รูปแบบการเปลี่ยน DB schema / API แบบ 3 ระยะ (**Expand** เพิ่มแบบ backward-compatible → **Migrate & Switch** → **Contract** ลบของเก่า) เพื่อให้ rollback กลับ `N-1` ได้เสมอ | [03-rollback-and-incident-recovery.md](03-rollback-and-incident-recovery.md) |
| **Database-per-Service vs Shared Core DB** | DB-per-Service vs Shared / Legacy Core DB | เกณฑ์เลือกที่เก็บ Liquibase scripts: 1 DB ต่อ 1 service เก็บ co-located ใน App Repo; DB ก้อนรวมใช้ Dedicated DB Repo แบบ Schema-First | [07-database-migration-liquibase.md](07-database-migration-liquibase.md) |
| **Schema-First (Forward-Only Linear)** | Schema-First Forward-Only Linear Strategy | แนวทางปล่อยเฉพาะ Expand changes ขึ้น Production นำหน้า Application เสมอสำหรับ Shared Core DB เพื่อไม่ให้หลายแอป release ชนกัน | [07-database-migration-liquibase.md](07-database-migration-liquibase.md) |
| **Changeset & `DATABASECHANGELOG`** | Liquibase Changeset & Tracking Table | หน่วยการเปลี่ยน schema ใน Liquibase (ระบุ id/author/changes) โดย Liquibase จะเก็บประวัติและ MD5 checksum ที่รันแล้วไว้ในตาราง `DATABASECHANGELOG` | [07-database-migration-liquibase.md](07-database-migration-liquibase.md) |
| **Immutable Changesets** | Immutable Changesets (Forward-Only Rule) | กฎห้ามแก้ไขไฟล์ changeset ที่เคยรันบน SIT+ ไปแล้ว เพราะ checksum จะไม่ตรง (`ValidationFailedException`) — ต้องเพิ่มไฟล์ใหม่ต่อท้ายเสมอ | [07-database-migration-liquibase.md](07-database-migration-liquibase.md) |
| **PreSync Hook Job (`sync-wave`)** | ArgoCD PreSync Hook Job | Kubernetes Job ที่รัน Migration Image (`db-migrate@sha256:...`) ให้จบ 100% ก่อนที่ ArgoCD จะเริ่ม deploy Application Pod รุ่นใหม่ | [07-database-migration-liquibase.md](07-database-migration-liquibase.md) |
| **DDL vs DML & Least-Privilege DB Roles** | Data Definition Language vs Data Manipulation Language | แยกสิทธิ์ DB ชัดเจน: `db_migrator_role` มีสิทธิ์ DDL (`CREATE`/`ALTER`/`INDEX`) ผูกเฉพาะ PreSync Job; `db_app_role` มีเฉพาะสิทธิ์ DML (`SELECT`/`INSERT`/`UPDATE`/`DELETE`) | [07-database-migration-liquibase.md](07-database-migration-liquibase.md) |
| **`liquibase update-sql` Dry-Run** | Liquibase `update-sql` Execution Plan | คำสั่งสร้าง SQL จริงที่จะรันโดยยังไม่แก้ฐานข้อมูล ใช้แนบเป็นหลักฐานให้ DBA ทำ 4-eyes review และ CAB Audit ก่อนขึ้น Production | [07-database-migration-liquibase.md](07-database-migration-liquibase.md) |
| **DB Drift & Thin-Clone / Snapshot Restore** | Database Drift & Snapshot/Thin-Clone Restore | ปัญหา schema ค้างใน SIT/UAT หลัง drop feature กลางคัน แก้ด้วยการ restore DB จาก Prod-masked baseline snapshot | [07-database-migration-liquibase.md](07-database-migration-liquibase.md) |

---

## 6. Security, Supply Chain & Compliance Gates

| คำศัพท์ / ตัวย่อ | คำเต็ม / ชื่อภาษาอังกฤษ | ความหมายและบทบาทในมาตรฐานนี้ | เอกสารอ้างอิง |
| :--- | :--- | :--- | :--- |
| **SoD** | Segregation of Duties | การแบ่งแยกหน้าที่อย่างเด็ดขาด (เช่น Dev ห้าม approve PR ตัวเอง, ห้าม push เข้า Prod Registry, ห้าม deploy Staging/Prod และ AI Agent ห้าม approve/merge) | [04-governance-and-compliance-gates.md](04-governance-and-compliance-gates.md), [08-platform-automation-and-ai-guardrails.md](08-platform-automation-and-ai-guardrails.md) |
| **4-Eyes Review** | Four-Eyes Principle / Peer Review | การบังคับให้ทุกการเปลี่ยนแปลง (โค้ด, GitOps manifest, SQL, waiver) ต้องได้รับการตรวจสอบและอนุมัติจากบุคคลอื่นอย่างน้อย 1 คนที่มิใช่ผู้เขียน | [01-branching-strategy.md](01-branching-strategy.md), [04-governance-and-compliance-gates.md](04-governance-and-compliance-gates.md) |
| **RACI Matrix** | Responsible, Accountable, Consulted, Informed | ตารางกำหนดบทบาทความรับผิดชอบและข้อห้าม (`X`) สำหรับทุกกิจกรรมสำคัญใน SDLC | [04-governance-and-compliance-gates.md](04-governance-and-compliance-gates.md) |
| **`CODEOWNERS`** | Code Owners File | ไฟล์กำหนดผู้อนุมัติที่บังคับตามโฟลเดอร์/environment ใน Git (ใช้บังคับ SoD ทางเทคนิคทั้ง App Repo, Monorepo และ GitOps Repo) | [02-release-and-artifact-promotion.md](02-release-and-artifact-promotion.md), [04-governance-and-compliance-gates.md](04-governance-and-compliance-gates.md) |
| **Compliance-as-Code** | Compliance-as-Code | การบังคับกฎกำกับดูแลผ่านระบบอัตโนมัติ (Branch Protection, CI Gates, Policy Engine) แทนการพึ่งพาเอกสารคู่มือหรือความสมัครใจเพียงอย่างเดียว | [04-governance-and-compliance-gates.md](04-governance-and-compliance-gates.md) |
| **SAST / SCA / DAST / Secret Scan** | Static Application Security Testing / Software Composition Analysis / Dynamic AST / Secret Scanning | ชุดสแกนความปลอดภัยอัตโนมัติ: วิเคราะห์ซอร์สโค้ด (SAST), ไลบรารี/dependency (SCA), ระบบที่กำลังรันจริง (DAST) และรหัสผ่าน/token ที่หลุด (Secret Scan) | [04-governance-and-compliance-gates.md](04-governance-and-compliance-gates.md) |
| **IaC / Manifest Scan** | Infrastructure-as-Code & Kubernetes Manifest Scan | การตรวจหา misconfiguration (เช่น privileged container, root user) ใน GitOps/YAML ด้วยเครื่องมืออย่าง Checkov, KubeLinter หรือ Trivy Config | [04-governance-and-compliance-gates.md](04-governance-and-compliance-gates.md) |
| **CVE** | Common Vulnerabilities and Exposures | รหัสช่องโหว่ด้านความปลอดภัยที่เปิดเผยต่อสาธารณะ (มาตรฐานกำหนด 0 Critical/High unmitigated CVE ก่อนขึ้น Prod) | [04-governance-and-compliance-gates.md](04-governance-and-compliance-gates.md) |
| **VEX / Waiver-as-Code** | Vulnerability Exploitability eXchange / Waiver-as-Code | การบันทึกข้อยกเว้นสำหรับ unfixable หรือ false-positive CVE เป็นไฟล์โค้ด (`.security/cve-waivers.yaml` หรือ CycloneDX VEX) ที่ต้องให้ AppSec อนุมัติและมีวันหมดอายุ | [04-governance-and-compliance-gates.md](04-governance-and-compliance-gates.md) |
| **TTL** | Time To Live (Expiry Period) | ระยะเวลาหมดอายุที่บังคับกับข้อยกเว้นชั่วคราว เช่น CVE waiver (Critical ≤ 30 วัน, High ≤ 90 วัน, P1 ≤ 7 วัน) หรือ Feature Flag lifecycle | [04-governance-and-compliance-gates.md](04-governance-and-compliance-gates.md), [05-application-adaptations.md](05-application-adaptations.md) |
| **SBOM (SPDX / CycloneDX)** | Software Bill of Materials | รายการส่วนประกอบซอฟต์แวร์ทั้งหมดภายใน artifact ในรูปแบบมาตรฐาน SPDX หรือ CycloneDX JSON เพื่อใช้ตรวจช่องโหว่และ Audit | [04-governance-and-compliance-gates.md](04-governance-and-compliance-gates.md) |
| **Cosign / KMS / HSM / SLSA** | Container Signing, Key Management Service, Hardware Security Module, Supply-chain Levels for Software Artifacts | กลไกลงลายเซ็นดิจิทัลและ provenance attestation ผูกกับ artifact digest ด้วยกุญแจใน KMS/HSM เพื่อยืนยันแหล่งที่มาและความถูกต้องของไฟล์ | [02-release-and-artifact-promotion.md](02-release-and-artifact-promotion.md), [04-governance-and-compliance-gates.md](04-governance-and-compliance-gates.md), [05-application-adaptations.md](05-application-adaptations.md) |
| **Admission Control (Kyverno / OPA)** | Kubernetes Admission Control / Open Policy Agent Gatekeeper | Policy engine ใน cluster ที่บังคับ Zero Trust runtime: รับเฉพาะ `prod-registry`, ต้องมี `@sha256:...`, signature ถูกต้อง และห้าม image `0.0.0-dev.*` ใน SIT+ | [04-governance-and-compliance-gates.md](04-governance-and-compliance-gates.md) |
| **WORM / Audit Evidence Package** | Write-Once-Read-Many Storage & Audit Evidence Package | พื้นที่จัดเก็บหลักฐานแบบแก้ไข/ลบย้อนหลังไม่ได้ สำหรับเก็บข้อมูลการปล่อยแต่ละรอบ (diff, PR approvals, scan reports, SBOM, CR, reconciliation, AI logs) | [04-governance-and-compliance-gates.md](04-governance-and-compliance-gates.md) |
| **Break-Glass Access** | Break-Glass Emergency Access | ช่องทางเข้าถึงสิทธิ์ระดับสูงเฉพาะกรณีฉุกเฉินขั้นสุดที่มีการบันทึก Audit Log เต็มรูปแบบ | [04-governance-and-compliance-gates.md](04-governance-and-compliance-gates.md) |

---

## 7. Governance, Change Management & Compliance Frameworks

| คำศัพท์ / ตัวย่อ | คำเต็ม / ชื่อภาษาอังกฤษ | ความหมายและบทบาทในมาตรฐานนี้ | เอกสารอ้างอิง |
| :--- | :--- | :--- | :--- |
| **CAB / ECAB** | Change Advisory Board / Emergency CAB | คณะกรรมการอนุมัติการเปลี่ยนแปลงขึ้น Production ตามรอบปกติ (`CAB`) และกรณีเหตุฉุกเฉิน P1/P0 หรือ override Change Freeze (`ECAB`) | [02-release-and-artifact-promotion.md](02-release-and-artifact-promotion.md), [04-governance-and-compliance-gates.md](04-governance-and-compliance-gates.md) |
| **ARB** | Architecture Review Board | คณะกรรมการพิจารณาสถาปัตยกรรมที่ต้องอนุมัติและตรวจ Entry Criteria ก่อนให้ทีมใดนำ repo เข้าสู่ Golden Path 2 (Independent Multi-Service Monorepo) | [06-monorepo-paved-road.md](06-monorepo-paved-road.md) |
| **ITSM / CR** | IT Service Management / Change Request | ระบบบริหารจัดการงานเปลี่ยนแปลง (เช่น ServiceNow / Jira Service Management) และเลขตั๋วขอเปลี่ยนแปลง (`CHG-...`) ที่ CI/Promotion Gate ใช้ตรวจสอบย้อนกลับ | [02-release-and-artifact-promotion.md](02-release-and-artifact-promotion.md), [04-governance-and-compliance-gates.md](04-governance-and-compliance-gates.md) |
| **Change Freeze Window** | Change Freeze Window | ช่วงเวลาห้ามปล่อยการเปลี่ยนแปลงขึ้น Production (เช่น สิ้นเดือน วันเงินเดือนออก ปิดงบ เทศกาล) ที่บังคับด้วย Automated Freeze Gate ใน CD | [01-branching-strategy.md](01-branching-strategy.md), [04-governance-and-compliance-gates.md](04-governance-and-compliance-gates.md) |
| **Standard / Normal / Emergency Change** | ITIL Change Classification | การจำแนกประเภทการเปลี่ยนแปลง: **Standard** (pre-approved, ไม่ต้องรอรอบ CAB สัปดาห์ละครั้ง), **Normal** (ผ่าน CAB ปกติ), **Emergency** (ผ่าน ECAB + PIR 24–48 ชม.) | [04-governance-and-compliance-gates.md](04-governance-and-compliance-gates.md) |
| **BOT (ธปท.) / PCI-DSS / ISO/IEC 27001** | Bank of Thailand / Payment Card Industry Data Security Standard / ISO/IEC 27001 | หน่วยงานและมาตรฐานกำกับดูแลหลักสำหรับสถาบันการเงินและระบบชำระเงินที่ใช้เป็นกรอบอ้างอิงของมาตรฐานชุดนี้ | [README.md](../README.md), [04-governance-and-compliance-gates.md](04-governance-and-compliance-gates.md) |
| **PII / PCI Data** | Personally Identifiable Information / Payment Card Industry Data | ข้อมูลส่วนบุคคลและข้อมูลบัตรชำระเงินที่ห้ามส่งออกไปยัง external SaaS / Feature Flag Server หรือ public LLM โดยไม่ผ่านการปิดบัง (redaction) | [05-application-adaptations.md](05-application-adaptations.md), [08-platform-automation-and-ai-guardrails.md](08-platform-automation-and-ai-guardrails.md) |

---

## 8. Platform Automation & AI-Agent Guardrails

| คำศัพท์ / ตัวย่อ | คำเต็ม / ชื่อภาษาอังกฤษ | ความหมายและบทบาทในมาตรฐานนี้ | เอกสารอ้างอิง |
| :--- | :--- | :--- | :--- |
| **Deterministic Platform Automation** | Deterministic Platform Automation (Layer 1) | ระบบอัตโนมัติที่ให้ผลลัพธ์แน่นอน 100% ทุกครั้ง ใช้บังคับ invariant หลัก เช่น Auto-Draft PR, Bake Timer, `prod-live` ref, Reconciliation Lock และ Stale-Base CI | [08-platform-automation-and-ai-guardrails.md](08-platform-automation-and-ai-guardrails.md) |
| **Prod-vs-`main` Reconciliation Lock** | Production-vs-`main` Reconciliation Lock | Hard gate ที่บล็อกการตัด `release/*` รอบใหม่หรือการ promote รอบถัดไป หากมี release ที่ผ่าน Bake Window ไปแล้วแต่ยังไม่ merge กลับเข้า `main` | [03-rollback-and-incident-recovery.md](03-rollback-and-incident-recovery.md), [08-platform-automation-and-ai-guardrails.md](08-platform-automation-and-ai-guardrails.md) |
| **Semantic Conflict** | Semantic Drift / Conflict | ความขัดแย้งเชิงความหมายหรือ business logic (เช่น แก้ API contract, DTO, DB table หรือเงื่อนไขเดียวกันแม้แก้ไขคนละไฟล์) ซึ่ง Git merge conflict ทั่วไปตรวจไม่พบ | [08-platform-automation-and-ai-guardrails.md](08-platform-automation-and-ai-guardrails.md) |
| **Advisory / Draft-Only SoD** | Advisory / Draft-Only Segregation of Duties | กรอบสิทธิ์ของ AI Agent ที่อนุญาตเฉพาะการอ่าน, คอมเมนต์, ติด label และเปิด Draft PR — ห้าม approve PR, ห้าม merge หรือ override gate เอง | [04-governance-and-compliance-gates.md](04-governance-and-compliance-gates.md), [08-platform-automation-and-ai-guardrails.md](08-platform-automation-and-ai-guardrails.md) |
| **Zero-Retention / Private LLM Boundary** | Enterprise Private / Zero-Retention LLM | ข้อกำหนดให้ AI Agent ใช้ LLM endpoint ภายใน/องค์กรที่ไม่จัดเก็บหรือนำ source code และ logs ไปเทรนโมเดลต่อ | [08-platform-automation-and-ai-guardrails.md](08-platform-automation-and-ai-guardrails.md) |
| **Prompt Injection** | Prompt Injection Attack | การโจมตีที่ซ่อนคำสั่งอันตรายไว้ใน untrusted data (เช่น PR comment, commit message, Jira text, log line) เพื่อหลอกให้ AI Agent ทำงานนอกขอบเขตสิทธิ์ | [08-platform-automation-and-ai-guardrails.md](08-platform-automation-and-ai-guardrails.md) |
| **Service Identity / Attribution** | Dedicated Service Identity & Audit Attribution | การแยกบัญชี identity เฉพาะของแต่ละบอท/AI Agent (เช่น `ai-release-bot`) และบันทึกเวอร์ชัน, tool calls และผู้อนุมัติที่เป็นมนุษย์ไว้ใน Audit Evidence Package | [04-governance-and-compliance-gates.md](04-governance-and-compliance-gates.md), [08-platform-automation-and-ai-guardrails.md](08-platform-automation-and-ai-guardrails.md) |
