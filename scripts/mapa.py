"""Genera el mapa por celdas a partir del SVG acreditado en docs/MAPA.md."""
import argparse
import json
import re
from collections import defaultdict, deque
from pathlib import Path
from xml.etree import ElementTree

import numpy as np
from PIL import Image, ImageChops, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
WIDTH, HEIGHT, SAMPLE = 119, 90, 7
SVG = "{http://www.w3.org/2000/svg}"
SOURCE = "https://github.com/jboekesteijn/provinces-of-spain/blob/master/Provinces_of_Spain.svg"
DECREE = "https://www.boe.es/eli/es/rd/2026/10/05/806"
# Orden de codificación provincial del INE. Escaños del anexo del RD 806/2026.
PROVINCES = [
    ("VI", "Araba/Álava", 4), ("AB", "Albacete", 4), ("A", "Alicante/Alacant", 12),
    ("AL", "Almería", 6), ("AV", "Ávila", 3), ("BA", "Badajoz", 5),
    ("PM", "Illes Balears", 8), ("B", "Barcelona", 32), ("BU", "Burgos", 4),
    ("CC", "Cáceres", 4), ("CA", "Cádiz", 8), ("CS", "Castellón/Castelló", 5),
    ("CR", "Ciudad Real", 5), ("CO", "Córdoba", 6), ("C", "A Coruña", 8),
    ("CU", "Cuenca", 3), ("GI", "Girona", 6), ("GR", "Granada", 7),
    ("GU", "Guadalajara", 3), ("SS", "Gipuzkoa", 6), ("H", "Huelva", 5),
    ("HU", "Huesca", 3), ("J", "Jaén", 5), ("LE", "León", 4),
    ("L", "Lleida", 4), ("LO", "La Rioja", 4), ("LU", "Lugo", 4),
    ("M", "Madrid", 38), ("MA", "Málaga", 11), ("MU", "Murcia", 10),
    ("NA", "Navarra", 5), ("OR", "Ourense", 4), ("O", "Asturias", 7),
    ("P", "Palencia", 3), ("GC", "Las Palmas", 8), ("PO", "Pontevedra", 7),
    ("SA", "Salamanca", 4), ("TF", "Santa Cruz de Tenerife", 7), ("S", "Cantabria", 5),
    ("SG", "Segovia", 3), ("SE", "Sevilla", 12), ("SO", "Soria", 2),
    ("T", "Tarragona", 6), ("TE", "Teruel", 3), ("TO", "Toledo", 6),
    ("V", "Valencia/València", 16), ("VA", "Valladolid", 5), ("BI", "Bizkaia", 8),
    ("ZA", "Zamora", 3), ("Z", "Zaragoza", 7), ("CE", "Ceuta", 1), ("ML", "Melilla", 1),
]
INSETS = [
    {"name": "Canarias", "x": 83, "y": 60, "width": 33, "height": 15},
    {"name": "Ceuta", "x": 83, "y": 77, "width": 15, "height": 12},
    {"name": "Melilla", "x": 101, "y": 77, "width": 15, "height": 12},
]
TOKEN = re.compile(r"[A-Za-z]|[-+]?(?:\d+\.?\d*|\.\d+)(?:[Ee][-+]?\d+)?")
DIRECTIONS = ((1, 0), (0, 1), (-1, 0), (0, -1))


def parse_rings(path):
    """El original usa únicamente movimientos y tramos rectilíneos."""
    tokens = TOKEN.findall(path.get("d"))
    offset = list(map(float, TOKEN.findall(path.get("transform", "")[10:-1])))
    dx, dy = offset if offset else (0, 0)
    rings, ring, idx = [], [], 0
    x = y = 0
    while idx < len(tokens):
        if tokens[idx].isalpha():
            cmd = tokens[idx]
            idx += 1
        if cmd.upper() == "Z":
            if ring:
                x, y = ring[0][0] - dx, ring[0][1] - dy
                rings.append(ring)
                ring = []
            continue
        absolute, kind = cmd.isupper(), cmd.upper()
        number = float(tokens[idx])
        idx += 1
        if kind in ("M", "L"):
            second = float(tokens[idx])
            idx += 1
            x, y = (number, second) if absolute else (x + number, y + second)
            if kind == "M":
                if ring:
                    rings.append(ring)
                ring = []
                cmd = "L" if absolute else "l"
        elif kind == "H":
            x = number if absolute else x + number
        elif kind == "V":
            y = number if absolute else y + number
        else:
            raise ValueError(f"Comando SVG fuera del formato previsto: {cmd}")
        ring.append((x + dx, y + dy))
    if ring:
        rings.append(ring)
    return [r for r in rings if len(r) >= 3]


