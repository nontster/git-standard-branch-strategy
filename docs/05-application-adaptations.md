# 05 — Application Adaptations & Future Evolution

[← กลับไปที่หน้าหลัก (README.md)](../README.md)

มาตรฐานหลักถูกออกแบบโดยยึด **Containerized Backend / Microservices (One repo per service)** เป็นแกนกลาง เอกสารนี้กำหนดแนวทางปรับใช้และข้อยกเว้นที่ยังคงรักษาหลักการ **Production-Aligned `main`**, **Build-Once Promote-Many**, **SoD** และ **Auditability** สำหรับ Application รูปแบบอื่น รวมถึง Roadmap สู่การใช้ Feature Flags ในอนาคต

---

## 1. Web Frontend (SPA / SSR)

### ข้อจำกัดเฉพาะ
- SPA frameworks (เช่น React, Angular, Vue) มัก **bake environment variables ลงใน JavaScript bundle ตอน `npm run build`** ซึ่งขัดกับหลักการ **Build-Once, Promote-Many** (ทำให้ต้อง rebuild แยกสำหรับ SIT, UAT, Staging, Prod)

### แนวทางปรับใช้
1. **SPA (Static Assets served via Nginx/Container):**
   - Build static bundle ครั้งเดียวโดยไม่ผูกค่าเฉพาะ environment แล้วบรรจุใน container image (`image@sha256:...`)
   - ใช้ **Runtime Configuration Injection**: เสิร์ฟไฟล์ `/env-config.js` หรือ `/config.json` ที่ mount มาจาก Kubernetes **ConfigMap** ในแต่ละ environment (โหลดก่อน application bootstrap)
   - ตัวอย่าง: `<script src="/env-config.js"></script>` ที่กำหนด `window.__APP_CONFIG__ = { API_BASE_URL: "...", ENV: "uat" }`
   - ยังคง promote container image digest เดิมผ่าน `SIT → UAT → Staging → Prod` ได้ 100%
2. **CDN / Object Storage Hosting:**
   - แทนที่จะ rebuild สำหรับแต่ละ environment ให้ copy artifact bundle ชุดเดียวกันพร้อม verify **SRI / SHA256 checksum manifest** จาก Non-Prod bucket → Prod bucket แล้วอัปเดตเฉพาะ config endpoint และ cache invalidation
3. **SSR (เช่น Next.js / Nuxt):**
   - อ่านค่า config เฉพาะ environment ผ่าน runtime server environment variables (หลีกเลี่ยง `NEXT_PUBLIC_*` สำหรับค่าที่เปลี่ยนตาม env) และใช้ GitOps promotion ตามมาตรฐาน backend ได้โดยตรง

---

## 2. Mobile Applications (iOS / Android)

### ข้อจำกัดเฉพาะ
1. **Store Review Gate:** ต้องส่ง binary (`.ipa` / `.aab`) ผ่าน Apple App Store / Google Play Review ซึ่งใช้เวลาหลายชั่วโมงถึงหลายวัน
2. **Cannot Rollback Installed Binary:** ไม่สามารถบังคับถอยเวอร์ชันแอปที่ติดตั้งไปแล้วบนเครื่องผู้ใช้ได้เหมือน container บน server
3. **Code Signing:** Signing certificate/keystore ของ Production ต้องถูกควบคุมเข้มงวดแยกจาก Non-Prod

### แนวทางปรับใช้
| กลไกมาตรฐาน | การปรับใช้กับ Mobile App |
| :--- | :--- |
| **Branching (`main` + `release/<x.y.z>`)** | ใช้โมเดลเดียวกัน 100% (Atomic feature merge, Mid-cycle drop/revert, Merge เข้า `main` หลัง rollout เสถียร) |
| **Build-Once, Promote-Many** | Build & test artifact ผ่าน Internal Testing → QA (SIT) → Business (UAT) → TestFlight/Closed Track (Staging) และใช้ Reproducible Build + **Store-managed signing / Dedicated CI Signing HSM** พร้อม verify checksum ของ binary ก่อนส่ง Store |
| **Progressive Delivery** | ใช้ **Phased Rollout / Staged Rollout** (เช่น 1% → 5% → 20% → 50% → 100% บน App Store Connect / Play Console) |
| **Rollback Compensation** | เนื่องจากถอย binary ไม่ได้ ต้องอาศัย 3 มาตรการร่วมกัน: **(1) Backend API Backward-Compatibility**, **(2) Remote Kill-Switch / Maintenance Banner & Minimum-Version Force Update**, และ **(3) Fast Roll-Forward (`hotfix/x.y.z` + Expedited Review)** |

