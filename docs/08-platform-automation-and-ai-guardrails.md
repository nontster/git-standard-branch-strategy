# 08 — Platform Automation & AI-Agent Guardrails

[← กลับไปที่หน้าหลัก (README.md)](../README.md)

เอกสารนี้กำหนดมาตรฐาน **Platform Automation** และ **AI-Agent Guardrails** เพื่อป้องกันความเสี่ยงเชิงปฏิบัติการ 2 จุดสำคัญของโมเดล Post-Bake Finalization (รอ Bake Window ก่อน merge `release/* → main`):

1. **ลืม Merge `release/* → main` หลัง Production ผ่าน Bake Window** ทำให้เกิด **Prod-to-`main` State Drift** ระยะยาว
2. **นักพัฒนา Clone หรือแตก `feature/*` จาก `main` ที่ไม่ใช่เวอร์ชันล่าสุด** (หรือแตก branch ช่วงที่ Production กำลัง bake `release/x.y.z` ซึ่งยังไม่ถูก merge เข้า `main`)

> **หลักการแกนกลาง:** **"Deterministic Platform Guardrails First, AI Agents as Advisory Force Multiplier"** — ใช้ Platform Automation (Deterministic) เป็นตัวบังคับกฎหลัก 100% และให้ AI Agent เข้ามาช่วยลดภาระการรวบรวมหลักฐาน ดักจับความขัดแย้งเชิงความหมาย (semantic conflict) และช่วยร่าง Draft PR ภายใต้กรอบ **Strict SoD** เท่านั้น

---

## 1. หลักการสถาปัตยกรรม 2 ชั้น (Two-Layer Enforcement Model)

| ชั้นกลไก | บทบาทหลัก | คุณสมบัติ | สถานะการใช้งาน |
| :--- | :--- | :--- | :--- |
| **Layer 1: Deterministic Platform Automation** | บังคับ invariant ที่ห้ามพลาด (Auto-Draft PR, Bake Timer, `prod-live` ref, Reconciliation Lock, Stale-Base CI) | Repeatable 100%, Auditable, ไม่มี hallucination | **บังคับใช้เป็นแกนหลัก (Day-1)** |
| **Layer 2: AI Agent Assistants** | งานที่ต้องใช้บริบทและ reasoning (สรุปหลักฐาน bake window, วิเคราะห์ semantic conflict, ช่วยร่าง sync/resolution PR) | Advisory / Draft-Only, ช่วยลด toil และเร่งความเร็วในการ review | **ส่วนเสริม (Opt-In ตาม Governance)** |

### แผนภาพการทำงาน End-to-End (Layer 1 + Layer 2)

```mermaid
sequenceDiagram
  autonumber
  participant Argo as GitOps / Argo Rollouts
  participant Plat as Platform Automation (Layer 1)
  participant Git as App Repo (main / release/*)
  participant AI as AI Agent Suite (Layer 2)
  actor RM as Release Mgr / SRE Lead
  actor Dev as Developer

  Argo->>Plat: Prod rollout 100% Healthy (v1.4.0-rc.1)
  Plat->>Git: Update read-only ref prod-live -> release/1.4.0 commit
  Plat->>Git: Open Draft PR (release/1.4.0 -> main) + Start Bake Timer
  Note over Plat,AI: Bake Window (e.g. 24h or EOD batch cut-off)
  AI->>Plat: Aggregate SLO, Alerts, EOD Reconciliation, ITSM
  AI->>Git: Post Verification Evidence Summary on Draft PR
  Plat->>Git: SLO & Reconcile PASS -> Mark Ready-for-Review + Notify/Escalate
  RM->>Git: Approve & Merge (--no-ff) + Signed Tag v1.4.0
  AI->>Git: Open Draft chore/sync-main-into-* PRs for active branches
  Dev->>Git: Review Draft PR & CI results -> Merge
```

---

## 2. Layer 1: Deterministic Platform Automation (Hard Guardrails)

### 2.1 ป้องกัน "ลืม Merge `release/* → main`" (Automated Finalization Loop)

1. **Event-Driven Auto-Draft PR & Bake Timer:**
   - ทันทีที่ GitOps Controller (เช่น ArgoCD / Argo Rollouts) รายงานว่า Production traffic ถึง `100%` และอยู่ในสถานะ Healthy ให้ Platform Automation เปิด **Draft Finalization PR** (`release/x.y.z → main`) อัตโนมัติทันที
   - เริ่มจับเวลา **Bake Timer** (เช่น 24 ชั่วโมง หรือรอ event ยืนยันว่าจบ EOD financial batch cut-off) และผูก ticket อ้างอิงกับ PR — **หากมี P1 hotfix deploy ทับระหว่าง Bake Window การอัปเดต `prod-live` จะรีเซ็ต Bake Timer สำหรับ commit ของ hotfix** ([03-rollback-and-incident-recovery.md](03-rollback-and-incident-recovery.md))
