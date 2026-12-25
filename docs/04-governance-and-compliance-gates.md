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

---

## 3. Environment Promotion Gate Checklist

| Gate / Environment | Entry Criteria | Mandatory Evidence | Approver |
| :--- | :--- | :--- | :--- |
| **DEV** | Ticket created, branch from `main` | CI build pass, Secret scan pass | Automated |
| **SIT** | Atomic feature merges into `release/*`, `vX.Y.Z-rc.N` built & signed | Unit/SAST/SCA/Container Scan, SBOM, Cosign Sig, Digest pin | Tech Lead / CI Gate |
| **UAT** | SIT Integration + Contract tests pass on exact digest | SIT Test Report, Defect triage summary, DAST (if applicable) | QA Lead |
| **Staging** | UAT passed + Business Sign-off (หรือ Exception ตามนโยบายสำหรับ `rc.N+1`) | UAT Sign-off record, `main`-ancestry pass, Release Scope Manifest | QA Lead + Release Manager |
| **Prod** | Staging passed (Smoke, Regression, Load, Failover) + CR approved | Staging Report, Zero Critical/High CVE, Registry Promotion Attestation, Approved CAB CR, Rollback Plan | Business UAT + CAB + SRE Prod Ops |
| **P1 Hotfix → Prod** | Incident P1 declared, minimal fix on `hotfix/*`, `vX.Y.Z-hf.N` | Mandatory Security/SBOM/Sign, Staging Smoke & Regression, ECAB Approval | ECAB + Incident Commander + SRE Prod Ops |

---

## 4. Audit Evidence Package Specification

สำหรับทุก Release ที่ขึ้น Production ระบบ CI/CD และ GitOps ต้องรวบรวมและเก็บบันทึกข้อมูลต่อไปนี้ไว้ใน **Immutable Storage (WORM / Audit Archive)** ตามระยะเวลาจัดเก็บที่กฎหมายและ ธปท. กำหนด:

1. **Release Identity & Scope:** `vX.Y.Z`, `vX.Y.Z-rc.N`/`hf.N`, Git Commit SHA, Diff ระหว่าง `vX.Y.(prev)` กับ `vX.Y.Z` และรายการ Ticket IDs ทั้งหมด (รวมถึง feature ที่ถูก drop กลางคันพร้อมผู้อนุมัติ)
2. **Code Review & Approval Logs:** รายชื่อ Author, Peer Reviewers, Timestamp ของทุก PR ทั้งใน App Repo และ GitOps Repo (พิสูจน์ 4-eyes และ SoD)
3. **Artifact Integrity & Supply Chain:** Exact `image@sha256:...`, Build Pipeline Run Log (immutable), SAST/SCA/Container Scan Reports, SBOM file (SPDX/CycloneDX), Cosign Signature และ Registry Promotion Log
4. **Testing & Sign-off Records:** SIT/UAT/Staging Test Results ที่ผูกกับ **digest เดียวกัน**, Business Owner UAT Sign-off และ Security Exception (ถ้ามีพร้อมวันหมดอายุ)
5. **Change & Deployment Records:** CAB / ECAB Ticket ID & Approval timestamp, GitOps Prod PR diff, Deployment timestamp, Canary/Verification metrics และ Post-Deploy Finalization PR (`release/*` → `main`)
6. **Exception & Incident Records (ถ้ามี):** บันทึกการขอข้าม SIT (พร้อม Dual Sign-off), บันทึก Rollback, หรือ P1 Hotfix PIR/RCA
