"""Yeşil Skor hesabı. Mantık docs/03-teknik-mimari.md'deki gibidir."""
from datetime import datetime, timezone
from collections import defaultdict
from .criteria import CRITERIA

EVIDENCE_DECLARED = 0.4   # sadece beyan
EVIDENCE_PHOTO = 0.8      # fotoğraflı
EVIDENCE_VERIFIED = 1.0   # fotoğraf + GPS doğrulandı
MIN_WEIGHT = 0.3          # altında "yetersiz veri"
FULL_CONFIDENCE_WEIGHT = 3.0


def reputation(xp: int) -> float:
    """Yeni hesap 0.5, 500 XP'de 1.0 etki."""
    return 0.5 + min(xp, 500) / 1000


def evidence(a) -> float:
    if a.photo and a.gps_verified:
        return EVIDENCE_VERIFIED
    return EVIDENCE_PHOTO if a.photo else EVIDENCE_DECLARED


def time_factor(created_at, now=None) -> float:
    """12 aydan eski veri doğrusal olarak ağırlık kaybeder (alt sınır 0.1)."""
    now = now or datetime.now(timezone.utc)
    if created_at.tzinfo is None:
        created_at = created_at.replace(tzinfo=timezone.utc)
    days = (now - created_at).days
    return 1.0 if days <= 365 else max(0.1, 1 - (days - 365) / 365)


def level(score: int | None) -> str:
    if score is None:
        return "yetersiz"
    for limit, name in ((90, "A"), (75, "B"), (55, "C"), (30, "D")):
        if score >= limit:
            return name
    return "E"


def compute(assessments, question_criterion: dict, now=None) -> dict:
    """assessments: Assessment listesi (answers + user yüklü). Her kullanıcının en son değerlendirmesi sayılır."""
    latest = {}
    for a in sorted(assessments, key=lambda x: (x.created_at.replace(tzinfo=None), x.id)):
        latest[a.user_id] = a
    crit_sum = defaultdict(float)
    crit_w = defaultdict(float)
    for a in latest.values():
        w = reputation(a.user.xp) * evidence(a) * time_factor(a.created_at, now)
        for ans in a.answers:
            c = question_criterion.get(ans.question_id)
            if c:
                crit_sum[c] += ans.value * w
                crit_w[c] += w
    per_crit = {}
    for c, tw in crit_w.items():
        if tw >= MIN_WEIGHT:
            per_crit[c] = {"score": round(crit_sum[c] / tw, 2), "weight": round(tw, 2)}
    if not per_crit:
        return {"score": None, "level": "yetersiz", "confidence": 0, "criteria": {}, "assessors": len(latest)}
    wsum = sum(CRITERIA[c][2] for c in per_crit)
    total = sum(CRITERIA[c][2] * v["score"] for c, v in per_crit.items()) / wsum
    score = round(total / 5 * 100)
    coverage = len(per_crit) / len(CRITERIA)
    depth = min(1.0, sum(crit_w.values()) / len(per_crit) / FULL_CONFIDENCE_WEIGHT)
    confidence = round(100 * (0.5 * coverage + 0.5 * depth))
    return {"score": score, "level": level(score), "confidence": confidence,
            "criteria": per_crit, "assessors": len(latest)}
