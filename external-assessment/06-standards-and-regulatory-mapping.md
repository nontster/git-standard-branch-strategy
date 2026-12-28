# 06 — Standards & Regulatory Mapping (การจับคู่กับมาตรฐานสากลและข้อกำหนดกำกับดูแล)

> [!IMPORTANT]
> **เอกสารแนะนำจากผู้ตรวจสอบภายนอก (External Assessor Advisory — Non-Normative)** — ไม่ใช่มาตรฐานบังคับใช้ขององค์กร

[← กลับไปหน้าสรุปการประเมิน](README.md)

> [!WARNING]
> การจับคู่ในเอกสารนี้เป็น **ระดับหัวข้อ/ข้อกำหนด (control-objective level)** เพื่อชี้ทิศทาง — **ไม่ใช่ความเห็นทางกฎหมาย** ฝ่าย IT Risk / Compliance ต้องยืนยันเลขข้อและฉบับที่มีผลบังคับใช้ของประกาศ ธปท. และกฎเกณฑ์อื่น ณ วันที่นำไปใช้ โดยเฉพาะ **ประกาศ ธปท. ที่ สกช. 5/2566** เรื่องหลักเกณฑ์การกำกับดูแลความเสี่ยงด้านเทคโนโลยีสารสนเทศของสถาบันการเงินและสถาบันการเงินเฉพาะกิจ (ซึ่งยกเลิก สนส. 21/2562)

---

## 1. ตารางจับคู่ข้อเสนอแนะกับมาตรฐาน (Recommendation → Standard Mapping)

### 1.1 กรอบกำกับดูแลและมาตรฐานความปลอดภัย

| ข้อเสนอแนะ | ธปท. สกช. 5/2566 (หัวข้อ) | PCI DSS v4.0.1 | ISO/IEC 27001:2022 Annex A | NIST |
| :--- | :--- | :--- | :--- | :--- |
| F-01 / T-01 Feature Flags + SoD ผ่าน GitOps | การบริหารการเปลี่ยนแปลงระบบ, การควบคุมการเข้าถึง | 6.5.1, 6.5.4 | 5.3, 8.32 | SP 800-53 CM-3, CM-5 |
| F-02 Prod truth = GitOps + signed tag | การบริหารการเปลี่ยนแปลง, การบันทึกหลักฐาน | 6.5.1, 10.2 | 8.9, 8.32, 8.15 | SSDF PS.3; SP 800-204D |
| F-03 / B-06 / T-04 Risk-based Change Approval | การบริหารการเปลี่ยนแปลงตามระดับความเสี่ยง | 6.5.1, 6.5.2 | 8.32 | SP 800-53 CM-3, CM-4 |
| F-04 / F-05 / T-06 / T-09 Test strategy, env แยก, test data | การพัฒนาและทดสอบระบบ, การแยกสภาพแวดล้อม, การคุ้มครองข้อมูล | **6.5.3, 6.5.5, 6.5.6** | 8.29, 8.31, 8.33 | SSDF PW.8; SP 800-53 SA-11 |
| F-06 Hotfix base = `prod-live` + Prod Descendant Gate | การบริหารการเปลี่ยนแปลงฉุกเฉิน | 6.5.1 | 8.32 | SP 800-53 CM-3 |
| F-07 / F-16 Tag บน commit ที่ build จริง, SemVer | ความถูกต้องสมบูรณ์ของซอฟต์แวร์ | 6.5.1 | 8.9, 8.32 | SSDF PS.2, PS.3 |
| F-09 Platform DR / Break-glass / rollback drill | การบริหารความต่อเนื่องทางธุรกิจ/IT DR | 12.10 | 5.29, 5.30 | SP 800-53 CP-2, CP-4 |
| F-10 / T-18 Signing KMS/HSM, private Sigstore | การบริหารกุญแจเข้ารหัส | 3.6, 3.7 (หลักการบริหารกุญแจ) | 8.24 | SSDF PS.2; SP 800-204D |
| F-11 / T-15 SLO & Observability | การติดตามและเฝ้าระวังระบบ | 10.4, 10.7 | 8.16 | SP 800-53 SI-4 |
| F-12 Control catalog + retention | ธรรมาภิบาล IT, การตรวจสอบ | 12.4 | 5.31, 5.33, 5.36 | SP 800-53 AU-11 |
| F-13 / T-17 / T-12 Toolchain มาตรฐาน + policy-as-code | การควบคุมความปลอดภัยของระบบ | 6.2, 6.3.2 | 8.25, 8.28 | SSDF PO.3, PO.5 |
| F-17 / T-02 Merge queue | การควบคุมคุณภาพการเปลี่ยนแปลง | 6.2.3 | 8.28, 8.32 | SSDF PW.7 |
| F-19 / T-11 Admission policy ทุก cluster | การควบคุมการติดตั้งซอฟต์แวร์ | 6.3.2, 6.5.1 | 8.19, 8.32 | SP 800-204D; SLSA verification |
| F-20 / T-10 Renovate + golden images | การบริหารช่องโหว่ทางเทคนิค | **6.3.1, 6.3.3** | 8.8 | SSDF RV.1, RV.2 |
| F-21 / B-13 Vendor contract clauses | การใช้บริการจากผู้ให้บริการภายนอก (third-party risk) | 12.8 | 5.19–5.22 | SSDF PO.1.3; SP 800-161r1 |
| F-22 AI agent governance | ธรรมาภิบาลและความเสี่ยงด้าน IT | — | 5.1 (+ ISO/IEC 42001) | NIST AI RMF 1.0 |
| F-23 / T-14 DORA metrics | การติดตามผลการดำเนินงาน IT | — | 5.1, 9.1 (ข้อกำหนดหลัก) | — |

