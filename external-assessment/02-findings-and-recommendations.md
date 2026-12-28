# 02 — Findings & Recommendations (ผลการตรวจพบและข้อเสนอแนะรายข้อ)

> [!IMPORTANT]
> **เอกสารแนะนำจากผู้ตรวจสอบภายนอก (External Assessor Advisory — Non-Normative)** — ไม่ใช่มาตรฐานบังคับใช้ขององค์กร

[← กลับไปหน้าสรุปการประเมิน](README.md)

รูปแบบของแต่ละข้อ: **ระดับ** (Critical/High/Medium/Low) · **Effort** (S/M/L) · **ประเภท** (🟨 พฤติกรรม / 🟦 เครื่องมือ / 🟩 แก้เอกสาร/การออกแบบ) · **หลักฐาน** (ลิงก์ไปยังบรรทัดในเอกสารมาตรฐาน) · **ข้อเสนอแนะ** · **อ้างอิงมาตรฐาน** (รายละเอียดใน [06](06-standards-and-regulatory-mapping.md))

---

## 0. ตารางสรุปผลการตรวจพบ (Findings Register)

| ID | หัวข้อ | ระดับ | Effort | ประเภท |
| :--- | :--- | :---: | :---: | :---: |
| [F-01](#f-01) | การไม่มี Feature Flags เป็นต้นเหตุหลักของความซับซ้อน แต่ถูกจัดเป็นอนาคตที่ไม่มีกำหนดเวลา | **High** | L | 🟦🟨 |
| [F-02](#f-02) | โมเดล "`main` = Prod หลัง Bake" สร้างสถานะซ้ำซ้อนกับ GitOps และปัญหาที่ต้องใช้ automation/AI มาประคอง | **High** | M→L | 🟩🟦 |
| [F-03](#f-03) | ด่านอนุมัติโดยมนุษย์มากเกินจำเป็น (~10–12 ด่าน) และ Release Manager เป็นคอขวด | **High** | M | 🟨🟦 |
| [F-04](#f-04) | วงจร Rebuild/Re-test ทวีคูณ บนสภาพ Manual Regression + SIT ชุดเดียว | **High** | M–L | 🟨🟦 |
| [F-05](#f-05) | ยังไม่มีมาตรฐาน Test Strategy และ Test Data Management (PDPA/PCI) | **High** | M | 🟩🟦 |
| [F-06](#f-06) | Hotfix แตกจาก `main` ระหว่าง Bake Window ไม่ใช่โค้ดที่รันบน Prod จริง — **Adopted** | **High** | S | 🟩 |
| [F-07](#f-07) | Signed Tag `vX.Y.Z` อยู่บน merge commit ไม่ใช่ commit ที่ build จริง | Medium | S | 🟩 |
| [F-08](#f-08) | คำเตือนเรื่อง Revert-of-Revert ไม่แม่นยำสำหรับกรณี Squash-and-Merge | Low | S | 🟩 |
| [F-09](#f-09) | ยังไม่มี Degraded-Mode / Break-Glass / DR ของตัว Delivery Platform | Medium | M | 🟩🟦 |
| [F-10](#f-10) | การอนุญาต Sigstore Keyless แบบสาธารณะอาจเปิดเผย metadata ภายในองค์กร | Medium | S | 🟩🟦 |
| [F-11](#f-11) | Canary/Bake อ้างอิง SLO แต่ยังไม่มีมาตรฐาน SLO และ Business KPI | Medium | M | 🟩🟦 |
| [F-12](#f-12) | การอ้างอิงกฎเกณฑ์ยังกว้าง ไม่มี Control Catalog และควรอ้างฉบับปัจจุบันของ ธปท. | Medium | S–M | 🟩 |
| [F-13](#f-13) | เปิดทางเลือกเครื่องมือหลายตัวต่อหนึ่งความสามารถ ทำให้หลักฐานไม่สม่ำเสมอ | Medium | S | 🟩 |
| [F-14](#f-14) | เอกสารยาวและผสม normative กับ informative ยังไม่มีเจ้าของ/รอบทบทวน | Medium | M | 🟩 |
| [F-15](#f-15) | RACI มีหลาย "A" ในแถวเดียว และจำนวน reviewer ไม่สอดคล้องกัน | Low | S | 🟩 |
| [F-16](#f-16) | Tag `v1.4.1-rollback` ขัดกับลำดับ SemVer | Low | S | 🟩 |
| [F-17](#f-17) | "Require up-to-date branch" + Stale-Base hard-fail จะเกิด rebase thrash เมื่อทีมโต | Medium | S–M | 🟦 |
| [F-18](#f-18) | ขั้นตอน Git ที่เสี่ยงสูงยังทำด้วยมือ (revert `-m 1`, re-cut, sync) | Medium | M | 🟦 |
| [F-19](#f-19) | ขอบเขตติดตั้ง Admission Control ขัดกับกฎข้อที่ 4 ของตัวเอง | Low | S | 🟩 |
| [F-20](#f-20) | ยังไม่มี Dependency Hygiene อัตโนมัติ ทำให้ต้องพึ่ง CVE Waiver/Hotfix มากเกินควร | Medium | S–M | 🟦🟨 |
| [F-21](#f-21) | ยังไม่ผลักภาระ Supply-Chain Evidence ไปที่สัญญากับ Vendor | Medium | M | 🟨 |
| [F-22](#f-22) | AI Governance ดีแล้ว แต่ควรผูกกับกรอบสากลและวัดผลความแม่นยำ | Low | S | 🟩 |
| [F-23](#f-23) | ยังไม่มีการวัดผล (DORA / Flow Metrics) | **High** | S–M | 🟨🟦 |

---

## 1. ประเด็นเชิงกลยุทธ์ (Strategic / Root-Cause Findings)

<a id="f-01"></a>
### F-01 — การไม่มี Feature Flags เป็นต้นเหตุหลักของความซับซ้อน · **High** · L · 🟦🟨

**หลักฐาน:** [README.md L3](../README.md#L3) ระบุเป็นข้อจำกัดแกนกลาง; [05 §6](../docs/05-application-adaptations.md#L121-L137) วาง Feature Flags เป็น "อนาคต" โดยไม่มีกำหนดเวลาหรือเจ้าของ

**ประเด็น:** กลไกส่วนใหญ่ในเอกสาร `01`, `03`, `07`, `08` (Selective Release, Atomic Merge, Mid-cycle Drop, Re-cut, DB Drift ใน SIT/UAT, Long-lived Feature Branch) มีไว้เพื่อ **แยก "การ deploy" กับ "การเปิดใช้ฟีเจอร์" ด้วย Git** ซึ่งเป็นวิธีที่แพงและผิดพลาดง่ายที่สุด ทั้งที่องค์กร **มีความสามารถพื้นฐานอยู่แล้ว** คือ Externalized Runtime Config ผ่าน GitOps ([02 §1 ข้อ 4](../docs/02-release-and-artifact-promotion.md#L14))

**ผลกระทบ:** Lead time ยาว, conflict สูง, ต้อง rebuild/re-test ทุกครั้งที่ถอดฟีเจอร์ และ Developer ต้องใช้ Git ระดับสูงซึ่งเสี่ยงผิดพลาด

**ข้อเสนอแนะ:**
1. **เปลี่ยนสถานะจาก "Roadmap อนาคต" เป็น "โครงการที่มีเจ้าของและกำหนดเวลา" (3–6 เดือน)**
2. **Phase 0 (ไม่มีค่า license, เริ่มได้ทันที): Flags-as-Code บน GitOps**
   - ใช้ **OpenFeature SDK** (CNCF Incubating, vendor-neutral) ในแอป และ provider แบบติดตั้งภายใน เช่น **flagd** ที่อ่าน flag definition จากไฟล์/ConfigMap
   - เก็บ flag definition ไว้ใน GitOps Repo (`envs/<env>/flags/*.yaml`) → **ได้ SoD, 4-eyes, Audit Trail และ Freeze Gate เดิมทั้งหมดโดยอัตโนมัติ** (`CODEOWNERS`: Business Owner/RM อนุมัติ release toggle บน Prod, SRE อนุมัติ kill-switch)
3. **Phase 1:** เมื่อจำนวน flag โตขึ้น ค่อยพิจารณา Flag Platform แบบ self-hosted ที่รองรับ OpenFeature (ดู [T-01](04-tooling-and-platform-recommendations.md#t-01)) — การใช้ OpenFeature ทำให้เปลี่ยน provider ได้โดยไม่แก้โค้ด
4. **กติกา Flag ที่ต้องเพิ่มในมาตรฐาน:** ประเภท flag (Release / Ops Kill-Switch / Permission), **ค่าเริ่มต้น = ปิด และปลอดภัยเมื่อ flag server ล่ม**, **TTL ของ Release Toggle ≤ 90 วัน** พร้อม CI ตรวจ flag หมดอายุ, **จำกัด Release Toggle ที่ active ≤ 5 ต่อ service** เพื่อคุม combinatorial testing และ **ทดสอบทั้งสถานะเปิดและปิด** ใน Automated Regression
5. **ระหว่างรอ Flag:** ใช้ **Branch by Abstraction** และ **Dark Launch** (deploy โค้ดใหม่ที่ยังไม่มี route เข้าถึง) สำหรับงานใหญ่ เพื่อลดจำนวน feature ที่ต้อง "ถอดด้วย Git"

**อ้างอิง:** DORA capability "Trunk-based development"; OpenFeature Specification; Microsoft Release Flow; Martin Fowler — Feature Toggles

---

<a id="f-02"></a>
### F-02 — โมเดล "`main` = Prod หลัง Bake" สร้างสถานะซ้ำซ้อนและปัญหาต่อเนื่อง · **High** · M→L · 🟩🟦

**หลักฐาน:** [README.md L120](../README.md#L120); [01 §7](../docs/01-branching-strategy.md#L183-L194); ทั้งเอกสาร [08](../docs/08-platform-automation-and-ai-guardrails.md) เกิดขึ้นเพื่อแก้ "ลืม merge" และ "แตก branch จาก `main` เก่า"; [03 §4](../docs/03-rollback-and-incident-recovery.md#L82-L158) Post-Bake Revert และกับดัก Revert-of-Revert

**ประเด็น:** "สิ่งที่รันบน Production" **มีแหล่งความจริงที่ดีกว่าอยู่แล้ว** คือ `envs/prod` ใน GitOps Repo (digest + revision ที่ตรวจย้อนได้) + Signed Tag + Audit Evidence Package การบังคับให้ `main` เป็นสำเนาของ Prod ด้วย ทำให้มี **สองแหล่งความจริงที่ต้องคอย sync กัน** จึงต้องมี `prod-live` ref, Reconciliation Lock, Bake Timer, Escalation SLA, Release Finalization Agent และ Post-Bake Revert 5 Phases

**ข้อเสนอแนะ:**

**ระยะสั้น (ยังไม่มี Flag) — ทำให้ Finalize เป็นงานของเครื่อง ไม่ใช่ของคน:**
1. **Deterministic Auto-Finalize:** ให้ Platform Identity (ไม่ใช่ AI) merge `release/* → main` อัตโนมัติเมื่อผ่านเงื่อนไขครบ: (ก) Bake SLO/Reconciliation = PASS, (ข) CR ปิดสถานะสำเร็จ, (ค) **tree ของผล merge เท่ากับ tree ของ commit ที่ deploy จริงทุกไบต์** (`git rev-parse <merge>^{tree}` = `git rev-parse <deployed-commit>^{tree}`)
2. **เหตุผลด้าน SoD:** merge ประเภทนี้ **ไม่นำเนื้อหาใหม่เข้า `main` เลย** (content-neutral) เพราะทุกบรรทัดผ่าน 4-eyes และ CAB มาแล้ว จึงไม่ขัดหลัก "ผู้นำการเปลี่ยนแปลงเข้าต้องไม่ใช่ผู้อนุมัติ" — ให้ปรับข้อความใน [04 §1](../docs/04-governance-and-compliance-gates.md#L32) เป็น *"Bot ห้าม merge ยกเว้น Content-Neutral Finalization Merge โดย Deterministic Platform Identity ที่มี tree-equality proof และ audit log"*
3. ผลที่ได้: Escalation SLA, Release Finalization Agent (ในบทบาท "เตือนให้ merge") และ Reconciliation Lock **แทบไม่ต้องทำงาน** เพราะ state ไม่ค้าง

**ระยะยาว (หลังมี Flag) — ตัดต้นเหตุ:**
4. ย้ายสู่ **Trunk-Based + Release Branch (Release Flow)**: `main` = integration trunk ที่ build ได้เสมอ, ฟีเจอร์ที่ยังไม่ปล่อยถูกปิดด้วย flag, `release/x.y` ตัดจาก `main` เพื่อ stabilize และรับ hotfix, **สถานะ Prod อ้างอิงจาก GitOps `envs/prod` + Signed Tag** (ดูรายละเอียดใน [05 §2](05-target-state-and-roadmap.md#2-target-state-branching--release-model))
5. เมื่อถึงจุดนั้น `prod-live` ref, Reconciliation Lock, Post-Bake Revert บน `main` และ Revert-of-Revert **ไม่จำเป็นอีกต่อไป** (Rollback = revert GitOps digest อย่างเดียว)

**อ้างอิง:** OpenGitOps Principles (Declarative, Versioned & Immutable); Microsoft Release Flow; trunkbaseddevelopment.com — Branch for Release

---

<a id="f-03"></a>
### F-03 — ด่านอนุมัติโดยมนุษย์มากเกินจำเป็น และ Release Manager เป็นคอขวด · **High** · M · 🟨🟦

**หลักฐาน:** ตารางนับด่านใน [01-context §5.1](01-context-and-constraint-analysis.md#51-ด่านอนุมัติโดยมนุษย์ใน-normal-release-1-feature-ไม่มี-defect-ไม่มี-db-change); [04 RACI](../docs/04-governance-and-compliance-gates.md#L13-L28); [09 §2.2](../docs/09-two-repo-workflows-and-cicd-pipelines.md#L60-L68)

**ประเด็น:** หลายด่าน **ไม่ได้เพิ่มการควบคุมความเสี่ยงจริง** เพราะตรวจสิ่งที่ระบบตรวจแล้ว (เช่น SIT promotion หลังโค้ดผ่าน 4-eyes และ security gate, การกด trigger Promotion Gate หลัง CR อนุมัติแล้ว, การ approve Finalize ที่ไม่มีเนื้อหาใหม่) งานวิจัย DORA (2019) พบว่า **กระบวนการอนุมัติจากภายนอกที่หนักไม่ช่วยลด Change Failure Rate แต่ทำให้ส่งมอบช้าลง** และแนะนำให้ใช้ peer review + automation แทน

**ข้อเสนอแนะ — คงด่านที่ "ตัดสินใจจริง" และให้ระบบทำที่เหลือ:**

| ด่าน | ปัจจุบัน | ข้อเสนอ | เหตุผล |
| :--- | :--- | :--- | :--- |
| Feature PR (4-eyes) | มนุษย์ | **คงไว้** | การควบคุมหลักตาม SoD / PCI 6.2 |
| Promote → SIT | Tech Lead approve | **อัตโนมัติ** เมื่อ security gate ผ่าน | Non-Prod, โค้ดผ่าน 4-eyes แล้ว |
| Promote → UAT | QA Lead approve | **อัตโนมัติ** เมื่อ SIT attestation = PASS (QA Lead จัดลำดับคิวผ่าน `env-lock`) | QA ยังคุมคิวได้ ไม่ต้องกด approve ซ้ำ |
| UAT Business Sign-off | มนุษย์ | **คงไว้** | การตัดสินใจทางธุรกิจ |
| Promote → Staging | RM + QA Lead | **อัตโนมัติ** เมื่อ Sign-off ถูกบันทึกและ ancestry gate ผ่าน | ทุกเงื่อนไขตรวจได้ด้วยเครื่อง |
| CAB Approval | ประชุม CAB | **Risk-Based:** Low/Standard = อนุมัติด้วย policy + evidence อัตโนมัติ, Medium = Change Authority ที่ได้รับมอบหมาย, High = CAB | ITIL 4 Change Enablement |
| Trigger Promotion Gate | RM กดเอง | **อัตโนมัติ** ด้วย ITSM webhook (เอกสารมีทางเลือกนี้แล้ว) | ไม่มีการตัดสินใจใหม่ |
| Prod GitOps PR | RM + SRE | **SRE 1 คน** (deploy window/สภาพระบบ) | RM อนุมัติผ่าน CR แล้ว |
| Finalize → `main` | RM/SRE | **อัตโนมัติ** ตาม [F-02](#f-02) | Content-neutral |
| Sync `main` → `release/*` | Tech Lead review | **Auto-merge เมื่อไม่มี conflict และ CI ผ่าน** (มี conflict → มนุษย์) | นำเฉพาะเนื้อหาที่อนุมัติแล้วเข้ามา |

ผล: เหลือ **4–5 ด่านมนุษย์** (Peer Review, Business Sign-off, Risk-based Change Approval, Prod Deploy, DBA กรณีมี DB change) โดย **หลักฐานครบกว่าเดิม** เพราะทุกด่านอัตโนมัติสร้าง attestation ที่ตรวจย้อนได้

**เพิ่มเติม:** กระจายงาน Release Manager ด้วย **Release Captain หมุนเวียน** และให้ RM เปลี่ยนบทบาทเป็นเจ้าของ "Release Policy" แทนผู้กดอนุมัติ (ดู [B-08](03-behavioral-and-process-changes.md#b-08))

**อ้างอิง:** DORA capability "Streamlining change approval"; ITIL 4 Change Enablement (Standard Change, Change Authority); PCI DSS v4.0.1 Req 6.5.1 (ต้องมี documented approval โดยผู้มีอำนาจ — Pre-approved Standard Change เป็นรูปแบบที่ยอมรับได้)

---

<a id="f-04"></a>
### F-04 — วงจร Rebuild/Re-test ทวีคูณ · **High** · M–L · 🟨🟦

**หลักฐาน:** [02 §5](../docs/02-release-and-artifact-promotion.md#L144-L162) (ทุก `rc.N+1` เริ่ม SIT ใหม่); [01 §6.2](../docs/01-branching-strategy.md#L153-L163) (sync แล้ว build RC ใหม่); [01 §6.3](../docs/01-branching-strategy.md#L165-L172) (SIT ชุดเดียว); [02 §6](../docs/02-release-and-artifact-promotion.md#L166-L197) (Distributed Monolith 3–10 repos)

**ประเด็น:** ดูการคำนวณใน [01-context §5.2](01-context-and-constraint-analysis.md#52-การทวีคูณของ-rebuildre-test-re-test-amplification) — เวลาที่ใช้ SIT ต่อ release อาจยาวหลายสัปดาห์และบล็อก release อื่นต่อเป็นทอด

**ข้อเสนอแนะ:**
1. **Automated Regression เป็นด่านหลัก:** ตั้งเป้า critical business flows มี automated test ≥ 80% ภายใน 12 เดือน แล้วจำกัด Manual Testing ไว้ที่ exploratory/UX
2. **Risk-Based Re-verification จาก diff จริง:** CI คำนวณ diff ระหว่าง `rc.N` กับ `rc.N+1` (หรือระหว่างก่อน/หลัง sync) แล้วเลือกชุดทดสอบด้วย **Test Impact Analysis** — กรณี sync ที่นำเข้าเฉพาะ hotfix ซึ่งผ่าน Prod มาแล้ว ให้รัน Automated Suite อย่างเดียว พร้อมบันทึกเหตุผลเป็น evidence
3. **WIP Limit:** ≤ 2 release ที่ active ต่อ service และ ≤ 1 release ต่อ SIT slot (ดู [B-03](03-behavioral-and-process-changes.md#b-03))
4. **ลดการพึ่ง SIT ชุดเดียว:** Service Virtualization / Core Banking Simulator และ Ephemeral Namespace สำหรับการทดสอบที่ไม่จำเป็นต้องต่อปลายทางจริง (ดู [T-06](04-tooling-and-platform-recommendations.md#t-06))
5. **ลด Coupled Release:** ตั้ง **API Versioning Policy** + **Consumer-Driven Contract Test เป็น blocking gate** และวัด "จำนวน repo ต่อ release" เป็น KPI ให้ลดลงทุกไตรมาส

**อ้างอิง:** DORA capabilities "Test automation", "Working in small batches", "Loosely coupled architecture"

---

<a id="f-05"></a>
### F-05 — ยังไม่มีมาตรฐาน Test Strategy และ Test Data Management · **High** · M · 🟩🟦

**หลักฐาน:** เอกสารกำหนด "ผลทดสอบผูกกับ digest" แต่ไม่ได้กำหนด *ว่าต้องทดสอบอะไร ระดับไหน ด้วยข้อมูลอะไร*; [07 §4](../docs/07-database-migration-liquibase.md#L159-L164) ใช้ "Prod-masked snapshot" ใน SIT/UAT/Staging โดยไม่มีมาตรฐานการ mask

**ข้อเสนอแนะ:** เพิ่มเอกสารมาตรฐาน `docs/11-testing-and-test-data.md` ครอบคลุม:
1. **Test Pyramid & Ownership:** Unit / Component / Contract / Integration / E2E / Performance / Resilience — ใครเขียน ใครดูแล และ gate ใดบังคับ
2. **Contract Testing:** ใช้ Contract Broker กลางและตรวจ `can-i-deploy` ก่อน promote
3. **Performance Baseline:** เกณฑ์ latency/throughput ต่อ critical flow บน Staging (เปรียบเทียบกับ release ก่อนหน้า)
4. **Test Data Management:**
   - **ห้ามใช้ข้อมูลจริง (Live PAN) ใน Pre-Production** เว้นแต่ environment อยู่ใน CDE (PCI DSS 6.5.5) และลบ test data/test account ก่อนขึ้น Prod (PCI DSS 6.5.6)
   - การใช้ข้อมูลส่วนบุคคลจาก Prod ต้องผ่าน **Irreversible Masking / Tokenization ที่ผ่านการรับรองโดย DPO** ตาม **พ.ร.บ.คุ้มครองข้อมูลส่วนบุคคล พ.ศ. 2562 (PDPA)** — ทางเลือกที่แนะนำคือ **Synthetic Data** สำหรับ DEV/SIT
5. **Flaky Test Policy:** กักกัน (quarantine) และมีเจ้าของแก้ภายในกำหนด ไม่ปล่อยให้ทีมชินกับการ re-run

**อ้างอิง:** DORA capabilities "Test automation", "Test data management"; ISO/IEC 27001:2022 A.8.29, A.8.33; PCI DSS v4.0.1 Req 6.5.5–6.5.6; PDPA

---

## 2. ช่องโหว่เชิงเทคนิคในการออกแบบ (Technical Design Gaps)

<a id="f-06"></a>
### F-06 — Hotfix แตกจาก `main` ระหว่าง Bake Window ไม่ใช่โค้ดที่รันบน Prod · **High** · S · 🟩

**สถานะ:** **Adopted** *(branch `docs/f-06-hotfix-base-prod-live` — แก้แล้วใน `README.md`, `docs/01-branching-strategy.md`, `docs/02-release-and-artifact-promotion.md`, `docs/03-rollback-and-incident-recovery.md`, `docs/04-governance-and-compliance-gates.md`, `docs/06-monorepo-paved-road.md`, `docs/08-platform-automation-and-ai-guardrails.md`, `docs/09-two-repo-workflows-and-cicd-pipelines.md`, `docs/10-glossary.md`; รอ Release Process Owner/SRE Lead ยืนยัน Design Decisions)*

**หลักฐาน *(ณ baseline `5417bbe` — เนื้อหาเดิมถูกแทนที่แล้ว)*:** [README.md L134](../README.md#L134), [01 L36](../docs/01-branching-strategy.md#L36) กำหนด base ของ `hotfix/*` = `main`; [03 L208](../docs/03-rollback-and-incident-recovery.md#L208) "Branch hotfix/1.3.1 from main"; แต่ [08 L64–L66](../docs/08-platform-automation-and-ai-guardrails.md#L64-L66) ยอมรับเองว่า **ระหว่าง Bake Window Production รัน `release/x.y.z` ที่ยังไม่ merge เข้า `main`**

**สถานการณ์ความเสี่ยง:** Prod รัน `v1.4.0` (อยู่ใน Bake 24 ชม.) → เกิด P1 ที่ไม่เกี่ยวกับ 1.4.0 → ทีมแตก `hotfix/1.3.1` จาก `main` (= `v1.3.0`) ตามมาตรฐาน → build `v1.3.1-hf.1` → deploy → **ฟีเจอร์ทั้งหมดของ 1.4.0 หายจาก Prod โดยไม่มีใครตั้งใจ** และ schema Expand ของ 1.4.0 ยังอยู่ (ต้องพึ่ง Expand-Contract ช่วยไว้) — ในบริบทธุรกรรมการเงิน นี่คือ **unauthorized functional rollback**

**ข้อเสนอแนะ (แก้เอกสารได้ทันที):**
1. เปลี่ยนกติกาเป็น **"Hotfix ต้องแตกจาก `prod-live` (commit ที่รันบน Prod จริง)"** — เมื่อไม่ได้อยู่ใน Bake จะเท่ากับ `main` ตามเดิม
2. ถ้าอยู่ใน Bake และปัญหาเกิดจาก release ใหม่ → ใช้ **In-Bake Rollback** ก่อน; ถ้าไม่เกี่ยว → แตก `hotfix/1.4.1` จาก `prod-live` แล้วให้ Finalization นำทั้ง 1.4.0 และ 1.4.1 เข้า `main`
3. เพิ่ม **Prod Descendant Gate** ใน Registry Promotion Gate: commit ต้นทางของ artifact ใหม่ **ต้องเป็นลูกหลานของ commit ที่รันบน Prod อยู่** (`git merge-base --is-ancestor <prod-live> <candidate-commit>`) ยกเว้นการ Rollback ที่ประกาศชัดใน Incident ticket — gate นี้กัน "Regression Ghost" ได้ทุกกรณี ไม่เฉพาะ hotfix

---

<a id="f-07"></a>
### F-07 — Signed Tag `vX.Y.Z` อยู่บน merge commit ไม่ใช่ commit ที่ build จริง · Medium · S · 🟩

**หลักฐาน:** [01 L190](../docs/01-branching-strategy.md#L190) ติด tag บน merge commit ของ `main`; ขณะที่ OCI label `org.opencontainers.image.revision` และ SLSA provenance อ้างอิง commit บน `release/*` ที่ build จริง ([02 L29](../docs/02-release-and-artifact-promotion.md#L29))

**ผลกระทบ:** Auditor ที่ไล่ `vX.Y.Z → image revision` จะพบ SHA ไม่ตรงกัน ต้องอธิบายด้วยตารางแมปเพิ่ม (เพิ่มงานและโอกาสโต้แย้ง)

**ข้อเสนอแนะ:** ติด `vX.Y.Z` บน **commit เดียวกับ `vX.Y.Z-rc.N` ที่ build จริง** (commit นี้จะเป็น ancestor ของ `main` หลัง merge อยู่แล้ว) หรือถ้ายังต้องติดบน merge commit ให้ CI **พิสูจน์ tree equality** และบันทึกทั้งสอง SHA ใน attestation

---

<a id="f-08"></a>
### F-08 — คำเตือน Revert-of-Revert ไม่แม่นยำสำหรับ Squash-and-Merge · Low · S · 🟩

**หลักฐาน:** [01 L124](../docs/01-branching-strategy.md#L124)

**ประเด็น:** เมื่อใช้ **Option A (Squash)** commit บน `release/*` **ไม่มีความสัมพันธ์ทาง ancestry กับ `feature/*`** ดังนั้นหลัง `release/1.4.0` (ที่มี squash C + revert C) เข้า `main` การเปิด PR จาก `feature/PAY-103-C` (ที่ sync `main` แล้ว) เข้า `release/1.5.0` **จะนำโค้ด C กลับเข้ามาได้ตามปกติ** ไม่ต้อง revert-of-revert — ปัญหา "Git มองว่า merge ไปแล้ว" เกิดกับ **Option B (`--no-ff`)** และกรณี **Post-Bake revert ของ release merge commit** เท่านั้น การเขียนรวมกันอาจทำให้ทีมทำขั้นตอนเกินจำเป็นหรือผิดวิธี

**ข้อเสนอแนะ:** แยกคำแนะนำตาม merge strategy และทำเป็นคำสั่งอัตโนมัติใน Release CLI ([F-18](#f-18))

---

<a id="f-09"></a>
### F-09 — ยังไม่มี Degraded-Mode / Break-Glass / DR ของ Delivery Platform · Medium · M · 🟩🟦

**หลักฐาน:** Break-Glass ถูกกล่าวถึงเพียงบรรทัดเดียวใน [04 L42](../docs/04-governance-and-compliance-gates.md#L42); Promotion Gate เป็น fail-closed และพึ่ง ITSM API ([09 §4.3](../docs/09-two-repo-workflows-and-cicd-pipelines.md#L167-L174)); Rollback ต้องผ่าน GitOps PR + approval ([03 §3](../docs/03-rollback-and-incident-recovery.md#L60-L68))

**ประเด็น:** เมื่อ Git server, ArgoCD, Registry, KMS หรือ ITSM ล่ม **องค์กรอาจ rollback หรือออก emergency fix ไม่ได้** ซึ่งกระทบ Availability และ Incident Response โดยตรง

**ข้อเสนอแนะ:**
1. จัด Delivery Platform เป็น **Tier-1 System** มี SLO, HA, Backup และ **Registry/Git Mirror** แยก site
2. เขียน **Degraded-Mode Runbook** รายองค์ประกอบ (เช่น ITSM ล่ม → ECAB อนุมัติผ่านช่องทางสำรองที่บันทึกได้ แล้วนำเข้า ITSM ภายหลัง)
3. **Break-Glass Procedure:** credential แบบปิดผนึก (sealed), dual control, จำกัดเวลา, บันทึก session, เปิด incident อัตโนมัติ, ทบทวนภายใน 24 ชม. และให้ ArgoCD reconcile กลับเมื่อระบบฟื้น
4. กำหนด **"Time-to-Rollback" Objective** (เช่น ≤ 15 นาที) และซ้อม Game Day รายไตรมาส

**อ้างอิง:** ISO/IEC 27001:2022 A.5.29–A.5.30 (ICT readiness for business continuity); ประกาศ ธปท. ด้าน IT Risk (หมวด BCP/การจัดการเหตุผิดปกติ)

---

<a id="f-10"></a>
### F-10 — Sigstore Keyless สาธารณะอาจเปิดเผย metadata ภายใน · Medium · S · 🟩🟦

**หลักฐาน:** [02 L82](../docs/02-release-and-artifact-promotion.md#L82) "Keyless/KMS"; [04 L59](../docs/04-governance-and-compliance-gates.md#L59) "Cosign (KMS / Sigstore Keyless)"

**ประเด็น:** การใช้ public-good Sigstore (Fulcio/Rekor) จะบันทึก identity และข้อมูล artifact ลง **transparency log สาธารณะถาวร** ซึ่งอาจเปิดเผยชื่อระบบ/โครงสร้างภายใน

**ข้อเสนอแนะ:** สำหรับ artifact ภายใน ให้ใช้ **KMS/HSM-backed keys** (แยก key ของ Build กับ Promotion, มี rotation policy) หรือ **ติดตั้ง Sigstore แบบ private** — ระบุใน Glossary ว่า "Keyless" หมายถึง private instance เท่านั้น

---

<a id="f-11"></a>
### F-11 — ยังไม่มีมาตรฐาน SLO และ Business KPI · Medium · M · 🟩🟦

**หลักฐาน:** Canary Auto-Abort ([03 L18](../docs/03-rollback-and-incident-recovery.md#L18)) และ SLO-Driven Readiness ([08 L54–L55](../docs/08-platform-automation-and-ai-guardrails.md#L54-L55)) อ้างอิง SLO แต่ไม่มีนิยามว่าใครกำหนด กำหนดอย่างไร

**ข้อเสนอแนะ:** สร้าง **SLO Catalog** ต่อ service (SLI, เป้าหมาย, window, error budget policy) รวม **Business SLI** เช่น อัตราธุรกรรมสำเร็จ, reconciliation mismatch และใช้ **AnalysisTemplate กลาง** ที่ Platform ดูแล — กำหนดเป็นเงื่อนไขก่อนเข้า Golden Path

**อ้างอิง:** Google SRE Workbook (Implementing SLOs, Canarying Releases); DORA capability "Monitoring and observability"

---

<a id="f-12"></a>
### F-12 — การอ้างอิงกฎเกณฑ์ยังกว้าง ไม่มี Control Catalog · Medium · S–M · 🟩

**หลักฐาน:** [README.md L3](../README.md#L3) และ [10 Glossary](../docs/10-glossary.md) อ้าง "ธปท. / PCI-DSS / ISO 27001" แบบกว้างโดยไม่ระบุข้อ; ไม่มีการกำหนดระยะเวลาจัดเก็บหลักฐาน ([04 §4](../docs/04-governance-and-compliance-gates.md#L161) เขียนว่า "ตามที่กฎหมายกำหนด"); ไม่กล่าวถึง PDPA

**ข้อเสนอแนะ:**
1. สร้าง **Control Catalog** ที่มี ID (เช่น `SDLC-SOD-01`) → ข้อกำหนดที่อ้างอิง → วิธีตรวจอัตโนมัติ → หลักฐานที่เก็บ (ตัวอย่างใน [06 §2](06-standards-and-regulatory-mapping.md#2-ตัวอย่างโครงสร้าง-control-catalog))
2. อ้างอิงประกาศ ธปท. **ฉบับปัจจุบัน**: ประกาศ ธปท. ที่ **สกช. 5/2566** เรื่องหลักเกณฑ์การกำกับดูแลความเสี่ยงด้านเทคโนโลยีสารสนเทศของสถาบันการเงินและสถาบันการเงินเฉพาะกิจ (ซึ่ง **ยกเลิก สนส. 21/2562**) — *ให้ Compliance ยืนยันฉบับล่าสุดอีกครั้ง*
3. กำหนด **Evidence Retention Period** เป็นตัวเลขร่วมกับ Compliance/Legal และเพิ่มหัวข้อ PDPA

---

<a id="f-13"></a>
### F-13 — ทางเลือกเครื่องมือหลายตัวต่อหนึ่งความสามารถ · Medium · S · 🟩

**หลักฐาน:** [04 §2.3](../docs/04-governance-and-compliance-gates.md#L50-L60) (Semgrep/SonarQube/Checkmarx, Trivy/Grype/Clair), [04 §2.4](../docs/04-governance-and-compliance-gates.md#L85) (Kyverno **หรือ** OPA), [02 §7](../docs/02-release-and-artifact-promotion.md#L203) (Jenkins/GitLab/GitHub)

**ผลกระทบ:** แต่ละทีมเลือกต่างกัน → รูปแบบหลักฐานไม่เหมือนกัน, policy ต้องเขียนหลายภาษา, ทีม Platform ต้องดูแลหลาย stack

**ข้อเสนอแนะ:** เลือก **"หนึ่งเครื่องมือมาตรฐานต่อหนึ่งความสามารถ"** และเผยแพร่เป็น **Technology Radar** (Adopt/Trial/Hold) — ทางเลือกอื่นต้องขอ exception ผ่าน ARB

---

<a id="f-14"></a>
### F-14 — เอกสารยาวและผสม normative/informative · Medium · M · 🟩

**หลักฐาน:** ประมาณ 260 KB, 10 เอกสาร, 8 variant; ไม่มี version/owner/review cycle/changelog ของตัวมาตรฐาน

**ข้อเสนอแนะ:**
1. แยกเป็น **(ก) Policy สั้น (MUST/SHOULD ตาม RFC 2119/8174)**, **(ข) Role-based Playbooks**, **(ค) Rationale/Design Notes**
2. ทำ **1-page Quick Start** ต่อบทบาท (Dev, QA, RM, SRE, Auditor)
3. ใส่ **Document Control** (เจ้าของ, เวอร์ชัน, วันที่ทบทวนถัดไป, changelog) และ **Exception Register** สำหรับการขอยกเว้นตัวมาตรฐาน
4. เผยแพร่ผ่าน Developer Portal (TechDocs) และทำ docs-as-code lint/link check ใน CI

---

<a id="f-15"></a>
### F-15 — RACI มีหลาย "A" และจำนวน reviewer ไม่สอดคล้อง · Low · S · 🟩

**หลักฐาน:** [04 L18, L22, L24, L28](../docs/04-governance-and-compliance-gates.md#L18-L28) มี Accountable มากกว่า 1 บทบาทในแถวเดียว; [01 L33](../docs/01-branching-strategy.md#L33) ระบุ "2 reviewers (หรือ Tech Lead)" แต่ RACI ระบุ Tech Lead เป็น A/R

**ข้อเสนอแนะ:** 1 กิจกรรมมี **A เพียง 1 บทบาท** (อีกบทบาทเป็น C หรือ R) และกำหนดจำนวน reviewer ตาม **Risk Tier ของ repo** (เช่น Tier-1 Core Financial = 2 reviewers โดย 1 คนเป็น CODEOWNER)

---

<a id="f-16"></a>
### F-16 — Tag `v1.4.1-rollback` ขัดกับลำดับ SemVer · Low · S · 🟩

**หลักฐาน:** [03 L143](../docs/03-rollback-and-incident-recovery.md#L143)

**ประเด็น:** ตาม SemVer 2.0.0 `v1.4.1-rollback` เป็น pre-release และ **มีลำดับต่ำกว่า** `v1.4.1` เครื่องมือที่ sort version จะแสดงผลผิด และชนกับ hotfix `v1.4.1` ที่อาจออกตามมา

**ข้อเสนอแนะ:** บันทึก rollback ใน GitOps/Release Record เป็นหลัก หากต้องติด tag บน `main` ให้ใช้ patch ถัดไปที่ไม่ชนกัน (เช่น `v1.4.1` พร้อม release note ว่าเนื้อหาเท่ากับ `v1.3.0`) หรือใช้ namespace แยก เช่น `rollback/2026-12-27-INC-9921`

---

<a id="f-17"></a>
### F-17 — Rebase Thrash จาก "Require up-to-date" + Stale-Base hard-fail · Medium · S–M · 🟦

**หลักฐาน:** [08 L73–L100](../docs/08-platform-automation-and-ai-guardrails.md#L73-L100)

**ประเด็น:** เมื่อมีหลาย PR รอ merge ทุกครั้งที่ base ขยับ ทุก PR ต้อง update และรัน CI ใหม่ → ทีมเสียเวลาเป็นวงจร

**ข้อเสนอแนะ:** ใช้ **Merge Queue / Merge Train** (ดู [T-02](04-tooling-and-platform-recommendations.md#t-02)) ซึ่งทดสอบ PR บนผลรวมล่าสุดให้อัตโนมัติ — คงหลักประกันเดิมโดยไม่ต้องให้คน rebase ซ้ำ

---

<a id="f-18"></a>
### F-18 — ขั้นตอน Git ที่เสี่ยงสูงยังทำด้วยมือ · Medium · M · 🟦

**หลักฐาน:** [01 §5.2–5.3](../docs/01-branching-strategy.md#L101-L139), [01 §6.2](../docs/01-branching-strategy.md#L156-L162), [03 §4.2 Phase 3](../docs/03-rollback-and-incident-recovery.md#L126-L145)

**ข้อเสนอแนะ:** สร้าง **Release CLI / ChatOps** ที่ทำงานแบบ deterministic และ **ผลลัพธ์เป็น PR เสมอ** ให้มนุษย์อนุมัติ เช่น

```text
rel drop    --release 1.4.0 --ticket PAY-103   # สร้าง revert PR ตาม merge strategy ของ repo
rel recut   --release 1.4.0 --keep PAY-101     # re-cut + archive tag อัตโนมัติ
rel sync    --target release/1.5.0             # sync main + เลือกชุดทดสอบจาก diff
rel hotfix  --incident INC-9921                # แตกจาก prod-live เสมอ (F-06)
rel rollback --env prod --to-previous          # GitOps revert PR + quarantine metadata
```

AI Agent ใน [08](../docs/08-platform-automation-and-ai-guardrails.md) ควร **เรียกใช้ CLI นี้** แทนการรันคำสั่ง Git เองเพื่อให้ผลลัพธ์ทำซ้ำได้

---

<a id="f-19"></a>
### F-19 — ขอบเขตติดตั้ง Admission Control ขัดกับกฎข้อที่ 4 · Low · S · 🟩

**หลักฐาน:** [04 L85](../docs/04-governance-and-compliance-gates.md#L85) ติดตั้ง Kyverno/OPA บน **Staging และ Production** แต่ [04 L90](../docs/04-governance-and-compliance-gates.md#L90) กำหนดให้ปฏิเสธ `0.0.0-dev.*` บน **SIT, UAT**, Staging และ Prod

**ข้อเสนอแนะ:** ติดตั้ง policy engine **ทุก cluster** — DEV เป็น `Audit` mode, SIT ขึ้นไปเป็น `Enforce` — เพื่อจับปัญหาตั้งแต่ต้นน้ำ

---

<a id="f-20"></a>
### F-20 — ยังไม่มี Dependency Hygiene อัตโนมัติ · Medium · S–M · 🟦🟨

**หลักฐาน:** [04 §2.3.1](../docs/04-governance-and-compliance-gates.md#L62-L82) เน้นการรับมือ CVE ด้วย waiver แต่ไม่มีมาตรการป้องกันการสะสมของ dependency เก่า

**ข้อเสนอแนะ:**
1. **Automated Dependency Update** (เช่น Renovate แบบ self-hosted) พร้อม auto-merge สำหรับ patch-level ที่ test ผ่าน (ภายใต้ 4-eyes policy ที่กำหนด)
2. **Golden Base Images** ที่ Platform ดูแล rebuild ทุกสัปดาห์ (minimal/distroless)
3. ใช้ **Reachability Analysis** ลด false positive ก่อนออก waiver
4. KPI: จำนวน waiver ที่ active และอายุเฉลี่ย — สอดคล้อง PCI DSS 6.3.3 (ติดตั้ง patch critical ภายในหนึ่งเดือน)

---

<a id="f-21"></a>
### F-21 — ยังไม่ผลักภาระ Supply-Chain Evidence ไปที่สัญญากับ Vendor · Medium · M · 🟨

**หลักฐาน:** [05 §5](../docs/05-application-adaptations.md#L100-L117) ออกแบบ Intake Pipeline ดีมาก แต่ภาระการตรวจทั้งหมดตกอยู่กับองค์กร

**ข้อเสนอแนะ:** ร่วมกับฝ่ายจัดซื้อ/กฎหมาย เพิ่มเงื่อนไขมาตรฐานในสัญญา: **SBOM (SPDX/CycloneDX) ทุกการส่งมอบ**, **signed artifact + provenance**, **Vulnerability Disclosure & Patch SLA**, **Secure SDLC Attestation**, **Right to Audit** และ **Escrow** สำหรับระบบวิกฤต — สอดคล้องแนวปฏิบัติการบริหารความเสี่ยงจากการใช้บริการบุคคลภายนอกของ ธปท.

---

<a id="f-22"></a>
### F-22 — AI Governance ควรผูกกับกรอบสากลและวัดความแม่นยำ · Low · S · 🟩

**หลักฐาน:** [08 §4](../docs/08-platform-automation-and-ai-guardrails.md#L125-L153) ครบถ้วนดีในด้านสิทธิ์และ privacy

**ข้อเสนอแนะ:** อ้างอิง **ISO/IEC 42001** และ **NIST AI RMF 1.0**; กำหนด **ตัวชี้วัดคุณภาพของ Agent** (precision/recall ของ semantic conflict, อัตรา draft PR ที่ถูกแก้/ปฏิเสธ), **kill-switch ของ Agent** และงบประมาณการใช้งาน — งานวิจัย DORA 2024 พบว่าการเพิ่มการใช้ AI สัมพันธ์กับ delivery stability ที่ลดลง จึงยิ่งยืนยันหลัก "Deterministic Gate Always Wins" ของเอกสาร

---

<a id="f-23"></a>
### F-23 — ยังไม่มีการวัดผล (DORA / Flow Metrics) · **High** · S–M · 🟨🟦

**หลักฐาน:** ไม่พบการกำหนดตัวชี้วัดประสิทธิภาพการส่งมอบในเอกสารใด (มีเพียง MTTR ระดับ incident ใน [03](../docs/03-rollback-and-incident-recovery.md#L73))

**ผลกระทบ:** พิสูจน์ไม่ได้ว่ากลไกใหม่ช่วยหรือเพิ่มภาระ และไม่มีข้อมูลสนับสนุนการขยาย Standard Change

**ข้อเสนอแนะ:**
1. วัด **DORA Software Delivery Metrics**: Change Lead Time, Deployment Frequency, Change Fail Rate, Failed Deployment Recovery Time (และ Rework Rate ตามแนวทาง DORA ล่าสุด)
2. วัด **Flow Metrics เฉพาะของโมเดลนี้**: เวลารออนุมัติต่อด่าน, เวลารอคิว SIT/UAT, จำนวน RC ต่อ release, จำนวน sync PR, % release ที่มี mid-cycle drop, finalize lag, จำนวน/อายุ waiver
3. ทบทวนรายเดือนใน Engineering Ops Review และใช้ข้อมูลนี้ **ขยาย Standard Change Catalog** อย่างมีหลักฐาน (ดู [T-14](04-tooling-and-platform-recommendations.md#t-14), [05 §5](05-target-state-and-roadmap.md#5-kpi--success-measures))

**อ้างอิง:** DORA Metrics Guide (dora.dev)
