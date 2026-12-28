# 04 — Governance & Compliance Gates

[← กลับไปที่หน้าหลัก (README.md)](../README.md)

เอกสารนี้กำหนดมาตรการกำกับดูแลระดับธนาคาร (**Full Banking-Grade Segregation of Duties**), กลไก **Compliance-as-Code** ที่บังคับใช้ด้วยระบบอัตโนมัติ, Checklist ของทุกด่าน (Environment Gate) และรายการหลักฐานสำหรับตรวจสอบ Audit (เช่น ธปท. / BOT, PCI-DSS, ISO/IEC 27001, External Audit)

---

## 1. Segregation of Duties (SoD) RACI Matrix

**ความหมาย:** `R` = Responsible (ผู้ลงมือ), `A` = Accountable (ผู้อนุมัติ/รับผิดชอบ), `C` = Consulted, `I` = Informed, **`X` = ห้ามโดยเด็ดขาด (Prohibited by Technical Control)**

| กิจกรรมสำคัญ | Dev | Tech Lead / Peer Reviewer | QA Lead | Business Owner | AppSec | Release Manager | CAB / ECAB | SRE / Prod Ops |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| พัฒนาโค้ดบน `feature/*` | **R** | C | I | I | C | I | I | I |
| Approve PR ของตัวเอง (Self-Approval) | **X** | **X** | **X** | **X** | **X** | **X** | **X** | **X** |
| 4-eyes Review & Merge เข้า `release/*` | I | **A/R** | C | I | C | C | I | I |
| ถอด Feature กลางคัน (Drop/Defer) | R | C | C | **A** | I | **A/R** | I | I |
| Approve Promote → **SIT** | I | **A/R** | C | I | I | I | I | I |
| Approve Promote → **UAT** | **X** | C | **A/R** | C | I | I | I | I |
| UAT Business Sign-off | **X** | I | C | **A/R** | I | I | I | I |
| Approve Promote → **Staging** | **X** | I | **A** | I | C | **A/R** | I | C |
| Push Image เข้า **Prod Registry** | **X** | **X** | **X** | **X** | **X** | **X** | **X** | **X** *(System Gate Only)* |
| Security Exception / Risk Acceptance | **X** | C | I | **A** | **A/R** | C | I | I |
| Approve Change Request (CR) → **Prod** | **X** | I | C | C | C | R | **A** | C |
| Merge GitOps PR & Deploy **Prod** | **X** | I | I | I | I | C | I | **A/R** |
| Emergency Rollback on Prod | **X** | C | I | I | I | C | I | **A/R** |
| Post-Deploy Finalize (`release/*` → `main`) | I | C | I | I | I | **A/R** | I | **A** |

> **หลักการสำคัญของ SoD:** ผู้ที่เขียนโค้ด (Dev) ต้องไม่สามารถ (1) approve PR ของตนเอง, (2) แก้ไข pipeline security gate ได้เอง, (3) push artifact เข้า Prod Registry และ (4) อนุมัติหรือ deploy ขึ้น Staging / Production
>
> **ข้อบังคับสำหรับ Platform Bots & AI Agents:** บอทและ AI Agent ต้องทำงานภายใต้กรอบ **Draft / Advisory Only** ตาม SoD เดียวกัน — ห้าม approve PR, ห้าม merge เข้า `main` / `release/*` / `hotfix/*`, ห้ามแก้ไข gate config หรือ override compliance gate โดยเด็ดขาด (ดู [08-platform-automation-and-ai-guardrails.md](08-platform-automation-and-ai-guardrails.md))

---

## 2. Technical Enforcement Controls (Compliance as Code)

ไม่พึ่งพาแค่ "ความสมัครใจ" หรือ "คู่มือกระดาษ" — ทุกกติกาต้องถูกบังคับด้วยระบบอัตโนมัติ:

