#!/usr/bin/env python3
"""Descarga un envío del Congreso del 29N y reemplaza la instantánea validada."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
import json
import math
import os
from pathlib import Path
import re
import sys
import tempfile
import unicodedata
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "data/live.json"
ELECTION = "ES-G-2026-11-29"
PUBLIC_URL = "https://datos.29nresponde.es/resultados-29n.json"
PUBLIC = {"name": "Ministerio del Interior · 29N Responde", "url": "https://29nresponde.es/es/resultados/"}
API = "https://api.generales29n.com/v1/congreso-2026-11/"
COLOR_VIVO = {"name": "Ministerio del Interior · Elecciones Generales 29N (Color Vivo)", "url": "https://generales29n.com/"}
PROVINCES = {f"{i:02}" for i in range(1, 53)}
OPEN = datetime(2026, 11, 29, 20, tzinfo=timezone.utc)   # 21:00 en Madrid
FIRST_ADVANCE = datetime(2026, 11, 29, 13, tzinfo=timezone.utc)
SECOND_ADVANCE = datetime(2026, 11, 29, 17, tzinfo=timezone.utc)


class NoRedirect(HTTPRedirectHandler):
    """El token privado solo puede viajar al host de la API configurada."""

    def redirect_request(self, *args):
        return None


def fetch(url, key=None):
    headers = {"Accept": "application/json", "User-Agent": "UrnaPixel/1.0 (electoral dashboard)"}
    if key:
        if not url.startswith(API):
            raise ValueError("Destino de credenciales inesperado")
        headers["X-Api-Key"] = key
    opener = build_opener(NoRedirect()) if key else build_opener()
    with opener.open(Request(url, headers=headers), timeout=18) as response:
        payload = response.read(12_000_001)
    if len(payload) > 12_000_000:
        raise ValueError("El envío supera el tamaño admitido")
    result = json.loads(payload)
    if not isinstance(result, dict):
        raise ValueError("El envío debe ser un objeto JSON")
    return result


def empty():
    return {"counted": None, "turnout": None, "advances": [], "parties": []}


def waiting(source):
    return {"electionId": ELECTION, "updatedAt": None, "phase": "waiting",
            "source": source, "national": empty(), "provinces": {}}


def value(row, *keys):
    return next((row[k] for k in keys if k in row and row[k] is not None), None)


def number(raw, integer=False):
    if raw is None:
        return None
    if isinstance(raw, bool):
        raise ValueError("Dato numérico booleano")
    if isinstance(raw, str):
        raw = raw.strip().removesuffix("%").replace(",", ".")
    n = float(raw)
    if not math.isfinite(n) or n < 0 or (integer and not n.is_integer()) or (not integer and n > 100):
        raise ValueError("Entero o porcentaje fuera de rango")
    return int(n) if integer else n


def timestamp(raw):
    if raw is None:
        return None
    dt = datetime.fromisoformat(str(raw).replace("Z", "+00:00"))
    if dt.utcoffset() is None:
        raise ValueError("La fecha del proveedor carece de zona horaria")
    return dt.astimezone(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def standard_id(name):
    if not isinstance(name, str) or not name.strip() or len(name) > 120:
        raise ValueError("Identificador de candidatura inesperado")
    name = name.removeprefix("otros:").strip().upper()
    folded = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode()
    token = re.sub(r"[^A-Z0-9]+", "-", folded).strip("-")
    aliases = {"EAJ-PNV": "PNV", "EH-BILDU": "BILDU", "JXCAT": "JUNTS",
               "JXCAT-JUNTS": "JUNTS", "B-N-G": "BNG", "U-P-N": "UPN",
               "CCA": "CC", "CCA-1OCAN": "CC", "CCA-1-CAN": "CC", "CCA-1OCANARIAS": "CC",
               "ADELANTE-ANDALUCIA": "AA", "COMPROMIS-EUPV-PODEM-ERPV": "COMPROMIS",
               "ARA-MES": "ARAMES", "UNIDAS-POR-CANARIAS": "UPC",
               "FRENTE-AMPLIO": "FA", "UPN-PP": "UPN", "DEMOCRACIA21": "D21",
               "DEMOCRACIA-21": "D21", "SE-ACABO-LA-FIESTA": "SALF"}
    if not token:
        raise ValueError("Siglas vacías")
    return aliases.get(token, token)


def parties(rows, fields):
    if not isinstance(rows, list):
        raise ValueError("Formato de candidaturas desconocido")
    ids, output = set(), []
    for item in rows:
        if not isinstance(item, dict):
            raise ValueError("Fila de candidatura inválida")
        tag = standard_id(value(item, *fields[0]))
        if tag in ids:
            raise ValueError(f"Candidatura duplicada: {tag}")
        ids.add(tag)
        output.append({"id": tag, "votes": number(value(item, *fields[1]), True),
                       "seats": number(value(item, *fields[2]), True),
                       "pct": number(value(item, *fields[3]))})
    if sum(row["seats"] or 0 for row in output) > 350:
        raise ValueError("Reparto superior a los 350 escaños del Congreso")
    if any(row["votes"] is None and row["seats"] is None and row["pct"] is None for row in output):
        raise ValueError("Candidatura sin datos reconocibles")
    return output


def advances(a, b):
    return [{"time": hour, "percent": number(raw)} for hour, raw in [("14:00", a), ("18:00", b)] if raw is not None]


def enforce_release(snap, now):
    """Un ensayo, incluso completo, nunca se usa en la jornada real."""
    if snap["phase"] in ("counting", "complete") and now < OPEN:
        raise ValueError("El proveedor ha enviado resultados antes de la hora de difusión")
    if snap["phase"] == "waiting":
        return
    if snap["updatedAt"]:
        observed = datetime.fromisoformat(snap["updatedAt"].replace("Z", "+00:00"))
        if observed < FIRST_ADVANCE or observed > now + timedelta(minutes=5):
            raise ValueError("La hora recibida no corresponde al envío de la jornada")
    for scope in [snap["national"], *snap["provinces"].values()]:
        if snap["phase"] == "turnout":
            if now < FIRST_ADVANCE or scope["parties"] or scope["counted"] is not None:
                raise ValueError("Avance de participación incoherente")
        for entry in scope["advances"]:
            if entry["time"] == "18:00" and now < SECOND_ADVANCE:
                raise ValueError("El segundo avance llegó antes de su hora")
    caps = {p["id"]: p["seats"] for p in json.loads((ROOT / "data/map.json").read_text())["provinces"]}
    for code, scope in snap["provinces"].items():
        if sum(p["seats"] or 0 for p in scope["parties"]) > caps[code]:
            raise ValueError(f"Reparto imposible para la circunscripción {code}")
    national = snap["national"]
    if snap["phase"] in ("counting", "complete"):
        if not national["parties"] or not any((p["votes"] or p["seats"] or p["pct"] or 0) > 0 for p in national["parties"]):
            raise ValueError("El recuento no contiene votos ni escaños")
        if snap["phase"] == "complete" and national["counted"] != 100:
            raise ValueError("No se puede cerrar el escrutinio por debajo del 100 %")
    if snap["phase"] == "turnout" and not (national["advances"] or national["turnout"] is not None or snap["provinces"]):
        raise ValueError("Avance sin valores publicados")


def read_spanish_scope(data):
    """Acepta campos electorales explícitos y deja nulos los campos ausentes."""
    if not isinstance(data, dict):
        raise ValueError("Ámbito territorial no reconocido")
    turn = value(data, "participacion", "participación")
    first = value(data, "avance1", "avance_1_pct", "participacion14")
    second = value(data, "avance2", "avance_2_pct", "participacion18")
    if isinstance(turn, dict):
        first = value(turn, "avance1", "avance_1_pct", "a14", "14:00") if first is None else first
        second = value(turn, "avance2", "avance_2_pct", "a18", "18:00") if second is None else second
        turn = value(turn, "pct", "porcentaje", "final")
    def percent(x):
        return value(x, "pct", "porcentaje", "percent") if isinstance(x, dict) else x
    timeline = {a["time"]: a["percent"] for a in advances(percent(first), percent(second))}
    events = data.get("avances", [])
    if isinstance(events, dict):
        events = [{"hora": k, "pct": percent(v)} for k, v in events.items()]
    for event in events or []:
        hour = str(value(event, "hora", "time"))
        if hour in ("14", "18", "14:00", "18:00"):
            pc = number(value(event, "pct", "porcentaje", "participacion", "percent"))
            if pc is not None:
                timeline[hour[:2] + ":00"] = pc
    rows = value(data, "candidaturas", "partidos", "filas")
    counted = value(data, "escrutado", "pctEscrutado", "porcentajeEscrutado", "pct_escrutado", "escrutinio")
    return {"counted": number(percent(counted)), "turnout": number(percent(turn)),
            "advances": [{"time": h, "percent": p} for h, p in sorted(timeline.items())],
            "parties": parties(rows or [], (("siglas", "id", "nombre"), ("votos",), ("escanos", "escaños"), ("pct", "porcentaje")))}


def public_data(raw):
    if raw.get("disponible") is False:
        return waiting(PUBLIC)
    if raw.get("disponible") is not True:
        raise ValueError("Falta el indicador de disponibilidad de 29N Responde")
    if any(raw.get(flag) for flag in ("demo", "ensayo", "simulacro", "simulado", "prueba")):
        raise ValueError("Envío de prueba descartado")
    identity = " ".join(str(raw[k]).lower() for k in
                        ("eleccion", "convocatoria", "camara", "año", "year", "tipo")
                        if raw.get(k) is not None)
    if "senado" in identity or any(x in identity for x in ("demo", "ensayo", "histórico", "simulacro")):
        raise ValueError("La fuente describe otra cámara o un ensayo")
    if any(year != "2026" for year in re.findall(r"\b(?:19|20)\d{2}\b", identity)):
        raise ValueError("La fuente describe otra convocatoria")
    nat = value(raw, "nacional", "estatal", "espana", "españa", "congreso")
    national = read_spanish_scope(nat if nat is not None else raw)
    regions = value(raw, "provincias", "circunscripciones") or {}
    if isinstance(regions, list):
        region_pairs = [(value(r, "ine", "codigo_ine", "codigo"), r) for r in regions]
    elif isinstance(regions, dict):
        region_pairs = list(regions.items())
    else:
        raise ValueError("Formato provincial desconocido")
    provinces = {}
    for code, scope in region_pairs:
        code = str(code).zfill(2)
        if code not in PROVINCES or code in provinces:
            raise ValueError("Código INE provincial desconocido o duplicado")
        provinces[code] = read_spanish_scope(scope)
    has_results = any((p["votes"] or p["seats"] or p["pct"] or 0) > 0 for p in national["parties"])
    if has_results:
        assigned = sum(row["seats"] or 0 for row in national["parties"])
        phase = "complete" if national["counted"] == 100 and assigned == 350 else "counting"
    elif national["advances"] or national["turnout"] is not None or any(scope["advances"] or scope["turnout"] is not None for scope in provinces.values()):
        phase = "turnout"
        for scope in [national, *provinces.values()]:
            if any((p["votes"] or p["seats"] or p["pct"] or 0) > 0 for p in scope["parties"]):
                raise ValueError("Recuento provincial mezclado con participación")
            scope.update(counted=None, parties=[])
    else:
        raise ValueError("El primer envío disponible aún no coincide con el esquema de resultados reconocido; consulte el directo incrustado")
    updated = value(raw, "actualizado", "actualizado_en", "updated_at", "actualizadoEn", "actualizacion")
    if updated is not None and not isinstance(updated, str):
        raise ValueError("Marca temporal desconocida")
    return {"electionId": ELECTION, "phase": phase, "updatedAt": timestamp(updated), "source": PUBLIC,
            "national": national, "provinces": provinces}


def color_scope(data, seq, scope_type, code, show_results):
    if data.get("official") is not True or data.get("seq") != seq or not data.get("source"):
        raise ValueError("Envío de Color Vivo no oficial o inconsistente")
    scope = data["scope"]
    if (scope.get("type"), str(scope.get("code"))) != (scope_type, code):
        raise ValueError("Ámbito de Color Vivo equivocado")
    turnout = data.get("turnout") or {}
    out = empty()
    out["advances"] = advances(turnout.get("advance_1_pct"), turnout.get("advance_2_pct"))
    out["turnout"] = number(turnout.get("pct"))
    if show_results:
        out["counted"] = number((data.get("counted") or {}).get("pct"))
        rows = data["results"]
        # Las cifras de elaboración propia se distinguen mediante la etiqueta del proveedor.
        label = data.get("seats_label")
        if any(r.get("seats_source") == "calc" and r.get("seats") is not None for r in rows) and not label:
            raise ValueError("Escaños de cálculo propio sin atribución")
        if label:
            out["seatsLabel"] = str(label)
        out["parties"] = parties(rows, (("acronym",), ("votes",), ("seats",), ("pct",)))
    return out


def color_data(key, previous):
    def get(url):
        return fetch(url, key)

    manifest = get(API + "manifest.json")
    phase = {"pre": "waiting", "turnout": "turnout", "results": "counting",
             "provisional_final": "complete", "final": "complete"}.get(manifest["phase"])
    if manifest.get("election") != "congreso-2026-11" or phase is None:
        raise ValueError("Manifiesto de otra convocatoria o fase")
    if phase == "waiting":
        return waiting(COLOR_VIVO)
    if manifest.get("official") is not True:
        raise ValueError("Manifiesto de pruebas")
    seq = manifest["seq"]
    if type(seq) is not int or seq < 0 or manifest.get("base") != f"{API}{seq}/":
        raise ValueError("Ruta de publicación inesperada")
    show = phase in ("counting", "complete")
    if show and manifest.get("embargo") is not False:
        raise ValueError("Recuento embargado")
    meta = {"providerSeq": seq, "providerStale": manifest.get("stale") is True,
            "provisional": manifest["phase"] != "final"}
    if previous.get("providerSeq") == seq and previous["source"] == COLOR_VIVO:
        return {**previous, **meta}
    base = manifest["base"]
    national = color_scope(get(base + "es.json"), seq, "es", "00", show)

    def provincial(code):
        data = get(base + f"prov/{code}.json")
        return code, color_scope(data, seq, "prov", code, show)

    # Cualquier fallo conserva la última instantánea completa para ese envío.
    with ThreadPoolExecutor(max_workers=3) as pool:
        provinces = dict(pool.map(provincial, sorted(PROVINCES)))
    return {"electionId": ELECTION, "phase": phase, "updatedAt": timestamp(manifest["generated_at"]),
            "source": COLOR_VIVO, "national": national, "provinces": provinces, **meta}


def save(data, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False)
    try:
        with temp:
            json.dump(data, temp, ensure_ascii=False, indent=2, allow_nan=False)
            temp.write("\n")
        os.chmod(temp.name, 0o644)
        os.replace(temp.name, path)
    finally:
        Path(temp.name).unlink(missing_ok=True)


def refresh(path=OUTPUT, now=None, download=None):
    now = now or datetime.now(timezone.utc)
    old = json.loads(path.read_text()) if path.exists() else {}
    key = os.environ.get("GENERALES29N_API_KEY", "").strip()
    data = color_data(key, old) if key and download is None else public_data((download or fetch)(PUBLIC_URL))
    enforce_release(data, now)
    if data["phase"] == "waiting" and old.get("phase") in ("turnout", "counting", "complete"):
        raise ValueError("El proveedor ha vuelto a espera; se conserva el último envío")
    if data["source"] == PUBLIC and old.get("source") == PUBLIC:
        if data["phase"] == "turnout" and old.get("phase") in ("counting", "complete"):
            raise ValueError("Se recibió un avance anterior al recuento guardado")
        if (data["updatedAt"] and old.get("updatedAt") and old.get("timestampKind") != "received"
                and data["updatedAt"] < old["updatedAt"]):
            raise ValueError("El envío es anterior a la última actualización conocida")
    if data["source"] == PUBLIC and data["phase"] != "waiting" and not data["updatedAt"]:
        # Si el fichero no ofrece hora de emisión, se marca la hora de incorporación SOLO al cambiar sus cifras.
        same = all(old.get(k) == data.get(k) for k in ("source", "phase", "national", "provinces"))
        data["updatedAt"] = old.get("updatedAt") if same else timestamp(now.isoformat())
        data["timestampKind"] = "received"
    if data != old:
        save(data, path)
        print("Instantánea actualizada:", data["phase"])
    else:
        print("Sin cambios:", data["phase"])


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--output", default=OUTPUT, type=Path)
    args = cli.parse_args()
    try:
        refresh(args.output)
    except (OSError, HTTPError, URLError, ValueError, TypeError, KeyError, AttributeError) as err:
        sys.exit(f"Actualización interrumpida. Se conserva la última instantánea. {err}")
