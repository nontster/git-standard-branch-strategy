# 04 — Tooling & Platform Recommendations (ข้อเสนอด้านเครื่องมือและแพลตฟอร์ม)

> [!IMPORTANT]
> **เอกสารแนะนำจากผู้ตรวจสอบภายนอก (External Assessor Advisory — Non-Normative)** — ไม่ใช่มาตรฐานบังคับใช้ขององค์กร

[← กลับไปหน้าสรุปการประเมิน](README.md)

> [!NOTE]
> ชื่อผลิตภัณฑ์ในเอกสารนี้เป็น **ตัวอย่างที่มีการใช้งานแพร่หลายและพิสูจน์แล้ว** เพื่อใช้เป็นจุดเริ่มต้นในการคัดเลือก **ไม่ใช่การรับรองหรือแนะนำผู้ขายรายใดรายหนึ่ง** องค์กรควรคัดเลือกผ่านกระบวนการจัดซื้อและประเมินความเสี่ยงตามปกติ โดยใช้เกณฑ์ใน [§1](#1-เกณฑ์คัดเลือกเครื่องมือสำหรับสถาบันการเงิน-fi-selection-criteria) และหลัก **"หนึ่งความสามารถ หนึ่งเครื่องมือมาตรฐาน"** (F-13)

---

## 1. เกณฑ์คัดเลือกเครื่องมือสำหรับสถาบันการเงิน (FI Selection Criteria)

| # | เกณฑ์ | คำอธิบาย / เหตุผล |
| :---: | :--- | :--- |
| 1 | **Deployment Model** | ติดตั้งภายใน (on-prem / private cloud) หรือ SaaS ที่ผ่านการประเมินและเก็บข้อมูลในพื้นที่ที่ยอมรับได้ (data residency) |
| 2 | **Identity & Access** | SSO (OIDC/SAML) กับ IdP องค์กร, RBAC ละเอียด, รองรับ SoD (ผู้แก้ ≠ ผู้อนุมัติ), MFA |
| 3 | **Audit Log** | บันทึก who/what/when ครบ, ส่งออกไป SIEM ได้, ป้องกันการแก้ไข (immutable/WORM) |
| 4 | **Open Standard / Foundation** | อิง open standard (OpenFeature, OpenTelemetry, SPDX/CycloneDX, in-toto, OCI) หรือเป็นโครงการใน CNCF/OpenSSF/Linux Foundation → ลด vendor lock-in |
| 5 | **Support & Viability** | มี commercial support/SLA หรือ community ที่ active, release cadence สม่ำเสมอ, มีแผน security response |
| 6 | **Security Posture** | ผ่าน OpenSSF Scorecard ในระดับที่ยอมรับได้, มี SBOM ของตัวเอง, signed releases |
| 7 | **Third-Party Risk** | ผ่านการประเมินตามแนวทางการใช้บริการจากผู้ให้บริการภายนอกของ ธปท. (สำหรับ SaaS/บริการที่มีนัยสำคัญ), มี exit plan |
| 8 | **Air-gap / Offline Capability** | ทำงานได้เมื่อ internet ขาด (สำคัญสำหรับ signing, policy, flag evaluation) |
| 9 | **Integration** | API/CLI ครบ, รองรับ GitOps (config-as-code), ทำงานร่วมกับ toolchain ปัจจุบัน |
| 10 | **Total Cost of Ownership** | license + infra + คนดูแล — เทียบกับต้นทุนงานมือที่ลดลง |

---

## 2. สรุปรายการเครื่องมือ (Capability Map)

| ID | ความสามารถ | ตัวอย่างที่พิสูจน์แล้ว | แก้ Finding / ข้อจำกัด | ลำดับ |
| :--- | :--- | :--- | :--- | :---: |
| [T-01](#t-01) | Feature Flag Platform | OpenFeature + flagd / Unleash / Flagsmith / GO Feature Flag (self-hosted) | F-01, C1–C3 | Wave 2 |
| [T-02](#t-02) | Merge Queue | GitHub Merge Queue / GitLab Merge Trains / Bors-style | F-17, C12 | Wave 1 |
| [T-03](#t-03) | Release CLI / ChatOps | CLI ภายใน (`rel`) + bot บน Teams/Slack | F-18, F-03 | Wave 1 |
| [T-04](#t-04) | ITSM Change Automation | ServiceNow DevOps Change Velocity / Jira Service Management deployment gating | F-03, C7 | Wave 1 |
| [T-05](#t-05) | Promotion Orchestration | Argo CD + Kargo / Argo Rollouts / Flagger | F-02 | Wave 1–3 |
| [T-06](#t-06) | Ephemeral Env + Service Virtualization | Argo CD ApplicationSet (PR generator), vCluster; WireMock, Microcks, Hoverfly, core-banking/ISO 8583/ISO 20022 simulators | F-04, C5 | Wave 2 |
| [T-07](#t-07) | Test Automation | Playwright, Karate, REST Assured, k6 | F-04, C6 | Wave 1–2 |
| [T-08](#t-08) | Contract Testing | Pact + Pact Broker, Specmatic | C8, F-04 | Wave 2 |
| [T-09](#t-09) | Test Data Management | Synthetic data generators, masking/tokenization pipeline | F-05 | Wave 2 |
| [T-10](#t-10) | Dependency Automation | Renovate (self-hosted) | F-20, C9 | Wave 1 |
| [T-11](#t-11) | Supply-Chain Evidence | in-toto attestations, Kyverno verifyImages, Dependency-Track, GUAC | F-10, F-12 | Wave 1–2 |
| [T-12](#t-12) | Reusable Pipeline Templates + Isolated Runners | Reusable workflows / CI components, Actions Runner Controller (ephemeral) | F-13, F-17 | Wave 1 |
| [T-13](#t-13) | Internal Developer Portal | Backstage (Software Templates, TechDocs, Scorecards) | F-14, B-15 | Wave 3 |
| [T-14](#t-14) | Delivery Metrics & VSM | Apache DevLake, Four Keys, VSM tooling | F-23 | Wave 0–1 |
| [T-15](#t-15) | SLO & Observability | OpenTelemetry, Prometheus, Sloth / Pyrra, OpenSLO | F-11 | Wave 1–2 |
| [T-16](#t-16) | Database DevOps | Liquibase (มีอยู่) + Squawk / SQLFluff lint, Bytebase (ทางเลือก) | docs/07 | Wave 1 |
| [T-17](#t-17) | Policy Engine Consolidation | Kyverno (cluster) + Conftest/OPA หรือ Kyverno CLI (pipeline) | F-13, F-19 | Wave 0–1 |
| [T-18](#t-18) | Signing: KMS/HSM / Private Sigstore | Cosign + Cloud KMS/HSM, private Fulcio/Rekor | F-10 | Wave 1 |

---

<a id="t-01"></a>
## T-01 — Feature Flag Platform (Flags-as-Code)

**เหตุผล:** การไม่มี flag เป็น root cause อันดับหนึ่ง (F-01) — กลไก Selective Release Branch, Atomic Merge/Revert, Re-cut และ re-test ส่วนใหญ่มีไว้ชดเชยการแยก *deploy* กับ *release* ไม่ได้

**สถาปัตยกรรมที่แนะนำ (FI-safe):**

```mermaid
flowchart LR
    Dev["Developer / PO"] -->|"PR แก้ flag file"| GitOps["GitOps Repo (flags/*.yaml)"]
    GitOps -->|"CODEOWNERS: Business Owner + SRE อนุมัติ"| Merge["Merge (signed, audited)"]
    Merge --> Sync["Argo CD sync ConfigMap"]
    Sync --> Flagd["flagd (in-cluster, per env)"]
    App["Application + OpenFeature SDK"] -->|"evaluate (local / sidecar)"| Flagd
    Flagd --> OTel["OpenTelemetry: flag evaluation events"]
    OTel --> SIEM["SIEM / Audit"]
```

- **OpenFeature** (CNCF Incubating) เป็น API มาตรฐานในโค้ด → เปลี่ยน backend ได้โดยไม่แก้โค้ด
- **flagd** อ่านไฟล์ flag จาก GitOps repo → ใช้ **CODEOWNERS/Branch Protection/Signed Commits เดิม** เป็นกลไก SoD และ audit trail (ไม่ต้องสร้างระบบอนุมัติใหม่) และทำงานได้ใน air-gap
- ทางเลือกที่มี UI/สิทธิ์ละเอียดกว่า: **Unleash, Flagsmith, GO Feature Flag** แบบ self-hosted (ทั้งหมดมี OpenFeature provider)

**กฎการใช้ flag (เสนอให้ใส่ในมาตรฐาน):**
1. Flag ใหม่ **default = off** ในทุก environment ที่เป็น prod
2. Release toggle มี **TTL ≤ 90 วัน** — เกินแล้ว pipeline เตือน/บล็อก (flag debt)
3. **≤ 5 active release toggles ต่อ service**
4. **ทดสอบทั้งสองสถานะ** (on/off) ใน CI สำหรับ release toggle
5. การเปิด flag บน prod = *Release decision* → ต้องมี Business Owner อนุมัติ (ผ่าน PR) และบันทึกเชื่อม ITSM record
6. **Kill switch** (ปิด flag) ทำได้โดย SRE ทันทีตาม runbook — ถือเป็น standard change
7. ห้ามใช้ flag เป็นที่เก็บ config ลับหรือ business rule ถาวร (แยก *release / ops / permission toggle* ตาม Martin Fowler's taxonomy)

---

<a id="t-02"></a>
## T-02 — Merge Queue

- ใช้ **GitHub Merge Queue** หรือ **GitLab Merge Trains** บน trunk/`develop`/`release/*` เพื่อทดสอบ PR *บนฐานล่าสุดรวมกับ PR ที่อยู่ข้างหน้า* ก่อน merge จริง
- แก้ปัญหา "stale base" และ "เขียวทีละ PR แต่แดงเมื่อรวมกัน" โดยไม่ต้องให้นักพัฒนา rebase ด้วยมือ
- ทำงานร่วมกับ required status checks และ CODEOWNERS ที่มีอยู่ — ไม่กระทบ SoD

---

<a id="t-03"></a>
## T-03 — Release CLI / ChatOps Bot

ห่อขั้นตอน Git ที่ซับซ้อนในมาตรฐาน (cut, drop, recut, sync, hotfix, finalize, rollback) เป็นคำสั่งเดียวที่ **deterministic, idempotent และตรวจสอบได้**:

```bash
rel cut     --service payments --version 2.14.0          # ตัด release/* + manifest + ITSM draft
rel drop    --release 2.14.0 --feature PAY-1234          # revert atomic + เปิด PR + แจ้ง QA ขอบเขต re-test
rel recut   --release 2.14.0                             # RC ใหม่ + tag บน commit ที่ build จริง
rel sync    --from release/2.14 --to release/2.15        # ancestry sync PR
rel hotfix  --base prod-live --ticket INC-5678           # แตกจาก prod-live เสมอ (F-06)
rel rollback --service payments --to v2.13.4             # GitOps PR ไป digest เดิม
```

- ทุกคำสั่งรันผ่าน **platform identity** ใน pipeline (ไม่ใช่สิทธิ์ส่วนตัว) และ log ลง audit
- เปิดให้เรียกผ่าน **ChatOps** (Teams/Slack) พร้อมการยืนยันสิทธิ์ตามบทบาท
- ลดความต้องการ AI agent สำหรับงานที่เป็น rule-based (F-22)

---

<a id="t-04"></a>
## T-04 — ITSM Change Automation

- เชื่อม pipeline กับ ITSM (เช่น **ServiceNow DevOps Change Velocity**, **Jira Service Management** deployment gating) เพื่อ:
  - สร้าง Change Record อัตโนมัติ พร้อมแนบหลักฐาน (test results, scan, SBOM, approvals, risk score)
  - **Auto-approve Standard Change** ที่ผ่าน policy ครบ และส่ง Normal Change ไปยัง Change Authority ตามระดับความเสี่ยง ([B-06](03-behavioral-and-process-changes.md#b-06))
  - ปิด Change Record อัตโนมัติเมื่อ deploy/bake สำเร็จ หรือเปิด incident เมื่อ rollback
- ผลลัพธ์: CAB ไม่ต้องตรวจเอกสารด้วยมือ, Audit ได้หลักฐานที่สม่ำเสมอ

---

<a id="t-05"></a>
## T-05 — Promotion Orchestration

- **Kargo** (โครงการจาก Akuity ทำงานคู่ Argo CD) หรือ pipeline-driven promotion ที่มีอยู่ — จัดการ "Freight" (digest + config) เลื่อนผ่าน stage พร้อม verification gate
- **Argo Rollouts / Flagger** สำหรับ canary/blue-green พร้อม automated analysis จาก SLO ([T-15](#t-15))
- เป้าหมายระยะยาว: **สถานะ prod อ่านได้จาก GitOps repo + signed tag** เพียงแหล่งเดียว → ลดการพึ่ง "`main` = Prod หลัง Bake" (F-02)

---

<a id="t-06"></a>
## T-06 — Ephemeral Environments + Service Virtualization

**เหตุผล:** SIT ชุดเดียวเป็นข้อจำกัดจริงเฉพาะ *ปลายทาง core banking* — แต่การทดสอบส่วนใหญ่ไม่จำเป็นต้องใช้ปลายทางจริง

| ชั้น | เครื่องมือตัวอย่าง | ใช้ทำอะไร |
| :--- | :--- | :--- |
| Ephemeral env ต่อ PR/release | Argo CD **ApplicationSet (Pull Request generator)**, **vCluster**, namespace-per-PR | ทดสอบ integration ของ service ตนเองโดยไม่แย่ง SIT |
| Service Virtualization | **WireMock**, **Microcks** (CNCF Sandbox), **Hoverfly** | จำลอง REST/gRPC/SOAP/event ของ downstream |
| Protocol / Core-banking simulator | ISO 8583 simulator, ISO 20022 message simulator, simulator จากผู้ขาย core banking | จำลองระบบชำระเงินและ core banking |
| Shared SIT (ของจริง) | คงไว้ | ใช้เฉพาะ end-to-end ที่จำเป็น + จองผ่าน lock/queue ([B-03](03-behavioral-and-process-changes.md#b-03)) |

> [!WARNING]
> Ephemeral env ต้องอยู่ในเครือข่าย non-prod ที่แยกจาก prod และ **ห้ามใช้ข้อมูลจริง** (PCI DSS v4.0.1 Req. 6.5.3–6.5.6, PDPA) — ใช้ข้อมูลจาก [T-09](#t-09)

---

<a id="t-07"></a>
## T-07 — Test Automation

- **UI / E2E:** Playwright (หลาย browser, trace viewer ช่วย debug)
- **API:** Karate หรือ REST Assured — เขียน scenario อ่านง่าย ผูกกับ acceptance criteria
- **Performance:** k6 (scripted, รันใน pipeline ได้)
- **Pipeline:** รัน regression แบบ parallel/sharded บน ephemeral env, แสดงผลเป็น evidence แนบ Change Record ([T-04](#t-04))
- จัดการ flaky test: quarantine อัตโนมัติ + SLA ในการแก้ (ไม่ให้บั่นทอนความเชื่อมั่น)

---

<a id="t-08"></a>
## T-08 — Contract Testing

- **Pact + Pact Broker** (consumer-driven) — ใช้ `can-i-deploy` เป็น gate ก่อน promote ทำให้รู้ว่า version ใดเข้ากันได้โดยไม่ต้องขึ้น SIT
- **Specmatic** สำหรับ contract จาก OpenAPI/AsyncAPI (spec-first)
- ช่วยลดจำนวน release ที่ต้อง coordinate ผ่าน manifest/wave และเป็นเงื่อนไขในการออกจาก release train ([B-11](03-behavioral-and-process-changes.md#b-11))

---

<a id="t-09"></a>
## T-09 — Test Data Management

- **Synthetic data** เป็นค่าเริ่มต้น (สร้างจาก schema/กฎธุรกิจ เช่น เลขบัญชี/บัตรที่ผ่าน checksum แต่ไม่ใช่ของจริง)
- **Masking/Tokenization pipeline** สำหรับกรณีที่ต้องใช้ข้อมูลลักษณะใกล้จริง — ต้อง irreversible, มีการอนุมัติจาก Data Owner และ DPO, บันทึก lineage
- **ห้าม PAN จริงใน pre-prod** (PCI DSS v4.0.1 Req. 6.5.5) และลบ test data/accounts ก่อนขึ้น prod (Req. 6.5.6)
- นโยบายสอดคล้อง **PDPA 2562** (หลักการใช้ข้อมูลเท่าที่จำเป็น, วัตถุประสงค์ชัดเจน)

---

<a id="t-10"></a>
## T-10 — Dependency Automation (Renovate)

- **Renovate แบบ self-hosted** เปิด PR อัปเดต dependency/base image อัตโนมัติ, จัดกลุ่ม, ตั้งเวลา (ไม่ชนช่วง freeze)
- ใช้ร่วมกับ **golden base images** (minimal/distroless) ที่ Platform Team ดูแล → ลด CVE และจำนวน waiver/VEX (C9, F-20)
- สนับสนุน PCI DSS v4.0.1 Req. 6.3.3 (patch ช่องโหว่สำคัญภายในเวลาที่กำหนด)

---

<a id="t-11"></a>
## T-11 — Supply-Chain Evidence

- **in-toto / SLSA provenance** attestations ทุก build; ตรวจด้วย **Kyverno `verifyImages`** ที่ admission ของ **ทุก cluster** (non-prod เริ่มที่ audit → enforce; prod enforce) — F-19
- **Dependency-Track** รวม SBOM ทั้งองค์กร → ตอบคำถาม "ระบบใดใช้ library X version Y" ได้ภายในนาที (กรณี zero-day)
- **GUAC** (OpenSSF) สำหรับ graph ของ supply-chain metadata เมื่อองค์กรเติบโต

---

<a id="t-12"></a>
## T-12 — Reusable Pipeline Templates + Ephemeral Isolated Runners

- **Pipeline templates กลาง** (reusable workflows / CI/CD components) ต่อ archetype — ทีมแอป *เรียกใช้* ไม่ใช่ *คัดลอก* → control เปลี่ยนที่เดียวมีผลทั้งองค์กร
- Version template แบบ SemVer และบังคับ minimum version ผ่าน policy
- **Ephemeral runners** (เช่น Actions Runner Controller บน Kubernetes) — runner ใหม่ทุก job, แยก network ตามระดับความไว้วางใจ (internal vs vendor), ไม่มี credential ค้าง (สอดคล้อง SLSA Build L3 "isolated build")

---

<a id="t-13"></a>
## T-13 — Internal Developer Portal (Backstage)

- **Software Templates:** สร้าง repo ใหม่ที่มี pipeline, CODEOWNERS, branch protection, flag SDK ครบตั้งแต่วันแรก (Golden Path)
- **TechDocs:** เอกสารมาตรฐานจัดตาม journey/บทบาท ([B-15](03-behavioral-and-process-changes.md#b-15))
- **Scorecards:** แสดงระดับการปฏิบัติตามมาตรฐานรายบริการ (เช่น มี SLO, มี contract test, ไม่มี waiver หมดอายุ)
- **Software Catalog:** owner, dependency, ระดับความสำคัญ (criticality) — ใช้ประกอบ risk score ของ change

---

<a id="t-14"></a>
## T-14 — Delivery Metrics (DORA) & Value Stream Mapping

- **Apache DevLake** (Apache Software Foundation) หรือ Four Keys — ดึงข้อมูลจาก Git, CI/CD, ITSM, incident เพื่อคำนวณ **DORA metrics** (Deployment Frequency, Lead Time for Changes, Change Failure Rate, Failed Deployment Recovery Time) + **Rework Rate**
- เพิ่ม **flow metrics** เฉพาะบริบทองค์กร: approvals/release, RCs/release, SIT queue time, finalize lag, sync PR count, waiver count/age
- เริ่มด้วย **Value Stream Mapping workshop** 1–2 วันกับ 2–3 value stream ตัวแทน เพื่อยืนยันตัวเลขจากเอกสาร (เช่น ~10–11 gates) ด้วยข้อมูลจริง — **ต้องทำใน Wave 0** เป็น baseline

---

<a id="t-15"></a>
## T-15 — SLO & Observability

- **OpenTelemetry** เป็นมาตรฐานเก็บ traces/metrics/logs
- **Prometheus** + **Sloth** หรือ **Pyrra** สร้าง SLO และ multi-window burn-rate alerts จาก spec
- **OpenSLO** เป็นรูปแบบ SLO-as-code เก็บใน repo → ผ่าน review/audit เหมือนโค้ด
- SLO catalog เป็น input ของ canary analysis (Argo Rollouts/Flagger) และของ bake gate (F-11)

---

<a id="t-16"></a>
## T-16 — Database DevOps

- คง **Liquibase** ตาม docs/07 และเพิ่ม **lint อัตโนมัติ** (เช่น Squawk สำหรับ PostgreSQL, SQLFluff) ตรวจ pattern อันตราย (lock ยาว, ลบคอลัมน์โดยไม่ผ่าน expand/contract)
- **Bytebase** เป็นทางเลือกเมื่อต้องการ UI review/approval และ drift detection แบบรวมศูนย์
- ทดสอบ migration + rollback บนสำเนา schema (ข้อมูล synthetic) ใน pipeline ทุกครั้ง

---

<a id="t-17"></a>
## T-17 — Policy Engine Consolidation

- เลือก **policy engine หลักหนึ่งตัวต่อชั้น** (แนะนำ **Kyverno** สำหรับ Kubernetes admission + Kyverno CLI หรือ Conftest/OPA ใน pipeline) แทนการเปิดหลายทางเลือก (F-13)
- Policy เก็บเป็น code, มี unit test, versioned, deploy ผ่าน GitOps
- ใช้ **policy reports** เป็นหลักฐาน compliance ต่อเนื่อง (ส่ง SIEM/Dependency-Track/Backstage scorecard)

---

<a id="t-18"></a>
## T-18 — Signing: KMS/HSM หรือ Private Sigstore

- **ค่าเริ่มต้นสำหรับ FI:** Cosign กับกุญแจใน **KMS/HSM** ขององค์กร (FIPS 140-2/3 validated) — ควบคุม key lifecycle, rotation และสิทธิ์ใช้งานได้ชัดเจน
- หากต้องการ keyless: ติดตั้ง **private Fulcio + Rekor** ภายใน — หลีกเลี่ยงการบันทึก metadata ภายใน (ชื่อ repo, identity) ลง transparency log สาธารณะ (F-10)
- Verification policy ที่ admission ตรวจทั้ง signature และ attestation ([T-11](#t-11))

---

## 3. ลำดับการลงทุนที่แนะนำ

```mermaid
flowchart LR
    A["Wave 0-1: Measure and Standardize — T-14 Metrics, T-17 Policy, T-12 Templates, T-02 Merge Queue, T-03 Release CLI, T-10 Renovate, T-18 Signing"] --> B["Wave 1-2: Test and Approve Faster — T-04 ITSM Automation, T-07 Test Automation, T-15 SLO, T-16 DB Lint"]
    B --> C["Wave 2: Decouple Testing — T-01 Feature Flags pilot, T-06 Ephemeral Env, T-08 Contract, T-09 Test Data, T-11 Evidence"]
    C --> D["Wave 3+: Scale and Self-Service — T-01 at scale, T-05 Promotion, T-13 Backstage"]
```

> [!TIP]
> ลงทุนที่ **การวัดผล (T-14)** ก่อนเสมอ — ทำให้ทุกการลงทุนถัดไปพิสูจน์ ROI ได้ และใช้เป็นหลักฐานต่อคณะกรรมการ/ผู้กำกับดูแลว่าการเปลี่ยนแปลงไม่ได้เพิ่มความเสี่ยง
