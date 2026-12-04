"""EKOÇANKAYA – Çankaya sürdürülebilirlik haritası (Streamlit prototipi).

Ana panel 1: Belediye & Vatandaş  -> (a) Belediye hizmetleri haritası, (b) Vatandaş bildirimleri
Ana panel 2: İşletme değerlendirme
"""
from html import escape

import folium
import streamlit as st
from folium.plugins import MarkerCluster
from streamlit_folium import st_folium

import store
from criteria import (BUSINESS_TYPES, FRAMEWORKS, SCALE, applicable_questions,
                      applicable_topics, min_topics)

CENTER = (39.9080, 32.8600)  # Çankaya
ZOOM = 13

st.set_page_config(page_title="EKOÇANKAYA", page_icon="🌱", layout="wide")
st.markdown("""
<style>
.stApp {background:#f4f7f3;}
section[data-testid="stSidebar"] {background:#14251e;}
section[data-testid="stSidebar"] label, section[data-testid="stSidebar"] p, section[data-testid="stSidebar"] h2, section[data-testid="stSidebar"] [data-testid="stCaptionContainer"] {color:#e8f2ea !important;}
section[data-testid="stSidebar"] code {background:transparent;color:#bfe3c9 !important;}
.hero {background:linear-gradient(120deg,#173b2c,#286044);padding:16px 22px;border-radius:16px;color:white;margin-bottom:10px;}
.hero h1 {color:white;margin:0;font-size:1.7rem;}
.hero div {color:#d6e7dc;font-size:12px;letter-spacing:.08em;}
div[data-testid="stMetric"] {background:white;padding:10px 14px;border-radius:12px;border:1px solid #e1e9e1;}
</style>""", unsafe_allow_html=True)

PLACE_KINDS = {  # tür: (harita rengi, fontawesome ikonu, emoji)
    "Atık kutusu / konteyner": ("gray", "trash", "🗑️"),
    "Geri dönüşüm noktası": ("green", "recycle", "♻️"),
    "Atık getirme merkezi": ("darkgreen", "industry", "🏭"),
    "Elektrikli araç şarj": ("orange", "bolt", "⚡"),
    "Yeşil alan": ("lightgreen", "tree", "🌳"),
    "Geri dönüşüm çalışması": ("purple", "star", "📣"),
}
POST_CATS = ["Taşmış / eksik çöp kutusu", "Geri dönüşüm kutusu eksik", "Çevre kirliliği",
             "Yeşil alan sorunu", "Bozuk altyapı", "Elektrikli şarj sorunu", "Diğer"]


# ---------------------------------------------------------------- yardımcılar
def init(name):
    if name not in st.session_state:
        st.session_state[name] = store.load(name)
    return st.session_state[name]


def commit(name):
    store.save(name, st.session_state[name])


def user() -> str:
    return (st.session_state.get("user") or "Misafir").strip()[:30] or "Misafir"


def nearest(items, obj, tol=2e-4):
    best, bd = None, tol
    for it in items:
        d = abs(it["lat"] - obj["lat"]) + abs(it["lon"] - obj["lng"])
        if d < bd:
            best, bd = it, d
    return best


def handle_clicks(res, ns, items):
    """Haritadaki son tıklamayı işler: işaretçi -> seçim, boş yer -> bekleyen nokta."""
    res = res or {}
    obj, pt = res.get("last_object_clicked"), res.get("last_clicked")
    if obj and obj != st.session_state.get(f"{ns}_po"):
        st.session_state[f"{ns}_po"] = obj
        st.session_state[f"{ns}_pp"] = pt  # aynı tıklamanın "boş yer" olarak sayılmaması için
        hit = nearest(items, obj)
        if hit:
            st.session_state[f"{ns}_sel"] = hit["id"]
            st.session_state[f"{ns}_pt"] = None
            return
    if pt and pt != st.session_state.get(f"{ns}_pp"):
        st.session_state[f"{ns}_pp"] = pt
        st.session_state[f"{ns}_pt"] = (round(pt["lat"], 6), round(pt["lng"], 6))
        st.session_state[f"{ns}_sel"] = None


