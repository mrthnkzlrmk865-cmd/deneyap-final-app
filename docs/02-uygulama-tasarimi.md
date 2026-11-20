# 2. Uygulama Tasarımı

## 2.1 Temel akış
1. Kullanıcı haritayı açar (GPS ile konumu bulunur) → yakındaki işletme/kurum/durak/bina listelenir.
2. Nesneyi seçer **veya** "Yeni nesne ekle" (tür seç + GPS + ad + fotoğraf). Otobüs gibi hareketli nesneler için **plaka/hat numarası + fotoğraf**, konum zorunlu değil.
3. Türe uygun kısa anketi doldurur, fotoğraf ekler.
4. Sistem Yeşil Skoru günceller; kullanıcı **puan/rozet** kazanır.
5. Harita renkli iğnelerle (kırmızı→yeşil) şehrin durumunu gösterir.

## 2.2 Ekranlar
Harita · Nesne detayı (skor, radar grafik, fotoğraflar, yorumlar) · Değerlendir · Nesne ekle · Liderlik tablosu · Profil/rozetler · Ödüller · "Yeşil Öneri" (nasıl iyileştirilir).

## 2.3 Ödül ve oyunlaştırma
- **XP / Yeşil Puan:** nesne ekleme (+20), değerlendirme (+10), fotoğraf kanıtı (+5), başkasının değerlendirmesini doğrulama (+3), doğrulanan değerlendirme bonusu (+10).
- **Rozetler:** "İlk Adım", "Otobüs Dedektifi", "Mahalle Bekçisi", "Yeşil Gezgin" vb.
- **Seviyeler ve haftalık görevler:** "Bu hafta 3 durağı değerlendir".
- **Gerçek ödül (öneri):** ortak işletmelerden indirim kuponları, belediye/sponsor ödülleri, ağaç dikimi bağışı ("puanını bir fidana çevir"), okul/mahalle bazlı takım yarışması (Deneyap sınıfı gibi).
- **İşletmeye ödül:** "Yeşil Ankara" sertifika tabelası/QR kod, yüksek skorlu işletmelerin öne çıkarılması.

## 2.4 Güvenilirlik ve kötüye kullanım önlemi
- Fotoğrafta EXIF/GPS ile **konumda mı çekildi** kontrolü; aynı fotoğrafın tekrar yüklenmesi (hash) engellenir.
- Yeni hesabın etkisi düşük; itibar arttıkça ağırlık artar.
- Çapraz doğrulama: aynı nesneyi birden çok kişi onaylarsa kanıt güçlenir.
- Aşırı uç/rakip kaynaklı kötü puan tespiti (aykırı değer süzme, medyan kullanımı).
- Şikâyet butonu + moderasyon paneli. Haksız karalama / iftira riskine karşı yorumlar **gerçeğe dayalı sorulara** (checkbox) dayanır, serbest metin sınırlıdır.
- Adil uyarı: işletmelere "itiraz/güncelleme gönderme" hakkı (doğrulanmış işletme hesabı).

## 2.5 Gizlilik / hukuk (KVKK)
Konum yalnızca değerlendirme anında kullanılır, kişisel veri minimumda tutulur, yüzler/plakalar fotoğrafta bulanıklaştırılır, hesap silme hakkı sunulur. Yaş sınırı: Deneyap öğrencileri için ebeveyn izni/anonim kullanım düşünülmeli.
