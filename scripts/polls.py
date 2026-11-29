"""Importa sondeos publicados del 29N. Usa solo la biblioteca estándar."""

from collections.abc import Mapping
from datetime import date, datetime
from html.parser import HTMLParser
import json
import math
import os
from pathlib import Path
import re
import sys
from tempfile import NamedTemporaryFile
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
ELECTION = "ES-G-2026-11-29"
MADRID = ZoneInfo("Europe/Madrid")
CLOSE = datetime(2026, 11, 29, 21, tzinfo=MADRID)
VOTING_DAY = CLOSE.date()
EMBARGO = date(2026, 11, 24)
AU_ID = "gesop-adelaide-20261128"
AU_ARTICLE = (
    "https://www.libertaddigital.com/espana/2026-11-28/"
    "ultimo-sondeo-australiano-bajan-pp-y-psoe-mientras-suben-vox-y-frente-amplio-7499005/"
)


def require(condition):
    if not condition:
        raise ValueError("El documento no cumple el contrato de publicación.")


def secure_url(value):
    require(isinstance(value, str) and 1 <= len(value) <= 2048)
    require(not re.search(r"[\s\\<>\x00-\x1f]", value))
    parts = urlsplit(value)
    require(parts.scheme == "https" and parts.hostname and parts.username is None
            and parts.password is None and parts.port in (443, None))
    return value