def to_grid(code, rings):
    if code in ("GC", "TF"):
        scale, ox, oy = .157, 83.6, 61.2 - 313 * .157
    elif code in ("CE", "ML"):
        xs, ys = zip(*(p for ring in rings for p in ring))
        scale = min(8 / (max(xs) - min(xs)), 4.8 / (max(ys) - min(ys)))
        ox = (90.5 if code == "CE" else 108.5) - (min(xs) + max(xs)) * scale / 2
        oy = 82.2 - (min(ys) + max(ys)) * scale / 2
    else:
        scale, ox, oy = 1 / 3.6, 1.4 - 144 / 3.6, 1.1 - 10 / 3.6
    return [[((x*scale+ox)*SAMPLE, (y*scale+oy)*SAMPLE) for x,y in ring] for ring in rings]


def read_pixels(source):
    groups = {g.get("id")[3:]: g for g in ElementTree.parse(source).getroot()}
    best = np.full((HEIGHT, WIDTH), 0.35)
    ids = np.zeros((HEIGHT, WIDTH), dtype="uint8")
    for idx, (code, _, _) in enumerate(PROVINCES, 1):
        path = groups[code].find(SVG + "path")
        rings = to_grid(code, parse_rings(path))
        mask = Image.new("1", (WIDTH*SAMPLE, HEIGHT*SAMPLE))
        for ring in rings:
            part = Image.new("1", mask.size)
            ImageDraw.Draw(part).polygon(ring, fill=1)
            mask = ImageChops.logical_xor(mask, part)
        coverage = np.asarray(mask).reshape(HEIGHT,SAMPLE,WIDTH,SAMPLE).mean(axis=(1,3))
        better = coverage > best
        ids[better], best[better] = idx, coverage[better]
    return ids


def outline(cells):
    """Bordes expuestos en sentido horario, con anillos de huecos en sentido contrario."""
    edges = defaultdict(set)
    for x,y in cells:
        for missing, start, direction in [
            ((x,y-1), (x,y), 0), ((x+1,y), (x+1,y), 1),
            ((x,y+1), (x+1,y+1), 2), ((x-1,y), (x,y+1), 3),
        ]:
            if missing not in cells:
                edges[start].add(direction)
    paths = []
    while edges:
        pos = start = min(edges)
        direction = min(edges[start])
        vertices = [start]
        while True:
            edges[pos].remove(direction)
            if not edges[pos]:
                del edges[pos]
            dx, dy = DIRECTIONS[direction]
            pos = pos[0]+dx, pos[1]+dy
            if pos == start:
                break
            turn = next(d for d in ((direction+1)%4,direction,(direction-1)%4)
                        if d in edges[pos])
            if turn != direction:
                vertices.append(pos)
            direction = turn
        path = f"M{start[0]} {start[1]}"
        for before, after in zip(vertices, vertices[1:]):
            path += f"H{after[0]}" if before[1] == after[1] else f"V{after[1]}"
        paths.append(path + "Z")
    return "".join(paths)


def label_point(cells):
    # La mayor distancia al perímetro deja el texto dentro del territorio.
    distances = {}
    queue = deque()
    for x, y in cells:
        if any((x+dx,y+dy) not in cells for dx,dy in DIRECTIONS):
            distances[x,y] = 0
            queue.append((x,y))
    while queue:
        x, y = queue.popleft()
        for dx,dy in DIRECTIONS:
            point = x+dx, y+dy
            if point in cells and point not in distances:
                distances[point] = distances[x,y]+1
                queue.append(point)
    cx = sum(p[0] for p in cells) / len(cells)
    cy = sum(p[1] for p in cells) / len(cells)
    x, y = max(cells, key=lambda p:(distances[p],-((p[0]-cx)**2+(p[1]-cy)**2),p))
    return x+.5, y+.5


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("svg", type=Path, help="Provinces_of_Spain.svg original")
    parser.add_argument("-o","--output", type=Path, default=ROOT/"data/map.json")
    args = parser.parse_args()
    ids = read_pixels(args.svg)
    rows = []
    for idx,(code,name,seats) in enumerate(PROVINCES, 1):
        cells = {(int(x),int(y)) for y,x in zip(*np.where(ids==idx))}
        if not cells:
            raise ValueError(f"Circunscripción vacía: {name}")
        x,y = label_point(cells)
        rows.append(dict(id=f"{idx:02}",code=code,name=name,seats=seats,path=outline(cells),x=x,y=y))
    assert len(rows) == 52 and sum(p["seats"] for p in rows) == 350
    credits = dict(geometry="Emilio Gómez Fernández, Javi C. S. y Joost-Wim Boekesteijn",
                   url=SOURCE,license="CC BY-SA 4.0",licenseUrl="https://creativecommons.org/licenses/by-sa/4.0/",
                   adaptation="Pixelización y recuadros de Urna Píxel",seatsUrl=DECREE)
    data = dict(viewBox=f"0 0 {WIDTH} {HEIGHT}",provinces=rows,insets=INSETS,attribution=credits)
    args.output.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n")


if __name__ == "__main__":
    main()