### 1.2 แนวปฏิบัติด้านวิศวกรรมที่ใช้อ้างอิง

| ข้อเสนอแนะ | แหล่งอ้างอิงสากลที่พิสูจน์แล้ว |
| :--- | :--- |
| Trunk-based + flags (F-01, F-02, 05 §2) | DORA Capabilities: *Trunk-based development*, *Continuous delivery*; Microsoft **Release Flow**; trunkbaseddevelopment.com; Martin Fowler *Feature Toggles* |
| Flags-as-code (T-01) | **OpenFeature** (CNCF Incubating), flagd |
| Small batch / WIP limit (B-02, B-03) | DORA Capabilities: *Working in small batches*, *Visual management*, *WIP limits* |
| Change approval (B-06, T-04) | DORA: *Streamlining change approval* (State of DevOps 2019); **ITIL 4 Change Enablement** |
| Test automation / data (B-05, T-07, T-09) | DORA: *Test automation*, *Test data management*; Test Pyramid |
| Supply chain (T-11, T-18, F-10) | **SLSA v1.0 Build Track**, **NIST SSDF SP 800-218**, **NIST SP 800-204D**, OpenSSF Scorecard / S2C2F, CIS Software Supply Chain Security Guide, in-toto |
| GitOps prod truth (F-02, T-05) | **OpenGitOps Principles** (Declarative, Versioned & Immutable, Pulled Automatically, Continuously Reconciled) |
| SLO / Canary / PIR (F-11, B-12) | **Google SRE Book & Workbook** (Implementing SLOs, Canarying Releases, Postmortem Culture), OpenSLO |
| Versioning / doc normativity (F-14, F-16) | **SemVer 2.0.0**, **RFC 2119 / RFC 8174** |
| AI agents (F-22) | **ISO/IEC 42001:2023**, **NIST AI RMF 1.0**, DORA 2024 report (ผลของ AI ต่อ delivery stability) |
| Data protection (F-05, T-09) | **พ.ร.บ. คุ้มครองข้อมูลส่วนบุคคล พ.ศ. 2562 (PDPA)**, PCI DSS v4.0.1 Req. 6.5.5–6.5.6 |

### 1.3 Peer Benchmarks (ผู้กำกับดูแลต่างประเทศ — ใช้เทียบเคียง ไม่ใช่ข้อบังคับ)