### 2.1 Git Branch Protection & CODEOWNERS
- บังคับเปิด **Require Pull Request before merging**, **Dismiss stale reviews on new push**, และ **Require Signed Commits (GPG/SSH/Sigstore)** บน `main`, `release/*`, `hotfix/*` และทุก branch ของ GitOps Repo
- **App Repo:** ปิดสิทธิ์ direct push / force-push / delete สำหรับทุกคน (รวมถึง admin ยกเว้น Break-Glass ที่มี audit log)
- **GitOps Repo:** แยกไฟล์ `CODEOWNERS` ราย environment เพื่อบังคับ SoD ทางเทคนิค และตั้ง CI check ให้ตรวจว่า **`envs/prod` เปลี่ยนได้เฉพาะ digest ที่มีอยู่ใน `prod-registry` เท่านั้น**

### 2.2 Ticket Traceability Validation
- CI check ตรวจสอบว่าชื่อ branch, PR title และ merge commit อ้างอิง **Ticket ID ที่ถูกต้องและมีสถานะเหมาะสม** ใน ITSM / Jira (เช่น `[PAY-1042]`, `[INC-9921]`, `[CHG-44102]`)

### 2.3 Security & Quality Gates Matrix

| Gate | เครื่องมือ/มาตรฐานตัวอย่าง | บล็อกที่ Stage | เกณฑ์ผ่าน (Pass Threshold) |
| :--- | :--- | :--- | :--- |
| **Unit Test & Coverage** | JUnit / Jest / Go test + SonarQube | PR → `release/*`, CI Build | Pass 100%, New Code Coverage >= 80%, No Blocker/Critical Code Smells |
| **Secret Scanning** | Gitleaks / TruffleHog | Every Commit & PR | **0** leaked secrets/credentials |
| **SAST** | Semgrep / SonarQube / Checkmarx | PR & CI Build | **0** Critical/High unmitigated findings |
| **SCA (Dependencies)** | Trivy / Snyk / Dependency-Track | CI Build | **0** Critical/High CVE (หรือมี Security Exception ที่ยังไม่หมดอายุ) |
| **IaC / Manifest Scan** | Checkov / KubeLinter / Trivy Config | GitOps PR | **0** Critical misconfigurations (เช่น privileged container, root user) |
| **Container Image Scan** | Trivy / Grype / Clair | CI Build & Registry Gate | **0** Critical/High fixable CVE |
| **SBOM Generation** | Syft (SPDX / CycloneDX JSON) | CI Build | สร้างและแนบเข้ากับ image digest เดียวกันใน Registry |
| **Image Signing** | Cosign (KMS / Sigstore Keyless) | CI Build & Promotion Gate | Valid cryptographic signature + provenance (SLSA attestation) |
| **DAST / API Security** | OWASP ZAP / API Sec suite | SIT / Staging | **0** Critical/High findings ก่อนเข้า Prod |

#### 2.3.1 CVE Exception & VEX-as-Code Policy (รองรับ Unfixable / False-Positive CVE)

เพื่อป้องกัน build pipeline และ P1 Hotfix ติดค้างจากเกณฑ์ `0 Critical/High CVE` เมื่อ upstream library ยังไม่มี patch หรือเป็น false positive / unreachable code — **ห้ามปิด scanner หรือลด threshold เอง** ให้ใช้กระบวนการ waiver แบบตรวจสอบได้ดังนี้:

```yaml
# .security/cve-waivers.yaml (หรือแนบในรูป CycloneDX VEX)
waivers:
  - cve_id: CVE-2026-XXXXX
    package: "org.example:legacy-lib@1.2.3"
    status: no_upstream_fix          # not_affected | no_upstream_fix
    justification: "Transitive dependency; vulnerable code path unreachable behind WAF."
    compensating_control: "WAF rule #4021 active; internal network isolation."
    ticket_id: SEC-2026-1184
    approved_by: "@appsec-team"
    expires_at: "2027-01-24"         # Critical <= 30 วัน, High <= 90 วัน
```

