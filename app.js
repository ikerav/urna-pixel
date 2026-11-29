"use strict";
const main = document.getElementById("main"), dlg = document.getElementById("dialog");
const datasets = { map: "map", parties: "parties", polls: "polls", extra: "polls-extra", live: "live", archive: "archive-2023" };
const pageNames = Object.fromEntries(pages.map(([k, v]) => [k, v]));
let returnFocus = null, refreshing = false, previousFallback = false;
function showFallback() {
    const now = Date.now(), live = DB.live;
    if (!live || window.urnaBundle || now < Date.parse("2026-11-29T14:00:00+01:00") || now >= Date.parse("2026-12-01T06:00:00+01:00"))
        return false;
    if (live.providerStale || ui.connectionError || live.phase === "waiting")
        return true;
    if (now >= FLAGS.close)
        return !live.national.parties.length || (live.phase !== "complete" && live.updatedAt && now - Date.parse(live.updatedAt) > 30 * 60000);
    return now >= Date.parse("2026-11-29T18:00:00+01:00") && !live.national.advances?.some(e => e.time === "18:00");
}
function loadPolls() {
    const list = [...DB.polls.polls, ...(Date.now() >= FLAGS.close ? (DB.extra?.polls || []) : [])];
    polls = [...new Map(list.filter(p => p.id && p.sourceUrl && validUrl(p.sourceUrl) && !(Date.parse(p.publishedAt) > Date.now())).map(p => [p.id, p])).values()].sort((a, b) => Date.parse(b.publishedAt) - Date.parse(a.publishedAt));
    if (!polls.some(p => p.id === ui.poll))
        ui.poll = polls[0]?.id || "";
}
function getPage() { const p = location.hash.slice(1); return pageNames[p] ? p : "panel"; }
function render() {
    ui.page = getPage();
    document.getElementById("nav").innerHTML = pages.map(([id, n, k]) => '<a href="#' + id + '"' + (id === ui.page ? ' aria-current="page"' : '') + '>' + ic(k) + n + '</a>').join("");
    const fn = { panel: home, atlas, encuestas: surveys, pactometro: coalition, personajes: persons }[ui.page];
    main.innerHTML = '<div class="' + (ui.page === "panel" ? "" : "inner-page") + '">' + fn() + '</div>';
    if (ui.page === "panel") {
        previousFallback = Boolean(showFallback());
        if (previousFallback) {
            const sect = main.querySelector('[data-action="feed"]')?.closest("section");
            if (sect)
                sect.querySelector(".card-body").insertAdjacentHTML("beforeend", '<p class="status-note">Mientras llega el siguiente envío a este panel, puedes seguir los datos en el visor de 29N Responde.</p><iframe class="embed" src="https://29nresponde.es/es/incrustar/resultados/" title="Directo alternativo de 29N Responde" loading="lazy" referrerpolicy="no-referrer"></iframe>');
        }
    }
    document.title = pageNames[ui.page] + " · UrnaPixel · 29N";
}
function dialogBody() {
    const d = ui.dialog;
    if (!d)
        return "";
    let title = "", pre = "UrnaPixel · 29N", content = "";
    if (d.type === "schedule") {
        title = "Horarios de la jornada";
        content = '<p>Domingo 29 de noviembre de 2026. Todas las horas corresponden a la España peninsular.</p>' + timeline() + '<p>' + link("Guía oficial de la jornada", "https://www.lamoncloa.gob.es/serviciosdeprensa/notasprensa/interior/Paginas/guia-dudas-elecciones-generales-29n.aspx")
            + '</p>';
    }
    else if (d.type === "feed") {
        title = "Directo del proveedor";
        pre = "29N Responde";
        content = '<p>Visor del reparto de escaños. Se actualiza en el servidor del proveedor de forma independiente del panel.</p><iframe class="embed" src="https://29nresponde.es/es/incrustar/resultados/" title="Resultados del 29N · 29N Responde" referrerpolicy="no-referrer"></iframe><p>'
            + link("Abrir el directo en su web", "https://29nresponde.es/es/directo/")
            + ' · ' + link("Consultar el portal oficial de Interior", "https://resultados.29neleccionesgenerales.es/")
            + '</p>';
    }
    else if (d.type === "sources") {
        title = "Fuentes y metodología";
        content = '<div class="source-list"><h3>Recuento del 29N</h3><p>' + snapshotNotice()
            + '. El panel comprueba su copia publicada cada minuto. La tarea de actualización consulta al proveedor aproximadamente cada cinco minutos durante la jornada. La noche electoral ofrece resultados provisionales, incluso al 100 %.</p><p>' + link("Difusión oficial de Interior", "https://resultados.29neleccionesgenerales.es/")
            + ' · ' + link("Datos reutilizables de 29N Responde", "https://29nresponde.es/es/datos/")
            + '</p><h3>Escaños y mapa</h3><p>El anexo de la convocatoria asigna los escaños de 2026. El mapa permite seleccionar provincias. Su superficie representa el territorio y los números indican los escaños.</p><p>' + link("Convocatoria y anexo provincial", DB.map.attribution.seatsUrl)
            + '</p><p>Cartografía adaptada de ' + link(DB.map.attribution.geometry, DB.map.attribution.url)
            + ' · ' + link(DB.map.attribution.license, DB.map.attribution.licenseUrl)
            + '. Pixelización y recuadros de UrnaPixel.</p><h3>23J de 2023</h3><p>Resultados definitivos de la Junta Electoral Central, incluidos los votos del exterior. La participación de cierre y los avances horarios utilizan censos de referencia distintos. Los porcentajes de voto se calculan sobre votos válidos.</p><p>' + link("Cuadros definitivos del 23J", DB.archive.source.url)
            + '</p><h3>Sondeos y comparaciones</h3><p>Cada ficha enlaza con la publicación original. El pactómetro admite estimaciones puntuales que suman 350 escaños. Los porcentajes y horquillas se reproducen con el alcance publicado. Una diferencia de voto se expresa en puntos porcentuales (pp).</p><h3>Personajes</h3><p>Los retratos son ilustraciones originales. La galería indica la circunscripción y el papel de cada representante.</p><p>' + link("Candidaturas proclamadas en el BOE", "https://www.boe.es/diario_boe/txt.php?id=BOE-A-2026-23103")
            + '</p><h3>Proveedor alternativo</h3><p>' + link("Elecciones Generales 29N", "https://generales29n.com/")
            + ' · ' + link("Color Vivo", "https://colorvivo.com/")
            + ' · ' + link("Noticias Madrid", "https://noticias.madrid/")
            + '. Si el proyecto configura este proveedor, cada cifra conserva su atribución y el aviso de estimación de escaños cuando corresponde.</p></div>';
    }
    else if (d.type === "national") {
        const hist = d.election === "archive", snap = hist ? DB.archive : DB.live;
        title = "Resultados nacionales";
        pre = hist ? "23J de 2023 · Definitivo" : "29N de 2026 · Recuento";
        content = '<div class="mini-grid"><div class="info"><small>Escrutado</small><b>' + pct(snap.national.counted, 2)
            + '</b></div><div class="info"><small>Participación</small><b>' + pct(participation(snap.national), 2)
            + '</b></div></div><h3 class="small-head">Reparto por candidatura</h3>' + scopeRows(snap.national, hist)
            + '<p class="source-line">'
            + (hist ? link(snap.source.name, snap.source.url) : snapshotNotice())
            + (snap.national.seatsLabel ? " · " + E(snap.national.seatsLabel) : "")
            + '</p>';
    }
    else if (d.type === "person") {
        const p = party(d.id);
        title = p.person;
        pre = p.label;
        content = '<div class="person-detail">' + avatar(p.id) + '<div><h3>' + E(p.name) + '</h3><p>' + E(p.role) + '</p><p>' + link("Candidatura proclamada", p.sourceUrl)
            + '</p></div></div>';
    }
    else if (d.type === "province") {
        const p = provinceIds.get(d.id);
        if (!p)
            return "";
        title = p.name;
        pre = "Circunscripción " + p.id;
        const arch = d.election === "archive", s = findProv(d.election, d.id);
        const seats = arch ? s.seats : p.seats;
        content = '<div class="tabs">' + action("29N 2026", "detail-election", "live", !arch) + action("23J 2023", "detail-election", "archive", arch)
            + '</div><div class="mini-grid foot-actions"><div class="info"><small>Escaños en juego</small><b>' + fmt(seats)
            + '</b></div><div class="info"><small>Participación'
            + (!Number.isFinite(s.turnout) && latestAdvance(s) ? " · " + E(latestAdvance(s).time) : "")
            + '</small><b>' + pct(participation(s), 2)
            + '</b></div></div><h3 class="small-head">'
            + (arch ? "Resultado definitivo" : "Escrutinio provisional")
            + '</h3><p class="small-note">Escrutado ' + pct(s.counted, 2)
            + (s.seatsLabel ? " · " + E(s.seatsLabel) : "")
            + '</p>' + scopeRows(s, arch)
            + '<h3 class="small-head">Participación</h3>' + turnoutRows(s)
            + '<p class="foot-actions">'
            + (arch ? link("Junta Electoral Central · 23J", DB.archive.source.url) : snapshotNotice())
            + '</p>';
    }
    return '<div class="dialog-head"><div><div class="kicker">' + E(pre) + '</div><h2 id="dialog-title">' + E(title)
        + '</h2></div><button class="icon-btn" data-action="close" aria-label="Cerrar">' + ic("cross")
        + '</button></div>' + content;
}
function openDialog(type, id = "", election = "live") {
    if (!dlg.open)
        returnFocus = document.activeElement;
    ui.dialog = { type, id, election };
    dlg.querySelector(".dialog-inner").innerHTML = dialogBody();
    dlg.setAttribute("aria-labelledby", "dialog-title");
    if (!dlg.open) {
        dlg.showModal();
        dlg.querySelector("[data-action=close]").focus();
    }
}
function changeTheme(theme) {
    document.documentElement.dataset.theme = theme;
    const t = document.getElementById("theme");
    t.innerHTML = ic(theme === "night" ? "sun" : "moon");
    t.setAttribute("aria-label", theme === "night" ? "Activar tema claro" : "Activar tema oscuro");
    try {
        localStorage.setItem("urna-pixel-theme", theme);
    }
    catch { }
}
function reloadKeepingFocus(el) {
    const key = el?.dataset?.action, val = el?.dataset?.value, id = el?.id;
    render();
    if (id)
        document.getElementById(id)?.focus({ preventScroll: true });
    else if (key) {
        const target = [...main.querySelectorAll("[data-action]")].find(b => b.dataset.action === key && (b.dataset.value || "") === (val || ""));
        target?.focus({ preventScroll: true });
    }
}
document.addEventListener("click", e => {
    const p = e.target.closest("[data-province]");
    if (p) {
        openDialog("province", p.dataset.province, ui.mapMode === "archive" ? "archive" : "live");
        return;
    }
    const el = e.target.closest("[data-action]");
    if (!el)
        return;
    const { action: a, value: v } = el.dataset;
    if (["feed", "sources", "schedule"].includes(a)) {
        openDialog(a);
        return;
    }
    if (a === "national") {
        openDialog("national", "", v);
        return;
    }
    if (a === "person") {
        openDialog("person", v);
        return;
    }
    if (a.startsWith("province-")) {
        openDialog("province", v, a.slice(9));
        return;
    }
    if (a === "close") {
        dlg.close();
        return;
    }
    if (a === "detail-election") {
        openDialog("province", ui.dialog.id, v);
        dlg.querySelector('[data-value="' + v + '"]')?.focus();
        return;
    }
    if (a === "map-mode") {
        ui.mapMode = v;
        ui.mapTouched = true;
    }
    if (a === "rank-mode")
        ui.rankMode = v;
    if (a === "poll-view")
        ui.pollView = v;
    if (a === "pick-survey") {
        ui.poll = v;
        const choice = currentPoll();
        ui.pollView = Object.keys(choice.voteShare || {}).length ? "vote" : "seats";
        if (ui.page !== "encuestas") {
            location.hash = "encuestas";
            return;
        }
        window.scrollTo(0, 0);
    }
    if (a === "coal-party") {
        if (ui.coalSet.has(v))
            ui.coalSet.delete(v);
        else
            ui.coalSet.add(v);
    }
    if (a === "coal-preset") {
        ui.coalSet = new Set(v === "right" ? ["PP", "VOX"] : v === "left" ? ["PSOE", ui.coalSource === "archive" ? "SUMAR" : "FA"] : []);
    }
    reloadKeepingFocus(el);
});
document.addEventListener("keydown", e => { const p = e.target.closest("[data-province]"); if (p && ["Enter", " "].includes(e.key)) {
    e.preventDefault();
    openDialog("province", p.dataset.province, ui.mapMode === "archive" ? "archive" : "live");
} });
document.addEventListener("change", e => {
    const map = { "atlas-mode": "atlasMode", "atlas-election": "atlasElection", "atlas-party": "atlasParty", "atlas-sort": "atlasSort", poll: "poll", "coal-source": "coalSource", "chart-party": "chartParty" };
    const key = map[e.target.id];
    if (!key)
        return;
    ui[key] = e.target.value;
    if (key === "coalSource")
        ui.coalSet.clear();
    if (key === "atlasElection")
        ui.atlasTouched = true;
    reloadKeepingFocus(e.target);
});
document.addEventListener("input", e => { if (e.target.id === "person-query") {
    ui.personQuery = e.target.value;
    document.getElementById("profiles").innerHTML = profileItems([...parties.values()].filter(p => p.person && p.sprite), ui.personQuery);
} });
dlg.addEventListener("click", e => { if (e.target === dlg) {
    const r = dlg.getBoundingClientRect();
    if (e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom)
        dlg.close();
} });
dlg.addEventListener("close", () => { ui.dialog = null; dlg.querySelector(".dialog-inner").replaceChildren(); if (DB.map)
    render(); if (returnFocus?.isConnected)
    returnFocus.focus({ preventScroll: true });
else if (returnFocus?.dataset.province)
    main.querySelector('[data-province="' + returnFocus.dataset.province + '"]')?.focus({ preventScroll: true });
else if (returnFocus?.dataset.action) {
    const el = [...document.querySelectorAll("[data-action]")].find(x => x.dataset.action === returnFocus.dataset.action && x.dataset.value === returnFocus.dataset.value);
    el?.focus({ preventScroll: true });
} returnFocus = null; });
window.addEventListener("hashchange", () => { if (!DB.map)
    return; if (dlg.open)
    dlg.close(); render(); window.scrollTo(0, 0); main.focus({ preventScroll: true }); });
