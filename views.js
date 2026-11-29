"use strict";
function home() {
    const n = DB.live.national, adv = latestAdvance(n);
    const specials = polls.filter(p => p.kind !== "pre");
    const bulletins = specials.length
        ? '<section class="poll-alert"><b>' + ic("radio") + ' Sondeos publicados</b><div class="tabs">'
            + specials.map(p => action((typeLabel[p.kind] || p.kind) + " · " + p.pollster, "pick-survey", p.id)).join("")
            + '</div></section>'
        : "";
    const cast = ["PP", "PSOE", "VOX", "FA", "PODEMOS"].map((id, i) => '<img style="--delay:-' + i * .52 + 's" src="' + E(asset("assets/sprites/" + party(id).sprite + ".svg")) + '" alt="">').join("");
    const metrics = [["seats", "350", "Escaños en juego"], ["flag", "176", "Mayoría absoluta"], ["box", pct(n.counted), "Escrutado"], ["people", pct(participation(n)), "Participación" + (!Number.isFinite(n.turnout) && adv ? " · " + adv.time : "")]];
    return '<section class="hero"><div class="hero-copy"><div class="eyebrow">' + ic("box")
        + ' Elecciones generales · 29N</div><h1>La noche electoral</h1><p>El Congreso de los Diputados, provincia a provincia.</p><div class="hero-state"><span class="hero-tag '
        + (DB.live.phase === "waiting" ? "" : "is-live")
        + '"><i class="dot"></i>' + E(phaseLabel())
        + '</span><button class="link" data-action="schedule">Ver horarios ' + ic("chevron")
        + '</button></div></div><div class="hero-cast" aria-hidden="true">' + cast
        + '</div></section><div class="metrics">' + metrics.map(([i, v, k]) => '<div class="metric">' + inkbox(i) + '<div><strong>' + v + '</strong><small>' + E(k) + '</small></div></div>').join("")
        + '</div>' + bulletins + '<div class="dashboard">' + mapView() + ranking()
        + '</div><div class="two-col lower">'
        +
            '<section class="card">' + head("radio", "La jornada en directo", "Participación y escrutinio · Hora peninsular")
        + '<div class="card-body">' + turnoutRows(n)
        + '<div class="foot-actions"><button class="btn outline" data-action="feed">' + ic("radio")
        + ' Abrir el directo</button></div></div><div class="source-line">' + snapshotNotice()
        + '</div></section>'
        +
            '<section class="card">' + head("coal", "Pactómetro", "Explora qué combinaciones alcanzan la mayoría", arrow("pactometro", "Abrir el pactómetro"))
        + '<div class="card-body"><div class="coal-mini"><strong class="chamber-total">176</strong><span class="sub">escaños para la mayoría absoluta</span></div><div class="seat-meter" aria-hidden="true"><i style="width:50%;background:var(--map-c)"></i></div><div class="spaced data-legend"><span>0</span><span>350 escaños</span></div><div class="foot-actions"><a class="link" href="#pactometro">Probar una combinación ' + ic("chevron")
        + '</a></div></div></section></div>';
}
function turnoutRows(scope) {
    const items = ["14:00", "18:00"].map(t => [t, scope.advances?.find(a => a.time === t)?.percent]);
    if (Number.isFinite(scope.turnout))
        items.push(["Cierre", scope.turnout]);
    return '<div class="turn-rows">'
        + items.map(([k, v]) => '<div class="turn-row"><b>' + k + '</b><div class="track"><i style="--w:' + (v ?? 0)
            + '%;--c:var(--purple2)"></i></div><span>' + pct(v)
            + '</span></div>').join("")
        + '</div>';
}
function scopeRows(scope, archive = false) {
    const rows = ranked(scope);
    if (!rows.length)
        return empty("Pendiente del primer reparto", "Las candidaturas aparecerán cuando la fuente publique sus cifras.");
    return '<div class="table-scroll"><table><thead><tr><th>Candidatura</th><th>Votos</th><th>% voto</th><th>Escaños</th></tr></thead><tbody>'
        + rows.map(r => '<tr><td>' + sw(r.id) + E(archive && r.id === "UPN" ? "UPN" : party(r.id).label) + '</td><td>' + fmt(r.votes) + '</td><td>' + pct(r.pct, 2)
            + '</td><td><b>' + fmt(r.seats)
            + '</b></td></tr>').join("")
        + '</tbody></table></div>';
}
function atlas() {
    const isHist = ui.atlasElection === "archive", snapshot = isHist ? DB.archive : DB.live;
    const partySet = new Set([...parties.keys(), ...snapshot.national.parties.map(r => r.id)]);
    const leading = ui.atlasMode === "lead", turnout = ui.atlasMode === "turnout", partyMetric = ui.atlasMode === "party";
    const choose = partyMetric ? '<label>Candidatura<select class="select" id="atlas-party">'
        + [...partySet].map(id => option(id, id === "UPN" && isHist ? "UPN" : party(id).label, ui.atlasParty)).join("")
        + '</select></label>' : "";
    const rows = DB.map.provinces.map(p => {
        const s = findProv(ui.atlasElection, p.id), win = winner(s), byVote = voted(s), rec = s.parties.find(r => r.id === ui.atlasParty);
        const val = turnout ? participation(s) : partyMetric ? rec?.pct : leading ? (win && byVote.length > 1 && Number.isFinite(byVote[0].pct) && Number.isFinite(byVote[1].pct) ? byVote[0].pct - byVote[1].pct : null) : s.counted;
        return { p, val, win };
    }).filter(r => Number.isFinite(r.val)).sort((a, b) => (ui.atlasSort === "desc" ? b.val - a.val : a.val - b.val) || a.p.name.localeCompare(b.p.name, "es"));
    return pageHead("Atlas provincial", "Explora el territorio y compara las 52 circunscripciones.")
        + '<div class="page-grid"><div class="dashboard">' + mapView()
        + '<section class="card">' + head("rank", "Ranking provincial", "Ordena por participación, apoyo o ventaja electoral.")
        + '<div class="card-body"><div class="inline-controls"><label>Elección<select id="atlas-election" class="select">' + option("live", "29N 2026 · Directo", ui.atlasElection) + option("archive", "23J 2023 · Definitivo", ui.atlasElection)
        + '</select></label><label>Indicador<select id="atlas-mode" class="select">' + [["turnout", "Participación"], ["party", "Voto a una candidatura"], ["lead", "Ventaja del ganador"], ["count", "Escrutado"]].map(([id, n]) => option(id, n, ui.atlasMode)).join("")
        + '</select></label>' + choose
        + '<label>Orden<select class="select" id="atlas-sort">' + option("desc", "De mayor a menor", ui.atlasSort) + option("asc", "De menor a mayor", ui.atlasSort)
        + '</select></label></div>'
        +
            (rows.length ? '<div class="table-scroll atlas-table"><table><thead><tr><th>Provincia</th><th>'
                + (leading ? "Ventaja" : turnout ? "Participación" : partyMetric ? "Voto" : "Escrutado")
                + '</th></tr></thead><tbody>' + rows.map(({ p, val, win }) => '<tr><td><button class="link" data-action="province-' + (isHist ? "archive" : "live") + '" data-value="' + p.id + '">' + E(p.name)
                + '</button></td><td>'
                + (leading ? sw(win) + E(party(win).label) + " · " : "") + fmt(val, 2)
                + (leading ? " pp" : " %")
                + '</td></tr>').join("")
                + '</tbody></table></div>' : empty("Sin cifras provinciales para este indicador", "Puedes consultar el 23J de 2023 mientras llega el dato del 29N."))
        + '</div><div class="source-line">'
        + (isHist ? link("Junta Electoral Central · Resultados definitivos 23J", DB.archive.source.url) : snapshotNotice())
        + '</div></section></div></div>';
}
function coalSources() {
    const list = [{ id: "live", name: "29N · Recuento provisional", rows: ranked(DB.live.national).filter(r => Number.isFinite(r.seats)), url: DB.live.source.url }, { id: "archive", name: "23J 2023 · Definitivo", rows: ranked(DB.archive.national).filter(r => r.seats > 0), url: DB.archive.source.url }];
    for (const p of polls) {
        const rows = Object.entries(p.seatPoint || {}).map(([id, seats]) => ({ id, seats }));
        if (rows.length && rows.reduce((a, b) => a + b.seats, 0) === 350)
            list.push({ id: p.id, name: p.pollster + " · " + dateLabel(p.publishedAt) + " · Estimación", rows: rows.sort((a, b) => b.seats - a.seats), url: p.sourceUrl });
    }
    return list;
}
function chamber(rows) {
    const sequence = [];
    for (const r of rows) {
        for (let i = 0; i < r.seats && sequence.length < 350; i++)
            sequence.push(r.id);
    }
    while (sequence.length < 350)
        sequence.push(null);
    const counts = [25, 31, 36, 42, 47, 52, 56, 61], spots = [];
    for (let k = 0; k < counts.length; k++) {
        const count = counts[k], radius = 65 + k * 13;
        for (let i = 0; i < count; i++) {
            const a = Math.PI - (i + .5) * Math.PI / count;
            spots.push({ x: 177 + Math.cos(a) * radius, y: 164 - Math.sin(a) * radius, a, k });
        }
    }
    spots.sort((s, t) => t.a - s.a || s.k - t.k);
    return '<svg class="chamber" role="img" aria-label="Hemiciclo con 350 escaños. Los partidos seleccionados aparecen en color." viewBox="0 0 354 170">'
        + spots.map((s, i) => {
            const id = sequence[i];
            return '<rect x="' + (s.x - 2.75).toFixed(2) + '" y="' + (s.y - 2.75).toFixed(2) + '" width="5.5" height="5.5" fill="'
                + (id && ui.coalSet.has(id) ? color(id) : "var(--line)")
                + '"/>';
        }).join("")
        + '</svg>';
}
function coalition() {
    const sources = coalSources();
    if (!ui.coalSource)
        ui.coalSource = sources[0].rows.length ? "live" : (sources[2]?.id || "archive");
    const src = sources.find(x => x.id === ui.coalSource) || sources[0], rows = src.rows.filter(r => r.seats > 0), allocated = rows.reduce((a, r) => a + r.seats, 0), selected = rows.filter(r => ui.coalSet.has(r.id)), sum = selected.reduce((a, r) => a + r.seats, 0);
    const kind = src.id === "live" ? "Recuento provisional" : src.id === "archive" ? "Resultado definitivo de 2023" : "Estimación de escaños del sondeo";
    const lab = id => id === "UPN" && src.id === "archive" ? "UPN" : party(id).label;
    return pageHead("Pactómetro", "Selecciona candidaturas y comprueba cuántos escaños sumarían.")
        + '<div class="two-col"><section class="card">' + head("seats", "El hemiciclo", "350 escaños · Mayoría absoluta en 176")
        + '<div class="card-body"><label class="field-label">Base de cálculo<select id="coal-source" class="select">' + sources.map(s => option(s.id, s.name, src.id)).join("")
        + '</select></label>'
        +
            (rows.length ? chamber(rows) + '<div class="spaced"><strong class="chamber-total">' + sum + ' / 350</strong><span class="tag">'
                + (sum >= 176 ? "Mayoría absoluta" : "Faltan " + (176 - sum))
                + '</span></div><div class="seat-meter">' + selected.map(r => '<i style="width:' + 100 * r.seats / 350 + '%;background:' + color(r.id) + '"></i>').join("")
                + '</div><p class="sub">'
                + (selected.length ? "Suma de " + selected.map(r => E(lab(r.id))).join(" + ") : "Selecciona al menos una candidatura.")
                + '</p>'
                + (allocated < 350 ? '<p class="status-note">' + (350 - allocated) + ' escaños aún sin asignar en este envío.</p>' : "") : empty("Todavía no hay escaños asignados", "Puedes simular una suma con el 23J o con una encuesta que publique el reparto completo."))
        + '</div><div class="source-line">' + link(kind, src.url)
        + (src.id === "live" && DB.live.national.seatsLabel ? " · " + E(DB.live.national.seatsLabel) : "")
        + ' · La suma expresa una posibilidad aritmética.</div></section><section class="card">' + head("coal", "Tu combinación", "Activa o desactiva cada candidatura.")
        + '<div class="card-body">'
        + (rows.length ? '<div class="choices">'
            + rows.map(r => '<button class="choice" aria-pressed="' + ui.coalSet.has(r.id) + '" data-action="coal-party" data-value="' + E(r.id)
                + '"><span class="check">'
                + (ui.coalSet.has(r.id) ? "✓" : "")
                + '</span>' + sw(r.id) + E(lab(r.id))
                + '<strong>' + r.seats
                + '</strong></button>').join("")
            + '</div><div class="tabs foot-actions">' + [["right", "PP + Vox"], ["left", src.id === "archive" ? "PSOE + Sumar" : "PSOE + Frente Amplio"], ["clear", "Vaciar"]].map(([id, l]) => action(l, "coal-preset", id)).join("")
            + '</div>' : empty("En espera del recuento"))
        + '</div></section></div>';
}
function pollChart() {
    const ids = polls.filter(p => p.kind === "pre" && Number.isFinite(p.voteShare?.[ui.chartParty]) && !(p.nonComparable || []).includes(ui.chartParty)).sort((a, b) => a.publishedAt.localeCompare(b.publishedAt) || a.pollster.localeCompare(b.pollster));
    const partyOpts = [...new Set(polls.flatMap(p => Object.keys(p.voteShare || {})))];
    const select = '<label class="field-label">Candidatura<select class="select" id="chart-party">'
        + partyOpts.map(id => option(id, party(id).label, ui.chartParty)).join("")
        + '</select></label>';
    if (!ids.length)
        return select + empty("Sin estimaciones comparables para esta candidatura");
    const max = Math.max(5, Math.ceil(Math.max(...ids.map(p => p.voteShare[ui.chartParty])) / 5) * 5);
    const baseline = 112, h = 85;
    const chart = ids.map((p, i) => {
        const w = 305 / ids.length, x = 39 + w * (i + .5), y = baseline - p.voteShare[ui.chartParty] / max * h;
        return '<g><title>' + E(p.pollster + " · " + dateLabel(p.publishedAt) + " · " + pct(p.voteShare[ui.chartParty])) + '</title><rect x="'
            + (x - w * .22)
            + '" y="' + y
            + '" width="'
            + (w * .44)
            + '" height="'
            + (baseline - y)
            + '" fill="' + color(ui.chartParty)
            + '"/><text x="' + x
            + '" y="'
            + (y - 4)
            + '">' + fmt(p.voteShare[ui.chartParty], 1)
            + '</text><text x="' + x
            + '" y="125">' + E(p.pollster)
            + '</text><text x="' + x
            + '" y="136">' + E(dateLabel(p.publishedAt))
            + '</text></g>';
    }).join("");
    return select
        + '<svg class="svg-chart" viewBox="0 0 360 145" role="img" aria-label="Comparación de las estimaciones preelectorales para ' + E(party(ui.chartParty).label)
        + '"><g text-anchor="middle" font-family="system-ui" font-size="7.4" fill="var(--ink)">' + [0, .5, 1].map(f => '<line x1="32" x2="344" y1="' + (baseline - f * h) + '" y2="' + (baseline - f * h) + '" stroke="var(--line)"/><text x="14" y="'
        + (baseline + 2 - f * h)
        + '">' + fmt(max * f, max * f % 1 ? 1 : 0)
        + ' %</text>').join("") + chart
        + '</g></svg><details><summary>Ver los valores del gráfico</summary><div class="table-scroll"><table><tbody>' + ids.map(p => '<tr><td>' + E(p.pollster + " · " + dateLabel(p.publishedAt)) + '</td><td>' + pct(p.voteShare[ui.chartParty], 2) + '</td></tr>').join("")
        + '</tbody></table></div></details>';
}
function surveys() {
    const p = currentPoll();
    if (!p)
        return pageHead("Encuestas", "Sondeos electorales y comparación con el escrutinio.") + empty("Sin sondeos disponibles");
    const nat = DB.live.national, seats = ui.pollView === "seats";
    const ids = [...new Set(seats ? [...Object.keys(p.seats || {}), ...Object.keys(p.seatPoint || {})] : Object.keys(p.voteShare || {}))];
    const estimate = id => seats ? (p.seatPoint?.[id] ?? p.seats?.[id]?.reduce((a, b) => a + b, 0) / 2) : p.voteShare[id];
    ids.sort((a, b) => estimate(b) - estimate(a) || a.localeCompare(b));
    const counterparty = id => nat.parties.find(r => r.id === id);
    const ranges = id => { const a = p.seats?.[id]; return a ? a[0] === a[1] ? fmt(a[0]) : a[0] + "–" + a[1] : "—"; };
    return pageHead("Encuestas", "Consulta cada ficha técnica y compara su estimación con el recuento publicado.")
        + '<div class="page-grid"><div class="dashboard"><section class="card">' + head("polls", "Observatorio de encuestas", "Sondeos publicados · Congreso")
        + '<div class="card-body"><label class="field-label">Selecciona un sondeo<select class="select" id="poll">' + surveyOptions()
        + '</select></label><div class="spaced small-head"><h3>' + E(p.pollster)
        + '</h3><span class="tag">' + E(typeLabel[p.kind] || p.kind)
        + '</span></div><p class="sub">' + E(p.publisher)
        + ' · ' + dateLabel(p.publishedAt, true)
        + '</p><div class="tabs foot-actions">' + action("Voto estimado", "poll-view", "vote", !seats) + action("Escaños", "poll-view", "seats", seats)
        + '</div>'
        +
            (ids.length ? '<div class="table-scroll"><table><thead><tr><th>Partido</th><th>' + (seats ? "Punto" : "Encuesta") + '</th>'
                + (seats ? '<th>Horquilla</th>' : '')
                + '<th>Recuento 29N</th><th>Diferencia</th></tr></thead><tbody>' + ids.map(id => {
                const r = counterparty(id), incomp = (p.nonComparable || []).includes(id), a = seats ? p.seatPoint?.[id] : p.voteShare[id], b = seats ? r?.seats : r?.pct, ok = Number.isFinite(a) && Number.isFinite(b) && !incomp;
                return '<tr><td>' + sw(id) + E(party(id).label) + (incomp ? " *" : "") + '</td><td>' + (seats ? fmt(a) : pct(a, 1)) + '</td>'
                    + (seats ? '<td>' + ranges(id) + '</td>' : '')
                    + '<td>'
                    + (incomp ? "—" : seats ? fmt(b) : pct(b, 1))
                    + '</td><td>'
                    + (ok ? (b - a > 0 ? "+" : "") + fmt(b - a, seats ? 0 : 1) + (seats ? "" : " pp") : "—")
                    + '</td></tr>';
            }).join("")
                + '</tbody></table></div>' : empty("El medio no publicó este indicador"))
        + '<p class="small-note foot-actions">Diferencia = recuento menos encuesta. Los guiones indican valores pendientes o sin publicar.</p>'
        + ((p.nonComparable || []).length ? '<p class="small-note">* La agrupación de candidaturas del sondeo afecta a la comparación directa.</p>' : '')
        + '</div><div class="source-line">' + link("Consultar la publicación original", p.sourceUrl)
        + '</div></section><div class="stack"><section class="card">' + head("box", "Ficha técnica", p.publisher)
        + '<div class="card-body"><div class="mini-grid"><div class="info"><small>Muestra</small><b>' + fmt(p.sample)
        + '</b></div><div class="info"><small>Margen de error</small><b>'
        + (Number.isFinite(p.margin) ? "±" + fmt(p.margin, 1) + " pp" : "—")
        + '</b></div></div><h3 class="small-head">Trabajo de campo</h3><p class="sub">'
        + (p.fieldStart && p.fieldEnd ? dateLabel(p.fieldStart) + " – " + dateLabel(p.fieldEnd) : "Fechas pendientes de publicación")
        + '</p><p class="sub">' + E(p.method || "Método pendiente de publicación.")
        + '</p>'
        + (p.note ? '<p class="sub foot-actions">' + E(p.note) + '</p>' : "")
        + '</div></section><section class="card">' + head("rank", "Comparar encuestadoras", "Voto estimado · Orden de publicación")
        + '<div class="card-body">' + pollChart()
        + '</div></section></div></div><section class="card">' + head("radio", "Sondeos de la jornada", "Publicaciones internacionales, de cierre y a pie de urna")
        + '<div class="card-body">'
        + (polls.some(x => x.kind !== "pre") ? '<div class="tabs">'
            + polls.filter(x => x.kind !== "pre").map(x => action(typeLabel[x.kind] + " · " + x.pollster, "pick-survey", x.id, x.id === p.id)).join("")
            + '</div>' : empty("En espera de una publicación verificable", "La incorporación de nuevos sondeos está habilitada a partir de las 21:00, hora peninsular. Cada ficha conserva la metodología de su fuente."))
        + '</div></section></div>';
}
function persons() {
    const query = ui.personQuery.toLocaleLowerCase("es");
    const figures = [...parties.values()].filter(p => p.sprite && p.person);
    return pageHead("Personajes", "Conoce a las personas que encabezan estas listas al Congreso.")
        + '<div class="inline-controls"><label>Buscar por persona o candidatura<input id="person-query" class="profiles-search" type="search" placeholder="Nombre o siglas" value="' + E(ui.personQuery)
        + '"></label></div><div class="grid-profiles" id="profiles">' + profileItems(figures, query)
        + '</div>';
}
function profileItems(figures, query) {
    const norm = s => s.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase();
    const arr = figures.filter(p => norm([p.id, p.label, p.name, p.person].join(" ")).includes(norm(query)));
    return arr.length ? arr.map(p => '<button class="profile card" data-action="person" data-value="' + E(p.id) + '"><div class="profile-art">' + avatar(p.id)
        + '</div><div class="profile-txt"><span class="tag">' + sw(p.id) + E(p.label)
        + '</span><h3>' + E(p.person)
        + '</h3><p>' + E(p.role)
        + '</p></div></button>').join("") : empty("Sin personajes con ese nombre", "Prueba con las siglas o el apellido.");
}