---

## 3. Monolith & Monorepo Classification (การจำแนก 3 รูปแบบ)

เพื่อไม่ให้ทีมส่วนใหญ่ต้องแบกรับความซับซ้อนเกินจำเป็น มาตรฐานนี้แบ่ง Monolith / Monorepo ออกเป็น **3 ประเภทชัดเจน** และกำหนด Golden Path ที่เหมาะสมสำหรับแต่ละประเภท:

| ประเภท Monorepo | ลักษณะโครงสร้าง | Golden Path | แนวทางการ Release |
| :--- | :--- | :--- | :--- |
| **1. Modular Monolith** | 1 repo = 1 deployable artifact (หลายโมดูลธุรกิจในโค้ดเบสเดียว) | **Golden Path 1** *(Standard / Default)* | ปล่อยเป็น 1 artifact เดียวต่อ `release/<x.y.z>` |
| **2. Domain Monorepo (Lockstep Release)** | 2–5 services ในโดเมนเดียวกันที่ปล่อยพร้อมกันเป็นชุด | **Golden Path 1** *(Multi-Artifact Variant)* | ปล่อยหลาย artifacts พร้อมกันเป็น Release Bundle เดียวภายใต้ `release/<x.y.z>` |
| **3. Independent Multi-Service Monorepo** | หลาย microservices + `libs/*` ที่ปล่อยแยกอิสระ | **Golden Path 2** *(Specialized / Opt-In)* | แยก Paved Road เฉพาะพร้อม Service-Scoped Naming & Graph Guardrails ([06-monorepo-paved-road.md](06-monorepo-paved-road.md)) |

### 3.1 Modular Monolith (1 repo = 1 deployable artifact) — Golden Path 1

หลายทีมพัฒนาหลาย feature พร้อมกันใน repository เดียวแต่ deploy เป็น artifact เดียว จึงมีโอกาสเกิด **merge conflict** และ **release coupling** สูงเมื่อไม่มี Feature Flags แนวทางปรับใช้เพื่อลดความเสี่ยง:

1. **Module-level `CODEOWNERS`:** แบ่ง ownership ตามโฟลเดอร์/โมดูล เพื่อให้ review และ SoD แยกตามโดเมนธุรกิจได้แม่นยำ
2. **Scheduled Release Train:** กำหนดรอบตัด release คงที่ (เช่น ทุก 2 สัปดาห์) และแต่งตั้ง **Release Captain** (หมุนเวียนตามทีม) รับผิดชอบการรวบรวม Scope, จัดการ conflict และคุม Code Freeze
3. **Nightly Integration Dry-Run:** ตั้ง CI job รายคืนเพื่อจำลอง merge `feature/*` ทั้งหมดที่เตรียมเข้ารอบถัดไปเข้ากับ `release/*` (disposable branch) เพื่อตรวจจับ conflict และ integration test failures ล่วงหน้าก่อนวันตัดรอบ
4. **Revert vs Clean Re-cut Criteria:**
   - Drop 1 feature ที่แยกโมดูลชัดเจน → ใช้ **Atomic `git revert`**
   - Drop มากกว่า 2 features หรือเกิด conflict ซ้อนกันหลายชั้น → ทำ **Clean Re-cut** `release/x.y.z` จาก `main`
5. **แยก Critical Path (ระยะยาว):** ทยอยแยก domain ที่ปล่อยบ่อยหรือมี risk profile ต่างกันออกเป็น microservice อิสระ (หรือ Domain Monorepo) เพื่อใช้ประโยชน์จาก standard หลักได้เต็มที่

### 3.2 Domain Monorepo — Lockstep Release (2–5 services ปล่อยพร้อมกัน) — Golden Path 1 (Multi-Artifact Variant)

เหมาะกับ **Bounded Context เดียวกัน** ที่มีบริการย่อย 2–5 services ซึ่งมี tight coupling หรือแชร์ database schema และทีมธุรกิจต้องการ **ทดสอบ, อนุมัติ UAT/CAB และปล่อยพร้อมกันเป็นชุดเดียวเสมอ**:

1. **Shared Release Branch & Tag:** ใช้ `release/<x.y.z>` เดียวร่วมกันทั้ง repo และออก tag เดียวกันคือ `vX.Y.Z-rc.N` (และ `vX.Y.Z` บน `main` หลัง Prod verify)
2. **Release Bundle Manifest:** CI build immutable container images ของทุก service ในชุดนั้น (แต่ละ service ได้ digest `@sha256:...` ของตัวเอง) และสร้างไฟล์ **Release Bundle Manifest** ผูกทุก digest เข้าด้วยกันภายใต้ `vX.Y.Z-rc.N`
3. **Atomic GitOps Promotion & Rollback:**
   - การ promote จาก `SIT → UAT → Staging → Prod` ต้องอัปเดต digest ของทั้งชุดพร้อมกันใน **1 PR ของ GitOps Repo**
   - หาก service ใด service หนึ่งในชุดมีปัญหาหลังขึ้น Prod ต้อง **Rollback ทั้งชุดพร้อมกัน** กลับสู่ Release Bundle Manifest ของ `N-1` (ห้ามปล่อยผสมเวอร์ชันโดยไม่ผ่านการทดสอบ)
4. **ข้อจำกัดสำคัญ:** หากในอนาคตบาง service ในโดเมนนี้เริ่มต้องการ **แยกวงรอบ release อิสระ** จากกัน ให้แยกออกไปเป็น **Polyrepo** หรือขออนุมัติ ARB เข้าสู่ **Golden Path 2** แทน

### 3.3 Independent Multi-Service Monorepo (หลาย microservices + `libs/*` ปล่อยแยกอิสระ) — Golden Path 2

> **ไม่รวมอยู่ใน Golden Path 1** เพื่อคงความเรียบง่ายให้กับระบบส่วนใหญ่ขององค์กร

หากองค์กรมี repository ที่มีหลาย microservices + `libs/*` ซึ่งต้อง **build, test, approve และ release แยกอิสระ** จะต้องผ่าน **ARB Approval Gate** และปฏิบัติตาม **4 กลไกบังคับเฉพาะ** (Service-Scoped Branching/Tagging, Path-Restriction PR Gate, Affected-Path `main`-Ancestry Sync Gate และ Shared Library Governance) ที่กำหนดไว้อย่างครบถ้วนใน:

- **[06-monorepo-paved-road.md](06-monorepo-paved-road.md)** — Golden Path 2: Independent Multi-Service Monorepo (Paved Road)

---

## 4. Evolution Path: Roadmap สู่ Feature Flags ในอนาคต

โมเดล **Production-Aligned `main` + Selective Release Branch** ถูกออกแบบมาให้ปลอดภัยสูงสุดในวันที่ **ยังไม่มี Feature Flags** อย่างไรก็ตาม ในอนาคตเมื่อองค์กรพร้อมลงทุนใน **Enterprise Feature Flag Platform** สามารถยกระดับสู่ **Trunk-Based Development (TBD)** ที่รวดเร็วขึ้นได้โดย **ไม่ทำลาย Compliance Controls**:

```mermaid
flowchart LR
  P1["Phase 1 (Current): Selective Release + No Flags"] --> P2["Phase 2: Adopt Governed Feature Flag Platform"]
  P2 --> P3["Phase 3: Decouple Deploy from Release"]
  P3 --> P4["Phase 4: Selective Trunk-Based Development"]
```

### สิ่งที่ต้องมีก่อนเปิดใช้ Feature Flags ในสถาบันการเงิน
1. **Compliance & Audit Integration:** ทุกการเปิด/ปิด flag ต้องมี **Audit Log (who/what/when/why)**, ผูกกับ Change/Ticket ID และรองรับ **4-eyes Approval / SoD** (Dev ห้ามเปิด flag บน Prod เอง)
2. **Kill-Switch & RBAC:** แยกสิทธิ์ระหว่าง *operational kill-switch* (SRE ปิดฉุกเฉินเมื่อระบบพัง) กับ *business release toggle* (Business/Release Manager เปิดฟีเจอร์)
3. **Flag Lifecycle & Expiry Policy:** บังคับวันหมดอายุ (TTL เช่น 30–90 วัน) และ CI reminder/check เพื่อให้ลบ flag เก่าออกหลังเปิดครบ 100% ป้องกัน *technical debt* และ *combinatorial test explosion*
4. **On-Prem / Private Cloud Security:** ข้อมูล flag evaluation ต้องไม่ส่ง PII หรือข้อมูลธุรกรรมออกไปยัง external SaaS และต้องมี fallback/default-safe behavior เมื่อ Flag Server ล่ม
5. **Retained Standards:** แม้จะเปลี่ยนจาก Selective Release Branch มาเป็น Trunk-Based + Feature Flags แล้ว **มาตรฐานส่วนอื่นๆ ทั้งหมดยังคงใช้เหมือนเดิม** ได้แก่ Build-Once Digest Promotion, Two-Repo GitOps, Registry Isolation, Admission Control, Expand-and-Contract DB Policy และ Full SoD