1. **Waiver / VEX-as-Code:** บันทึกข้อยกเว้นไว้ใน repo (`.security/cve-waivers.yaml` หรือ CycloneDX VEX) เพื่อให้ CI อ่านและตรวจสอบอัตโนมัติ แทนการกด ignore แบบไร้ร่องรอยใน UI
2. **SoD via `CODEOWNERS`:** Dev สามารถเปิด PR ขอ waiver ได้ แต่ต้องให้ `@appsec-team` (และ Business Risk Owner สำหรับความเสี่ยงสูง) เป็นผู้อนุมัติเท่านั้น (Dev ห้าม approve waiver ของตัวเอง)
3. **Mandatory TTL & Auto Re-Block:** ทุก waiver ต้องกำหนดวันหมดอายุชัดเจน (**Critical ≤ 30 วัน**, **High ≤ 90 วัน**) — เมื่อครบกำหนด CI จะกลับมา **BLOCK** อัตโนมัติหากยังไม่มีการแก้ไขหรือต่ออายุอนุมัติใหม่
4. **P1 Emergency Temporary Waiver:** กรณี P1 Hotfix ติด unfixable CVE ให้ AppSec On-Call และ ECAB อนุมัติ Temporary Waiver (**TTL ≤ 7 วัน**) พร้อมระบุแผน remediation ไว้ใน Post-Implementation Review (PIR)

### 2.4 Kubernetes Admission Control (Policy Engine)
ติดตั้ง **Kyverno** หรือ **OPA Gatekeeper** บนคลัสเตอร์ Staging และ Production เพื่อบังคับกฎในระดับ Runtime (Zero Trust Deployment):

1. **Trusted Registry Only:** Production Cluster อนุญาตเฉพาะ image ที่มาจาก `prod-registry.internal/...` เท่านั้น (บล็อก `nonprod-registry` และ public registries ทั้งหมด)
2. **Digest Pinning Enforcement:** ปฏิเสธทุก Pod/Deployment ที่ไม่ได้ระบุ `@sha256:...`
3. **Signature Verification:** ตรวจสอบ Cosign signature ของ image digest เทียบกับ KMS Public Key ขององค์กรก่อนอนุญาตให้สร้าง Pod
4. **No Dev Artifact in Non-Dev Clusters:** ปฏิเสธ image ที่มี tag/label `0.0.0-dev.*` บนคลัสเตอร์ SIT, UAT, Staging และ Prod

### 2.5 `main`-Ancestry Sync Gate
ใน CI/Promotion pipeline ของ `release/<x.y.z>`:
```bash
# บังคับตรวจสอบก่อน Promote ขึ้น Staging หรือ Prod
git fetch origin main
git merge-base --is-ancestor origin/main HEAD || {
  echo "BLOCKED: release branch is missing latest commits/hotfixes from main."
  exit 1
}
```
หากล้มเหลว ระบบจะบล็อกการ Promote ทันทีจนกว่าทีมจะ merge `main` ล่าสุดเข้า `release/<x.y.z>` และ re-test

### 2.6 Automated Change Freeze Gate & Standard Change Path (รองรับ Change Freeze & รอบ CAB ช้า)

1. **Automated Change Freeze Window Gate:** ฝังปฏิทิน Change Freeze (เช่น สิ้นเดือน, วันเงินเดือนออก, ปิดงบ, เทศกาล) ลงใน CD / Registry Promotion Gate เพื่อบล็อกการ promote ขึ้น Production โดยอัตโนมัติ
   - ระหว่าง Freeze **ยังอนุญาต**ให้ build/test บน Non-Prod และรัน Scheduled Drift Check ตาม [01-branching-strategy.md](01-branching-strategy.md)
   - การ override เพื่อขึ้น Production ในช่วง Freeze ทำได้เฉพาะเมื่อแนบ **Approved ECAB Ticket** และระบบจะบันทึกเหตุการณ์ override ลง Audit Log อัตโนมัติ
2. **Standard Change Path (ลด Large-Batch Bottleneck จากรอบ CAB ช้า):** จำแนกประเภทการเปลี่ยนแปลงให้ชัดเจนเพื่อลดงานค้างรอรอบ CAB และลดขนาด release batch

