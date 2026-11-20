const $ = (s, r = document) => r.querySelector(s);
const API = "/api";
let token = localStorage.getItem("token") || "";
let meta, map, markers = [], myPos = null, pickMarker = null;

const COLORS = { A: "#0e7a3f", B: "#4caf50", C: "#d9b400", D: "#f08a24", E: "#d33", yetersiz: "#8a9a90" };
const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

async function api(path, opts = {}) {
  opts.headers = { ...(opts.headers || {}), ...(token ? { Authorization: "Bearer " + token } : {}) };
  if (opts.json) { opts.body = JSON.stringify(opts.json); opts.headers["Content-Type"] = "application/json"; }
  const r = await fetch(API + path, opts);
  const data = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(typeof data.detail === "string" ? data.detail : "İstek başarısız");
  return data;
}
function toast(msg) { const t = $("#toast"); t.textContent = msg; t.hidden = false; setTimeout(() => t.hidden = true, 3200); }
const dlg = $("#dlg");
function openDlg(html) { dlg.innerHTML = html; dlg.showModal(); }
function closeDlg() { dlg.close(); }

/* ---------- Harita ---------- */
async function init() {
  meta = await api("/meta");
  for (const t of meta.types) $("#typeFilter").add(new Option(t.label, t.code));
  map = L.map("map").setView(meta.center, 12);
  L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", { attribution: "© OpenStreetMap" }).addTo(map);
  map.on("moveend", loadEntities);
  loadEntities();
  if ("serviceWorker" in navigator) navigator.serviceWorker.register("sw.js").catch(() => {});
}
function locate(cb) {
  if (!navigator.geolocation) return toast("Tarayıcı konumu desteklemiyor");
  navigator.geolocation.getCurrentPosition(p => {
    myPos = { lat: p.coords.latitude, lng: p.coords.longitude };
    cb && cb(myPos);
  }, () => toast("Konum izni verilmedi"), { enableHighAccuracy: true, timeout: 10000 });
}
async function loadEntities() {
  const c = map.getCenter(), b = map.getBounds();
  const radius = Math.min(Math.max(c.distanceTo(b.getNorthEast()), 500), 30000);
  const p = new URLSearchParams({ lat: c.lat, lng: c.lng, radius });
  if ($("#typeFilter").value) p.set("type", $("#typeFilter").value);
  const q = $("#search").value.trim();
  const url = q ? "/entities?" + new URLSearchParams({ q, ...($("#typeFilter").value && { type: $("#typeFilter").value }) }) : "/entities?" + p;
  const items = await api(url);
  markers.forEach(m => m.remove()); markers = [];
  $("#list").innerHTML = "";
  for (const e of items) {
    if (e.lat != null) {
      const m = L.circleMarker([e.lat, e.lng], { radius: 10, color: "#fff", weight: 2, fillColor: COLORS[e.level], fillOpacity: .95 }).addTo(map);
      m.on("click", () => showEntity(e.id)); markers.push(m);
    }
    const li = document.createElement("li");
    li.innerHTML = `<div><b>${esc(e.name)}</b><br><small>${esc(e.type_label)}${e.plate ? " · " + esc(e.plate) : ""}${e.distance_m != null ? " · " + e.distance_m + " m" : ""} · ${e.assessors} değerlendirme</small></div>
      <div class="badge lv-${e.level}">${e.score ?? "?"}</div>`;
    li.onclick = () => showEntity(e.id);
    $("#list").append(li);
  }
  if (!items.length) $("#list").innerHTML = "<li>Bu bölgede kayıt yok. İlk eklemeyi sen yap! ＋</li>";
}

/* ---------- Giriş ---------- */
function loginDialog(after) {
  openDlg(`<h3>Giriş / Kayıt</h3><form id="f">
    <label>Kullanıcı adı</label><input name="username" required minlength="3" autocomplete="username">
    <label>Şifre (en az 6)</label><input name="password" type="password" required minlength="6" autocomplete="current-password">
    <p id="err" style="color:#d33"></p>
    <div class="row"><button type="button" onclick="closeDlg()">Vazgeç</button>
    <button type="button" id="reg">Kayıt ol</button><button class="primary">Giriş</button></div></form>`);
  const go = async path => {
    const fd = Object.fromEntries(new FormData($("#f")));
    try { const r = await api(path, { method: "POST", json: fd }); token = r.token; localStorage.setItem("token", token); closeDlg(); toast("Hoş geldin " + r.username); after && after(); }
    catch (e) { $("#err").textContent = e.message; }
  };
  $("#f").onsubmit = ev => { ev.preventDefault(); go("/auth/login"); };
  $("#reg").onclick = () => go("/auth/register");
}
const needLogin = fn => token ? fn() : loginDialog(fn);

