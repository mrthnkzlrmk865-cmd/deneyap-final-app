"""OpenStreetMap'ten Çankaya'daki geri dönüşüm / şarj / çöp / park noktalarını data/places.json'a ekler.

Kullanım (internet gerekir):   python fetch_osm.py
Veri © OpenStreetMap katkıcıları (ODbL). Gönüllü verisidir; resmî/doğrulanmış değildir.
Kaynakta zaten olan noktalar (osm_id ile) tekrar eklenmez; elle eklediklerin silinmez.
"""
import json
import sys

import requests

import store

QUERY = """
[out:json][timeout:120];
area["name"="Çankaya"]["boundary"="administrative"]["admin_level"="6"]->.a;
(
  nwr(area.a)["amenity"="recycling"];
  nwr(area.a)["amenity"="charging_station"];
  nwr(area.a)["amenity"="waste_disposal"];
  nwr(area.a)["amenity"="waste_transfer_station"];
  nwr(area.a)["amenity"="waste_basket"];
  way(area.a)["leisure"="park"]["name"];
);
out center tags;
"""


def classify(tags: dict):
    a = tags.get("amenity")
    if a == "recycling":
        return "Atık getirme merkezi" if tags.get("recycling_type") == "centre" else "Geri dönüşüm noktası"
    if a == "charging_station":
        return "Elektrikli araç şarj"
    if a in ("waste_disposal", "waste_transfer_station"):
        return "Atık getirme merkezi" if a == "waste_transfer_station" else "Atık kutusu / konteyner"
    if a == "waste_basket":
        return "Atık kutusu / konteyner"
    if tags.get("leisure") == "park":
        return "Yeşil alan"
    return None


def to_places(elements):
    out = []
    for e in elements:
        kind = classify(e.get("tags", {}))
        lat = e.get("lat") or e.get("center", {}).get("lat")
        lon = e.get("lon") or e.get("center", {}).get("lon")
        if not kind or lat is None or lon is None:
            continue
        t = e["tags"]
        name = t.get("name") or t.get("operator") or t.get("brand") or kind
        note = ", ".join(x for x in [t.get("operator"), t.get("recycling:glass") and "cam", t.get("capacity") and f"{t['capacity']} soket"] if x)
        out.append({"id": f"osm-{e['type']}-{e['id']}", "name": name, "kind": kind, "lat": lat, "lon": lon,
                    "note": (note + " · " if note else "") + "Kaynak: OpenStreetMap"})
    return out


def main():
    r = requests.post("https://overpass-api.de/api/interpreter", data={"data": QUERY}, timeout=180,
                      headers={"User-Agent": "ekocankaya-prototype"})
    r.raise_for_status()
    new = to_places(r.json().get("elements", []))
    cur = store.load("places")
    have = {p["id"] for p in cur}
    added = [p for p in new if p["id"] not in have]
    store.save("places", cur + added)
    print(f"{len(added)} yeni nokta eklendi (toplam {len(cur) + len(added)}).")


if __name__ == "__main__":
    sys.exit(main())