| กรอบ | ประเด็นที่สอดคล้องกับข้อเสนอ |
| :--- | :--- |
| **EU DORA — Regulation (EU) 2022/2554** (Digital Operational Resilience Act, มีผล 17 ม.ค. 2025) | ICT change management ภายใต้กรอบ ICT risk management, การทดสอบ digital operational resilience, ICT third-party risk — สนับสนุน F-09, F-12, F-21 |
| **MAS Technology Risk Management Guidelines (2021)** | หมวด Software Application Development & Management (รวมแนวทาง DevSecOps), IT Service Management (change management), IT Resilience — แสดงว่าผู้กำกับดูแลชั้นนำ *ยอมรับ* DevSecOps และ automated controls ในสถาบันการเงิน |

> [!TIP]
> ทั้ง EU DORA และ MAS TRM **ไม่ได้บังคับให้ใช้ CAB แบบประชุมสำหรับทุก change** — สิ่งที่ต้องการคือ *กระบวนการที่ควบคุมความเสี่ยงได้, มีการอนุมัติที่เหมาะสม, ทดสอบ และตรวจสอบย้อนหลังได้* ซึ่งข้อเสนอ risk-based automated approval (B-06) ตอบโจทย์ได้ครบ

---

## 2. ตัวอย่างโครงสร้าง Control Catalog

เสนอให้องค์กรจัดทำ **Control Catalog** เป็นไฟล์ (เช่น YAML/CSV ใน repo มาตรฐาน) ที่ผูก *ข้อกำหนด → กฎเกณฑ์ → การตรวจอัตโนมัติ → หลักฐาน → เจ้าของ* เพื่อให้ Internal Audit และผู้ตรวจของ ธปท. ตรวจสอบได้ในที่เดียว (F-12)

| Control ID | ข้อกำหนดภายใน (Requirement) | อ้างอิงกฎเกณฑ์ | การตรวจอัตโนมัติ (Automated Check) | หลักฐาน (Evidence) / ที่เก็บ | เจ้าของ | Retention |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| CTL-CHG-01 | ทุก change ไป prod ต้องมี change record ที่อนุมัติตามระดับความเสี่ยง | สกช. 5/2566 (change mgmt); PCI 6.5.1; ISO 8.32 | Pipeline gate ตรวจ ITSM record state = Approved ก่อน promote | ITSM record + pipeline log → SIEM | Change Manager | ตามนโยบายเก็บรักษาเอกสาร (เช่น ≥ 5 ปี — ให้ Compliance กำหนด) |
| CTL-SOD-01 | ผู้เขียนโค้ดต้องไม่เป็นผู้อนุมัติ PR/promotion ของตนเอง | PCI 6.5.4; ISO 5.3 | Branch protection + CODEOWNERS + policy ตรวจ author ≠ approver | Git audit log, PR metadata | Platform Lead | เช่นเดียวกัน |
| CTL-ART-01 | เฉพาะ image ที่ signed + มี provenance จาก build ที่อนุญาตเท่านั้นที่รันบน prod | SSDF PS.2; SLSA Build L3; SP 800-204D | Kyverno `verifyImages` (enforce) | Policy report, Rekor/attestation store | Platform Security | เช่นเดียวกัน |
| CTL-ENV-01 | ห้ามใช้ PAN/ข้อมูลส่วนบุคคลจริงใน pre-prod | PCI 6.5.5; PDPA; ISO 8.33 | DLP/data scanner บน non-prod DB + test data pipeline policy | Scan report, data lineage | Data Owner / DPO | เช่นเดียวกัน |
| CTL-VUL-01 | ช่องโหว่ Critical/High ต้องแก้หรือมี waiver (VEX) ที่ยังไม่หมดอายุ | PCI 6.3.1, 6.3.3; ISO 8.8 | SCA gate + VEX TTL check | SBOM + scan + VEX ใน Dependency-Track | AppSec | เช่นเดียวกัน |
| CTL-FLG-01 | การเปิด release flag บน prod ต้องได้รับอนุมัติจาก Business Owner + SRE | สกช. 5/2566 (change mgmt); ISO 5.3, 8.32 | CODEOWNERS บน `flags/prod/*` + policy ตรวจ TTL | Git PR + flag evaluation events (OTel) | Product Owner / SRE | เช่นเดียวกัน |
| CTL-HFX-01 | Hotfix/release candidate ต้องเป็น descendant ของ `prod-live` | สกช. 5/2566 (emergency change); ISO 8.32 | `git merge-base --is-ancestor <prod-live> <candidate>` | Pipeline log | Release Process Owner | เช่นเดียวกัน |
| CTL-DR-01 | Rollback ต้องทำได้ภายใน 15 นาที และซ้อมอย่างน้อยไตรมาสละครั้ง | สกช. 5/2566 (BCP/DR); ISO 5.30 | Drill automation + timer | Drill report, PIR | SRE Lead | เช่นเดียวกัน |