def base_map(ns):
    view = st.session_state.get(f"{ns}_view", (*CENTER, ZOOM))
    return folium.Map(location=view[:2], zoom_start=view[2], tiles="OpenStreetMap", control_scale=True), view


def pending_marker(m, ns):
    pt = st.session_state.get(f"{ns}_pt")
    if pt:
        folium.Marker(pt, tooltip="Seçilen nokta", icon=folium.Icon(color="black", icon="plus", prefix="fa")).add_to(m)


def focus(ns, lat, lon, zoom=17):
    st.session_state[f"{ns}_view"] = (lat, lon, zoom)


def popup(title, *lines):
    body = "<br>".join(escape(str(l)) for l in lines if l)
    return folium.Popup(f"<b>{escape(title)}</b><br>{body}", max_width=260)


def score_color(s):
    return "blue" if s is None else "green" if s >= 4 else "orange" if s >= 3 else "red"


# ---------------------------------------------------------------- kenar çubuğu
places, businesses, posts = init("places"), init("businesses"), init("posts")

with st.sidebar:
    st.markdown("## 🌱 EKOÇANKAYA")
    st.caption("Sürdürülebilir şehir platformu")
    st.text_input("Takma adın", value="Misafir", key="user", max_chars=30,
                  help="Oy, yorum ve değerlendirmelerde görünür.")
    st.divider()
    st.caption(f"🏛️ {len(places)} belediye noktası\n\n📣 {len(posts)} vatandaş bildirimi\n\n🏪 {len(businesses)} işletme")
    st.divider()
    st.caption("Prototip · veriler `ekocankaya/data/` klasöründe JSON olarak saklanır.")

st.markdown('<div class="hero"><h1>🌱 EKOÇANKAYA</h1><div>ANKARA · ÇANKAYA · SÜRDÜRÜLEBİLİR ŞEHİR</div></div>',
            unsafe_allow_html=True)

main = st.radio("Ana panel", ["🏛️ Belediye & Vatandaş", "🏪 İşletme Değerlendirme"],
                horizontal=True, label_visibility="collapsed", key="main_panel")


# ================================================================ PANEL 1A
def municipal_section():
    ns = "mun"
    left, right = st.columns([1, 3.2])
    visible = {}
    with left:
        st.markdown("##### Katmanlar")
        counts = {k: sum(1 for p in places if p["kind"] == k) for k in PLACE_KINDS}
        for kind, (_, _, emoji) in PLACE_KINDS.items():
            visible[kind] = st.checkbox(f"{emoji} {kind} ({counts[kind]})", value=True, key=f"layer_{kind}")
        st.caption("Noktaları haritadan tıklayıp ayrıntısını görebilirsin.")

    shown = [p for p in places if visible.get(p["kind"])]
    with right:
        m, view = base_map(ns)
        for kind, (color, icon, _) in PLACE_KINDS.items():
            pts = [p for p in shown if p["kind"] == kind]
            if not pts:
                continue
            grp = MarkerCluster(name=kind).add_to(m)
            for p in pts:
                folium.Marker([p["lat"], p["lon"]], tooltip=escape(p["name"]),
                              popup=popup(p["name"], kind, p.get("date"), p.get("note")),
                              icon=folium.Icon(color=color, icon=icon, prefix="fa")).add_to(grp)
        pending_marker(m, ns)
        res = st_folium(m, height=540, use_container_width=True, key="map_mun", center=view[:2], zoom=view[2],
                        returned_objects=["last_clicked", "last_object_clicked"])
        handle_clicks(res, ns, shown)

        sel = next((p for p in places if p["id"] == st.session_state.get(f"{ns}_sel")), None)
        if sel:
            emoji = PLACE_KINDS[sel["kind"]][2]
            with st.container(border=True):
                st.markdown(f"### {emoji} {sel['name']}")
                st.caption(f"{sel['kind']} · {sel['lat']:.5f}, {sel['lon']:.5f}")
                if sel.get("date"):
                    st.write(f"📅 {sel['date']}")
                if sel.get("note"):
                    st.write(sel["note"])
        pt = st.session_state.get(f"{ns}_pt")
        with st.expander("➕ Haritaya nokta ekle (yönetici)", expanded=bool(pt)):
            if not pt:
                st.info("Önce haritada eklemek istediğin yere tıkla.")
            else:
                st.caption(f"Seçilen konum: {pt[0]:.6f}, {pt[1]:.6f}")
                with st.form("add_place", clear_on_submit=True):
                    name = st.text_input("Nokta adı")
                    kind = st.selectbox("Tür", list(PLACE_KINDS))
                    date = st.text_input("Tarih (yalnızca 'Geri dönüşüm çalışması' için)", placeholder="örn. 12 Nisan 2027, 10:00")
                    note = st.text_area("Açıklama")
                    if st.form_submit_button("Haritaya ekle", type="primary"):
                        if not name.strip():
                            st.error("Nokta adı gerekli.")
                        else:
                            places.append({"id": store.new_id(), "name": name.strip(), "kind": kind, "lat": pt[0],
                                           "lon": pt[1], "note": note.strip(), "date": date.strip() or None})
                            commit("places")
                            st.session_state[f"{ns}_pt"] = None
                            st.rerun()


