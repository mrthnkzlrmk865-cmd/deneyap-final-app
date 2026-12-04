"""Çevresel değerlendirme soruları, işletme türleri ve genel kriter çerçeveleri.

Puan yönü: her soru POZİTİF sorulur, 5 = çok iyi, 1 = çok yetersiz.
(İlk taslaktaki "gereksiz ışık açık mı?" gibi ters sorular, puanın yönü karışmasın
diye olumlu biçime çevrildi.)
"""

FOOD = {"Kafe", "Restoran", "Fırın / Pastane"}
RETAIL = {"Market / Bakkal", "Mağaza", "Fırın / Pastane"}

BUSINESS_TYPES = [
    "Kafe", "Restoran", "Fırın / Pastane", "Market / Bakkal", "Mağaza",
    "Otel / Konaklama", "Kuaför / Güzellik", "Ofis / Hizmet", "Diğer",
]

# (soru, sadece_şu_türler)  ->  None = her işletme türü
TOPICS = {
    "Enerji tüketimi ve verimliliği": [
        ("Gereksiz yere açık bırakılan ışık yok mu (ışıklar ihtiyaca göre kullanılıyor mu)?", None),
        ("Gün ışığı yeterliyken yapay aydınlatma azaltılıyor mu?", None),
        ("Kullanılmayan alanlardaki elektrikli cihazlar kapatılıyor mu?", None),
        ("Kapı açıkken klima veya ısıtıcı çalıştırılmıyor mu?", None),
    ],
    "Su tüketimi ve yönetimi": [
        ("Musluklarda gereksiz su akışı veya kaçak yok mu?", None),
        ("Tuvalet ve lavabolarda su tasarrufu sağlayan uygulamalar var mı?", None),
        ("Temizlik sırasında gereksiz su tüketimi önleniyor mu?", None),
        ("Müşterilerin kullandığı alanlarda su tasarrufuna dikkat ediliyor mu?", None),
    ],
    "Atık yönetimi ve geri dönüşüm": [
        ("Geri dönüştürülebilir atıklar diğer çöplerden ayrı toplanıyor mu?", None),
        ("Kâğıt, plastik ve cam gibi atıklar ayrı toplanıyor mu?", None),
        ("Çöp kutuları taşmadan düzenli boşaltılıyor mu?", None),
        ("İşletme çevresinde atıkların gelişigüzel bırakılması önleniyor mu?", None),
    ],
    "Plastik ve tek kullanımlık ürünler": [
        ("Tek kullanımlık plastik bardak ve tabak kullanımından kaçınılıyor mu?", FOOD),
        ("Müşteri istemediğinde pipet, çatal, kaşık veya poşet verilmiyor mu?", FOOD),
        ("Yeniden kullanılabilir bardak, tabak ve çatal-bıçak tercih ediliyor mu?", FOOD | {"Otel / Konaklama"}),
        ("Paket servislerde gereksiz ambalaj kullanımından kaçınılıyor mu?", FOOD),
        ("Alışverişte plastik poşet yerine bez çanta/kâğıt torba gibi alternatifler sunuluyor mu?", RETAIL),
    ],
    "Karbon ayak izi ve emisyonlar": [
        ("Gereksiz motorlu araç kullanımını azaltmaya yönelik uygulamalar var mı?", None),
        ("Yakın mesafeli tedariklerde yerel seçenekler tercih ediliyor mu?", FOOD | RETAIL),
        ("Kapı ve pencerelerden kaynaklanan ısı kaybı azaltılıyor mu?", None),
        ("Isıtma ve soğutma sistemleri verimli kullanılıyor mu?", None),
    ],
    "Sürdürülebilir ürün ve malzemeler": [
        ("Ürünlerde gereksiz ambalaj kullanımından kaçınılıyor mu?", FOOD | RETAIL),
        ("Geri dönüştürülebilir ambalajlar tercih ediliyor mu?", FOOD | RETAIL),
        ("Tek kullanımlık malzemeler yerine tekrar kullanılabilir malzemeler tercih ediliyor mu?", FOOD | {"Otel / Konaklama", "Kuaför / Güzellik"}),
        ("Kâğıt ve diğer sarf malzemelerinin gereksiz tüketimi önleniyor mu?", None),
    ],
    "Sürdürülebilir tedarik ve yerel üretim": [
        ("Mümkün olduğunda yerel üreticilerden tedarik yapılıyor mu?", FOOD | {"Market / Bakkal"}),
        ("Mevsiminde yetişen ürünler tercih ediliyor mu?", FOOD | {"Market / Bakkal"}),
        ("Tedarik edilen ürünlerde aşırı ambalajdan kaçınılıyor mu?", FOOD | RETAIL),
        ("Tekrar kullanılabilir taşıma kasaları veya ambalajlar kullanılıyor mu?", FOOD | {"Market / Bakkal"}),
    ],
    "Biyolojik çeşitlilik ve doğal yaşam": [
        ("İşletme önündeki yeşil alanlara ve bitkilere zarar verilmiyor mu?", None),
        ("Ağaçların ve bitkilerin korunmasına dikkat ediliyor mu?", None),
        ("Açık alanlarda gereksiz kimyasal ilaçlama sınırlandırılıyor mu?", None),
        ("Çevredeki yeşil alanlar ve canlıların yaşam alanları korunuyor mu?", None),
    ],
    "Kimyasal kullanımı ve çevre kirliliği": [
        ("Temizlik kimyasalları ihtiyaç kadar kullanılıyor mu?", None),
        ("Kimyasal ürünler lavaboya veya doğaya kontrolsüz dökülmüyor mu?", None),
        ("Atık yağlar lavaboya veya normal çöpe dökülmüyor mu?", FOOD),
        ("Daha az çevresel etkili temizlik ürünleri tercih ediliyor mu?", None),
    ],
    "Gıda israfı ve organik kaynak yönetimi": [
        ("Mutfakta gıda israfını azaltan uygulamalar var mı?", FOOD),
        ("Tüketilebilir fazla gıdalar çöpe atılmak yerine değerlendiriliyor mu?", FOOD | {"Market / Bakkal"}),
        ("Farklı porsiyon seçenekleri sunuluyor mu?", FOOD),
        ("Organik mutfak atıkları diğer atıklardan ayrı toplanıyor mu?", FOOD | {"Market / Bakkal"}),
    ],
    "Yeşil bina ve fiziksel çevre": [
        ("İşletme önündeki kaldırım ve çevre temiz tutuluyor mu?", None),
        ("İşletmenin çevresindeki yeşil alanlara özen gösteriliyor mu?", None),
        ("Doğal ışık ve havalandırmadan yararlanılıyor mu?", None),
        ("Isıtma ve soğutma sistemlerinin gereksiz çalışması önleniyor mu?", None),
    ],
    "Çevresel sorumluluk ve bilinç": [
        ("Geri dönüşüm konusunda müşterileri bilgilendiren işaretler var mı?", None),
        ("Müşterilere gereksiz tek kullanımlık ürün verilmesi önleniyor mu?", FOOD | RETAIL),
        ("İşletme çevresel konulardaki müşteri önerilerini dikkate alıyor mu?", None),
        ("İşletmenin çevreyi korumaya yönelik gözlemlenebilir uygulamaları var mı?", None),
    ],
}