document.getElementById("theme").addEventListener("click", () => changeTheme(document.documentElement.dataset.theme === "night" ? "day" : "night"));
try {
    changeTheme(localStorage.getItem("urna-pixel-theme") || "day");
}
catch {
    changeTheme("day");
}
async function dataFile(key) {
    if (window.urnaBundle)
        return window.urnaBundle[key];
    const res = await fetch("./data/" + datasets[key] + ".json", { cache: ["live", "extra"].includes(key) ? "no-store" : "default" });
    if (!res.ok)
        throw Error("Falta el archivo " + datasets[key]);
    return res.json();
}
async function refresh() {
    if (refreshing || document.hidden || window.urnaBundle)
        return;
    refreshing = true;
    try {
        const updates = await Promise.allSettled([dataFile("live"), dataFile("extra")]);
        const before = JSON.stringify([DB.live, DB.extra, ui.connectionError]);
        const next = updates[0];
        ui.connectionError = next.status !== "fulfilled" || next.value.electionId !== FLAGS.election || !next.value.national || !Array.isArray(next.value.national.parties);
        if (!ui.connectionError)
            DB.live = next.value;
        const extras = updates[1];
        if (extras.status === "fulfilled" && extras.value.electionId === FLAGS.election && Array.isArray(extras.value.polls))
            DB.extra = extras.value;
        if (before !== JSON.stringify([DB.live, DB.extra, ui.connectionError]) || (ui.page === "panel" && previousFallback !== Boolean(showFallback()))) {
            loadPolls();
            if (!ui.atlasTouched && DB.live.phase !== "waiting")
                ui.atlasElection = "live";
            if (!ui.mapTouched && DB.live.national.parties.length)
                ui.mapMode = "live";
            if (!dlg.open)
                reloadKeepingFocus(document.activeElement);
            else if (["province", "national"].includes(ui.dialog?.type))
                openDialog(ui.dialog.type, ui.dialog.id, ui.dialog.election);
            document.getElementById("notice").textContent = "Se ha actualizado el estado de los datos.";
        }
    }
    finally {
        refreshing = false;
    }
}
async function run() {
    try {
        const entries = await Promise.all(Object.keys(datasets).map(async (k) => [k, await dataFile(k)]));
        Object.assign(DB, Object.fromEntries(entries));
        if (DB.live.electionId !== FLAGS.election || DB.polls.electionId !== FLAGS.election)
            throw Error("Convocatoria incompatible");
        parties = new Map(DB.parties.map(p => [p.id, p]));
        parties.set("SUMAR", { id: "SUMAR", label: "Sumar", name: "Sumar (2023)", color: "#d45388" });
        provinceIds = new Map(DB.map.provinces.map(p => [p.id, p]));
        loadPolls();
        if (DB.live.phase !== "waiting")
            ui.atlasElection = "live";
        if (DB.live.national.parties.length)
            ui.mapMode = "live";
        render();
        setInterval(refresh, 60000);
        document.addEventListener("visibilitychange", refresh);
    }
    catch (err) {
        main.innerHTML = '<div class="card card-pad error-box"><h1 class="pixel">No se pudo abrir el panel</h1><p>Comprueba la conexión. Para ejecutar el proyecto descargado, abre la carpeta con un servidor HTTP o utiliza la vista previa HTML.</p><button id="retry" class="btn foot-actions">Volver a cargar</button></div>';
        document.getElementById("retry").onclick = () => location.reload();
        console.error(err);
    }
}
run();
