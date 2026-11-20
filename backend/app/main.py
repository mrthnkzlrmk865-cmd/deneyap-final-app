import json, math, os, secrets
from pathlib import Path
from fastapi import FastAPI, Depends, HTTPException, UploadFile, File, Form, Header
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from sqlalchemy import select, func
from sqlalchemy.orm import Session, selectinload

from .db import Base, engine, get_db, SessionLocal
from . import models as m, criteria as C, scoring, gamification as G
from .security import hash_password, verify_password, new_token

BASE = Path(__file__).resolve().parent.parent
UPLOADS = Path(os.getenv("UPLOAD_DIR", BASE / "uploads"))
FRONTEND = BASE.parent / "frontend"
MAX_IMG = 5 * 1024 * 1024
IMG_TYPES = {"image/jpeg": ".jpg", "image/png": ".png", "image/webp": ".webp"}
ANKARA = (39.9334, 32.8597)
VERIFY_RADIUS_M = 300


def seed(db: Session):
    if db.scalar(select(func.count(m.Question.id))):
        return
    for crit, text, types in C.QUESTIONS:
        db.add(m.Question(criterion=crit, text=text, types=types))
    db.commit()


def create_app() -> FastAPI:
    UPLOADS.mkdir(parents=True, exist_ok=True)
    Base.metadata.create_all(engine)
    with SessionLocal() as db:
        seed(db)
    app = FastAPI(title="YeşilAnkara API", version="0.1.0")
    register_routes(app)
    app.mount("/uploads", StaticFiles(directory=UPLOADS), name="uploads")
    if FRONTEND.exists():
        app.mount("/", StaticFiles(directory=FRONTEND, html=True), name="frontend")
    return app