ตัวอย่างรูปแบบไฟล์ (as-code):

```yaml
- id: CTL-ART-01
  requirement: "Only signed images with SLSA provenance from approved builders run in prod"
  references:
    - "BOT SorKorChor 5/2566 — IT security controls (verify clause with Compliance)"
    - "NIST SP 800-218 PS.2"
    - "SLSA v1.0 Build L3"
  automated_check:
    engine: kyverno
    policy: verify-image-signature-and-provenance
    mode: enforce
    scope: [prod]
  evidence:
    - type: policy-report
      sink: siem
  owner: platform-security
  review_cycle: quarterly
```

---

## 3. รายการเอกสารอ้างอิง (References)

| # | เอกสาร | URL |
| :---: | :--- | :--- |
| 1 | ธนาคารแห่งประเทศไทย — ประกาศ ธปท. ที่ สกช. 5/2566 (IT Risk) และแนวทางการใช้บริการจากผู้ให้บริการภายนอก | https://www.bot.or.th |
| 2 | PCI DSS v4.0.1 | https://www.pcisecuritystandards.org/document_library/ |
| 3 | ISO/IEC 27001:2022 | https://www.iso.org/standard/27001 |
| 4 | NIST SP 800-218 — Secure Software Development Framework (SSDF) v1.1 | https://csrc.nist.gov/pubs/sp/800/218/final |
| 5 | NIST SP 800-204D — Software Supply Chain Security in DevSecOps CI/CD Pipelines (Feb 2024) | https://csrc.nist.gov/pubs/sp/800/204/d/final |
| 6 | NIST SP 800-53 Rev. 5 | https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final |
| 7 | SLSA v1.0 | https://slsa.dev/spec/v1.0/ |
| 8 | OpenSSF Scorecard / S2C2F | https://scorecard.dev · https://github.com/ossf/s2c2f |
| 9 | CIS Software Supply Chain Security Guide | https://www.cisecurity.org/insights/white-papers/cis-software-supply-chain-security-guide |
| 10 | OpenGitOps Principles | https://opengitops.dev |
| 11 | DORA Research & Capabilities | https://dora.dev · https://dora.dev/capabilities/ |
| 12 | ITIL 4 — Change Enablement | https://www.axelos.com/certifications/itil-service-management |
| 13 | Google SRE Book & Workbook | https://sre.google/books/ |
| 14 | Microsoft — How Microsoft develops with DevOps (Release Flow) | https://learn.microsoft.com/en-us/devops/develop/how-microsoft-develops-devops |
| 15 | OpenFeature | https://openfeature.dev |
| 16 | Martin Fowler — Feature Toggles | https://martinfowler.com/articles/feature-toggles.html |
| 17 | Trunk Based Development | https://trunkbaseddevelopment.com |
| 18 | Semantic Versioning 2.0.0 | https://semver.org |
| 19 | RFC 2119 / RFC 8174 | https://www.rfc-editor.org/rfc/rfc2119 · https://www.rfc-editor.org/rfc/rfc8174 |
| 20 | ISO/IEC 42001:2023 — AI Management System | https://www.iso.org/standard/81230.html |
| 21 | NIST AI Risk Management Framework 1.0 | https://www.nist.gov/itl/ai-risk-management-framework |
| 22 | พ.ร.บ. คุ้มครองข้อมูลส่วนบุคคล พ.ศ. 2562 (PDPC) | https://www.pdpc.or.th |
| 23 | EU Regulation 2022/2554 (DORA) | https://eur-lex.europa.eu/eli/reg/2022/2554/oj |
| 24 | MAS Technology Risk Management Guidelines | https://www.mas.gov.sg/regulation/guidelines/technology-risk-management-guidelines |
| 25 | OpenSLO | https://openslo.com |