| ประเภทการเปลี่ยนแปลง (Change Type) | ตัวอย่างขอบเขต | การอนุมัติ (Change Gate) | Security / Review / Staging Gates |
| :--- | :--- | :--- | :--- |
| **Standard Change (Pre-Approved)** | Low-risk patch, non-breaking config update, dependency bump ที่มี automated regression ผ่านครบและอยู่ใน whitelist ของ CAB | ใช้ **Pre-Approved Template** + Release Manager verify *(ไม่ต้องรอรอบ CAB รายสัปดาห์)* | **บังคับครบ 100%** (4-eyes review, Security/SBOM/Signing, Staging verification, SoD) |
| **Normal Change** | Feature release ปกติ, DB Expand/Contract migration, API change, หรือระบบที่กระทบธุรกรรมหลัก | **CAB Approval** ตามรอบปกติ + UAT Business Sign-off | **บังคับครบ 100%** |
| **Emergency Change** | P1/P0 Hotfix หรือ override ช่วง Change Freeze | **ECAB Approval** + PIR/RCA ภายใน 24–48 ชม. | **บังคับครบ 100%** (ห้ามข้าม Security/Signing/Staging) |

### 2.7 Prod Descendant Gate (Registry Promotion Gate — Fail-Closed)

เพื่อป้องกัน **Regression Ghost** และ **unauthorized functional rollback** ทุกกรณี (ทั้ง `release/*` และ `hotfix/*` — เช่น กรณีมีคนแตก hotfix จาก `main` ระหว่าง Bake Window หรือ `release/1.5.0` ถูกตัดก่อนที่ hotfix บน `prod-live` จะเข้า `main`) ให้บังคับใช้ **Prod Descendant Gate** ใน **Registry Promotion Gate** (`registry-promote-gate`):

- **กติกาบังคับ:** source commit SHA ของ artifact ที่จะ promote ขึ้น Production **ต้องเป็นลูกหลานของ `prod-live`** (ใน Golden Path 2 Monorepo ใช้ `<service>/prod-live` ตาม [06-monorepo-paved-road.md](06-monorepo-paved-road.md))
- **แหล่งข้อมูลที่เชื่อถือได้:** candidate commit SHA **ต้องอ่านจาก signed SLSA provenance ของ `image@sha256:...` เท่านั้น** — ห้ามรับจาก input ของผู้ใช้หรือ PR metadata
- **Fail-Closed & Audit:** หากไม่สามารถอ่าน provenance/ref ได้ หรือไม่เป็น descendant ให้ **BLOCK ทันที** และบันทึกผลการตรวจลง Audit Evidence Package
- **ข้อยกเว้นเดียว:** **Declared Rollback** ที่ระบุชัดเจนใน Incident/Change Ticket ที่อนุมัติแล้ว (เช่น ถอยกลับ digest ของ `v1.3.0`) — ต้องบันทึก Ticket ID และตัวตนของผู้อนุมัติเป็นหลักฐาน

```bash
# Prod Descendant Gate (แนวคิด) — รันใน registry-promote-gate (isolated, fail-closed)
git fetch origin --tags
PROD_LIVE="$(git rev-parse refs/tags/prod-live^{commit})"
# สำหรับ Golden Path 2 Monorepo: refs/tags/<service>/prod-live^{commit}
CANDIDATE="<source commit SHA อ่านจาก signed SLSA provenance ของ image@sha256:...>"

if ! git merge-base --is-ancestor "$PROD_LIVE" "$CANDIDATE"; then
  if [ "<มี declared rollback ticket ที่อนุมัติแล้ว>" = "true" ]; then
    echo "ALLOWED: declared rollback (<ticket-id>, approved-by=<approver>) — recorded as audit evidence"
  else
    echo "BLOCKED: candidate is not a descendant of prod-live (would drop changes running in Production)."
    exit 1
  fi
fi
echo "PASS: candidate $CANDIDATE is a descendant of prod-live $PROD_LIVE."
```

---

## 3. Environment Promotion Gate Checklist

