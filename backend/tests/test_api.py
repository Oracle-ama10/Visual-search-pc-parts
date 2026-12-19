"""ชุดทดสอบระบบ (Functional Test) — ใช้ฐานข้อมูลจริง แต่ใช้ตัวสกัดเวกเตอร์จำลอง (FAKE_EMBED)
เพื่อทดสอบตรรกะของ API: ค้นหา, Hard Block, Threshold, Login, บันทึก Log"""
import io
import os
import pathlib
import subprocess
import sys

import bcrypt
import numpy as np
from PIL import Image

from db import get_conn, get_threshold


def make_img(seed: int) -> bytes:
    arr = np.random.default_rng(seed).integers(0, 255, (64, 64, 3), dtype=np.uint8)
    buf = io.BytesIO()
    Image.fromarray(arr).save(buf, format="PNG")
    return buf.getvalue()


def login(client):
    with get_conn() as c:
        c.execute("INSERT INTO admin_users(email,password_hash) VALUES (%s,%s) ON CONFLICT (email) DO NOTHING",
                  ("admin@test.com", bcrypt.hashpw(b"secret123", bcrypt.gensalt()).decode()))
    r = client.post("/api/admin/login", json={"email": "admin@test.com", "password": "secret123"})
    assert r.status_code == 200
    return {"Authorization": "Bearer " + r.json()["access_token"]}


def add_part(client, h, name, seeds):
    files = [("images", (f"{i}.png", make_img(s), "image/png")) for i, s in enumerate(seeds)]
    r = client.post("/api/admin/parts", headers=h, files=files,
                    data={"name": name, "category": "GPU", "price": "1500", "stock_qty": "2"})
    assert r.status_code == 200, r.text
    return r.json()["part_id"]


def test_health(client):
    assert client.get("/health").json()["status"] == "ok"


def test_login_wrong_password(client):
    login(client)
    r = client.post("/api/admin/login", json={"email": "admin@test.com", "password": "wrong"})
    assert r.status_code == 401


def test_admin_endpoints_require_token(client):
    assert client.get("/api/admin/threshold").status_code == 401
    assert client.get("/api/admin/logs").status_code == 401


def test_add_part_and_search_match(client):
    h = login(client)
    pid = add_part(client, h, "GPU_TEST_A", [1, 2])
    r = client.post("/api/search", files={"file": ("q.png", make_img(1), "image/png")})
    body = r.json()
    assert r.status_code == 200
    assert body["is_hard_blocked"] is False
    assert body["results"][0]["part_id"] == pid
    assert body["top1_score"] > 0.99


def test_hard_block_on_unknown_image(client):
    h = login(client)
    add_part(client, h, "GPU_TEST_B", [10])
    r = client.post("/api/search", files={"file": ("q.png", make_img(999), "image/png")})
    body = r.json()
    assert body["is_hard_blocked"] is True and body["results"] == []
    assert body["fallback_message"]


def test_threshold_update_and_validation(client):
    h = login(client)
    assert client.put("/api/admin/threshold", headers=h, json={"value": 1.5}).status_code == 422
    assert client.put("/api/admin/threshold", headers=h, json={"value": 0.0}).status_code == 200
    r = client.post("/api/search", files={"file": ("q.png", make_img(999), "image/png")})
    assert r.json()["is_hard_blocked"] is False          # threshold 0 -> ไม่ตัด
    client.put("/api/admin/threshold", headers=h, json={"value": 0.9241})
    assert client.get("/api/admin/threshold", headers=h).json()["similarity_threshold"] == 0.9241


def test_logs_recorded(client):
    h = login(client)
    client.post("/api/search", files={"file": ("q.png", make_img(5), "image/png")})
    d = client.get("/api/admin/logs", headers=h).json()
    assert d["total"] >= 1 and "latency_ms" in d["items"][0]


def test_invalid_image_rejected(client):
    r = client.post("/api/search", files={"file": ("x.txt", b"not an image", "text/plain")})
    assert r.status_code == 400