2. **SLO-Driven Readiness & Escalation:**
   - เมื่อครบ Bake Window และผลตรวจจาก Monitoring (Prometheus SLO / error rate / latency) รวมถึง Financial Reconciliation = `PASS` ให้ automation เปลี่ยนสถานะ PR เป็น **Ready-for-Review** อัตโนมัติ
   - ส่งแจ้งเตือนไปยัง Release Manager และ SRE Lead (ผ่าน Slack/Teams/ITSM) และตั้ง **Escalation SLA** (เช่น แจ้งซ้ำและ escalate หัวหน้าทีมหาก PR ยังไม่ถูก merge เกิน 4 ชั่วโมงหลังครบ bake window)
3. **Hard Gate — Prod-vs-`main` Reconciliation Lock:**
   - เพิ่ม CI/CD gate เปรียบเทียบ revision/digest ที่รันจริงบน `envs/prod` กับ commit บน `origin/main`
   - หากมี release ที่ผ่าน Bake Window ไปแล้วแต่ยังไม่ได้ merge เข้า `main` ระบบจะ **BLOCK การตัด `release/*` รอบใหม่ หรือ BLOCK การ promote รอบถัดไปขึ้น Staging/Prod** จนกว่ารอบเก่าจะถูก finalize เรียบร้อย
   - *(สำหรับ Coupled Multi-Repo Release ใน [02-release-and-artifact-promotion.md](02-release-and-artifact-promotion.md): ให้รอ **ทุก component ใน `release-manifest.yaml`** ผ่าน Bake Window ครบทั้งชุดก่อน จึงเปลี่ยน Draft PR เป็น Ready-for-Review และ finalize เข้า `main` พร้อมกัน)*

### 2.2 ป้องกัน "Clone / แตก Branch จาก `main` ที่ไม่ใช่เวอร์ชันล่าสุด" (Stale-Base Prevention)

1. **Read-Only Ref `prod-live` ชี้ตรง Production จริง:**
   - ให้ CD pipeline อัปเดต read-only tag/ref ชื่อ `prod-live` *(หรือ `<service>/prod-live` สำหรับ Golden Path 2 Monorepo ตาม [06-monorepo-paved-road.md](06-monorepo-paved-road.md))* ให้ชี้ไปยัง commit ที่รันอยู่บน Production จริงเสมอ (เมื่อ rollout Healthy 100% เท่านั้น แม้ยังอยู่ในช่วง Bake Window ที่ `release/x.y.z` ยังไม่ merge เข้า `main`)
   - ทำให้ทุกเครื่องมือ (CI, CLI, Backstage, AI Agent) ตรวจพบทันทีเมื่อ `prod-live != origin/main`
2. **Developer Portal (Backstage) / Internal CLI Scaffolding & Git Hooks:**
   - ให้ Developer สร้าง `feature/*` และ `hotfix/*` ผ่าน Internal CLI หรือ Developer Portal แทนการรัน `git checkout -b` จาก local clone เก่า
   - บังคับ `git fetch` และเปรียบเทียบ local `HEAD` กับ `origin/main` และ `prod-live` ก่อนเริ่มงาน:
     - สำหรับ `feature/*`: หาก local ล้าหลังให้บังคับ sync และหากอยู่ในช่วง Bake Window (`prod-live != origin/main`) ให้แสดง banner เตือนชัดเจนว่า Production กำลังรัน `release/x.y.z` อยู่
     - **สำหรับ `hotfix/*`:** **บังคับใช้ `prod-live` (หรือ `<service>/prod-live`) เป็น base เสมอ** — ปฏิเสธ/บล็อกการสร้าง `hotfix/*` จาก `main` หาก `prod-live != origin/main` (ป้องกัน unauthorized functional rollback ตาม [03-rollback-and-incident-recovery.md](03-rollback-and-incident-recovery.md))
3. **CI Stale-Base & `prod-live` Ancestry PR Check:**
   - เปิด Git Branch Protection *"Require branches to be up to date before merging"*
   - เพิ่ม CI check บนทุก `feature/*`, `release/*` และ **`hotfix/*`** PR เพื่อตรวจความสดใหม่ของ base branch, บังคับให้ `hotfix/*` มี `prod-live` เป็น ancestor และติด label `stale-base` อัตโนมัติทันทีที่ `origin/main` หรือ `prod-live` ขยับ:

