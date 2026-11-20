# Deneyap Final – Ankara Sürdürülebilirlik Haritası (çalışma adı: **YeşilAnkara**)

Ankara'daki işletme, kurum, bina, toplu taşıma aracı gibi her şeyi **GPS + fotoğraf + kullanıcı değerlendirmesi** ile
sürdürülebilirlik kriterlerine göre puanlayan, katkı yapanları **ödüllendiren** bir mobil/web uygulama fikri.

## Belgeler
| Belge | İçerik |
|---|---|
| [docs/01-surdurulebilirlik-kriterleri.md](docs/01-surdurulebilirlik-kriterleri.md) | Değerlendirme kriterleri, puanlama, nesne türlerine göre sorular |
| [docs/02-uygulama-tasarimi.md](docs/02-uygulama-tasarimi.md) | Özellikler, ödül/oyunlaştırma, doğrulama, güvenlik |
| [docs/03-teknik-mimari.md](docs/03-teknik-mimari.md) | Yazılım dili, mimari, veritabanı, API, puan algoritması, yol haritası |
| [docs/04-acik-sorular.md](docs/04-acik-sorular.md) | Kodlamaya geçmeden önce takımın karar vermesi gerekenler |

## MVP'yi çalıştırma
```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload      # http://localhost:8000  (web arayüzü + API, /docs: Swagger)
python -m pytest -q                # testler
```
Varsayılan veritabanı SQLite'tır. PostgreSQL için `DATABASE_URL` ortam değişkenini verin.

## Yapı
- `backend/app` — FastAPI: kriterler (`criteria.py`), skor motoru (`scoring.py`), XP/rozet (`gamification.py`), API (`main.py`)
- `frontend/` — Leaflet haritalı PWA (vanilla JS), API ile aynı sunucudan servis edilir
- `docs/` — tasarım belgeleri

## Durum
Aşama 1: Fikir/belgeler ✅ · Aşama 2: MVP (harita, nesne ekleme, anket, skor, XP/rozet, liderlik) ✅ · Sıradaki: bkz. docs/03 yol haritası (v2).