# ---------------- ทดสอบการแก้ข้อบกพร่องจาก D08-A (#21 #23 #24 #25 #27) ----------------
def test_uploads_folder_not_public(client):
    # DR-05 (#21): ไม่มีเส้นทาง /uploads ให้เปิดไฟล์ตรง ๆ แล้ว
    assert client.get("/uploads/queries/x.jpg").status_code == 404


def test_query_image_admin_only(client):
    # DR-05 (#21): ภาพค้นหาเปิดได้เฉพาะผู้ดูแลระบบที่มีโทเคน
    h = login(client)
    client.post("/api/search", files={"file": ("q.png", make_img(7), "image/png")})
    item = client.get("/api/admin/logs", headers=h).json()["items"][0]
    name = item["query_image"].replace("\\", "/").split("/")[-1]
    assert client.get(f"/api/admin/queries/{name}").status_code == 401
    assert client.get(f"/api/admin/queries/{name}", headers=h).status_code == 200
    assert client.get("/api/admin/queries/..%2Fschema.sql", headers=h).status_code == 404


def test_part_image_public(client):
    h = login(client)
    pid = add_part(client, h, "GPU_TEST_IMG", [21])
    path = client.get(f"/api/parts/{pid}").json()["images"][0]
    name = path.replace("\\", "/").split("/")[-1]
    assert client.get(f"/api/parts/images/{name}").status_code == 200


def test_default_threshold_matches_brl01():
    # BRL-01 (#23): ค่าเกณฑ์ตั้งต้นในฐานข้อมูลใหม่คือ 0.8900
    with get_conn() as c:
        c.execute("DELETE FROM system_settings WHERE setting_key='similarity_threshold'")
    schema = (pathlib.Path(__file__).resolve().parents[1] / "schema.sql").read_text(encoding="utf-8")
    with get_conn() as c:
        c.execute(schema)
        assert get_threshold(c) == 0.89


def test_inactive_account_token_rejected(client):
    # FR-04.04 (#24): โทเคนเดิมใช้ไม่ได้หลังบัญชีถูกเปลี่ยนเป็น inactive
    h = login(client)
    assert client.get("/api/admin/threshold", headers=h).status_code == 200
    with get_conn() as c:
        c.execute("UPDATE admin_users SET status='inactive' WHERE email='admin@test.com'")
    try:
        assert client.get("/api/admin/threshold", headers=h).status_code == 401
    finally:
        with get_conn() as c:
            c.execute("UPDATE admin_users SET status='active' WHERE email='admin@test.com'")


def test_production_requires_jwt_secret():
    # NFR-12 (#25): โหมด production ที่ไม่ตั้ง JWT_SECRET ต้องไม่เริ่มบริการ
    env = {k: v for k, v in os.environ.items() if k != "JWT_SECRET"}
    env["APP_ENV"] = "production"
    backend = pathlib.Path(__file__).resolve().parents[1]
    r = subprocess.run([sys.executable, "-c", "import main"], cwd=backend, env=env, capture_output=True, text=True)
    assert r.returncode != 0
    assert "JWT_SECRET" in r.stderr


def test_reject_non_jpg_png(client):
    # BRL-03, FR-01.03 (#27): ภาพที่เปิดได้แต่ไม่ใช่ JPG/PNG ต้องถูกปฏิเสธ
    buf = io.BytesIO()
    Image.new("RGB", (32, 32), "red").save(buf, format="GIF")
    r = client.post("/api/search", files={"file": ("q.gif", buf.getvalue(), "image/gif")})
    assert r.status_code == 400


def test_reject_file_over_10mb(client):
    # BRL-03, FR-01.04 (#27): ไฟล์เกิน 10 MB ต้องถูกปฏิเสธพร้อมแจ้งขนาดสูงสุด
    big = make_img(1) + b"0" * (10 * 1024 * 1024)
    r = client.post("/api/search", files={"file": ("big.png", big, "image/png")})
    assert r.status_code == 413
    assert "10 MB" in r.json()["detail"]