| Gate / Environment | Entry Criteria | Mandatory Evidence | Approver |
| :--- | :--- | :--- | :--- |
| **DEV** | Ticket created, branch from `main` | CI build pass, Secret scan pass | Automated |
| **SIT** | Atomic feature merges into `release/*`, `vX.Y.Z-rc.N` built & signed | Unit/SAST/SCA/Container Scan, SBOM, Cosign Sig, Digest pin | Tech Lead / CI Gate |
| **UAT** | SIT Integration + Contract tests pass on exact digest | SIT Test Report, Defect triage summary, DAST (if applicable) | QA Lead |
| **Staging** | UAT passed + Business Sign-off (หรือ Exception ตามนโยบายสำหรับ `rc.N+1`) | UAT Sign-off record, `main`-ancestry pass, Release Scope Manifest | QA Lead + Release Manager |
| **Prod** | Staging passed (Smoke, Regression, Load, Failover) + CR approved + **Prod Descendant Gate pass** | Staging Report, Zero Critical/High CVE, Registry Promotion Attestation, **Prod Descendant Gate attestation (SLSA provenance vs `prod-live`)**, Approved CAB CR, Rollback Plan | Business UAT + CAB + SRE Prod Ops |
| **P1 Hotfix → Prod** | Incident P1 declared, minimal fix on `hotfix/*` (**base: `prod-live`**), `vX.Y.Z-hf.N` | Mandatory Security/SBOM/Sign, Staging Smoke & Regression, **Prod Descendant Gate pass (or approved rollback ticket)**, ECAB Approval | ECAB + Incident Commander + SRE Prod Ops |

---

## 4. Audit Evidence Package Specification

สำหรับทุก Release ที่ขึ้น Production ระบบ CI/CD และ GitOps ต้องรวบรวมและเก็บบันทึกข้อมูลต่อไปนี้ไว้ใน **Immutable Storage (WORM / Audit Archive)** ตามระยะเวลาจัดเก็บที่กฎหมายและ ธปท. กำหนด:

1. **Release Identity & Scope:** `vX.Y.Z`, `vX.Y.Z-rc.N`/`hf.N`, Git Commit SHA, Diff ระหว่าง `vX.Y.(prev)` กับ `vX.Y.Z` และรายการ Ticket IDs ทั้งหมด (รวมถึง feature ที่ถูก drop กลางคันพร้อมผู้อนุมัติ)
2. **Code Review & Approval Logs:** รายชื่อ Author, Peer Reviewers, Timestamp ของทุก PR ทั้งใน App Repo และ GitOps Repo (พิสูจน์ 4-eyes และ SoD)
3. **Artifact Integrity & Supply Chain:** Exact `image@sha256:...`, Build Pipeline Run Log (immutable), SAST/SCA/Container Scan Reports, SBOM file (SPDX/CycloneDX), Cosign Signature, Registry Promotion Log และ **ผลตรวจ Prod Descendant Gate (SLSA provenance commit vs `prod-live`)**
4. **Testing & Sign-off Records:** SIT/UAT/Staging Test Results ที่ผูกกับ **digest เดียวกัน**, Business Owner UAT Sign-off, **Targeted Regression Impact Assessment** (กรณีใช้ Tiered Verification) และ **Signed VEX / CVE Waiver files** (ถ้ามีพร้อมวันหมดอายุและ compensating control)
5. **Change & Deployment Records:** CAB / ECAB Ticket ID & Approval timestamp, GitOps Prod PR diff, Deployment timestamp, Canary/Verification metrics และ Post-Deploy Finalization PR (`release/*` → `main`)
6. **Exception & Incident Records (ถ้ามี):** บันทึกการขอข้าม SIT (พร้อม Dual Sign-off), บันทึกการ **Override Change Freeze ด้วย ECAB Ticket**, **บันทึกข้อยกเว้น Prod Descendant Gate สำหรับ Declared Rollback (Ticket ID และผู้อนุมัติ)**, บันทึก Rollback, หรือ P1 Hotfix PIR/RCA
7. **AI Agent / Automation Audit Trail (ถ้ามีการใช้งาน):** Service Identity ของ bot/agent, Verification Evidence Summary, tool call logs, prompt/context hash และตัวตนของ Human Approver ที่ยืนยันผลลัพธ์ (ดู [08-platform-automation-and-ai-guardrails.md](08-platform-automation-and-ai-guardrails.md))