# ================================================================ PANEL 1B
def vote(post, delta):
    u = user()
    votes = post.setdefault("votes", {})
    votes[u] = 0 if votes.get(u) == delta else delta  # aynı oya tekrar basınca geri al
    commit("posts")


def post_score(p):
    return sum(p.get("votes", {}).values())


def render_post(p, key):
    with st.container(border=True):
        c1, c2 = st.columns([1, 12])
        with c1:
            st.button("▲", key=f"up_{key}", on_click=vote, args=(p, 1))
            st.markdown(f"<div style='text-align:center;font-weight:700'>{post_score(p)}</div>", unsafe_allow_html=True)
            st.button("▼", key=f"dn_{key}", on_click=vote, args=(p, -1))
        with c2:
            st.caption(f"{p['category']} · {p['author']} · {p['created']}")
            st.markdown(f"#### {p['title']}")
            if p.get("text"):
                st.write(p["text"])
            if p.get("photo") and (store.PHOTO_DIR / p["photo"]).exists():
                st.image(str(store.PHOTO_DIR / p["photo"]), use_container_width=True)
            if p.get("lat"):
                st.caption(f"📍 {p['lat']:.5f}, {p['lon']:.5f}")
            with st.expander(f"💬 Yorumlar ({len(p.get('comments', []))})"):
                for c in p.get("comments", []):
                    st.markdown(f"**{c['author']}** · {c['created']}")
                    st.write(c["text"])
                with st.form(f"cm_{key}", clear_on_submit=True):
                    txt = st.text_input("Yorum yaz", max_chars=500)
                    if st.form_submit_button("Gönder") and txt.strip():
                        p.setdefault("comments", []).append({"author": user(), "text": txt.strip(), "created": store.now()})
                        commit("posts")
                        st.rerun()


