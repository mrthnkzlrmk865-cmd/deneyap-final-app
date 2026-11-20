# 3. Teknik Mimari (Yazılım Tarafı)

## 3.1 Dil ve teknoloji seçenekleri
| Katman | Önerilen (başlangıç için kolay) | Alternatif |
|---|---|---|
| Mobil/Web arayüz | **React Native (Expo) + TypeScript** — tek kodla Android/iOS; hızlı prototip için **PWA (React + Vite)** | Flutter (Dart) |
| Harita | **Leaflet / MapLibre + OpenStreetMap** (ücretsiz) | Google Maps SDK (ücretli) |
| Sunucu (API) | **Python FastAPI** (Deneyap öğrencileri için okunaklı) | Node.js + Express |
| Veritabanı | **PostgreSQL + PostGIS** (konum sorguları) | Hızlı prototip: **Supabase** (PostgreSQL + auth + dosya depolama hazır) |
| Fotoğraf depolama | Supabase Storage / S3 uyumlu | Cloudinary |
| Kimlik doğrulama | Supabase Auth / JWT (e-posta, Google) | Firebase Auth |
| Yapay zekâ (ileri) | Claude API veya TensorFlow Lite ile fotoğraf sınıflandırma | |
| Dağıtım | Render/Railway/Vercel, GitHub Actions CI | |

**Öneri:** MVP için **Supabase + React (PWA, TypeScript) + Leaflet**, ileri aşamada FastAPI servisi (puan algoritması, AI).

## 3.2 Genel mimari
```
[Mobil/Web App] --HTTPS--> [API (FastAPI)] --> [PostgreSQL+PostGIS]
        |                        |--> [Fotoğraf depolama]
        |                        |--> [Skor motoru / AI servisi]
        '--> Harita (OSM tiles)  '--> [Açık veri içe aktarma (cron)]
```

## 3.3 Veri modeli (özet)
- `users(id, ad, itibar, xp, seviye, rol)`
- `entities(id, tur[isletme|kurum|bina|otobus|park...], ad, konum geography(Point), plaka_hat, olusturan, durum)`
- `criteria(id, kod, ad, sutun, sdg)` ve `entity_type_criteria(tur, criterion_id, agirlik)`
- `questions(id, criterion_id, metin, tur_filtre)`
- `assessments(id, entity_id, user_id, tarih, gps_dogrulandi)`
- `answers(assessment_id, question_id, deger 0-5, kanit_tipi)`
- `photos(id, assessment_id, url, exif_konum, hash)`
- `scores(entity_id, kriter_skorlari jsonb, toplam, guven, guncelleme)`
- `badges`, `user_badges`, `rewards`, `redemptions`, `reports(sikayet)`

## 3.4 Skor algoritması (sözde kod)
```python
def kriter_skoru(cevaplar):
    # cevap: değer 0-5, kullanıcı itibarı, kanıt çarpanı, yaş (gün)
    agirlik_toplam = sum(c.itibar * c.kanit * zaman_carpani(c.yas) for c in cevaplar)
    if agirlik_toplam < ESIK: return None            # yetersiz veri
    return sum(c.deger * w(c) for c in cevaplar) / agirlik_toplam   # ağırlıklı medyan da kullanılabilir

def yesil_skor(entity):
    ks = {k: kriter_skoru(...) for k in kriterler(entity.tur)}
    mevcut = {k: v for k, v in ks.items() if v is not None}
    toplam = sum(AGIRLIK[k] * v for k, v in mevcut.items()) / sum(AGIRLIK[k] for k in mevcut)
    return round(toplam / 5 * 100), guven(mevcut, cevap_sayisi)
```

## 3.5 Örnek API uçları
```
GET  /entities?lat=39.93&lng=32.85&radius=500&type=
POST /entities                       (yeni nesne + foto)
GET  /entities/{id}                  (skor, kriter dağılımı)
GET  /entities/{id}/questions        (türe göre anket)
POST /entities/{id}/assessments      (cevaplar + foto)
GET  /leaderboard?scope=mahalle
POST /rewards/{id}/redeem
```
PostGIS: `ST_DWithin(konum, ST_MakePoint(:lng,:lat)::geography, :radius)`.

## 3.6 Geliştirme yol haritası
1. **MVP (1–2 ay):** harita + nesne ekleme + 10 evrensel kriter anketi + basit ortalama skor + giriş.
2. **v2:** fotoğraf kanıtı + EXIF doğrulama + XP/rozet + liderlik tablosu.
3. **v3:** türe özel anketler, güven skoru, moderasyon, açık veri entegrasyonu (OSM, Ankara açık veri).
4. **v4:** ödül mağazası/sponsorlar, işletme paneli, AI fotoğraf analizi, bildirimler.

## 3.7 Takım görev dağılımı (öneri)
Arayüz/UX · Harita ve konum · Backend/veritabanı · Skor algoritması ve veri (kriterler) · Test, belge, sunum.

## 3.8 Depo yapısı (kodlama aşamasında)
```
/docs  /backend (FastAPI)  /frontend (React+Vite PWA)  /db (şema, seed: kriterler/sorular)
```