```bash
# ตัวอย่างแนวคิด CI Stale-Base, Bake-Window & Hotfix Base Check
BRANCH_NAME="${GITHUB_HEAD_REF:-$(git rev-parse --abbrev-ref HEAD)}"
git fetch origin main --tags

# 1. กรณี hotfix/* — บังคับต้องมี prod-live เป็น ancestor เสมอ (Fail-Closed)
if [[ "$BRANCH_NAME" == hotfix/* ]]; then
  PROD_LIVE="$(git rev-parse --verify refs/tags/prod-live^{commit})" || {
    echo "BLOCKED: missing refs/tags/prod-live; cannot verify hotfix base."
    exit 1
  }
  if ! git merge-base --is-ancestor "$PROD_LIVE" HEAD; then
    echo "BLOCKED: hotfix branch must be based on prod-live ($PROD_LIVE), not stale main."
    exit 1
  fi
  echo "PASS: hotfix branch includes prod-live ($PROD_LIVE)."
  exit 0
fi

# 2. กรณี feature/* / release/* — ตรวจว่ามี commit ล่าสุดของ main หรือยัง
if ! git merge-base --is-ancestor origin/main HEAD; then
  echo "STALE-BASE: Branch is behind origin/main. Please sync/rebase."
  # แนบ label "stale-base" ผ่าน Git platform API
  exit 1
fi

# 3. เตือนกรณี Production กำลัง bake release ที่ยังไม่ merge เข้า main
if git rev-parse --verify -q refs/tags/prod-live > /dev/null; then
  if [ "$(git rev-parse refs/tags/prod-live^{commit})" != "$(git rev-parse origin/main)" ]; then
    echo "WARNING: Active bake window detected (prod-live != origin/main)."
    echo "For feature/*: check schema/API deps on baking release. For hotfix/*: MUST branch from prod-live."
  fi
fi
```

---

## 3. Layer 2: AI Agent Assistants (Context-Aware Automation)

AI Agent ทำหน้าที่เสริม Layer 1 ในงานที่ต้องอ่านและสังเคราะห์ข้อมูลหลายแหล่ง โดยมี **3 บทบาทหลัก** ที่ให้ผลตอบแทนสูงในบริบทสถาบันการเงิน:

| บทบาท AI Agent | ปัญหาที่ช่วยแก้ | การทำงานหลัก (Output) |
| :--- | :--- | :--- |
| **1. Release Finalization Agent** | ลืมปิดรอบหรือเสียเวลาไล่รวบหลักฐานจากหลาย dashboard หลัง Bake Window | รวบรวมสัญญาณจาก Argo Rollouts, Prometheus (error/latency delta), Alertmanager, EOD reconciliation และ ITSM แล้วโพสต์ **Verification Evidence Summary** ลงบน Finalization Draft PR — หากพบ anomaly ระหว่าง bake จะระงับสถานะ Ready-for-Review พร้อมสรุปอาการเบื้องต้นให้ SRE |
| **2. Semantic Drift & Conflict Agent** | Dev แตก branch ช่วง Bake Window หรือจาก `main` เก่าแล้วชนเชิง logic (แม้แก้คนละไฟล์) | วิเคราะห์ diff เชิงความหมายของ open `feature/*` เทียบกับ `release/*` ที่กำลัง bake และ `main` ที่เพิ่ง finalize เพื่อตรวจจับการแก้ **API contract, DTO, DB table หรือ business rule เดียวกัน** แล้วคอมเมนต์เตือนล่วงหน้าใน PR / Slack |
| **3. Assisted Sync & Conflict Resolution Agent** | Active `release/*` หรือ `feature/*` ติด `main`-ancestry gate หลัง release/hotfix เข้า `main` | เปิด Draft PR `chore/sync-main-into-<target>` ให้อัตโนมัติ; หากเกิด merge conflict จะอ่านเจตนาจาก Jira Ticket + PR diff ทั้งสองฝั่งเพื่อเสนอ **Draft Resolution + คำอธิบายเหตุผล** พร้อมสั่งรัน CI tests ให้ Dev เป็นผู้ตรวจสอบและตัดสินใจ |

---

## 4. Banking-Grade AI Agent Governance & Compliance Guardrails (Non-Negotiable)

การนำ AI Agent เข้ามาทำงานใน SDLC ของสถาบันการเงินต้องปฏิบัติตามมาตรการกำกับดูแลต่อไปนี้โดยไม่มีข้อยกเว้น:

### 4.1 Strict SoD & Least-Privilege RBAC Matrix