def citizen_section():
    ns = "post"
    feed, right = st.columns([3, 2.4])
    with right:
        st.markdown("##### Bildirim haritası")
        st.caption("Yeni bildirim için boş bir yere tıkla; mevcut bildirimi görmek için işaretçiye tıkla.")
        m, view = base_map(ns)
        located = [p for p in posts if p.get("lat")]
        for p in located:
            folium.Marker([p["lat"], p["lon"]], tooltip=escape(p["title"]), popup=popup(p["title"], p["category"]),
                          icon=folium.Icon(color="red", icon="camera", prefix="fa")).add_to(m)
        pending_marker(m, ns)
        res = st_folium(m, height=520, use_container_width=True, key="map_post", center=view[:2], zoom=view[2],
                        returned_objects=["last_clicked", "last_object_clicked"])
        handle_clicks(res, ns, located)

    with feed:
        pt = st.session_state.get(f"{ns}_pt")
        with st.expander("📷 Yeni bildirim paylaş", expanded=bool(pt)):
            with st.form("new_post", clear_on_submit=True):
                title = st.text_input("Başlık", max_chars=120, placeholder="örn. Park girişindeki çöp kutusu taşmış")
                cat = st.selectbox("Kategori", POST_CATS)
                text = st.text_area("Ayrıntı (isteğe bağlı)", max_chars=1500)
                photo = st.file_uploader("Fotoğraf", type=["png", "jpg", "jpeg"])
                st.caption(f"📍 Konum: {pt[0]:.5f}, {pt[1]:.5f}" if pt else "📍 Konum seçilmedi (haritaya tıkla).")
                if st.form_submit_button("Paylaş", type="primary"):
                    if not title.strip():
                        st.error("Başlık gerekli.")
                    elif photo and photo.size > 5_000_000:
                        st.error("Fotoğraf en fazla 5 MB olabilir.")
                    else:
                        pid = store.new_id()
                        fname = store.save_photo(pid, photo.name, photo.getvalue()) if photo else None
                        posts.append({"id": pid, "title": title.strip(), "category": cat, "text": text.strip(),
                                      "author": user(), "created": store.now(), "photo": fname,
                                      "lat": pt[0] if pt else None, "lon": pt[1] if pt else None,
                                      "votes": {user(): 1}, "comments": []})
                        commit("posts")
                        st.session_state[f"{ns}_pt"] = None
                        st.rerun()

        c1, c2 = st.columns(2)
        sort = c1.selectbox("Sırala", ["Yeni", "En çok oy alan"], label_visibility="collapsed")
        flt = c2.selectbox("Kategori", ["Tümü"] + POST_CATS, label_visibility="collapsed")
        items = [p for p in posts if flt == "Tümü" or p["category"] == flt]
        items.sort(key=(lambda p: p["created"]) if sort == "Yeni" else post_score, reverse=True)
        sel = st.session_state.get(f"{ns}_sel")
        if sel:
            chosen = next((p for p in posts if p["id"] == sel), None)
            if chosen:
                st.markdown("**📍 Haritadan seçilen bildirim**")
                render_post(chosen, f"sel_{chosen['id']}")
                items = [p for p in items if p["id"] != sel]
                st.divider()
        if not items and not sel:
            st.info("Henüz bildirim yok. İlk bildirimi sen paylaş!")
        for p in items:
            render_post(p, p["id"])


# ================================================================ PANEL 2
def change_question(ikey, skey):
    st.session_state[ikey] = st.session_state.get(ikey, 0) + 1
    st.session_state[skey] = "N/A"  # soru değişince eski puan yeni soruya taşınmasın


def clear_rating_state(bid):
    for k in [k for k in st.session_state if k.startswith((f"qi_{bid}_", f"sc_{bid}_"))]:
        del st.session_state[k]


def rating_ui(b):
    btype = b["type"]
    topics = applicable_topics(btype)
    need = min_topics(btype)
    st.caption(f"Her başlıktan bir soru geldi. **1** Çok yetersiz · **2** Yetersiz · **3** Orta · **4** İyi · **5** Çok iyi · "
               f"**N/A** gözlemleyemedim/uygulanamaz. Puanın yayımlanması için en az **{need}** başlığı puanla. "
               "Soru işletmene uymuyorsa 🔄 ile aynı başlıktan başka bir soru getir.")
    answers = {}
    for t in topics:
        qs = applicable_questions(t, btype)
        ikey, skey = f"qi_{b['id']}_{t}", f"sc_{b['id']}_{t}"
        idx = st.session_state.setdefault(ikey, 0) % len(qs)
        st.session_state.setdefault(skey, "N/A")
        with st.container(border=True):
            st.markdown(f"**{t}**")
            st.write(qs[idx])
            c1, c2 = st.columns([3, 1])
            score = c1.radio("Puan", ["N/A", 1, 2, 3, 4, 5], horizontal=True, key=skey,
                             label_visibility="collapsed", format_func=lambda v: v if v == "N/A" else f"{v} · {SCALE[v]}")
            if len(qs) > 1:
                c2.button("🔄 Soruyu değiştir", key=f"chg_{ikey}", on_click=change_question, args=(ikey, skey))
            if score != "N/A":
                answers[t] = {"q": qs[idx], "score": score}

    done = len(answers)
    st.progress(min(done / need, 1.0) if need else 1.0, text=f"{done} başlık puanlandı (en az {need} gerekli)")
    if st.button("⭐ Değerlendirmeyi kaydet", type="primary", key=f"save_rating_{b['id']}"):
        if done < need:
            st.error(f"Puan yayımlanması için en az {need} başlık değerlendirilmeli.")
        else:
            avg = sum(a["score"] for a in answers.values()) / done
            reviews = b.setdefault("reviews", [])
            reviews[:] = [r for r in reviews if r["user"] != user() or user() == "Misafir"]  # aynı kişi: son değerlendirme geçerli
            reviews.append({"user": user(), "answers": answers, "avg": avg, "created": store.now()})
            commit("businesses")
            clear_rating_state(b["id"])
            st.session_state["flash"] = f"Değerlendirme kaydedildi. Bu değerlendirmenin ortalaması: {avg:.2f}/5"
            st.rerun()


