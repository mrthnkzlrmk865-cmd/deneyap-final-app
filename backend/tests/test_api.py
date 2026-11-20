import os, tempfile
os.environ["DATABASE_URL"] = f"sqlite:///{tempfile.mkdtemp()}/t.db"
os.environ["UPLOAD_DIR"] = tempfile.mkdtemp()
import json
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)
PNG = b"\x89PNG\r\n\x1a\n" + b"0" * 50


def auth(name="ali"):
    r = client.post("/api/auth/register", json={"username": name, "password": "sifre123"})
    assert r.status_code == 200, r.text
    return {"Authorization": "Bearer " + r.json()["token"]}


def test_flow():
    h = auth()
    assert client.post("/api/auth/register", json={"username": "ali", "password": "sifre123"}).status_code == 409
    assert client.post("/api/auth/login", json={"username": "ali", "password": "yanlis1"}).status_code == 401
    assert client.post("/api/entities", data={"name": "X", "type": "park"}).status_code == 401
    # konum zorunlu
    assert client.post("/api/entities", data={"name": "Park A", "type": "park"}, headers=h).status_code == 400
    r = client.post("/api/entities", data={"name": "Kuğulu Park", "type": "park", "lat": 39.9026, "lng": 32.8601}, headers=h)
    assert r.status_code == 201, r.text
    eid = r.json()["id"]
    assert r.json()["score"] is None  # henüz veri yok
    assert client.post("/api/entities", data={"name": "kuğulu park", "type": "park", "lat": 39.9026, "lng": 32.8601}, headers=h).status_code == 409

    qs = client.get(f"/api/entities/{eid}/questions").json()
    assert qs and all(q["text"] for q in qs)
    ans = {str(q["id"]): 5 for q in qs}
    # sahte konum: doğrulanmaz
    r = client.post(f"/api/entities/{eid}/assessments", headers=h, data={"answers": json.dumps(ans), "lat": 40.5, "lng": 33.0},
                    files={"photo": ("a.png", PNG, "image/png")})
    assert r.status_code == 201 and r.json()["gps_verified"] is False
    r1 = r.json()
    assert r1["entity"]["score"] == 100 and r1["entity"]["level"] == "A"
    # yakın konum: doğrulanır, tekrar XP yok
    r = client.post(f"/api/entities/{eid}/assessments", headers=h, data={"answers": json.dumps({str(q["id"]): 0 for q in qs}), "lat": 39.9027, "lng": 32.8602},
                    files={"photo": ("a.png", PNG, "image/png")}).json()
    assert r["gps_verified"] is True and r["xp_gained"] == 0
    assert r["entity"]["score"] == 0  # aynı kullanıcının son değerlendirmesi sayılır
    me = client.get("/api/me", headers=h).json()
    assert me["xp"] == 20 + 10 + 5 and "İlk Adım" in me["badges"]

    near = client.get("/api/entities", params={"lat": 39.9026, "lng": 32.86, "radius": 500}).json()
    assert [e["id"] for e in near] == [eid] and near[0]["distance_m"] < 50
    assert client.get("/api/entities", params={"lat": 41.0, "lng": 29.0, "radius": 500}).json() == []
    assert client.get("/api/leaderboard").json()[0]["username"] == "ali"


def test_validation_and_vehicle():
    h = auth("veli")
    r = client.post("/api/entities", data={"name": "EGO 442", "type": "otobus", "plate": "442"}, headers=h)
    assert r.status_code == 400  # fotoğraf şart
    r = client.post("/api/entities", data={"name": "EGO 442", "type": "otobus", "plate": "442"}, headers=h,
                    files={"photo": ("b.png", PNG, "image/png")})
    assert r.status_code == 201 and r.json()["lat"] is None
    eid = r.json()["id"]
    assert client.get("/api/entities", params={"q": "442"}).json()[0]["id"] == eid
    bad = client.post("/api/entities", data={"name": "Mal", "type": "park", "lat": 39.9, "lng": 32.8}, headers=h,
                      files={"photo": ("x.exe", b"MZ", "application/octet-stream")})
    assert bad.status_code == 400
    qs = client.get(f"/api/entities/{eid}/questions").json()
    assert any("Euro" in q["text"] for q in qs)
    r = client.post(f"/api/entities/{eid}/assessments", headers=h, data={"answers": json.dumps({str(qs[0]["id"]): 9})})
    assert r.status_code == 400
