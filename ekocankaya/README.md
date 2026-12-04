# EKOÇANKAYA

Çankaya (Ankara) için sürdürülebilirlik haritası. Streamlit + Folium prototipi.

## Çalıştırma
```bash
cd ekocankaya
pip install -r requirements.txt
streamlit run app.py          # http://localhost:8501
```
Harita karoları ve Leaflet internetten yüklenir, bu yüzden internet gerekir.

## İki ana panel
**1) 🏛️ Belediye & Vatandaş**
- *Belediye hizmetleri*: Witcher haritası tarzı katman listesi (sayaçlı onay kutuları) + harita. Atık kutusu, geri dönüşüm noktası,
  atık getirme merkezi, elektrikli araç şarjı, yeşil alan, geri dönüşüm çalışmaları. Haritaya tıklayıp nokta ekleyebilirsin.
- *Vatandaş bildirimleri*: Reddit tarzı akış. Fotoğraflı bildirim, konum (haritaya tıklayarak), ▲▼ oy, yorum, sıralama/süzme.

**2) 🏪 İşletme Değerlendirme**
- İşletmeyi **haritadan tıkla** veya **arama kutusuyla** bul; listede yoksa haritada boş bir yere tıklayıp **yeni işletme ekle**.
- Önce **yorum** (yıldızsız). Sonra **çevresel değerlendirme**: 12 başlığın her birinden bir soru, 1–5 puan veya N/A,
  🔄 **Soruyu değiştir** ile aynı başlıktan başka soru. Sorular işletme türüne göre süzülür.
- En az 6 başlık puanlanmalı (türe uygun başlık azsa o sayı düşer). Değerlendirme puanı = cevapların ortalaması,
  işletme puanı = değerlendirmelerin ortalaması. Aynı takma adla yeni değerlendirme eskisinin yerine geçer.

## Gerçek konum verisi
`python fetch_osm.py` Çankaya'daki geri dönüşüm, şarj, çöp kutusu ve park noktalarını OpenStreetMap'ten `data/places.json`'a ekler
(gönüllü verisi, resmî değildir; internet gerekir). İlk açılışta yalnızca 2 yaklaşık park konumu vardır ve "doğrulanmalı" notu taşır.

## Dosyalar
`app.py` arayüz · `criteria.py` sorular/türler/çerçeveler · `store.py` JSON depolama ve puan · `fetch_osm.py` OSM içe aktarma

## Sınırlar (prototip)
Kimlik doğrulama yok (takma ad), JSON dosya depolama, moderasyon yok. Gerçek yayın için veritabanı, giriş, moderasyon,
fotoğraf güvenliği ve konum doğrulaması gerekir.