def business_detail(b):
    score = store.business_score(b)
    n = len(b.get("reviews", []))
    st.markdown(f"### {b['name']}")
    st.caption(f"{b['type']} · {b['address']}")
    if st.session_state.get("flash"):
        st.success(st.session_state.pop("flash"))
    if score is None:
        st.metric("Çevresel puan", "—", "Henüz puanlanmadı", delta_color="off")
    else:
        st.metric("Çevresel puan", f"{score:.2f} / 5", f"{n} değerlendirme", delta_color="off")
        with st.expander("Başlık bazında ortalamalar"):
            for t, v in sorted(store.topic_averages(b).items(), key=lambda kv: -kv[1]):
                st.progress(v / 5, text=f"{t}: {v:.1f}")
    tab_c, tab_r = st.tabs([f"💬 Yorumlar ({len(b.get('comments', []))})", "⭐ Çevresel değerlendirme"])
    with tab_c:
        st.caption("Yorumlara yıldız verilmez; puan yalnızca 'Çevresel değerlendirme' sekmesindeki sorulardan oluşur.")
        with st.form(f"cmt_{b['id']}", clear_on_submit=True):
            txt = st.text_area("Yorumun", max_chars=800)
            if st.form_submit_button("Yorum yap") and txt.strip():
                b.setdefault("comments", []).append({"author": user(), "text": txt.strip(), "created": store.now()})
                commit("businesses")
                st.rerun()
        for c in reversed(b.get("comments", [])):
            with st.container(border=True):
                st.markdown(f"**{c['author']}** · {c['created']}")
                st.write(c["text"])
    with tab_r:
        rating_ui(b)


def add_business_form(pt):
    st.markdown("### ➕ Buraya yeni işletme ekle")
    st.caption(f"Seçilen konum: {pt[0]:.6f}, {pt[1]:.6f}")
    with st.form("add_biz", clear_on_submit=True):
        name = st.text_input("İşletme adı", max_chars=80)
        btype = st.selectbox("İşletme türü", BUSINESS_TYPES)
        addr = st.text_input("Adres / mahalle", max_chars=160)
        if st.form_submit_button("İşletmeyi ekle", type="primary"):
            dup = any(b["name"].lower() == name.strip().lower() and abs(b["lat"] - pt[0]) + abs(b["lon"] - pt[1]) < 5e-4
                      for b in businesses)
            if not name.strip() or not addr.strip():
                st.error("İşletme adı ve adres zorunludur.")
            elif dup:
                st.error("Bu işletme zaten burada kayıtlı görünüyor; haritadan seçip değerlendirebilirsin.")
            else:
                bid = store.new_id()
                businesses.append({"id": bid, "name": name.strip(), "type": btype, "address": addr.strip(),
                                   "lat": pt[0], "lon": pt[1], "comments": [], "reviews": [], "created": store.now()})
                commit("businesses")
                st.session_state["biz_sel"], st.session_state["biz_pt"] = bid, None
                focus("biz", pt[0], pt[1])
                st.rerun()


