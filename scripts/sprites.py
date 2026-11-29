"""Redraw the original Urna Píxel portraits on their 36 × 39 tile grid.

Run with Python 3 from any directory. The SVGs use horizontal pixel runs,
so the application can enlarge them without raster dependencies.
"""

from collections import defaultdict
from dataclasses import dataclass
from html import escape
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "assets" / "sprites"
INK = "#202033"
SOLE = "#313342"
WHITE = "#fff5e9"
W, H = 36, 39

# Hair colours from deepest shadow to the light hitting the crown.
HAIR = {
    "ash": ("#52505a", "#797580", "#aaa5a8", "#d8cfd0"),
    "black": ("#252533", "#39333a", "#51454b", "#76616a"),
    "dark": ("#382932", "#50363a", "#714a48", "#95706a"),
    "chestnut": ("#4c3033", "#72483d", "#9c6650", "#bd8971"),
    "copper": ("#533038", "#824537", "#a95a42", "#d88c68"),
    "blond": ("#6f4b40", "#a47858", "#cc9e73", "#e7c599"),
    "silver": ("#595965", "#83838d", "#b0b0b7", "#d3d2d2"),
}
SKIN = {
    "peach": ("#ca8777", "#e9ab8c", "#ffd1ad", "#ffe2bb", "#e99e91"),
    "warm": ("#b67564", "#d79372", "#f3bd96", "#ffd1a6", "#df9485"),
    "light": ("#cb9083", "#eab39e", "#ffd6bd", "#ffe5c9", "#eba59c"),
}
# Jacket colours from shadow to seam highlight.
CLOTH = {
    "navy": ("#2f3a59", "#425577", "#637999", "#90a3bb"),
    "ink": ("#353343", "#494958", "#636172", "#898697"),
    "blue": ("#3d5271", "#57769a", "#7d9cba", "#a6c1d1"),
    "olive": ("#3c4b40", "#52664d", "#748368", "#a1ad82"),
    "berry": ("#703747", "#95485d", "#bb6476", "#df8995"),
    "purple": ("#4d3b61", "#6a4e82", "#9272a5", "#baa0c5"),
    "green": ("#334f52", "#466e6a", "#628e7c", "#98b6a2"),
    "sand": ("#685452", "#947b69", "#b69b82", "#d4bca0"),
    "cream": ("#85716c", "#aa958b", "#c9b9a3", "#eee0c8"),
    "terracotta": ("#734438", "#9d5c46", "#be7b55", "#dfa27a"),
    "rose": ("#7a405e", "#a7577d", "#cc759f", "#eaa3ba"),
}
@dataclass(frozen=True)
class Portrait:
    name: str
    hair: str
    cut: str
    skin: str
    coat: str
    outfit: str
    shirt: str
    accent: str
    beard: str = ""
    glasses: str = ""
    earring: bool = False


PEOPLE = {
    "feijoo": Portrait("Alberto Núñez Feijóo", "ash", "feijoo", "light", "navy", "suit", WHITE, "#5794ce", glasses="#454553"),
    "sanchez": Portrait("Pedro Sánchez", "black", "sanchez", "warm", "navy", "suit", WHITE, "#b95058"),
    "abascal": Portrait("Santiago Abascal", "dark", "abascal", "warm", "olive", "zip", "#7a8671", "#acb098", beard="full"),
    "colau": Portrait("Ada Colau", "chestnut", "waves", "peach", "berry", "blazer", "#f0d8c8", "#dbb8a0", earring=True),
    "montero": Portrait("Irene Montero", "chestnut", "ponytail", "light", "purple", "blazer", "#eadcdd", "#bb98af", earring=True),
    "rufian": Portrait("Gabriel Rufián", "dark", "quiff", "peach", "ink", "tee", "#4f5262", "#d7c59b", beard="stubble"),
    "nogueras": Portrait("Míriam Nogueras", "dark", "straight", "peach", "sand", "blazer", "#494448", "#bba598", earring=True),
    "matute": Portrait("Oskar Matute", "silver", "shaved", "peach", "blue", "shirt", "#a3bfd0", "#bbc9c9", beard="shortgrey"),
    "vaquero": Portrait("Maribel Vaquero", "chestnut", "fringe", "light", "navy", "blazer", "#e2d5a8", "#ceb871", earring=True),
    "gonzalez": Portrait("Miriam González Durántez", "blond", "lob", "light", "berry", "blazer", "#e5d8c1", "#e6bf90", earring=True),
    "alvise": Portrait("Alvise Pérez", "dark", "alvise", "peach", "ink", "suit", WHITE, "#8d8fa2", beard="dark"),
    "rego": Portrait("Néstor Rego", "silver", "short", "light", "navy", "blazer", "#b1c2c8", "#a8bdc6", beard="grey", glasses="#51484d"),
    "valido": Portrait("Cristina Valido", "dark", "lob", "warm", "blue", "blazer", "#e2ded1", "#c7c9af", earring=True),
    "mico": Portrait("Àgueda Micó", "chestnut", "straight", "light", "terracotta", "blazer", WHITE, "#dea67d", earring=True),
    "garcia": Portrait("José Ignacio García", "ash", "crop", "peach", "sand", "blazer", "#444952", "#aaa28d", beard="shortgrey", glasses="#363743"),
    "sanmartin": Portrait("Leticia San Martín", "copper", "braid", "light", "rose", "blazer", "#ebe0ce", "#deb093", earring=True),
}
# Bounding spans by scanline. An inset fill leaves a one-pixel stepped ink edge.
HEAD = [(13,23),(10,26),(8,28),(7,29),(6,30),(6,30),(5,31),
        (5,31),(5,31),(5,31),(5,31),(5,31),(5,31),(6,30),
        (6,30),(7,29),(7,29),(8,28),(10,26),(12,24),(14,22)]