| การกระทำ (Action) | สิทธิ์ของ AI Agent | เงื่อนไข / การควบคุม |
| :--- | :---: | :--- |
| Read source code, diffs, Jira/ITSM tickets, metrics (masked) | **Allowed** | เฉพาะ repository / scope ที่ได้รับมอบหมาย |
| Open **Draft PR** (เช่น `chore/sync-main-into-*`) | **Allowed** | สร้างในนาม dedicated service identity เท่านั้น |
| Post PR Comment, Evidence Summary, Label (`stale-base`) | **Allowed** | ระบุชัดเจนว่าเป็นข้อความที่สร้างโดย AI Agent |
| Trigger CI Test / Drift Check | **Allowed** | เฉพาะ Non-Prod CI pipelines |
| Approve PR (ทุก branch) | **X (Prohibited)** | ต้องเป็นมนุษย์ผ่าน 4-eyes review เท่านั้น |
| Merge เข้า `main`, `release/*`, `hotfix/*` หรือ GitOps Repo | **X (Prohibited)** | บล็อกด้วย Branch Protection & `CODEOWNERS` |
| Push image เข้า Prod Registry หรือ deploy Staging/Prod | **X (Prohibited)** | ทำได้เฉพาะ Automated Promotion Gate + SRE/Ops |
| แก้ไข `.ci/`, `CODEOWNERS`, หรือ `.security/cve-waivers.yaml` | **X (Prohibited)** | ห้าม Agent ลด/ปิดหรือขอ waiver ใน security gate เอง |
| Override Change Freeze หรือ Compliance Gate | **X (Prohibited)** | ต้องผ่าน ECAB approval โดยมนุษย์เท่านั้น |

### 4.2 Deterministic Gate Always Wins
- ทุก branch/commit ที่ AI Agent ร่างขึ้น **ไม่มีข้อยกเว้นใดๆ** — ต้องผ่าน 4-eyes human review, `CODEOWNERS`, Unit/Contract Tests, SAST/SCA/Secret Scan และ `main`-ancestry gate เช่นเดียวกับโค้ดที่นักพัฒนาเขียนเอง

### 4.3 Data Privacy, Enterprise LLM Boundary & Prompt Injection Defense
1. **Private / Zero-Retention LLM Boundary:** ต้องประมวลผลผ่าน Enterprise / On-Prem / Private Cloud LLM endpoint ที่มีข้อตกลง Zero Data Retention (ห้ามส่ง source code, internal architecture หรือ logs ออกไปยัง public SaaS ที่นำไปใช้ train โมเดล)
2. **Secret & PII Redaction Layer:** บังคับผ่านตัวกรองลบ secrets, tokens, keys และข้อมูลส่วนบุคคล (PII/PCI) จาก log หรือ ticket ก่อนส่งเข้า context ของ LLM
3. **Prompt Injection Defense:** แยกข้อมูลที่ไม่น่าเชื่อถือ (**untrusted data**: PR comments, commit messages, Jira descriptions, log lines) ออกจาก system instructions อย่างเคร่งครัด และบังคับ tool call allowlist ฝั่ง platform เพื่อไม่ให้ข้อความใน PR สั่ง Agent ทำงานนอกขอบเขตได้

### 4.4 AI Auditability & Attribution
- แยก **Service Identity** ของแต่ละ Agent ให้ชัดเจน (เช่น `ai-release-bot`, `ai-sync-bot`) ห้ามใช้ personal token ของ Dev/SRE
- บันทึก immutable audit record (Agent version, timestamp, prompt/context hash, tool calls ที่เรียกใช้, output summary และ **ตัวตนของ Human Reviewer/Approver** ที่ยืนยันผล) เก็บเข้า **Audit Evidence Package** ตาม [04-governance-and-compliance-gates.md](04-governance-and-compliance-gates.md)

---

## 5. Phased Adoption Roadmap

```mermaid
flowchart LR
  P1["Phase 1: Deterministic Platform Guardrails"] --> P2["Phase 2: Read-Only Advisory AI Agents"]
  P2 --> P3["Phase 3: Assisted Draft-PR AI Agents (Human SoD)"]
```

1. **Phase 1 — Deterministic Platform Guardrails (ทำก่อนเป็นมาตรฐานพื้นฐาน):** เปิดใช้งาน `prod-live` ref, Auto-Draft Finalization PR, Bake Timer + Escalation SLA, Prod-vs-`main` Reconciliation Lock, Internal CLI/Portal scaffolding และ CI Stale-Base Check
2. **Phase 2 — Read-Only Advisory AI Agents:** เปิดใช้ **Release Finalization Agent** (โพสต์ Verification Evidence Summary) และ **Semantic Drift & Conflict Agent** (แจ้งเตือน conflict เชิงความหมาย) โดยยังไม่มีสิทธิ์เปิด PR หรือเขียน branch
3. **Phase 3 — Assisted Draft-PR AI Agents:** ขยายสู่ **Assisted Sync & Conflict Resolution Agent** ที่เปิด Draft PR และเสนอ conflict resolution ให้ Dev/Release Manager รีวิวและกด merge ภายใต้ 4-eyes SoD และ Audit Archive เต็มรูปแบบ
