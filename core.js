"use strict";
const FLAGS = { election: "ES-G-2026-11-29", close: Date.parse("2026-11-29T21:00:00+01:00") };
const paths = {
    panel: "M2 2h8v8H2zM13 2h8v5h-8zM13 10h8v11h-8zM2 13h8v8H2z",
    map: "M1 5h3V4h3V3h2v2h4v2h2V5h3V4h4v15h-3v1h-3v1h-2v-2h-4v-2H8v1H5v1H1zM4 8v8h3V7zm6-1v8h3V8zm6 1v9h3V7z",
    polls: "M2 19h20v2H2zM4 12h3v5H4zM10 7h3v10h-3zM16 3h3v14h-3z",
    coal: "M9 2h6v3h-2v4h7v3h2v6h-2v3h-6v-3h-3v3H4v-3H2v-6h2V9h6V5H9zM5 13v4h4v-4zm10 0v4h4v-4z",
    people: "M5 2h6v2h2v6h-2v2H5v-2H3V4h2zM4 14h8v2h2v5H1v-5h3zM15 5h4v2h2v4h-2v2h-4v-2h1V7h-1zM16 15h4v2h2v4h-6z",
    moon: "M11 2h4V4h-3v4h-1v4h2v3h3v2h5v2h-2v2H9v-2H5v-3H3V7h2V4h4V2z",
    sun: "M10 0h3v4h-3zM10 19h3v4h-3zM0 10h4v3H0zM19 10h4v3h-4zM4 3h3v3H4zM17 3h3v3h-3zM4 17h3v3H4zM17 17h3v3h-3zM8 6h7v2h2v7h-2v2H8v-2H6V8h2z",
    seats: "M2 3h5v5H2zM9 3h5v5H9zM16 3h5v5h-5zM2 10h5v5H2zM9 10h5v5H9zM16 10h5v5h-5zM2 17h19v3H2z",
    flag: "M3 2h3v1h13v3h-2v2h-2v2h3v2h2v2H6v7H3z",
    box: "M7 1h7v2h2v2h-2v2h-2v3H9V7H7zM4 10h3v2h8v-2h3v2h2v3H2v-3h2zM2 17h18v5H2z",
    clock: "M7 2h9v2h3v3h2v9h-2v3h-3v2H7v-2H4v-3H2V7h2V4h3zM8 5v1H6v2H5v7h1v2h2v1h7v-1h2v-2h1V8h-1V6h-2V5zM10 7h3v5h3v2h-6z",
    rank: "M2 12h5v9H2zM9 6h5v15H9zM16 9h5v12h-5zM10 1h3v3h-3z",
    chevron: "M8 4h3v3h3v3h3v3h-3v3h-3v3H8v-4h3v-3h3v-1h-3V8H8z",
    external: "M11 3h10v10h-3V8h-2v2h-2v2h-2v2H9v-3h2V9h2V7h2V6h-4zM3 6h6v3H6v10h10v-4h3v7H3z",
    cal: "M5 2h3v3h7V2h3v3h3v16H2V5h3zM5 10v8h13v-8zM7 12h3v3H7zM12 12h3v3h-3z",
    cross: "M4 3h3v3h3v3h3V6h3V3h3v4h-3v3h-3v3h3v3h3v4h-3v-3h-3v-3h-3v3H7v3H4v-4h3v-3h3v-3H7V7H4z",
    radio: "M3 5h2v3H3v7h2v3H3v-2H1V7h2zM7 7h2v3H7v3h2v3H7v-2H5V9h2zM11 10h3v3h-3zM16 7h2v2h2v5h-2v2h-2v-3h2v-3h-2zM20 4h2v3h2v9h-2v3h-2v-4h2V8h-2z",
};
const pages = [["panel", "Panel", "panel"], ["atlas", "Atlas", "map"], ["encuestas", "Encuestas", "polls"], ["pactometro", "Pactómetro", "coal"], ["personajes", "Personajes", "people"]];
const E = s => String(s ?? "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const ic = k => '<svg class="ico" viewBox="0 0 24 24" aria-hidden="true" fill-rule="evenodd"><path d="' + (paths[k] || paths.panel)
    + '"/></svg>';
const inkbox = k => '<span class="ico-box">' + ic(k) + '</span>';
const fmt = (v, d = 0) => Number.isFinite(v) ? v.toLocaleString("es-ES", { minimumFractionDigits: d, maximumFractionDigits: d, useGrouping: "always" }) : "—";
const pct = (v, d = 1) => Number.isFinite(v) ? fmt(v, d) + " %" : "—";
const asset = path => window.urnaAssets?.[path] || "./" + path;
const validUrl = url => { try {
    const s = new URL(url);
    return s.protocol === "https:" ? s.href : "";
}
catch {
    return "";
} };
const link = (label, url) => validUrl(url) ? '<a href="' + E(validUrl(url)) + '" target="_blank" rel="noopener noreferrer">' + E(label) + '</a>' : E(label);
const dateLabel = (date, full = false) => date ? new Date(date.length === 10 ? date + "T12:00:00+01:00" : date).toLocaleDateString("es-ES", { day: "numeric", month: full ? "long" : "short", timeZone: "Europe/Madrid" }) : "—";
const clockLabel = date => date ? new Date(date).toLocaleString("es-ES", { day: "2-digit", month: "2-digit", hour: "2-digit", minute: "2-digit", timeZone: "Europe/Madrid" }) : "";
const typeLabel = { pre: "Preelectoral", closing: "Sondeo de cierre", exit: "A pie de urna", international: "Internacional" };
const emptyScope = { counted: null, turnout: null, advances: [], parties: [] };
const DB = {};
const ui = { page: "panel", mapMode: "seats", mapTouched: false, rankMode: "auto", atlasMode: "turnout", atlasElection: "archive", atlasParty: "PP", atlasSort: "desc", poll: "", pollView: "vote", coalSource: "", coalSet: new Set(), personQuery: "", compareMode: "live", dialog: null, connectionError: false, chartParty: "PP" };
let parties = new Map(), provinceIds = new Map(), polls = [];
function party(id) { return parties.get(id) || { id, label: id, name: id, color: id === "SUMAR" ? "#cd5793" : "#797386", person: null, sprite: null }; }
const color = id => { const c = party(id).color; return /^#[\da-f]{6}$/i.test(c) ? c : "#796c86"; };
const sw = id => '<i class="swatch" style="--c:' + color(id) + '"></i>';
function avatar(id, cls = "") { const p = party(id); return p.sprite ? '<img class="avatar ' + cls + '" src="' + E(asset("assets/sprites/" + p.sprite + ".svg")) + '" alt="">' : '<span class="avatar avatar-fallback ' + cls + '" aria-hidden="true">' + E(p.label.slice(0, 2)) + '</span>'; }
function option(val, text, sel) { return '<option value="' + E(val) + '"' + (val === sel ? " selected" : "") + '>' + E(text) + '</option>'; }
function action(text, name, arg = "", active = null) {
    return '<button type="button" data-action="' + E(name) + '" data-value="' + E(arg) + '"'
        + (active === null ? "" : ' aria-pressed="' + active + '"')
        + '>' + E(text)
        + '</button>';
}
const latestAdvance = s => [...(s?.advances || [])].sort((a, b) => b.time.localeCompare(a.time))[0];
const participation = s => Number.isFinite(s?.turnout) ? s.turnout : latestAdvance(s)?.percent;
const currentPoll = () => polls.find(x => x.id === ui.poll) || polls[0];
const surveyOptions = () => polls.map(p => option(p.id, p.pollster + " · " + dateLabel(p.publishedAt) + " · " + p.publisher, ui.poll)).join("");
const findProv = (key, id) => DB[key]?.provinces?.[id] || emptyScope;
const voted = s => [...(s?.parties || [])].filter(r => Number.isFinite(r.votes) || Number.isFinite(r.pct)).sort((a, b) => (b.votes ?? b.pct) - (a.votes ?? a.pct));
const ranked = s => [...(s?.parties || [])].sort((a, b) => (b.seats ?? -1) - (a.seats ?? -1) || (b.votes ?? b.pct ?? -1) - (a.votes ?? a.pct ?? -1));
function winner(s) { const v = voted(s); if (!v[0] || !(v[0].votes > 0 || v[0].pct > 0))
    return null; return v[1] && (v[0].votes ?? v[0].pct) === (v[1].votes ?? v[1].pct) ? "EMPATE" : v[0].id; }
function empty(title, body = "") { return '<div class="empty"><strong>' + E(title) + '</strong>' + E(body) + '</div>'; }
function head(icon, title, sub, extra = "") {
    return '<div class="card-head">' + inkbox(icon) + '<div><h2>' + E(title) + '</h2><p class="sub">' + E(sub) + '</p></div>' + extra
        + '</div>';
}
function arrow(dest, label) { return '<a class="more" href="#' + dest + '" aria-label="' + E(label) + '" title="' + E(label) + '">' + ic("chevron") + '</a>'; }
function pageHead(title, desc, extra = "") {
    return '<div class="page-head"><div><div class="kicker">' + ic("box") + ' Congreso · 29N 2026</div><h1>' + E(title) + '</h1><p>' + E(desc)
        + '</p></div>' + extra
        + '</div>';
}
function snapshotNotice() {
    if (window.urnaBundle)
        return "Vista previa descargada · " + link("Consultar el directo del proveedor", "https://29nresponde.es/es/directo/");
    const s = DB.live;
    if (!s)
        return "";
    const last = s.updatedAt ? ((s.timestampKind === "received" ? "Recibido" : "Último dato") + " " + clockLabel(s.updatedAt) + " h peninsular") : "Pendiente del primer envío";
    let warn = ui.connectionError ? "No se ha podido consultar la última actualización. " : s.providerStale ? "El proveedor indica que su envío está desactualizado. " : "";
    if (!warn && s.updatedAt && s.phase !== "complete" && Date.now() < Date.parse("2026-12-01T00:00:00+01:00") && Date.now() - Date.parse(s.updatedAt) > 30 * 60e3)
        warn = "Se conserva el último envío disponible. ";
    return E(warn + last) + " · " + link(s.source.name, s.source.url)
        + (s.source.name.includes("Color Vivo") ? " · " + link("Color Vivo", "https://colorvivo.com/") : "");
}
function phaseLabel() { if (window.urnaBundle)
    return "Vista previa · 29N"; if (DB.live.phase === "waiting" && Date.now() >= Date.parse("2026-11-29T14:00:00+01:00"))
    return "Esperando datos del 29N"; return { waiting: "Previa electoral", turnout: "Avance de participación", counting: "Escrutinio provisional", complete: "Recuento publicado" }[DB.live.phase] || "Esperando datos"; }
const times = [["09:00", "Apertura de los colegios"], ["14:00", "Primer avance de participación"], ["18:00", "Segundo avance de participación"], ["20:00", "Cierre de los colegios en la Península"], ["21:00", "Cierre en Canarias e inicio de la difusión"]];
function timeline() {
    return '<div class="timeline">'
        + times.map(([t, n]) => '<div class="time-row"><time>' + t + '</time><i></i><b>' + n + '</b></div>').join("")
        + '</div>';
}
function band(n) { return n <= 3 ? 0 : n <= 5 ? 1 : n <= 8 ? 2 : n <= 15 ? 3 : 4; }
const mapTone = i => "var(--map-" + ["a", "b", "c", "d", "e"][i] + ")";
function legendBox(c, txt) { return '<span><i style="background:' + c + '"></i> ' + E(txt) + '</span>'; }
function mapView() {
    const m = ui.mapMode, map = DB.map;
    const modes = [["seats", "Escaños"], ["live", "Ganador 29N"], ["turnout", "Participación"], ["archive", "Ganador 23J"]];
    const legendIds = new Set();
    let has = false;
    const nodes = map.provinces.map(p => {
        const scope = findProv(m === "archive" ? "archive" : "live", p.id), turn = participation(scope);
        let c, lab = "", textColor = "var(--map-txt)", value = "";
        if (m === "seats") {
            const b = band(p.seats);
            c = mapTone(b);
            lab = p.seats;
            textColor = b >= 3 ? "white" : textColor;
            value = p.seats + " escaños";
        }
        else if (m === "turnout") {
            if (Number.isFinite(turn)) {
                const b = Math.min(4, Math.floor(turn / 20));
                c = mapTone(b);
                has = true;
                value = pct(turn);
                lab = p.code;
                textColor = b >= 3 ? "white" : textColor;
            }
        }
        else {
            const win = winner(scope);
            if (win) {
                c = color(win);
                legendIds.add(win);
                lab = p.code;
                value = party(win).label;
                has = true;
                textColor = lightText(c);
            }
        }
        const name = p.name + " · " + (value || "Pendiente");
        return '<g><path class="land" data-province="' + p.id + '" tabindex="0" role="button" aria-label="' + E(name) + '" d="' + p.path
            + '" fill="'
            + (c || "var(--line)")
            + '"><title>' + E(name)
            + '</title></path><text class="prov-label" x="' + p.x
            + '" y="' + p.y
            + '" fill="' + textColor
            + '">' + E(lab || p.code)
            + '</text></g>';
    }).join("");
    const legend = m === "seats" ? ["1–3", "4–5", "6–8", "9–15", "16–38"].map((n, i) => legendBox(mapTone(i), n)).join(" ") : m === "turnout" && has ? ["0–19", "20–39", "40–59", "60–79", "80–100 %"].map((n, i) => legendBox(mapTone(i), n)).join(" ") : legendIds.size ? [...legendIds].sort().map(id => legendBox(color(id), party(id).label)).join(" ") : "Pendiente de datos del 29N";
    return '<section class="card">'
        + head("map", "Mapa de España", "52 circunscripciones · Congreso de los Diputados", ui.page === "panel" ? arrow("atlas", "Abrir el atlas provincial") : "")
        + '<div class="tabs map-tabs">' + modes.map(([id, n]) => action(n, "map-mode", id, id === m)).join("")
        + '</div><div class="map-stage"><svg class="map" viewBox="' + E(map.viewBox)
        + '" aria-label="Mapa interactivo por circunscripción">' + map.insets.map(t => '<g><rect class="inset-box" x="' + t.x + '" y="' + t.y + '" width="' + t.width + '" height="' + t.height
        + '"/><text class="inset-label" x="'
        + (t.x + 1)
        + '" y="'
        + (t.y + 2.2)
        + '">' + E(t.name)
        + '</text></g>').join("") + nodes
        + '</svg></div><div class="map-foot"><div class="legend data-legend">' + legend
        + '</div><span class="map-caption">Selecciona una provincia</span></div></section>';
}
function lightText(hex) { const a = hex.slice(1).match(/../g).map(x => parseInt(x, 16) / 255).map(c => c <= .04 ? c / 12.92 : ((c + .055) / 1.055) ** 2.4); return .2126 * a[0] + .7152 * a[1] + .0722 * a[2] > .34 ? "#211b2e" : "#fff"; }
function nationalButton(mode) {
    return '<button class="more" data-action="national" data-value="' + E(mode)
        + '" aria-label="Ver todos los resultados nacionales" title="Ver todos los resultados nacionales">' + ic("chevron")
        + '</button>';
}
function ranking() {
    const data = DB.live.national, mode = ui.rankMode === "auto" ? (data.parties.length ? "live" : "poll") : ui.rankMode;
    const chosen = currentPoll();
    const p = Object.keys(chosen?.voteShare || {}).length ? chosen : polls.find(item => Object.keys(item.voteShare || {}).length);
    let rows, note, title;
    if (mode === "poll") {
        rows = Object.entries(p?.voteShare || {}).sort((a, b) => b[1] - a[1]).slice(0, 5).map(([id, val]) => ({ id, val, txt: pct(val) }));
        note = p ? "Estimación de voto · " + link(p.pollster + " · " + dateLabel(p.publishedAt), p.sourceUrl) : "Sin encuesta disponible";
        title = "Voto estimado · Candidaturas desglosadas";
    }
    else {
        const s = (mode === "archive" ? DB.archive : DB.live).national;
        rows = ranked(s).slice(0, 5).map(r => ({ id: r.id, val: r.seats ?? r.pct, txt: Number.isFinite(r.seats) ? fmt(r.seats) : pct(r.pct), unit: Number.isFinite(r.seats) ? "escaños" : "voto" }));
        note = mode === "archive" ? link("Resultado definitivo · 23J 2023", DB.archive.source.url) : snapshotNotice();
        title = mode === "archive" ? "Congreso elegido el 23J de 2023" : "Escrutinio provisional · Congreso";
        if (s.seatsLabel)
            note += " · " + E(s.seatsLabel);
    }
    const max = Math.max(1, ...rows.map(x => x.val));
    return '<section class="card rank-card">'
        + head("rank", "Ranking de partidos", title, mode === "poll" ? arrow("encuestas", "Ver todos los datos del sondeo") : nationalButton(mode))
        + '<div class="tabs rank-tabs">' + [["poll", "Encuesta"], ["live", "Recuento"], ["archive", "23J 2023"]].map(([id, n]) => action(n, "rank-mode", id, id === mode)).join("")
        + '</div><div class="leader-list">'
        + (rows.length ? rows.map((r, i) => '<div class="leader"><span class="position">' + String(i + 1).padStart(2, "0") + '</span>' + avatar(r.id)
            + '<div><span class="leader-name">' + E(party(r.id).label)
            + '</span><div class="track"><i style="--w:' + 100 * r.val / max
            + '%;--c:' + color(r.id)
            + '"></i></div></div><span class="rank-val">' + E(r.txt)
            + (r.unit ? '<small>' + r.unit + '</small>' : '')
            + '</span></div>').join("") : empty("El recuento está pendiente", "Las primeras cifras se publican desde las 21:00, hora peninsular."))
        + '</div><div class="rank-note">' + note
        + '</div></section>';
}
