"""Sürdürülebilirlik kriterleri ve sorular (docs/01-surdurulebilirlik-kriterleri.md ile uyumlu)."""

TYPES = {
    "isletme": "İşletme",
    "kurum": "Kurum",
    "bina": "Bina / Yapı",
    "otobus": "Otobüs / Araç",
    "durak": "Durak / İstasyon",
    "park": "Park / Açık alan",
}
MOBILE_TYPES = {"otobus"}  # konumu sabit olmayan türler

# kod: (ad, sütun, ağırlık)
CRITERIA = {
    "enerji": ("Enerji verimliliği", "E", 1.0),
    "yenilenebilir": ("Yenilenebilir enerji", "E", 1.0),
    "su": ("Su yönetimi", "E", 1.0),
    "atik": ("Atık yönetimi", "E", 1.0),
    "karbon": ("Karbon ayak izi / emisyon", "E", 1.2),
    "yesil": ("Yeşil alan ve biyoçeşitlilik", "E", 1.0),
    "malzeme": ("Malzeme ve tedarik", "E", 0.8),
    "erisim": ("Erişilebilirlik ve ulaşım", "S", 1.0),
    "saglik": ("Sağlık, konfor ve toplum", "S", 1.0),
    "seffaflik": ("Şeffaflık ve dayanıklılık", "G", 0.8),
}

# (kriter, soru metni, türler) — cevap: Evet=5, Kısmen=3, Hayır=0
QUESTIONS = [
    ("enerji", "Aydınlatmada LED/tasarruflu ampul kullanılıyor mu?", "*"),
    ("enerji", "Bina/araç yalıtımlı ve gereksiz enerji kaybı yok mu (kapı/pencere, klima)?", "isletme,kurum,bina,durak"),
    ("enerji", "Enerji kimlik belgesi / yüksek enerji sınıfı var mı?", "kurum,bina"),
    ("yenilenebilir", "Güneş paneli, ısı pompası veya yeşil elektrik kullanılıyor mu?", "isletme,kurum,bina,durak,park"),
    ("yenilenebilir", "Araç elektrikli veya hibrit mi?", "otobus"),
    ("su", "Su tasarruflu armatür/damlama sulama var mı?", "isletme,kurum,bina,park"),
    ("su", "Yağmur suyu toplama veya gri su geri kazanımı var mı?", "kurum,bina,park"),
    ("atik", "Ayrı geri dönüşüm kutuları (kâğıt/plastik/cam) mevcut ve kullanılıyor mu?", "*"),
    ("atik", "Tek kullanımlık plastik azaltılmış mı?", "isletme,kurum,park"),
    ("atik", "Sıfır Atık belgesi var mı?", "isletme,kurum,bina"),
    ("karbon", "Egzoz dumanı/koku gibi belirgin emisyon sorunu yok mu?", "otobus,isletme"),
    ("karbon", "Araç Euro 5/6 veya daha temiz yakıt sınıfında mı?", "otobus"),
    ("karbon", "Bisiklet/yaya ve toplu taşımayı teşvik eden düzenleme var mı?", "isletme,kurum,bina,durak"),
    ("yesil", "Çevrede yeterli ağaç, gölge veya yeşil alan var mı?", "isletme,kurum,bina,durak,park"),
    ("yesil", "Yeşil çatı/duvar veya su geçiren zemin var mı?", "bina,kurum,park"),
    ("malzeme", "Yerel, geri dönüştürülmüş veya sertifikalı malzeme/ürün kullanılıyor mu?", "isletme,bina,kurum"),
    ("malzeme", "Gıda/malzeme israfı azaltılıyor (bağış, düzenli bakım) mu?", "isletme,kurum"),
    ("erisim", "Engelli erişimi (rampa, asansör, alçak taban) mevcut mu?", "*"),
    ("erisim", "Toplu taşıma durağı yürüme mesafesinde ve bisiklet park yeri var mı?", "isletme,kurum,bina,park,durak"),
    ("saglik", "Temizlik, hava kalitesi ve gürültü seviyesi konforlu mu?", "*"),
    ("saglik", "Güvenli ve herkesin kullanabileceği bir ortam mı (aydınlatma, oturma yeri)?", "durak,park,kurum,bina"),
    ("seffaflik", "Çevre/sürdürülebilirlik belgesi veya bilgilendirme (tabela, rapor) var mı?", "isletme,kurum,bina"),
    ("seffaflik", "Bakımlı, uzun ömürlü ve düzenli bakım yapılan bir yapı/araç mı?", "*"),
]