# ---------- yardımcılar ----------
def haversine(lat1, lng1, lat2, lng2) -> float:
    r = 6371000
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dphi, dl = p2 - p1, math.radians(lng2 - lng1)
    a = math.sin(dphi / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


def current_user(authorization: str = Header(default=""), db: Session = Depends(get_db)) -> m.User:
    token = authorization.removeprefix("Bearer ").strip()
    user = db.scalar(select(m.User).where(m.User.token == token)) if token else None
    if not user:
        raise HTTPException(401, "Giriş gerekli")
    return user


async def save_image(f: UploadFile | None) -> str | None:
    if not f or not f.filename:
        return None
    ext = IMG_TYPES.get(f.content_type or "")
    if not ext:
        raise HTTPException(400, "Sadece JPEG/PNG/WEBP görsel yüklenebilir")
    data = await f.read(MAX_IMG + 1)
    if len(data) > MAX_IMG:
        raise HTTPException(400, "Görsel en fazla 5 MB olabilir")
    name = secrets.token_hex(12) + ext
    (UPLOADS / name).write_bytes(data)
    return name


def question_criterion_map(db: Session) -> dict:
    return {q.id: q.criterion for q in db.scalars(select(m.Question))}


def entity_dict(e: m.Entity, db: Session, qmap: dict, with_detail=False) -> dict:
    assessments = db.scalars(
        select(m.Assessment).where(m.Assessment.entity_id == e.id)
        .options(selectinload(m.Assessment.answers), selectinload(m.Assessment.user))
    ).all()
    s = scoring.compute(assessments, qmap)
    d = {"id": e.id, "name": e.name, "type": e.type, "type_label": C.TYPES[e.type],
         "lat": e.lat, "lng": e.lng, "plate": e.plate,
         "photo": f"/uploads/{e.photo}" if e.photo else None,
         "score": s["score"], "level": s["level"], "confidence": s["confidence"], "assessors": s["assessors"]}
    if with_detail:
        d["criteria"] = [{"code": c, "name": C.CRITERIA[c][0], "pillar": C.CRITERIA[c][1], **v}
                         for c, v in s["criteria"].items()]
        d["photos"] = [f"/uploads/{a.photo}" for a in assessments if a.photo][-8:]
    return d


# ---------- şemalar ----------
class Credentials(BaseModel):
    username: str = Field(min_length=3, max_length=40, pattern=r"^[A-Za-z0-9_.çğıöşüÇĞİÖŞÜ-]+$")
    password: str = Field(min_length=6, max_length=100)


# ---------- uçlar ----------
def register_routes(app: FastAPI):
    @app.get("/api/health")
    def health():
        return {"ok": True}

    @app.get("/api/meta")
    def meta():
        return {"center": ANKARA,
                "types": [{"code": k, "label": v, "mobile": k in C.MOBILE_TYPES} for k, v in C.TYPES.items()],
                "criteria": [{"code": k, "name": v[0], "pillar": v[1]} for k, v in C.CRITERIA.items()]}

    @app.post("/api/auth/register")
    def register(c: Credentials, db: Session = Depends(get_db)):
        if db.scalar(select(m.User).where(m.User.username == c.username)):
            raise HTTPException(409, "Bu kullanıcı adı alınmış")
        u = m.User(username=c.username, password_hash=hash_password(c.password), token=new_token())
        db.add(u); db.commit()
        return {"token": u.token, "username": u.username}

    @app.post("/api/auth/login")
    def login(c: Credentials, db: Session = Depends(get_db)):
        u = db.scalar(select(m.User).where(m.User.username == c.username))
        if not u or not verify_password(c.password, u.password_hash):
            raise HTTPException(401, "Kullanıcı adı veya şifre hatalı")
        return {"token": u.token, "username": u.username}

    @app.get("/api/me")
    def me(user: m.User = Depends(current_user), db: Session = Depends(get_db)):
        return profile(user, db)

    @app.get("/api/entities")
    def list_entities(lat: float | None = None, lng: float | None = None, radius: float = 3000,
                      type: str | None = None, q: str | None = None, limit: int = 100,
                      db: Session = Depends(get_db)):
        stmt = select(m.Entity)
        if type:
            stmt = stmt.where(m.Entity.type == type)
        if q:
            like = f"%{q}%"
            stmt = stmt.where(m.Entity.name.ilike(like) | m.Entity.plate.ilike(like))
        if lat is not None and lng is not None:
            dlat = radius / 111000
            dlng = radius / (111000 * max(math.cos(math.radians(lat)), 0.01))
            stmt = stmt.where(m.Entity.lat.between(lat - dlat, lat + dlat),
                              m.Entity.lng.between(lng - dlng, lng + dlng))
        items = db.scalars(stmt.limit(500)).all()
        if lat is not None and lng is not None:
            items = [e for e in items if haversine(lat, lng, e.lat, e.lng) <= radius]
            items.sort(key=lambda e: haversine(lat, lng, e.lat, e.lng))
        qmap = question_criterion_map(db)
        out = []
        for e in items[:min(limit, 200)]:
            d = entity_dict(e, db, qmap)
            if lat is not None and lng is not None:
                d["distance_m"] = round(haversine(lat, lng, e.lat, e.lng))
            out.append(d)
        return out

    @app.post("/api/entities", status_code=201)
    async def create_entity(name: str = Form(..., min_length=2, max_length=120), type: str = Form(...),
                            lat: float | None = Form(None), lng: float | None = Form(None),
                            plate: str | None = Form(None, max_length=40), photo: UploadFile | None = File(None),
                            user: m.User = Depends(current_user), db: Session = Depends(get_db)):
        if type not in C.TYPES:
            raise HTTPException(400, "Geçersiz tür")
        if type in C.MOBILE_TYPES:
            if not plate:
                raise HTTPException(400, "Araçlar için plaka/hat numarası gerekli")
            if not photo:
                raise HTTPException(400, "Araçlar için fotoğraf gerekli")
        elif lat is None or lng is None:
            raise HTTPException(400, "Konum (lat/lng) gerekli")
        if lat is not None and not (-90 <= lat <= 90 and -180 <= lng <= 180):
            raise HTTPException(400, "Geçersiz koordinat")
        dup = db.scalar(select(m.Entity).where(m.Entity.type == type, func.lower(m.Entity.name) == name.lower()))
        if dup and (lat is None or haversine(lat, lng, dup.lat or 0, dup.lng or 0) < 100):
            raise HTTPException(409, f"Bu nesne zaten kayıtlı (id={dup.id})")
        e = m.Entity(name=name.strip(), type=type, lat=lat, lng=lng, plate=plate,
                     photo=await save_image(photo), created_by=user.id)
        user.xp += G.XP_ADD_ENTITY
        db.add(e); db.add(user); db.commit()
        return entity_dict(e, db, question_criterion_map(db), with_detail=True)

    @app.get("/api/entities/{entity_id}")
    def get_entity(entity_id: int, db: Session = Depends(get_db)):
        e = db.get(m.Entity, entity_id)
        if not e:
            raise HTTPException(404, "Bulunamadı")
        return entity_dict(e, db, question_criterion_map(db), with_detail=True)

    @app.get("/api/entities/{entity_id}/questions")
    def questions(entity_id: int, db: Session = Depends(get_db)):
        e = db.get(m.Entity, entity_id)
        if not e:
            raise HTTPException(404, "Bulunamadı")
        out = []
        for q in db.scalars(select(m.Question).order_by(m.Question.id)):
            if q.types == "*" or e.type in q.types.split(","):
                out.append({"id": q.id, "criterion": q.criterion,
                            "criterion_name": C.CRITERIA[q.criterion][0], "text": q.text})
        return out

    @app.post("/api/entities/{entity_id}/assessments", status_code=201)
    async def assess(entity_id: int, answers: str = Form(...), lat: float | None = Form(None),
                     lng: float | None = Form(None), photo: UploadFile | None = File(None),
                     user: m.User = Depends(current_user), db: Session = Depends(get_db)):
        e = db.get(m.Entity, entity_id)
        if not e:
            raise HTTPException(404, "Bulunamadı")
        try:
            raw = {int(k): float(v) for k, v in json.loads(answers).items()}
        except Exception:
            raise HTTPException(400, "answers {soru_id: 0-5} JSON olmalı")
        valid = {q["id"] for q in questions(entity_id, db)}
        raw = {k: v for k, v in raw.items() if k in valid}
        if not raw:
            raise HTTPException(400, "En az bir geçerli cevap gerekli")
        if any(not 0 <= v <= 5 for v in raw.values()):
            raise HTTPException(400, "Cevaplar 0-5 arasında olmalı")
        photo_name = await save_image(photo)
        verified = bool(e.lat is not None and lat is not None and lng is not None
                        and haversine(lat, lng, e.lat, e.lng) <= VERIFY_RADIUS_M)
        first = not db.scalar(select(m.Assessment.id).where(
            m.Assessment.entity_id == e.id, m.Assessment.user_id == user.id))
        a = m.Assessment(entity_id=e.id, user_id=user.id, photo=photo_name, gps_verified=verified,
                         answers=[m.Answer(question_id=k, value=v) for k, v in raw.items()])
        gained = 0
        if first:  # tekrar değerlendirme skoru günceller ama XP vermez (XP kasmayı önler)
            gained = G.XP_ASSESS + (G.XP_PHOTO if photo_name else 0) + (G.XP_VERIFIED_BONUS if verified and photo_name else 0)
            user.xp += gained
        db.add(a); db.add(user); db.commit()
        return {"xp_gained": gained, "gps_verified": verified, "xp": user.xp,
                "entity": entity_dict(e, db, question_criterion_map(db), with_detail=True)}

    @app.get("/api/leaderboard")
    def leaderboard(db: Session = Depends(get_db)):
        users = db.scalars(select(m.User).order_by(m.User.xp.desc()).limit(20)).all()
        return [{"username": u.username, "xp": u.xp, "level": G.level_of(u.xp)} for u in users]

    @app.get("/api/rewards")
    def rewards():
        return G.REWARDS


def profile(user: m.User, db: Session) -> dict:
    n_ent = db.scalar(select(func.count(m.Entity.id)).where(m.Entity.created_by == user.id))
    rows = db.execute(select(m.Assessment.photo, m.Entity.type).join(m.Entity).where(m.Assessment.user_id == user.id)).all()
    return {"username": user.username, "xp": user.xp, "level": G.level_of(user.xp),
            "badges": G.badges(n_ent, len(rows), sum(1 for p, _ in rows if p), len({t for _, t in rows})),
            "entities_added": n_ent, "assessments": len(rows)}


app = create_app()