/* ---------- Nesne detayı ---------- */
async function showEntity(id) {
  const e = await api("/entities/" + id);
  const crit = e.criteria.map(c => `<div class="crit"><small>${esc(c.name)} (${c.pillar}) — ${c.score}/5</small><div class="bar"><i style="width:${c.score * 20}%"></i></div></div>`).join("");
  openDlg(`<div style="display:flex;justify-content:space-between;gap:10px"><div><h3 style="margin:0">${esc(e.name)}</h3>
    <small>${esc(e.type_label)}${e.plate ? " · " + esc(e.plate) : ""}</small></div>
    <div class="badge lv-${e.level}" style="align-self:flex-start">${e.score ?? "?"}<br><small>${e.level === "yetersiz" ? "veri yok" : e.level}</small></div></div>
    <p><small>Güvenilirlik: %${e.confidence} · ${e.assessors} değerlendirici</small></p>
    ${e.photo ? `<img src="${esc(e.photo)}" style="max-width:100%;border-radius:8px">` : ""}
    ${crit || "<p>Henüz yeterli veri yok. İlk değerlendiren sen ol!</p>"}
    <div class="thumbs">${e.photos.map(p => `<img src="${esc(p)}">`).join("")}</div>
    <div class="row"><button onclick="closeDlg()">Kapat</button><button class="primary" id="rate">Değerlendir</button></div>`);
  $("#rate").onclick = () => needLogin(() => rateDialog(e));
}

async function rateDialog(e) {
  const qs = await api(`/entities/${e.id}/questions`);
  let html = `<h3>${esc(e.name)} — Değerlendir</h3><p><small>Gördüğüne göre cevapla. Fotoğraf ve konum doğrulaması skora güven katar.</small></p><form id="f">`;
  let last = "";
  for (const q of qs) {
    if (q.criterion_name !== last) { html += `<h4 style="margin:12px 0 0">${esc(q.criterion_name)}</h4>`; last = q.criterion_name; }
    html += `<div class="q"><div>${esc(q.text)}</div><div class="opts">
      ${[["Hayır", 0], ["Kısmen", 3], ["Evet", 5]].map(([l, v]) => `<label><input type="radio" name="q${q.id}" value="${v}"><span>${l}</span></label>`).join("")}</div></div>`;
  }
  html += `<label>Fotoğraf kanıtı (isteğe bağlı)</label><input type="file" name="photo" accept="image/*" capture="environment">
    <p id="gps"><small>📍 Konum alınıyor…</small></p><p id="err" style="color:#d33"></p>
    <div class="row"><button type="button" onclick="closeDlg()">Vazgeç</button><button class="primary">Gönder</button></div></form>`;
  openDlg(html);
  locate(p => $("#gps").innerHTML = "<small>📍 Konum alındı (nesneye 300 m içindeysen doğrulanır)</small>");
  $("#f").onsubmit = async ev => {
    ev.preventDefault();
    const fd = new FormData($("#f")), answers = {};
    for (const [k, v] of fd.entries()) if (k.startsWith("q")) answers[k.slice(1)] = Number(v);
    if (!Object.keys(answers).length) return $("#err").textContent = "En az bir soruyu cevapla";
    const body = new FormData();
    body.append("answers", JSON.stringify(answers));
    if (myPos) { body.append("lat", myPos.lat); body.append("lng", myPos.lng); }
    const f = fd.get("photo"); if (f && f.size) body.append("photo", f);
    try {
      const r = await api(`/entities/${e.id}/assessments`, { method: "POST", body });
      closeDlg(); toast(`+${r.xp_gained} XP${r.gps_verified ? " · konum doğrulandı ✓" : ""}`); loadEntities(); showEntity(e.id);
    } catch (er) { $("#err").textContent = er.message; }
  };
}