SCALE = {
    1: "Çok yetersiz", 2: "Yetersiz", 3: "Orta", 4: "İyi", 5: "Çok iyi",
}
MIN_TOPICS = 6  # puanın yayımlanması için gereken en az geçerli (N/A olmayan) başlık


def applicable_questions(topic: str, btype: str) -> list[str]:
    return [q for q, only in TOPICS[topic] if only is None or btype in only]


def applicable_topics(btype: str) -> list[str]:
    return [t for t in TOPICS if applicable_questions(t, btype)]


def min_topics(btype: str) -> int:
    return min(MIN_TOPICS, len(applicable_topics(btype)))


# Genel (küresel) işletme sürdürülebilirlik çerçeveleri ve bizim 12 başlıkla ilişkisi.
# Genel bilgi amaçlıdır; resmî belge/standart metinleri için ilgili kuruma bakılmalıdır.
FRAMEWORKS = [
    ("ISO 14001 – Çevre Yönetim Sistemi", "Atık, su, enerji, kimyasal, emisyon, sürekli iyileştirme",
     "Enerji · Su · Atık · Kimyasal · Karbon"),
    ("ISO 50001 – Enerji Yönetimi", "Enerji tüketiminin ölçülmesi ve azaltılması",
     "Enerji · Karbon · Yeşil bina"),
    ("B Corp (B Impact Assessment)", "Yönetişim, çalışanlar, toplum, ÇEVRE, müşteriler",
     "Çevresel sorumluluk · Tedarik · Atık · Enerji"),
    ("LEED / BREEAM (yeşil bina)", "Enerji, su, malzeme, atık, iç mekân kalitesi, arazi/ekoloji",
     "Yeşil bina · Su · Enerji · Biyoçeşitlilik"),
    ("Green Key / Green Globe / GSTC (turizm-konaklama)", "Su-enerji tasarrufu, atık, kimyasal, tedarik, misafir bilinci",
     "Hemen hemen tüm başlıklar"),
    ("AB Ecolabel / Eko-etiketler", "Ürün/hizmetin yaşam döngüsü, ambalaj, kimyasal içeriği",
     "Sürdürülebilir ürün · Kimyasal · Ambalaj"),
    ("GRI Standartları / CDP (raporlama)", "Malzeme, enerji, su, emisyon, atık göstergeleri",
     "Enerji · Su · Karbon · Atık"),
    ("Türkiye – Sıfır Atık Belgesi", "Kaynakta ayrıştırma, geri dönüşüm, atık azaltma",
     "Atık yönetimi · Plastik · Gıda israfı"),
]