LONG = {"waves", "ponytail", "straight", "fringe", "lob", "braid"}


class Tile:
    def __init__(self):
        self.pixels = [[None] * W for _ in range(H)]

    def rect(self, color, x, y, w=1, h=1):
        for row in range(max(0,y), min(H,y+h)):
            for col in range(max(0,x), min(W,x+w)):
                self.pixels[row][col] = color

    def rows(self, color, start, spans):
        for y, (x, end) in enumerate(spans, start):
            self.rect(color, x, y, end-x+1)

    def runs(self, color, spans):
        for x, y, width in spans:
            self.rect(color, x, y, width)

    def silhouette(self, top, spans, fill):
        self.rows(INK, top, spans)
        # A pixel has four filled neighbours when it is inside the contour.
        for i, (left, right) in enumerate(spans[1:-1],1):
            x = max(left+1, spans[i-1][0], spans[i+1][0])
            end = min(right-1, spans[i-1][1], spans[i+1][1])
            self.rect(fill, x, top+i, end-x+1)

    def svg(self, title):
        groups = defaultdict(list)
        for y, row in enumerate(self.pixels):
            x = 0
            while x < W:
                color = row[x]
                end = x + 1
                while end < W and row[end] == color:
                    end += 1
                if color:
                    width = end-x
                    groups[color].append(f"M{x} {y}h{width}v1H{x}z")
                x = end
        paths = "".join(f'<path fill="{color}" d="{"".join(runs)}"/>' for color,runs in groups.items())
        return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" shape-rendering="crispEdges" role="img"><title>{escape(title)}</title>{paths}</svg>\n'


