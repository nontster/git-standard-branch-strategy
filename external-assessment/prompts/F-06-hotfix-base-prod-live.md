# Prompt: แก้ไขมาตรฐานตาม F-06 — Hotfix Base = `prod-live` + Prod Descendant Gate

> **ไฟล์นี้คือ prompt สำเร็จรูปสำหรับสั่ง AI coding agent** ให้แก้เอกสารมาตรฐานตามข้อเสนอ [F-06](../02-findings-and-recommendations.md#f-06)
> วิธีใช้: คัดลอกทุกอย่างในกรอบ "PROMPT" ด้านล่างไปวางในแชทของ agent (เปิด workspace ที่ root ของ repository นี้) — ปรับส่วน `[ตัวเลือก]` ก่อนส่งถ้าจำเป็น

---

## PROMPT

````markdown
# งาน: แก้มาตรฐาน Hotfix ตามข้อเสนอ F-06 ของผู้ประเมินภายนอก

## บทบาท
คุณคือ Technical Writer + Platform/Release Engineer ขององค์กร (สถาบันการเงิน) ได้รับมอบหมายให้นำข้อเสนอ **F-06** จากรายงานผู้ประเมินภายนอกไปแก้ **เอกสารมาตรฐานจริง** ใน `README.md` และ `docs/` ข้อความนี้ถือเป็น **คำสั่งชัดเจนจากผู้ใช้ให้แก้ `docs/`** ตาม Playbook 7.3 ใน `external-assessment/AGENTS.md`

## อ่านก่อนเริ่ม (บังคับ)
1. `external-assessment/AGENTS.md` — กฎและข้อตกลงของโฟลเดอร์การประเมิน
2. `external-assessment/02-findings-and-recommendations.md` หัวข้อ `F-06` (anchor `#f-06`)
3. เอกสารมาตรฐานที่เกี่ยวข้องทั้งฉบับ (ไม่ใช่แค่บรรทัดที่อ้าง): `README.md`, `docs/01`, `docs/02`, `docs/03`, `docs/04`, `docs/06`, `docs/08`, `docs/09`, `docs/10`

## ปัญหา (สรุปจาก F-06)
- มาตรฐานปัจจุบันกำหนด base ของ `hotfix/*` = `main` (`README.md` ตาราง branch, `docs/01` ตาราง branch, `docs/03` sequence diagram "Branch hotfix/1.3.1 from main (v1.3.0)", `docs/06` P1 Emergency Hotfix ของ monorepo)
- แต่ `docs/08` §2.2 ยอมรับเองว่า **ระหว่าง Bake Window, Production รัน `release/x.y.z` ที่ยังไม่ merge เข้า `main`** และมี read-only tag `prod-live` ชี้ commit ที่รันบน Prod จริง
- ผลคือ ถ้าเกิด P1 ระหว่าง bake ของ `v1.4.0` แล้วทีมทำตามมาตรฐาน → แตก hotfix จาก `main` (= `v1.3.0`) → deploy → **ฟีเจอร์ทั้งหมดของ 1.4.0 หายจาก Prod โดยไม่ตั้งใจ** (unauthorized functional rollback / Regression Ghost)

## สิ่งที่ต้องเปลี่ยน (Required Changes)

### R1 — กติกา base ของ hotfix
- เปลี่ยนเป็น: **`hotfix/*` ต้องแตกจาก `prod-live` (commit ที่รันบน Production จริง)**
  - เมื่อไม่ได้อยู่ใน Bake Window (`prod-live == origin/main`) ผลลัพธ์เท่ากับกติกาเดิม — ระบุให้ชัดเพื่อไม่ให้ผู้อ่านคิดว่า flow ปกติเปลี่ยน
- แก้ทุกจุดที่ระบุ base = `main` ให้สอดคล้อง รวมถึง monorepo (`docs/06`) — ถ้า `docs/06` ยังไม่มี `prod-live` ต่อ service ให้กำหนดรูปแบบให้สอดคล้องกับ tag `<service>/vX.Y.Z` ที่มีอยู่ (เช่น `<service>/prod-live`) และบันทึกเป็น Design Decision

### R2 — Decision flow เมื่อเกิด P1 ระหว่าง Bake Window
เพิ่มกติกาใน `docs/03` (หัวข้อ P1 Hotfix) และอ้างอิงจาก `docs/01`:
1. **ถ้า P1 เกิดจาก release ที่กำลัง bake** → ใช้ **In-Bake Rollback** (`docs/03` §3) ก่อนเสมอ ไม่ใช่ hotfix
2. **ถ้า P1 ไม่เกี่ยวกับ release ที่กำลัง bake** → แตก `hotfix/<x.y.(z+1)>` จาก `prod-live` (เช่น `hotfix/1.4.1` จาก commit ของ `release/1.4.0`)
   - **Back-merge ไปที่ `release/1.4.0` (release ที่กำลัง bake) ไม่ใช่ `main`** — เพราะการ merge เข้า `main` ตอนนี้จะดึงโค้ด 1.4.0 ที่ยังไม่ผ่าน bake เข้า `main` ก่อนเวลา
   - Post-Deployment Finalization ตามปกติจะนำทั้ง 1.4.0 และ 1.4.1 เข้า `main` พร้อมกัน แล้ว `main`-ancestry gate/sync เดิมพาไปยัง active `release/*` อื่น
   - กำหนดผลต่อ Bake Timer: **เสนอค่าเริ่มต้นให้ Bake Window เริ่มนับใหม่สำหรับ commit ของ hotfix** (เพราะ `prod-live` เปลี่ยน) — ถ้าเลือกต่างจากนี้ให้ระบุเหตุผล
3. **ถ้าอยู่ระหว่าง canary/progressive rollout (ยังไม่ 100%)** → abort rollout ตาม `docs/03` ก่อน แล้วจึงประเมินข้อ 1/2 (ระวัง: `docs/09` §4.4 อัปเดต `prod-live` เมื่อ healthy 100% เท่านั้น)
- เพิ่ม decision diagram (mermaid `flowchart TD`) สำหรับ flow นี้

### R3 — Prod Descendant Gate
เพิ่ม gate ใหม่ใน **Registry Promotion Gate** (`docs/02` §3.3, `docs/09` §4.3 Pipeline 3 ข้อ Verification, `docs/04` §3 Environment Promotion Gate Checklist แถว Prod และ P1 Hotfix → Prod):
- **กติกา:** commit ต้นทางของ artifact ที่จะ promote ขึ้น Prod **ต้องเป็นลูกหลานของ `prod-live`** — ใช้ได้ทั้ง release และ hotfix (กัน Regression Ghost ทุกกรณี ไม่เฉพาะ hotfix)
- **แหล่งของ candidate commit ต้องมาจาก signed SLSA provenance ของ digest** (ไม่รับค่าจาก input ของผู้ใช้/PR) เพื่อคงความน่าเชื่อถือของ supply chain
- **Fail-closed** และบันทึกผลเป็นหลักฐานใน Audit Evidence Package (`docs/04` §4)
- **ข้อยกเว้นเดียว:** Rollback ที่ประกาศชัดใน Incident/Change ticket ที่อนุมัติแล้ว (เช่น ถอยกลับ digest ของ `v1.3.0`) — ต้องบันทึก ticket ID และผู้อนุมัติ
- ตัวอย่างแนวคิด (ปรับให้เข้ากับสไตล์ snippet เดิมใน `docs/04`/`docs/08`):
  ```bash
  # Prod Descendant Gate (แนวคิด) — รันใน registry-promote-gate (isolated, fail-closed)
  git fetch origin --tags
  PROD_LIVE="$(git rev-parse refs/tags/prod-live^{commit})"
  CANDIDATE="<source commit SHA อ่านจาก SLSA provenance ของ image@sha256:...>"
  if ! git merge-base --is-ancestor "$PROD_LIVE" "$CANDIDATE"; then
    if [ "<มี rollback ticket ที่อนุมัติแล้ว>" = "true" ]; then
      echo "ALLOWED: declared rollback (<ticket-id>) — recorded as audit evidence"
    else
      echo "BLOCKED: candidate is not a descendant of prod-live (would drop changes running in Production)."
      exit 1
    fi
  fi
  ```
- ตรวจ `docs/09` §4.5 Cross-Repo Credential & Trust Boundary Matrix: Pipeline 3 ต้องมีสิทธิ์ **read-only** ต่อ App Repo (refs/tags) — ถ้ายังไม่มีให้เพิ่มแถว/หมายเหตุ

### R4 — ปรับเอกสารประกอบ
- `docs/03` sequence diagram ของ P1 Hotfix: แก้ขั้น "Branch hotfix … from main" เป็น "from prod-live" และแสดง Prod Descendant Gate ที่ Registry Promotion Gate — **ถ้าต้องการให้เห็นกรณีใน bake ให้เพิ่ม diagram ที่ 2** แทนการทำ diagram เดียวให้ซับซ้อน
- `docs/03` กติกาสำคัญของ P1 Hotfix ข้อ Mandatory Back-Propagation: แยกกรณี "ไม่อยู่ใน bake" (merge → `main` + tag + sync ทุก active `release/*` ตามเดิม) กับ "อยู่ใน bake" (merge → release ที่กำลัง bake, รอ Finalization)
- `docs/08` §2.2: ทำให้ CLI/Backstage **บังคับใช้ `prod-live` เป็น base ของ `hotfix/*`** และเปลี่ยนข้อความ WARNING ใน snippet ให้ครอบคลุมกรณี hotfix (เช่น บล็อก hotfix ที่ base ไม่ใช่ `prod-live`)
- `docs/10-glossary.md`: เพิ่มคำ **Prod Descendant Gate**; ปรับนิยาม `prod-live` Ref และ Regression Ghost ให้อ้างถึง gate ใหม่
- `README.md`: แก้ตาราง branch (แถว `hotfix/<x.y.z>`) และข้อความสรุปที่เกี่ยวข้องให้ตรงกับ `docs/01`

## ข้อจำกัด (Constraints)
- **คง Core Enterprise Invariants ทั้งหมด**: Build-Once/Digest Promotion, Registry Isolation, Signed Artifacts + SBOM/Provenance, SoD (4-eyes, CODEOWNERS), Two-Repo GitOps, Immutable Audit Trail, Expand/Contract DB
- **ห้ามลดหรือข้าม gate เดิม** ของ P1 Hotfix (4-eyes, SAST/SCA/Container Scan, SBOM, Signing, Staging Verification, ECAB, PIR)
- **ขอบเขตเฉพาะ F-06** — ห้ามแก้เรื่องของ finding อื่น (เช่น ตำแหน่ง signed tag = F-07, รูปแบบ rollback tag = F-16) แม้จะเห็นว่าเกี่ยวข้อง ให้ระบุไว้ในรายงานท้ายงานแทน
- เขียนภาษาไทยใช้ศัพท์เทคนิคภาษาอังกฤษตามสไตล์เดิม รักษาโครงสร้างหัวข้อ เลขข้อ ตาราง และคอมเมนต์ที่ไม่เกี่ยวข้อง
- Mermaid: ใส่เครื่องหมายคำพูดใน label ที่มีอักขระพิเศษ และห้ามใช้ HTML tag ใน label
- ห้ามแก้เนื้อหาการประเมินใน `external-assessment/` นอกจากที่ระบุในหัวข้อ "หลังแก้เสร็จ"

## ทดสอบความถูกต้องด้วยสถานการณ์ (Acceptance Scenarios)
หลังแก้ ให้เดินตามเอกสารใหม่ทีละสถานการณ์และยืนยันว่าได้ผลลัพธ์ตามคาด:

| # | สถานการณ์ | ผลที่ต้องได้ตามเอกสารใหม่ |
| :---: | :--- | :--- |
| A | ไม่อยู่ใน bake (`prod-live == main` = `v1.3.0`), เกิด P1 | แตก `hotfix/1.3.1` จาก `prod-live` (= `main`), merge → `main` + tag + sync active `release/*` — เหมือนเดิม |
| B | Prod กำลัง bake `v1.4.0`, เกิด P1 ที่ไม่เกี่ยวกับ 1.4.0 | แตก `hotfix/1.4.1` จาก `prod-live`, deploy แล้ว 1.4.0 ยังอยู่ครบ, merge → `release/1.4.0`, bake เริ่มนับใหม่, Finalization นำ 1.4.0 + 1.4.1 เข้า `main` |
| C | Prod กำลัง bake `v1.4.0`, P1 เกิดจาก 1.4.0 | In-Bake Rollback ก่อน (ไม่ใช่ hotfix) |
| D | มีคนแตก hotfix จาก `main` ระหว่าง bake (ผิดกติกา) | CLI/CI เตือน/บล็อก และ **Prod Descendant Gate บล็อก** ที่ Registry Promotion Gate |
| E | `release/1.5.0` ถูกตัดก่อนที่ 1.4.1 จะเข้า `main` และพยายาม promote ขึ้น Prod | Prod Descendant Gate บล็อก (เสริม `main`-ancestry gate เดิม) |
| F | ประกาศ rollback กลับ digest `v1.3.0` พร้อม ticket ที่อนุมัติ | Gate อนุญาตตามข้อยกเว้น และบันทึกหลักฐาน |
| G | Monorepo: P1 ของ `payment-svc` ระหว่างที่ `payment-svc` กำลัง bake | ใช้ `prod-live` ของ service นั้น (เช่น `payment-svc/prod-live`) และไม่กระทบ service อื่น |

## หลังแก้เสร็จ (Definition of Done)
1. ค้นซ้ำว่าไม่เหลือข้อความที่ขัดกัน: `grep -rniE "hotfix.*(from|จาก|base).*main" README.md docs/` และตรวจแถว `hotfix/<x.y.z>` ในตาราง branch ของ `README.md` และ `docs/01` — ทุกผลลัพธ์ที่เหลือต้องเป็นกรณีที่ตั้งใจ (เช่น อธิบายว่าเมื่อไม่อยู่ใน bake จะเท่ากับ `main`)
2. ตรวจลิงก์ภายในเอกสารที่แก้ (relative links/anchors) ไม่เสีย และ mermaid ถูก syntax
3. การแก้ `docs/` จะทำให้เลขบรรทัดเลื่อน — ให้รัน `python3 external-assessment/scripts/check-links.py` และ **อัปเดตลิงก์หลักฐานแบบเลขบรรทัด (`#Lnn`) ใน `external-assessment/01` และ `02` ที่ชี้ไปยังไฟล์ที่คุณแก้** ให้ยังชี้เนื้อหาเดิม (ถ้าเนื้อหาเดิมถูกแทนที่แล้ว ให้ระบุว่า "ณ baseline `5417bbe`")
4. ใน `external-assessment/02` หัวข้อ F-06 และแถวใน Findings Register: เพิ่มสถานะ **"Adopted"** พร้อมรายการไฟล์ที่แก้ (ไม่ลบเนื้อหา finding เดิม)
5. ใน `external-assessment/AGENTS.md`: อัปเดต §7.4 Open Items และเพิ่มแถวใน §8 Changelog
6. [ตัวเลือก] ทำงานบน branch `docs/f-06-hotfix-base-prod-live`, commit message อ้าง `F-06` — **ห้าม push/เปิด PR จนกว่าผู้ใช้จะสั่ง**

## รายงานท้ายงาน
สรุปสั้น ๆ: (1) ไฟล์และหัวข้อที่แก้ (2) Design Decisions ที่ต้องให้ Release Process Owner/SRE Lead ยืนยัน (เช่น Bake Timer reset, รูปแบบ `prod-live` ต่อ service ใน monorepo) (3) ผลการเดิน Acceptance Scenarios A–G (4) ประเด็นที่พบแต่อยู่นอกขอบเขต F-06
````

---

## หมายเหตุสำหรับผู้ใช้ prompt
- Prompt นี้อ้างอิงเนื้อหามาตรฐาน ณ baseline `5417bbe` — ถ้า `docs/` เปลี่ยนไปมากแล้ว ให้ agent ตรวจว่าจุดที่ระบุยังมีอยู่ก่อนแก้
- Design Decision ที่ prompt เสนอค่าเริ่มต้นไว้ (Bake Timer reset, `<service>/prod-live`) ควรได้รับการยืนยันจาก Release Process Owner และ SRE Lead ก่อน merge
- การเปลี่ยนนี้เป็น **การแก้เอกสาร (Effort S)** แต่การบังคับใช้จริงต้องมีงาน platform ตามมา: ปรับ Release CLI/Backstage ให้ใช้ `prod-live` เป็น base และเพิ่ม Prod Descendant Gate ใน Pipeline 3