class NoRedirect(HTTPRedirectHandler):
    """El token se envía únicamente a la URL HTTPS configurada."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def download(url, token=None):
    secure_url(url)
    headers = {"User-Agent": "UrnaPixel/1.0 (seguimiento electoral)"}
    if token:
        headers["Authorization"] = "Bearer " + token
    request = Request(url, headers=headers)
    with build_opener(NoRedirect()).open(request, timeout=18) as response:
        require(response.geturl() == url)
        raw = response.read(1_000_001)
        require(len(raw) <= 1_000_000)
        return raw.decode(response.headers.get_content_charset() or "utf-8")


def text_field(value, limit):
    require(isinstance(value, str) and 0 < len(value.strip()) <= limit
            and not re.search(r"[<>\x00-\x1f]", value))
    return value.strip()


def as_number(value, maximum, integer=False):
    require(type(value) in ((int,) if integer else (int, float))
            and 0 <= value <= maximum and math.isfinite(value))
    return value


def when(value):
    if not isinstance(value, str):
        raise ValueError("Fecha inválida")
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        return datetime.combine(date.fromisoformat(value), datetime.min.time(), MADRID)
    dt = datetime.fromisoformat(value)
    require(dt.tzinfo is not None)
    return dt.astimezone(MADRID)


def validate(row, parties, *, bundled=False):
    require(isinstance(row, Mapping))
    ident = text_field(row.get("id"), 100)
    require(re.fullmatch(r"[a-z0-9][a-z0-9.-]*", ident))
    kind = row.get("kind")
    require(kind in (("pre",) if bundled else ("exit", "closing", "international")))
    pub = when(row.get("publishedAt"))
    require(pub.year == 2026)
    if kind in ("exit", "closing"):
        require("T" in row["publishedAt"] and pub.date() >= VOTING_DAY)
    if bundled:
        require(pub.date() < EMBARGO)
    out = {"id": ident, "kind": kind, "publishedAt": row["publishedAt"]}
    for key, limit in (("pollster", 100), ("publisher", 140), ("method", 400)):
        out[key] = text_field(row.get(key), limit)
    out["sourceUrl"] = secure_url(row.get("sourceUrl"))
    out["note"] = text_field(row["note"], 800) if row.get("note") else ""
    out["fieldStart"], out["fieldEnd"] = row.get("fieldStart"), row.get("fieldEnd")
    first, last = [date.fromisoformat(out[key]) for key in ("fieldStart", "fieldEnd")]
    require(first <= last <= min(pub.date(), VOTING_DAY) and first.year == 2026)
    if kind == "exit":
        require(first == last == VOTING_DAY)
    out["sample"] = as_number(row.get("sample"), 10_000_000, True)
    require(out["sample"] > 0)
    for key in ("margin", "confidence"):
        out[key] = as_number(row[key], 100) if row.get(key) is not None else None
    for key in ("voteShare", "seatPoint", "seats"):
        figures = row.get(key, {})
        require(isinstance(figures, dict) and set(figures) <= parties)
        out[key] = {}
        for party, value in figures.items():
            if key == "seats":
                require(isinstance(value, list) and len(value) == 2)
                lo, hi = [as_number(n, 350, True) for n in value]
                require(lo <= hi)
                out[key][party] = [lo, hi]
            else:
                out[key][party] = as_number(value, 350 if key == "seatPoint" else 100, key == "seatPoint")
    require(any(out[key] for key in ("voteShare", "seats", "seatPoint")))
    require(sum(out["voteShare"].values()) <= 100.5 and sum(out["seatPoint"].values()) <= 350)
    require(sum(r[0] for r in out["seats"].values()) <= 350)
    for key in out["seatPoint"].keys() & out["seats"].keys():
        low, high = out["seats"][key]
        require(low <= out["seatPoint"][key] <= high)
    flags = row.get("nonComparable", [])
    require(isinstance(flags, list) and all(isinstance(k, str) and k in parties for k in flags))
    out["nonComparable"] = list(dict.fromkeys(flags))
    return out


class Paragraphs(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.rows = []
        self.parts = None

    def handle_starttag(self, tag, attrs):
        if tag == "p":
            self.parts = []

    def handle_data(self, data):
        if self.parts is not None:
            self.parts.append(data)

    def handle_endtag(self, tag):
        if tag == "p" and self.parts is not None:
            self.rows.append(" ".join("".join(self.parts).split()))
            self.parts = None


def adelaide(html):
    """Extrae los valores anclados al párrafo de cada partido en la crónica del quinto estudio."""
    parser = Paragraphs()
    parser.feed(html)
    text = " ".join(parser.rows)
    require("The Adelaide Review" in text and "quinto" in text.lower() and "Gesop" in text)
    vote, seats = {}, {}
    pair = re.compile(r"(\d{1,2}(?:[,.]\d+)?)\s*% de (?:los votos|los sufragios|las papeletas)"
                      r" y entre (\d+) y (\d+) (?:escaños|diputados)", re.I)
    anchors = {"PP": r"^El Partido Popular ", "PSOE": r"^El presidente del Gobierno .*?PSOE",
               "VOX": r"^Vox,? liderado", "FA": r"^La mayor subida .*?Frente Amplio"}
    for party, anchor in anchors.items():
        paragraphs = [p for p in parser.rows if re.search(anchor, p, re.I)]
        require(len(paragraphs) == 1)
        current = pair.search(paragraphs[0])
        require(current is not None)
        pct, low, high = current.groups()
        vote[party], seats[party] = float(pct.replace(",", ".")), [int(low), int(high)]
    return {
        "id": AU_ID, "kind": "international", "pollster": "GESOP", "publisher": "The Adelaide Review",
        "publishedAt": "2026-11-28", "fieldStart": "2026-11-25", "fieldEnd": "2026-11-27",
        "sample": 900, "method": "Tracking preelectoral de ámbito estatal. Quinta ola.",
        "sourceUrl": AU_ARTICLE, "voteShare": vote, "seats": seats, "nonComparable": ["FA"],
        "note": "Edición australiana. Cuatro estimaciones y horquillas transcritas por Libertad Digital. "
                "Frente Amplio figura con la agrupación territorial publicada.",
    }


def read_rows(document):
    require(isinstance(document, dict) and document.get("electionId") == ELECTION)
    rows = document.get("polls")
    require(isinstance(rows, list) and len(rows) <= 120)
    return rows


def save(path, rows):
    payload = json.dumps({"electionId": ELECTION, "polls": rows}, ensure_ascii=False, indent=2) + "\n"
    if path.exists() and path.read_text(encoding="utf-8") == payload:
        return
    with NamedTemporaryFile("w", dir=path.parent, encoding="utf-8", delete=False) as temp:
        temp.write(payload)
    Path(temp.name).chmod(0o644)
    os.replace(temp.name, path)


def run(now, *, directory=DATA, fetch=download, feed=None, token=None):
    parties = {p["id"] for p in json.loads((directory/"parties.json").read_text())}
    bundled = read_rows(json.loads((directory/"polls.json").read_text()))
    ids = {validate(p, parties, bundled=True)["id"] for p in bundled}
    require(len(ids) == len(bundled))
    path = directory / "polls-extra.json"
    if now < CLOSE:
        save(path, [])
        return 0

    def eligible(row):
        return when(row["publishedAt"]) <= now and row["id"] not in ids

    retained = {}
    if path.exists():
        try:
            previous = read_rows(json.loads(path.read_text()))
        except (ValueError, TypeError):
            previous = []
        for old in previous:
            try:
                row = validate(old, parties)
                if eligible(row):
                    retained[row["id"]] = row
            except (ValueError, KeyError, TypeError):
                continue

    rows = {}
    errors = []
    try:
        au = validate(adelaide(fetch(AU_ARTICLE)), parties)
        rows[AU_ID] = au
    except (OSError, ValueError, TypeError, KeyError):
        errors.append("No se ha podido comprobar la última ola australiana.")
        if AU_ID in retained:
            rows[AU_ID] = retained[AU_ID]
    if feed:
        try:
            external = read_rows(json.loads(fetch(secure_url(feed), token)))
            corrected = {}
            received = set()
            for item in external:
                row = validate(item, parties)
                ident = row["id"]
                require(ident not in received and ident != AU_ID and ident not in ids)
                require(row["sourceUrl"] != feed and (not token or token not in json.dumps(row, ensure_ascii=False)))
                received.add(ident)
                if eligible(row):
                    corrected[ident] = row
            rows.update(corrected)
        except (OSError, ValueError, KeyError, TypeError):
            errors.append("La fuente editorial no respondió con un documento válido.")
            rows.update({k: v for k, v in retained.items() if k != AU_ID})
    save(path, sorted(rows.values(), key=lambda r: (r["publishedAt"], r["id"]), reverse=True))
    for msg in errors:
        print(msg, file=sys.stderr)
    return int(bool(errors))


if __name__ == "__main__":
    sys.exit(run(datetime.now(MADRID), feed=os.environ.get("POLL_FEED_URL"),
                 token=os.environ.get("POLL_FEED_TOKEN")))