def body(t, p):
    dark, base, light, bright = CLOTH[p.coat]
    shadow, mid, skin, _, _ = SKIN[p.skin]
    # Separate boots and stepped shoulders; short jackets taper into the boots.
    t.silhouette(29, [(10,25),(10,25),(10,25),(10,25),(10,25),(10,25),(9,25),(9,25)], SOLE)
    t.rect(None,17,33,2,4)
    t.rect(INK,16,34,1,3)
    t.rect(INK,19,34,1,3)
    t.rect("#5e6074",11,33,4,2)
    t.rect("#494c64",20,33,4,2)
    t.rect("#4b4753",10,35,4)
    t.rect("#4b4753",21,35,3)
    # The hands peek below the sleeves.
    t.silhouette(25, [(9,11),(7,12),(6,12),(5,12),(5,12),(5,12),(5,11),(6,10),(7,9)], base)
    t.silhouette(25, [(24,26),(23,28),(23,29),(23,30),(23,30),(23,30),(24,30),(25,29),(26,28)], base)
    t.rect(dark,6,29,4)
    t.rect(light,7,27,2,2)
    t.rect(skin,6,30,4,2)
    t.rect(mid,6,31,1)
    t.rect(skin,26,30,4,2)
    t.rect(mid,29,30,1,2)
    t.rect(dark,26,29,4)
    t.rect(bright,27,27,1)
    t.silhouette(22, [(14,22),(12,24),(10,26),(9,26),(9,26),(9,26),(9,26),
                      (9,26),(9,26),(9,26),(9,26),(10,25)], base)
    t.rect(dark,10,27,1,5)
    t.rect(dark,24,26,2,6)
    t.rect(light,12,26,1,4)
    t.rect(mid,15,23,7,2)
    if p.outfit in {"suit","blazer"}:
        t.rows(p.shirt,25,[(14,22),(15,21),(15,21),(16,20),(16,20),(17,19),(17,19),(18,18)])
        if p.outfit == "suit":
            t.runs("#b8bbc5",[(14,25,1),(15,26,1),(21,26,1),(20,27,1)])
            t.rect(p.accent,17,26,2,1)
            t.rect(p.accent,18,27,1,1)
            t.rect(p.accent,17,28,2,2)
        else:
            t.rect(mid,16,25,5)
            t.rect(skin,17,26,3)
            t.rect(p.accent,17,28,2)
        t.runs(light,[(12,25,2),(13,26,2),(14,27,1),(14,28,2),(15,29,1),(16,30,1),
                      (22,26,1),(21,27,1),(20,28,1)])
        t.rect(dark,14,27)
        t.rect(dark,21,28)
        t.rect(light,21,29,3)
        t.rect(bright,11,25)
        t.rect(dark,17,32,2)
    elif p.outfit in {"shirt", "zip"}:
        t.runs(light,[(12,26,4),(15,27,2),(20,27,2),(21,26,3)])
        t.runs(dark,[(12,27,2),(14,28,2),(21,28,2),(23,27,1)])
        t.rect(p.shirt,17,25,3,1)
        t.rect(p.accent,18,27,1,5)
        t.rect(dark,19,28,1,4)
        t.rect(dark,21,30,3)
        t.rect(light,12,31,2)
    else:
        t.runs(dark,[(13,25,2),(15,26,5),(20,25,2)])
        t.rect(p.shirt,12,28,11,3)
        t.rect(light,12,31,8)
        t.rect(bright,24,26)
    t.rect(dark,11,32,4)


def long_back(t,p):
    shadow,base,highlight,glint = HAIR[p.hair]
    if p.cut == "ponytail" or p.cut == "braid":
        # Low side-bound ponytail sits behind one shoulder.
        t.silhouette(12,[(5,9),(4,10),(3,10),(3,11),(2,11),(2,10),(2,10),
                          (3,10),(3,10),(3,9),(4,9),(4,8),(5,8),(5,7)],shadow)
        t.runs(base,[(4,15,2),(4,16,2),(3,17,2),(4,19,2),(5,20,2),(5,21,2),(6,24,1)])
        t.rect(highlight,4,17,1,2)
        t.rect("#775978" if p.cut=="ponytail" else "#bc8580",5,14,3)
        return
    spans = [(11,26),(8,28),(7,29),(6,30),(5,31),(5,31),(5,31),(4,31),
             (4,31),(4,32),(4,32),(4,32),(4,32),(3,32),(3,32),(4,32),
             (3,32),(3,32),(4,31),(4,31),(5,31),(5,30),(6,30),(7,29),(8,28)]
    if p.cut in {"straight","fringe"}:
        spans += [(8,28),(9,27)]
    t.silhouette(2,spans,shadow)
    t.runs(base,[(5,16,2),(4,19,2),(5,21,2),(6,23,2),(7,24,2),
                 (30,15,1),(30,17,2),(29,20,2),(29,22,2),(28,24,2)])
    if p.cut in {"waves","lob"}:
        t.runs(highlight,[(4,19,2),(5,21,1),(7,23,1),(29,22,2),(30,19,1)])