/* ---------- Nesne ekle ---------- */
function addDialog() {
  const opts = meta.types.map(t => `<option value="${t.code}" data-mobile="${t.mobile}">${t.label}</option>`).join("");
  openDlg(`<h3>Yeni nesne ekle</h3><form id="f">
    <label>Tür</label><select name="type">${opts}</select>
    <label>Ad</label><input name="name" required minlength="2" maxlength="120" placeholder="Örn. Kuğulu Park, EGO 442">
    <div id="plateBox" hidden><label>Plaka / hat numarası</label><input name="plate"></div>
    <div id="locBox"><label>Konum</label>
      <button type="button" id="useMe">📍 Konumumu kullan</button>
      <small id="locTxt"> veya haritada bir noktaya dokun (diyalog kapanır)</small></div>
    <label>Fotoğraf <span id="photoReq"></span></label><input type="file" name="photo" accept="image/*" capture="environment">
    <p id="err" style="color:#d33"></p>
    <div class="row"><button type="button" onclick="closeDlg()">Vazgeç</button><button class="primary">Ekle</button></div></form>`);
  let pos = null;
  const setPos = p => { pos = p; $("#locTxt").textContent = ` ${p.lat.toFixed(5)}, ${p.lng.toFixed(5)}`; };
  const sel = $("#f [name=type]");
  const sync = () => { const mob = sel.selectedOptions[0].dataset.mobile === "true";
    $("#plateBox").hidden = !mob; $("#locBox").hidden = mob; $("#photoReq").textContent = mob ? "(zorunlu)" : "(isteğe bağlı)"; };
  sel.onchange = sync; sync();
  $("#useMe").onclick = () => locate(setPos);
  $("#locBox small").onclick = () => { closeDlg(); toast("Haritada konuma dokun"); map.once("click", ev => { if (pickMarker) pickMarker.remove(); pickMarker = L.marker(ev.latlng).addTo(map); addDialog(); setTimeout(() => setPos({ lat: ev.latlng.lat, lng: ev.latlng.lng }), 0); }); };
  $("#f").onsubmit = async ev => {
    ev.preventDefault();
    const fd = new FormData($("#f"));
    if (!fd.get("photo").size) fd.delete("photo");
    if (!fd.get("plate")) fd.delete("plate");
    if (pos && sel.selectedOptions[0].dataset.mobile !== "true") { fd.append("lat", pos.lat); fd.append("lng", pos.lng); }
    try { const e = await api("/entities", { method: "POST", body: fd }); closeDlg(); toast("+20 XP · eklendi"); if (e.lat) map.setView([e.lat, e.lng], 16); loadEntities(); showEntity(e.id); }
    catch (er) { $("#err").textContent = er.message; }
  };
}

/* ---------- Sekmeler ---------- */
async function renderBoard() {
  const rows = await api("/leaderboard");
  $("#boardList").innerHTML = rows.map(r => `<li><b>${esc(r.username)}</b> — ${r.xp} XP (Seviye ${r.level})</li>`).join("") || "<li>Henüz kimse yok</li>";
}
async function renderProfile() {
  const box = $("#tab-profile");
  if (!token) { box.innerHTML = `<h2>Profil</h2><button class="primary" id="lg">Giriş / Kayıt</button>`; $("#lg").onclick = () => loginDialog(renderProfile); return; }
  try {
    const [me, rewards] = await Promise.all([api("/me"), api("/rewards")]);
    box.innerHTML = `<h2>${esc(me.username)}</h2><p>Seviye <b>${me.level}</b> · ${me.xp} XP · ${me.entities_added} nesne · ${me.assessments} değerlendirme</p>
      <p>${me.badges.map(b => `<span class="pill">🏅 ${esc(b)}</span>`).join("") || "Henüz rozet yok"}</p>
      <h3>Ödüller</h3>${rewards.map(r => `<p><b>${esc(r.name)}</b> — ${r.cost} XP<br><small>${esc(r.desc)}</small></p>`).join("")}
      <button id="out">Çıkış</button>`;
    $("#out").onclick = () => { token = ""; localStorage.removeItem("token"); renderProfile(); };
  } catch { token = ""; localStorage.removeItem("token"); renderProfile(); }
}
document.querySelectorAll("nav button").forEach(b => b.onclick = () => {
  document.querySelectorAll("nav button").forEach(x => x.classList.toggle("active", x === b));
  for (const t of ["map", "board", "profile"]) $("#tab-" + t).hidden = t !== b.dataset.tab;
  if (b.dataset.tab === "board") renderBoard();
  if (b.dataset.tab === "profile") renderProfile();
  if (b.dataset.tab === "map") setTimeout(() => map.invalidateSize(), 50);
});
$("#addBtn").onclick = () => needLogin(addDialog);
$("#locate").onclick = () => locate(p => { map.setView([p.lat, p.lng], 16); });
$("#typeFilter").onchange = loadEntities;
$("#search").oninput = (() => { let t; return () => { clearTimeout(t); t = setTimeout(loadEntities, 300); }; })();
init();