def pick_business(bid, lat, lon):
    st.session_state["biz_sel"], st.session_state["biz_pt"] = bid, None
    focus("biz", lat, lon)


def business_panel():
    ns = "biz"
    with st.expander("ℹ️ Puanlama kriterleri nereden geliyor, puan nasıl hesaplanıyor?"):
        st.markdown(
            "- 12 çevresel başlığın her biri için **bir soru** sorulur; soru uymuyorsa değiştirilebilir.\n"
            "- Her soru **1–5** puanlanır, gözlemlenemeyenler **N/A** bırakılır. Sorular işletme türüne göre süzülür "
            "(örn. gıda israfı soruları yalnızca kafe/restoran/fırın/market için).\n"
            "- Bir değerlendirmenin puanı, N/A olmayan cevapların **ortalamasıdır**; işletme puanı da tüm değerlendirmelerin ortalamasıdır.\n"
            "- Aynı takma adla yapılan yeni değerlendirme eskisinin yerine geçer ('Misafir' hariç).\n\n"
            "**Başlıklar küresel çerçevelerdeki şu alanlara dayanır** (genel özet; resmî metinler için ilgili kuruma bakınız):")
        st.table({"Çerçeve": [f[0] for f in FRAMEWORKS], "Ölçtüğü alanlar": [f[1] for f in FRAMEWORKS],
                  "Bizim başlıklarla ilişki": [f[2] for f in FRAMEWORKS]})

    q = st.text_input("🔍 İşletme ara", placeholder="İsim, tür veya adres yaz…", key="biz_q")
    ql = q.strip().lower()
    matches = [b for b in businesses if ql in f"{b['name']} {b['type']} {b['address']}".lower()] if ql else businesses
    if ql:
        if not matches:
            st.info("Eşleşen işletme yok. Haritada ilgili yere tıklayıp yeni işletme olarak ekleyebilirsin.")
        for b in matches[:6]:
            s = store.business_score(b)
            st.button(f"{b['name']} · {b['type']} · {'—' if s is None else f'{s:.1f}/5'}", key=f"res_{b['id']}",
                      on_click=pick_business, args=(b["id"], b["lat"], b["lon"]))

    mapcol, detail = st.columns([3, 2.4])
    with mapcol:
        m, view = base_map(ns)
        for b in matches:
            s = store.business_score(b)
            folium.Marker([b["lat"], b["lon"]], tooltip=escape(b["name"]),
                          popup=popup(b["name"], b["type"], "Puan: " + ("—" if s is None else f"{s:.2f}/5")),
                          icon=folium.Icon(color=score_color(s), icon="leaf", prefix="fa")).add_to(m)
        pending_marker(m, ns)
        res = st_folium(m, height=560, use_container_width=True, key="map_biz", center=view[:2], zoom=view[2],
                        returned_objects=["last_clicked", "last_object_clicked"])
        handle_clicks(res, ns, matches)
        st.caption("🟢 4+ · 🟠 3–4 · 🔴 3 altı · 🔵 henüz puanlanmadı · Boş bir yere tıklayarak yeni işletme ekleyebilirsin.")
    with detail:
        sel = next((b for b in businesses if b["id"] == st.session_state.get(f"{ns}_sel")), None)
        pt = st.session_state.get(f"{ns}_pt")
        if sel:
            business_detail(sel)
        elif pt:
            add_business_form(pt)
        else:
            st.info("Haritadan bir işletmeye tıkla veya arama yap.\n\nListede yoksa, haritada işletmenin bulunduğu yere "
                    "tıklayıp **yeni işletme ekleyebilirsin.**")


# ================================================================ yönlendirme
if main.startswith("🏛️"):
    sub = st.radio("Bölüm", ["🏛️ Belediye hizmetleri", "📷 Vatandaş bildirimleri"], horizontal=True,
                   label_visibility="collapsed", key="sub_panel")
    if sub.startswith("🏛️"):
        municipal_section()
    else:
        citizen_section()
else:
    business_panel()