# Individual hairlines, from x=6 to 30. Values mark the last row of hair.
HAIRLINE = {
    "feijoo": [15,14,12,11,10,9,9,8,8,8,7,7,7,7,7,7,7,8,8,8,9,9,10,12,14],
    "sanchez": [15,14,12,10,9,8,8,8,9,9,8,8,7,7,7,7,7,8,8,9,9,10,11,13,15],
    "abascal": [15,14,13,12,10,9,8,8,8,8,8,8,8,7,7,7,7,7,7,7,8,9,11,13,15],
    "quiff": [15,14,13,11,11,10,9,9,9,8,8,8,8,7,7,7,7,7,8,8,9,9,10,13,15],
    "alvise": [15,14,12,11,10,10,10,10,9,9,9,8,8,8,8,8,8,9,9,9,10,11,12,14,15],
    "waves": [19,18,16,15,13,12,12,11,10,10,9,9,8,7,7,8,9,10,10,11,12,13,15,17,19],
    "ponytail": [16,15,14,12,11,11,10,10,9,9,8,8,7,7,6,6,6,6,7,8,8,9,10,12,14],
    "braid": [16,15,14,12,11,10,9,9,9,9,8,8,8,8,7,7,7,8,8,9,9,10,11,12,14],
    "straight": [21,20,17,15,14,13,12,11,10,9,8,7,7,8,9,10,11,12,13,14,15,16,18,20,21],
    "fringe": [21,19,17,15,14,11,12,12,11,11,12,12,11,11,12,11,10,11,11,12,12,14,16,18,21],
    "lob": [20,19,16,15,13,12,11,11,10,10,9,9,8,8,8,7,7,7,8,9,10,11,13,16,19],
    "short": [14,12,11,10,9,9,9,8,8,8,8,8,8,8,8,8,8,8,8,8,8,9,10,12,14],
    "crop": [15,13,12,11,10,10,10,10,10,10,10,10,9,9,10,10,9,10,10,10,10,10,11,12,15],
}


def hair(t,p):
    shade,base,high,glint = HAIR[p.hair]
    if p.cut == "shaved":
        t.runs("#b1a09a",[(7,11,1),(7,12,2),(7,13,1),(29,10,1),(29,11,2),(29,12,2),(29,13,1)])
        t.runs("#cdb1a0",[(9,8,2),(11,7,2),(14,6,4),(23,7,2),(26,8,2)])
        return
    line = HAIRLINE[p.cut]
    for i, end_y in enumerate(line):
        x = 6+i
        for y in range(2, end_y+1):
            if 2 <= y-2 < len(HEAD):
                left,right=HEAD[y-2]
                if left < x < right:
                    t.rect(shade if y>=end_y-1 or x>26 else base,x,y)
    # Crown extends beyond the face to give each haircut its own silhouette.
    crown = [(12,23),(10,26),(8,28),(7,29),(6,30)]
    top = 2
    if p.cut in {"sanchez","quiff","feijoo","alvise"}:
        crown = [(15,21),(11,25),(9,27),(8,28),(7,29),(6,30)]
        top = 1
    if p.cut in {"sanchez","quiff"}:
        crown = [(17,23),(13,25),(10,27),(8,28),(7,29),(6,30)]
    t.rows(INK,top,crown)
    for i,(left,right) in enumerate(crown[1:],1):
        before = crown[i-1]
        left = max(left+1,before[0])
        right = min(right-1,before[1])
        t.rect(base,left,top+i,right-left+1)
    t.rect(base,7,7,23)
    if p.cut == "feijoo":
        t.runs(high,[(13,3,8),(11,4,12),(10,5,9),(9,6,7),(8,7,5),(7,8,3),(8,9,1),
                     (22,5,5),(24,6,4),(27,8,2),(29,10,1),(29,12,1)])
        t.runs(glint,[(14,3,5),(11,4,5),(9,6,3),(26,6,2)])
    elif p.cut in {"sanchez","quiff","alvise","abascal"}:
        t.runs(high,[(15,3,8),(12,4,10),(10,5,7),(9,6,4),(8,8,2),
                     (23,4,2),(24,5,3),(26,7,2),(28,9,1)])
        if p.cut in {"sanchez","quiff"}:
            t.runs(glint,[(17,3,4),(13,4,4),(10,6,2)])
            if p.cut=="sanchez":
                t.rect("#7d797c",7,12,1,2)
                t.rect("#7d797c",29,12,1,2)
        if p.cut=="abascal":
            t.runs("#a0948c",[(7,12,2),(7,13,1),(28,12,2),(29,13,1)])
    elif p.cut in {"short","crop"}:
        t.runs(high,[(12,4,4),(17,3,5),(20,4,5),(22,6,3),(17,6,2),(10,6,3),(8,8,2),(27,8,2)])
        t.runs(glint,[(18,3,3),(12,5,2),(25,6,1)])
    elif p.cut == "fringe":
        t.runs(high,[(12,4,5),(17,3,6),(23,4,3),(9,6,3),(11,7,2),(13,8,2),(17,6,2),(21,7,2),(25,8,2),
                    (8,11,1),(7,13,1),(28,11,1)])
    else:
        # Long strands flow from an offset part, with distinct left/right glints.
        t.runs(high,[(14,4,4),(12,5,5),(11,6,4),(10,7,3),(9,8,3),(8,9,2),(8,10,1),
                     (20,4,4),(22,5,4),(23,6,4),(25,7,3),(26,8,2),(28,10,1)])
        t.runs(glint,[(14,4,3),(11,6,2),(23,5,2)])
        if p.cut in {"waves","lob", "straight"}:
            t.runs(high,[(7,13,1),(7,14,1),(28,13,2),(29,14,1)])
            if p.cut=="waves":
                t.rect(high,8,16,1,2)
    if p.cut == "fringe":
        t.rect(glint,14,4,3)


