"""Basit JSON depolama (prototip). Çok kullanıcılı yayın için gerçek veritabanı gerekir."""
import json
import os
import tempfile
import time
import uuid
from pathlib import Path

DATA_DIR = Path(os.environ.get("EKO_DATA_DIR", Path(__file__).parent / "data"))
PHOTO_DIR = DATA_DIR / "photos"
FILES = {
    "places": DATA_DIR / "places.json",
    "businesses": DATA_DIR / "businesses.json",
    "posts": DATA_DIR / "posts.json",
}

# Doğrulanmış resmî veri DEĞİLDİR; yalnızca haritanın boş görünmemesi için yaklaşık konumlar.
SEED_PLACES = [
    {"id": "seed-kugulu", "name": "Kuğulu Park", "kind": "Yeşil alan", "lat": 39.9025, "lon": 32.8590,
     "note": "Yaklaşık konum – doğrulanmalı."},
    {"id": "seed-segmenler", "name": "Seğmenler Parkı", "kind": "Yeşil alan", "lat": 39.9087, "lon": 32.8586,
     "note": "Yaklaşık konum – doğrulanmalı."},
]
DEFAULTS = {"places": SEED_PLACES, "businesses": [], "posts": []}


def new_id() -> str:
    return uuid.uuid4().hex[:12]


def now() -> str:
    return time.strftime("%Y-%m-%d %H:%M")


def load(name: str):
    path = FILES[name]
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        save(name, DEFAULTS[name])
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return json.loads(json.dumps(DEFAULTS[name]))


def save(name: str, data) -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    path = FILES[name]
    fd, tmp = tempfile.mkstemp(dir=DATA_DIR, suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    os.replace(tmp, path)  # yarım yazılmış dosya kalmasın


def save_photo(post_id: str, filename: str, content: bytes) -> str:
    PHOTO_DIR.mkdir(parents=True, exist_ok=True)
    ext = Path(filename).suffix.lower()
    if ext not in {".png", ".jpg", ".jpeg"}:
        raise ValueError("Desteklenmeyen dosya türü")
    out = PHOTO_DIR / f"{post_id}{ext}"
    out.write_bytes(content)
    return out.name


def business_score(b: dict):
    """İşletme puanı = tüm değerlendirmelerin ortalamasının ortalaması. Yoksa None."""
    vals = [r["avg"] for r in b.get("reviews", []) if r.get("avg") is not None]
    return sum(vals) / len(vals) if vals else None


def topic_averages(b: dict) -> dict:
    acc: dict[str, list[int]] = {}
    for r in b.get("reviews", []):
        for t, a in r.get("answers", {}).items():
            acc.setdefault(t, []).append(a["score"])
    return {t: sum(v) / len(v) for t, v in acc.items()}
