XP_ADD_ENTITY = 20
XP_ASSESS = 10
XP_PHOTO = 5
XP_VERIFIED_BONUS = 5

REWARDS = [
    {"id": "fidan", "name": "Bir fidan bağışı", "cost": 200, "desc": "Puanın Ankara'da bir fidana dönüşür (pilot)."},
    {"id": "kupon", "name": "Ortak işletme indirim kuponu", "cost": 350, "desc": "Yüksek skorlu ortak işletmelerde indirim (sponsorla belirlenecek)."},
    {"id": "rozet-altin", "name": "Altın Yeşil profil çerçevesi", "cost": 500, "desc": "Profilde özel çerçeve."},
]


def level_of(xp: int) -> int:
    return xp // 100 + 1


def badges(n_entities: int, n_assess: int, n_photos: int, n_types: int) -> list[str]:
    out = []
    if n_assess >= 1: out.append("İlk Adım")
    if n_assess >= 10: out.append("Mahalle Bekçisi")
    if n_entities >= 3: out.append("Keşfedici")
    if n_photos >= 5: out.append("Kanıt Avcısı")
    if n_types >= 4: out.append("Yeşil Gezgin")
    return out