def beard(t,p):
    kind = p.beard
    if not kind:
        return
    shade,base,high,_=HAIR[p.hair]
    if kind == "stubble":
        t.runs("#ba907d",[(9,19,1),(10,20,1),(12,21,1),(15,22,2),(19,22,3),
                           (23,21,1),(25,20,1),(27,19,1)])
        return
    if kind in {"shortgrey","grey"}:
        shade,base,high = "#696668","#938780","#b9a89a"
    if kind == "full":
        shade,base,high = "#4b4346","#675650","#9a8c82"
    t.rows(shade,19,[(8,10),(9,12),(10,26),(12,24)])
    t.rows(base,19,[(9,10),(10,12),(12,24),(15,22)])
    t.runs(shade,[(26,19,2),(24,20,3),(12,19,3),(15,18,2),(20,18,2),(22,19,2)])
    t.runs(base,[(14,19,3),(20,19,3),(25,20,1),(17,21,3)])
    t.runs(high,[(10,20,2),(13,21,2),(21,21,2),(25,19,1)])
    t.runs(shade,[(8,17,1),(8,18,2),(27,17,2),(27,18,1)])
    if kind in {"full", "grey"}:
        t.runs(high,[(9,18,1),(13,20,1),(15,22,3),(21,20,1),(26,18,1)])
    t.rect(SKIN[p.skin][2],17,19,3)


def face(t,p):
    shade,mid,skin,highlight,blush = SKIN[p.skin]
    t.silhouette(2,HEAD,skin)
    t.runs(mid,[(7,12,2),(7,13,2),(7,14,2),(7,15,2),(8,16,2),(8,17,2),(9,18,2),
                (10,19,2),(11,20,3),(13,21,3),(15,22,7),(24,20,2),(27,18,1)])
    t.runs(highlight,[(12,11,4),(17,10,5),(20,11,4),(24,11,2)])
    t.silhouette(13,[(5,7),(4,7),(4,8),(4,8),(5,8),(6,7)],mid)
    t.silhouette(13,[(29,31),(29,32),(28,32),(28,32),(28,31),(29,30)],mid)
    t.rect(skin,5,15,2,2)
    t.rect(shade,6,16)
    t.rect(skin,29,15,2,2)
    t.rect(shade,30,16)
    hair(t,p)
    # Tiny brown brows, two-dot eyes and a single small, neutral smile.
    brow = HAIR[p.hair][0]
    t.runs(brow,[(11,12,4),(22,12,4)])
    if p.cut in {"abascal","quiff"}:
        t.rect(brow,14,13)
        t.rect(brow,22,13)
    t.rect(INK,12,14,2,3)
    t.rect(INK,23,14,2,3)
    t.rect("#68525a",13,16)
    t.rect("#68525a",24,16)
    t.rect(blush,9,17,2)
    t.rect(blush,26,17,2)
    t.rect(mid,18,16,1,2)
    t.rect(shade,19,17)
    t.rect(mid,20,17)
    t.rect("#b77470",17,20,4)
    beard(t,p)
    if p.glasses:
        frame = p.glasses
        for x in (9,21):
            t.rect(frame,x,13,7)
            t.rect(frame,x,14,1,3)
            t.rect(frame,x+6,14,1,3)
            t.rect(frame,x+1,17,5)
            t.rect("#e6dace",x+1,14,2)
        t.rect(frame,16,14,5)
        t.rect(frame,7,14,2)
        t.rect(frame,28,14,2)
    if p.earring:
        t.rect("#af8273",6,18)
        t.rect("#eace8a",6,19)
        t.rect("#eace8a",30,18)


def draw(person):
    tile = Tile()
    if person.cut in LONG:
        long_back(tile,person)
    body(tile,person)
    face(tile,person)
    return tile


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for slug,person in PEOPLE.items():
        (OUT / f"{slug}.svg").write_text(draw(person).svg(person.name),encoding="utf-8")


if __name__ == "__main__":
    main()
