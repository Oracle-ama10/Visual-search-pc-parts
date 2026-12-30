# ระบบค้นหาอะไหล่คอมพิวเตอร์มือสองด้วยรูปภาพ (Visual Search for Used PC Parts)

ช่วยผู้ซื้อ ช่างซ่อม และผู้ขายอะไหล่คอมพิวเตอร์มือสอง ระบุรุ่นอะไหล่จากรูปถ่าย เมื่อไม่มีสติกเกอร์ชื่อรุ่นให้อ่าน

## ภาพหน้าจอ

![หน้าเดโมค้นหาอะไหล่ด้วยรูปภาพ](docs/images/demo-search.png)

หน้าเดโม (`docs/visual_search_demo.html`) ใช้แสดงการทำงานของ API ค้นหาด้วยภาพ RAM_08 แล้วระบบแสดงอะไหล่ที่คล้ายที่สุดไม่เกิน 5 รายการ พร้อมคะแนนความคล้าย หน้านี้ไม่ใช่เว็บที่ผู้ใช้จะใช้จริง ส่วนเว็บ React ยังไม่เริ่มพัฒนา

## 1. ภาพรวมโครงงาน

- **รหัสทีม ENGSE601:** T04 · โครงงาน ENGSE212 ภาคการศึกษาที่ 2/2569
- **ระบบทำอะไร:** ผู้ใช้อัปโหลดรูปอะไหล่และครอบเฉพาะชิ้นที่สนใจ (Crop-to-Search) ระบบแปลงภาพเป็นเวกเตอร์ด้วยโมเดลสกัดคุณลักษณะภาพ แล้วค้นหาอะไหล่ที่คล้ายที่สุดใน PostgreSQL + pgvector แสดงไม่เกิน 5 รายการพร้อมสเปก ราคาอ้างอิง และคะแนนความคล้าย ถ้าคะแนนอันดับ 1 ต่ำกว่าเกณฑ์ ระบบจะตัดผลทั้งหมด (Hard Block) และแจ้งว่าไม่พบ ผู้ดูแลระบบจัดการคลังอะไหล่ ตั้งค่าเกณฑ์ และดูประวัติการค้นหาผ่านหลังบ้าน
- **ผู้ใช้หลัก:** ลูกค้า (ผู้ซื้อ ช่างซ่อม ผู้ขายอะไหล่มือสอง ใช้งานโดยไม่ต้องเข้าสู่ระบบ) และผู้ดูแลระบบ
- **หน่วยงานหรือผู้ใช้จริงที่ร่วมโครงงาน:** ยังไม่มีหน่วยงานร่วมอย่างเป็นทางการ วางแผนชวนร้านคอมพิวเตอร์และนักศึกษามาทำ UAT ช่วง ก.พ. 2570 (ยังไม่ได้ยืนยัน)
- **สถานะตอนนี้:** ปลาย Sprint 1 (Core Pipeline & Vector Indexing)
  - เสร็จแล้ว: ฐานข้อมูล 6 ตารางบน Neon พร้อมดัชนี HNSW (cosine) และ `model_version` · นำเข้าคลังภาพตั้งต้น 32 ภาพจากอะไหล่ 28 ชิ้น · API 10 จุดจาก 17 จุดที่ออกแบบไว้ (ค้นหาพร้อม Hard Block, รายละเอียดและภาพอะไหล่, เข้าสู่ระบบด้วย JWT, อ่านและตั้งเกณฑ์, เพิ่มอะไหล่พร้อมสกัดเวกเตอร์, ประวัติและภาพค้นหา, health) · เปรียบเทียบโมเดลเบื้องต้น 9 ตัวเลือก · SRS ฉบับ 1.2 · เอกสารออกแบบ (SDD) ฉบับ 1.0 และ `openapi.yaml` · CI ตรวจ Ruff และ pytest ทุก pull request
  - ยังไม่เริ่ม: หน้าเว็บ React (Sprint 2), แก้ไข ลบ และแสดงรายการอะไหล่, กรองหมวดหมู่และราคา
  - ข้อบกพร่องที่เปิดอยู่: โค้ดยังโหลดโมเดล `ViT-B-32` ไม่ใช่ `ViT-B-32-quickgelu` ตาม CON-02 ([#22](https://github.com/Oracle-ama10/Visual-search-pc-parts/issues/22)) และการค้นหายังไม่ตรวจ `model_version` ([#26](https://github.com/Oracle-ama10/Visual-search-pc-parts/issues/26))
- **ระบบที่ deploy แล้ว:** ยังไม่มี (ตอนนี้รัน API บนเครื่องผู้พัฒนาและต่อฐานข้อมูลบน Neon)

## 2. ทีมและหน้าที่

| สมาชิก | GitHub | บทบาทในโครงงาน | ฟีเจอร์หรือโมดูลที่รับผิดชอบ | งาน V&V ที่รับผิดชอบ |
|---|---|---|---|---|
| ภูริณัฐ เต๋จ๊ะ | [@Oracle-ama10](https://github.com/Oracle-ama10) | ผู้พัฒนาคนเดียว · backend, AI, frontend, ฐานข้อมูล | F-01 ถึง F-06 ทั้งหมด | ทุกระดับการทดสอบ ตาม [V&V Strategy](docs/vv/02-vv-strategy.md) · ส่วนระดับ 3 (หลังบ้านและการเก็บภาพ) ให้คนที่ 2 รีวิว |

- อาจารย์ที่ปรึกษาโครงงาน: อาจารย์นริศ กำแพงแก้ว

## 3. เทคโนโลยีและการรันระบบ

- **ภาษา เฟรมเวิร์ก และฐานข้อมูล:** Python 3.11 · FastAPI + Uvicorn · PyTorch + open_clip (ตอนนี้ใช้ ViT-B-32 น้ำหนัก openai บน CPU จะเปลี่ยนเป็น ViT-B-32-quickgelu ตาม #22) · PostgreSQL 16 + pgvector (บน Neon) · PyJWT + bcrypt · React (Sprint 2 ยังไม่เริ่ม)
- **บริการภายนอกที่ระบบใช้:** Neon (PostgreSQL บนคลาวด์ ภูมิภาคสิงคโปร์) · ไลบรารี open_clip ดาวน์โหลดน้ำหนักโมเดลครั้งแรกที่รัน แล้วเก็บแคชในเครื่อง · ไม่มีบริการอีเมลหรือการเข้าสู่ระบบภายนอก
- **สิ่งที่ต้องติดตั้งก่อน:** Python 3.11 ขึ้นไป · Git · ฐานข้อมูล PostgreSQL ที่มี pgvector (บัญชี Neon หรือ Docker Desktop สำหรับรันในเครื่อง) · ภาพ Dataset (เก็บนอก Git)

**โครงสร้าง repo**

| โฟลเดอร์ | เนื้อหา |
|---|---|
| `backend/` | FastAPI (`main.py`), ตัวสกัดเวกเตอร์ (`embedder.py`), สคริปต์ฐานข้อมูลและการวัดผล, ชุดทดสอบ `tests/` |
| `frontend/` | เว็บ React (ยังไม่เริ่ม) |
| `experiments/` | `compare_models.py` และผลเปรียบเทียบโมเดลใน `model_comparison/` |
| `docs/` | SRS, เอกสารออกแบบ, V&V และหน้าเดโม `visual_search_demo.html` |

**ติดตั้งและรันบนเครื่องตัวเอง** (PowerShell บน Windows)

```powershell
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt

# ตั้งค่าตัวแปรสำหรับหน้าต่างนี้ (รายชื่อตัวแปรทั้งหมดอยู่ใน .env.example ห้าม commit ค่าจริง)
$env:DATABASE_URL = "postgresql://USER:PASSWORD@HOST/DBNAME?sslmode=require"
$env:JWT_SECRET   = "ข้อความสุ่มยาวอย่างน้อย 32 ตัวอักษร"   # ถ้าไม่ตั้ง โหมดพัฒนาจะสุ่มให้ชั่วคราว ส่วน APP_ENV=production จะไม่เริ่มบริการ

python apply_schema.py                                 # สร้างตาราง ครั้งแรกครั้งเดียว
python ingest_gallery.py <โฟลเดอร์ gallery>             # นำภาพเข้าคลังและสกัดเวกเตอร์
python create_admin.py <อีเมลผู้ดูแลระบบ> <รหัสผ่าน>      # สร้างบัญชีผู้ดูแลระบบ
uvicorn main:app --reload                              # เปิด http://127.0.0.1:8000/docs
```

ถ้าไม่มีบัญชี Neon ให้รัน `docker compose up -d` ในโฟลเดอร์ `backend` แล้วข้ามการตั้ง `DATABASE_URL` (ค่าเริ่มต้นชี้ไปที่ฐานข้อมูลในเครื่อง)

**รันชุดทดสอบ**

```powershell
cd backend
pip install -r requirements-test.txt
pytest -q tests        # 16 กรณี ใช้ตัวสกัดเวกเตอร์จำลอง ไม่ต้องโหลดโมเดล
```

ชุดทดสอบสร้างและลบฐานข้อมูล `visualsearch_test` เอง จึงต้องมี PostgreSQL + pgvector ที่สร้างฐานข้อมูลได้ (ค่าเริ่มต้นคือ Docker ในเครื่อง ถ้าใช้ที่อื่นให้ตั้ง `TEST_DB_ADMIN_URL`)

**วัดความแม่นยำ**

```powershell
python evaluate.py <โฟลเดอร์ query>                    # Top-1, Top-5, MRR และเวลา ผลอยู่ใน evaluation_results.csv
```

**API**

| Method | Path | ผู้ใช้ | หน้าที่ |
|---|---|---|---|
| GET | `/health` | – | ตรวจว่าบริการทำงาน |
| POST | `/api/search` | ลูกค้า | ค้นหาด้วยภาพ + Hard Block + บันทึกประวัติ |
| GET | `/api/parts/{part_id}` | ลูกค้า | รายละเอียดอะไหล่ |
| POST | `/api/admin/login` | ผู้ดูแลระบบ | เข้าสู่ระบบ (JWT อายุ 8 ชั่วโมง) |
| GET / PUT | `/api/admin/threshold` | ผู้ดูแลระบบ | อ่านและตั้งค่าเกณฑ์ความคล้าย |
| GET | `/api/parts/images/{name}` | ลูกค้า | ภาพในคลังอะไหล่ |
| POST | `/api/admin/parts` | ผู้ดูแลระบบ | เพิ่มอะไหล่และสกัดเวกเตอร์ |
| GET | `/api/admin/logs` | ผู้ดูแลระบบ | ประวัติการค้นหาและ Hard Block |
| GET | `/api/admin/queries/{name}` | ผู้ดูแลระบบ | ภาพค้นหาของลูกค้า (DR-05) |

ไลบรารีโอเพนซอร์สและสัญญาอนุญาต: open_clip (MIT) · pgvector (PostgreSQL License) · FastAPI (MIT) · PyTorch (BSD-3)

## 4. เอกสารของโครงงาน

| เอกสาร | ไฟล์ใน repo | ฉบับหรือสถานะ |
|---|---|---|
| แบบเสนอโครงงาน | [docs/srs/proposal.pdf](docs/srs/proposal.pdf) | SE-02 ฉบับแก้ไขหลังสอบหัวข้อ |
| SRS และ RTM | [docs/srs/SRS-T04.pdf](docs/srs/SRS-T04.pdf) · [.docx](docs/srs/SRS-T04.docx) | 1.2 · 27 ธ.ค. 2569 · tag `srs-v1.2` เติมคอลัมน์การออกแบบ (ฉบับก่อนอยู่ที่ tag `srs-v1.0` และ `srs-v1.1`) · RTM อยู่ในบทที่ 7 |
| เอกสารออกแบบ (SDD) | [docs/design/SDD-T04.pdf](docs/design/SDD-T04.pdf) · [.docx](docs/design/SDD-T04.docx) | 1.0 · 27 ธ.ค. 2569 · tag `sdd-v1.0` · [ผล walkthrough ของร่าง 0.2](docs/design/walkthrough-d08a.md) · ฉบับ 1.1 ส่ง 12 ม.ค. 2570 |
| สเปก API | [docs/design/openapi.yaml](docs/design/openapi.yaml) | OpenAPI 3.1 จำนวน 17 จุด · `x-status` บอกว่าจุดใดเขียนโค้ดแล้ว |
| V&V Profile | [docs/vv/00-vv-profile.md](docs/vv/00-vv-profile.md) | 24 พ.ย. 2569 |
| วิเคราะห์กรณีความล้มเหลว (ครั้งที่ 1) | [docs/vv/01-case-analysis.pdf](docs/vv/01-case-analysis.pdf) | 24 พ.ย. 2569 |
| V&V Strategy | [docs/vv/02-vv-strategy.md](docs/vv/02-vv-strategy.md) | 1.0 · 26 พ.ย. 2569 |
| จุดตรวจ CP1–CP5 | [docs/vv/](docs/vv/) | [CP1](docs/vv/cp1/README.md) ทบทวน SRS 8 ธ.ค. 2569 และออก SRS 1.1 · [CP2](docs/vv/cp2/README.md) แผนการทดสอบหลัก ฉบับ 1.0 · CP3–CP5 ยังไม่ถึงกำหนด |
| ผลเปรียบเทียบโมเดล | [experiments/model_comparison/](experiments/model_comparison/) | ผลเบื้องต้น 9 ตัวเลือก รอทำซ้ำกับชุดทดสอบที่ใหญ่ขึ้น (TC-MODEL-01) |

## 5. การทำงานร่วมกันและการแจ้งข้อบกพร่อง

- **branch หลัก:** `main` ห้าม push ตรง
- **วิธีรวมโค้ด:** ทำงานใน branch แยก เช่น `feature/F-03-filter` หรือ `fix/21-uploads` แล้วเปิด pull request เข้า `main` ต้องผ่าน CI และมีผู้รีวิวกด Approve อย่างน้อย 1 คนจึง merge ได้ · ทีมนี้มีผู้พัฒนาคนเดียว ผู้รีวิวคือคู่จากทีมอื่นใน ENGSE601 ครั้งที่ 3 ซึ่งเชิญเป็น collaborator เพื่อรีวิวและ Approve เท่านั้น ไม่ push โค้ด · ส่วนหลังบ้านและการเก็บภาพ (ระดับ 3 ใน V&V Strategy) ต้องรีวิวทุกครั้ง
- **ความเห็นในการรีวิว:** ขึ้นต้นด้วย `[ต้องแก้]` `[ถาม]` หรือ `[เสนอ]` เจ้าของ PR แก้หรือตอบทุกข้อก่อน merge
- **CI ที่รันทุก pull request:** [.github/workflows/lint.yml](.github/workflows/lint.yml) มี 2 งาน คือ `lint` รัน Ruff ตามกฎใน [ruff.toml](ruff.toml) (ไม่พบปัญหา และความซับซ้อนของฟังก์ชันไม่เกิน 10) และ `test` รัน pytest กับ PostgreSQL + pgvector ต้องผ่านทั้งหมด (NFR-10) · ตรวจในเครื่องได้ด้วย `ruff check backend`
- **แจ้งข้อบกพร่อง:** เปิด issue ติดป้าย `type:defect` กับป้ายความรุนแรงหนึ่งป้าย `severity:critical`, `severity:major` หรือ `severity:minor`
- **ขอเปลี่ยน SRS ระหว่างออกแบบ:** เปิด issue ติดป้าย `type:change` บอกข้อที่แก้ เหตุผล และส่วนของแบบที่กระทบ (SRS ฉบับ 1.2 เป็น baseline)
- **รุ่นของเอกสาร:** ใช้ git tag เช่น `srs-v1.0`, `srs-v1.1`, `sdd-v1.0`