"""Draw the original 640×144 Madrid twilight scene for the electoral dashboard."""
from pathlib import Path
from random import Random
from PIL import Image, ImageDraw

W, H = 640, 144
rng = Random(2911)
im = Image.new('RGB', (W, H))
d = ImageDraw.Draw(im)

def rgb(h):
    return tuple(bytes.fromhex(h.lstrip('#')))

def blend(a, b, t):
    return tuple(round(x+(y-x)*t) for x, y in zip(a, b))

def fill(v):
    return '#'+v if isinstance(v,str) and not v.startswith('#') else v

def rect(x, y, w, h, c):
    if w > 0 and h > 0:
        d.rectangle((x, y, x+w-1, y+h-1), fill=fill(c))

def poly(coords, c):
    d.polygon(coords, fill=fill(c))

def ln(coords, c, w=1):
    d.line(coords, fill=fill(c), width=w)

# A tiny ordered screen between 8-level colour bands, as on a game background.
left = rgb('251c3d')
sky = [(0,'76629f'),(30,'a48ebf'),(55,'c9a6c6'),(84,'f1c0ae'),(106,'c18b9f'),(143,'916a93')]
threshold = [0,8,2,10,12,4,14,6,3,11,1,9,15,7,13,5]
for y in range(H):
    k = next(k for k in range(1,len(sky)) if sky[k][0]>=y)
    y0,c0=sky[k-1]; y1,c1=sky[k]
    base=blend(rgb(c0),rgb(c1),(y-y0)/(y1-y0))
    for x in range(W):
        t=max(0,min(1,(x-176)/396)); t=t*t*(3-2*t)
        color=blend(left,base,t)
        offset=threshold[(x%4)+(y%4)*4]/16-.5
        im.putpixel((x,y),tuple(min(255,max(0,round((v+offset*2)/3)*3)) for v in color))

# A four-step honey-coloured disc, partly hidden in the far-plain haze.
for dy,width in enumerate([7,13,17,19,21,23,25,25,27,27,27,27,27,27,27,27,27,25,25,23,21,19,17,13,7]):
    rect(574-width//2,17+dy,width,1,'ffd6a6' if dy<14 else 'fac7a0')
for x,y,w in [(558,36,12),(578,39,13),(567,42,8)]: rect(x,y,w,1,'dab0ba')

# Pixel cumuli are built from stacked, offset light bands with flat undersides.
def cloud(x,y,scale,colors):
    outline=[(0,11),(6,11),(6,9),(11,9),(11,6),(18,6),(18,4),(21,4),(21,2),(26,2),(26,0),(34,0),(34,2),(39,2),(39,5),(44,5),(44,7),(49,7),(49,9),(55,9),(55,11),(60,11),(60,13),(0,13)]
    def shape(points,col):poly([(x+round(a*scale),y+round(b*scale)) for a,b in points],col)
    shape(outline, colors[0]);shape([(3,13),(7,10),(14,10),(16,8),(21,8),(23,10),(27,10),(27,12),(40,12),(42,10),(49,10),(51,11),(59,11),(59,13)], colors[1]);shape([(12,6),(19,6),(19,4),(22,4),(22,2),(27,2),(27,1),(33,1),(34,2),(29,2),(28,4),(23,4),(23,6),(17,6),(16,7),(12,7)],colors[2])
    rect(x+int(8*scale),y+int(15*scale),max(8,int(19*scale)),1,colors[1]);rect(x+int(36*scale),y+int(14*scale),max(3,int(12*scale)),1,colors[0])
cloud(320,26,.56,['806890','725f88','9c80a3']); cloud(393,11,.85,['b19bbd','a086b1','c9b2cc']);cloud(516,10,.48,['c7adca','b099bd','e1c1ce']);cloud(592,24,.99,['ddbdcc','c9a9be','efd1d4']);cloud(350,48,.46,['997d9b','876f94','ac8eaa'])
for x,y,v in [(34,20,'5d4b72'),(92,46,'59456f'),(173,21,'68537f'),(227,14,'756082'),(282,12,'907b9f'),(299,40,'917995'),(370,18,'ddc4d7'),(388,39,'ddc6d7'),(475,13,'ebd2d8'),(504,25,'efcfd6'),(550,9,'ecd8e0'),(619,12,'eed4d7')]:
    rect(x,y,1,1,v)
    if x in [227,370,475,619]: rect(x-1,y,3,1,v);rect(x,y-1,1,3,v)

# Low silhouette of Madrid: layered terraces, esplanade, cupolas and chimneys.
def skyline(start,end,base,low,high,shades, details):
    x=start
    while x<end:
        w=rng.randint(8,18); h=rng.randint(low,high); col=shades[rng.randrange(len(shades))]; y=base-h
        rect(x,y,w,h,col);rect(x-1,y,w+2,1,col)
        if rng.random()<.5:rect(x+2,y-2,max(2,w-5),2,col)
        if rng.random()<.3:rect(x+w-4,y-5,2,6,col)
        if details:
            for wy in range(y+4,base-1,5):
                for wx in range(x+2,x+w-1,4):
                    if rng.random()<.48:rect(wx,wy,2,2,details[rng.randrange(len(details))])
        x+=w+rng.randrange(0,3)
skyline(85,262,112,9,18,['342744','362945'],None)
skyline(245,420,94,9,19,['746385','79658b'],None)
skyline(386,640,86,10,19,['a68ba6','b194aa','ab8ea4'],None)
skyline(271,438,104,15,29,['615374','73617e'],['a48699','8f7994'])
skyline(516,640,101,15,34,['8e728c','987b94','997d94'],['c5a0a4','b694a1'])

def cupola(x,y,shade,light):
    rect(x-5,y+10,11,14,shade);rect(x-3,y+6,7,4,shade);rect(x-1,y+3,3,4,shade);rect(x,y,1,4,shade)
    rect(x-3,y+10,2,3,light);rect(x-3,y+15,1,5,light)
cupola(346,59,'776281','a38497');cupola(619,45,'9b7d95','c6a1aa')

# Ground and receding horizontal courses.
poly([(0,111),(230,109),(298,105),(362,102),(640,104),(640,144),(0,144)],'534664');rect(0,119,W,25,'534260')
for y,c in [(115,'67536f'),(121,'70596d'),(127,'5d4864'),(132,'70566d'),(139,'45354f')]:rect(0,y,W,1,c)
for i in range(170):
    y=rng.randrange(116,144);x=rng.randrange(196,640);rect(x,y,rng.randrange(2,12),1,rng.choice(['775d74','654f68','4e405b']))

# Chamber facade. Six free-standing fluted Corinthian columns, golden stone cut by violet shadow.
ink='51445f'; black='483d58'; dark='78647d'; stone='c4a4a3'; mid='ab8b91'; pale='e1c0af'; lit='f0d0b3'; bronze='706276'
def wing(x,w):
    rect(x,60,w,47,dark);rect(x+2,63,w-3,41,mid);rect(x+3,65,w-5,35,stone)
    rect(x-2,60,w+4,2,ink);rect(x-2,59,w+4,2,pale);rect(x-1,62,w+2,2,mid);rect(x+1,65,w-1,1,pale)
    rect(x+1,85,w-1,1,pale);rect(x,88,w,1,mid);rect(x,101,w,2,pale);rect(x-1,104,w+2,3,dark)
    for tx in range(x+3,x+w-3,8):
        rect(tx,58,1,2,dark);rect(tx+1,57,2,3,pale)
    for wx in range(x+6,x+w-5,13):
        for wy,wh in [(69,11),(91,8)]:
            rect(wx-1,wy-1,7,wh+2,pale);rect(wx,wy,6,wh,ink);rect(wx+1,wy+1,4,wh-2,'8d7788');rect(wx+2,wy+2,1,wh-3,'c0a2a6');rect(wx,wy+4,5,1,dark);rect(wx-2,wy+wh,9,1,mid)
        rect(wx-2,67,9,1,mid)
    for yy in [79,83,94,98]:
        for xx in range(x+3+(yy%4),x+w-2,10):rect(xx,yy,3,1,'b79a9b')
wing(372,47);wing(525,59)
# Rear block and tunnel-like shadow between column rows.
rect(412,57,117,48,ink);rect(415,60,112,44,mid);rect(418,65,106,38,dark)
for px in [421,439,457,476,494,512]: rect(px,66,7,36,'a48a92');rect(px,66,2,35,'b49a99');rect(px-1,100,9,3,'927d88')
for px in [431,465,500]:
    rect(px,80,10,22,'55485e');rect(px+1,78,8,4,'65546a');rect(px+2,79,5,19,'786276');rect(px+5,82,1,17,'ac8c92');rect(px+1,82,8,1,mid);rect(px+1,88,8,1,mid)
# Layers of foundation and forward-projecting steps.
for x,y,w,c1,c2 in [(408,104,123,pale,dark),(406,107,127,'cfad9f','9c8390'),(403,110,133,'dabbab','927b87'),(400,113,139,'d1af9e','907989'),(396,116,147,'c8a7a1','877486'),(392,119,155,'c2a19c','7e6b7e')]:rect(x,y,w,2,c1);rect(x,y+2,w,1,c2)
# Fluted shafts with profile highlights, volutes and leaf relief.
for cx in [425,443,461,479,497,515]:
    rect(cx-4,65,9,38,ink);rect(cx-3,66,7,36,stone);rect(cx-4,81,9,21,stone)
    for xx,v in [(-3,pale),(-2,'bd9e9c'),(-1,'e8c8b0'),(0,'b29798'),(1,'d8b6a8'),(2,'9c8490'),(3,mid)]:rect(cx+xx,66,1,36,v)
    rect(cx-5,62,11,3,dark);rect(cx-4,63,9,3,mid);rect(cx-5,62,5,2,lit);rect(cx+2,62,3,2,pale)
    for sx in [-5,2]:
        rect(cx+sx,62,3,3,pale);rect(cx+sx+1,63,1,1,dark)
    rect(cx-2,65,5,1,pale);rect(cx-6,102,13,2,mid);rect(cx-5,101,11,2,pale);rect(cx-6,104,13,1,ink)
# Cornice, triglyphs and low triangular pediment, hallmark of Congreso.
rect(408,54,124,8,ink);rect(409,55,122,2,lit);rect(411,57,118,3,stone)
for x in range(413,530,5):rect(x,59,2,1,dark);rect(x+1,58,1,1,pale)
rect(406,53,128,2,dark);rect(407,52,126,2,pale)
poly([(406,52),(470,29),(534,52)], ink);poly([(409,51),(470,30),(531,51)],lit);poly([(418,50),(470,34),(522,50)],dark);poly([(423,49),(470,35),(517,49)],'b59a9e');ln([(411,51),(470,31),(529,51)],'ddbbad')
# The sculpted allegories of the tympanum in small relief clusters.
for cx,cy,k in [(434,47,0),(440,46,1),(447,45,2),(454,43,1),(461,42,2),(469,39,3),(476,42,2),(483,43,1),(490,44,2),(498,45,1),(505,47,0)]:
    rect(cx,cy,2,2,pale);poly([(cx-1,cy+2),(cx+2,cy+2),(cx+3,49),(cx-2,49)],'98818d');ln([(cx,cy+2),(cx-2,cy+4),(cx-3,49)],'d6b7ac');rect(cx+2,49,4,1,pale)
rect(407,51,127,1,lit);rect(470,16,1,13,ink);rect(470,16,1,1,pale)
poly([(471,17),(475,17),(477,18),(480,17),(481,17),(481,22),(477,23),(474,22),(471,22)],'bf6a72');poly([(471,19),(475,19),(477,20),(481,19),(481,21),(477,22),(474,21),(471,21)],'f3c77c')
# Mirror bronze sleeping lions on stone plinths. Profiles face the centre of the steps.
def lion(x,y,flip):
    def pp(points,c):poly([(x+(17-a if flip else a),y+b) for a,b in points],c)
    rect(x-1,y+12,21,2,dark);rect(x,y+10,19,2,pale);rect(x+2,y+7,15,3,mid);rect(x+1,y+7,17,1,pale);rect(x+3,y+8,13,1,stone)
    pp([(0,5),(2,4),(3,2),(6,2),(7,3),(10,3),(11,2),(12,0),(15,0),(15,1),(17,2),(17,3),(15,4),(15,6),(17,6),(17,7),(11,7),(11,6),(7,6),(5,7),(0,7)],ink)
    pp([(2,5),(4,3),(6,3),(8,4),(11,4),(13,2),(14,2),(13,4),(12,5),(11,6),(6,5),(4,6),(2,6)],bronze)
    pp([(11,3),(12,1),(15,1),(15,2),(13,2)],'b29a96')
lion(385,99,False);lion(537,99,True)
# Cast shadows and leafy clumps in layered tones. Keep the staircase clear for sprites.
def tree(cx,ground,scale,cols):
    def localshape(pts,c):poly([(cx+round(a*scale),ground+round(b*scale)) for a,b in pts],c)
    localshape([(-2,0),(-2,-16),(-7,-21),(-5,-22),(-2,-19),(2,-22),(2,-1)],cols[0]);
    pts=[(-14,-17),(-17,-19),(-17,-24),(-15,-24),(-15,-28),(-12,-28),(-12,-32),(-8,-32),(-8,-35),(-4,-35),(-4,-38),(3,-38),(3,-36),(7,-36),(7,-33),(11,-33),(11,-30),(14,-30),(14,-26),(17,-26),(17,-21),(14,-21),(14,-18),(8,-18),(8,-16),(-2,-16),(-2,-15),(-10,-15),(-10,-17)]
    localshape(pts,cols[1]);localshape([(-15,-24),(-14,-28),(-10,-28),(-10,-31),(-7,-31),(-7,-34),(-3,-34),(-3,-36),(2,-36),(2,-34),(7,-34),(7,-32),(9,-32),(9,-29),(4,-29),(4,-26),(0,-26),(0,-27),(-5,-27),(-5,-24),(-9,-24),(-9,-22),(-13,-22)],cols[2]);localshape([(-8,-31),(-7,-33),(-4,-33),(-4,-35),(1,-35),(1,-34),(-3,-34),(-3,-32),(-5,-32),(-5,-31)],cols[3]);
    for a,b in [(-8,-23),(-4,-24),(4,-29),(8,-24),(3,-20),(-5,-28)]:
        rect(cx+round(a*scale),ground+round(b*scale),max(1,round(scale*2)),1,cols[2])
cols=['64516e','806a85','92798e','ad8d98']; tree(362,107,.61,cols);tree(598,107,.78,cols); tree(612,103,.50,cols)
cols=['3e364f','58465f','735b73','937587'];tree(342,114,.76,cols);tree(375,117,.52,cols);tree(586,120,.67,cols);tree(632,118,1.2,cols)
# Warm glass lamps and slender dark cast iron poles.
def lamp(x,y):
    rect(x,y,1,14,ink);rect(x-1,y+13,3,2,dark);rect(x-2,y-4,5,1,ink);rect(x-1,y-3,3,3,'f6d2a0');rect(x-2,y-3,1,3,dark);rect(x+2,y-3,1,3,dark);rect(x-1,y,3,1,dark);rect(x,y-6,1,2,ink)
lamp(361,106);lamp(570,105)
# Lower edge fades into rich ink like the sides of an arcade stage.
for x in range(364):
    amount=max(0,1-(max(0,x-168)/196));amount=amount*amount*(3-2*amount)*.96
    for y in range(H):
        if y<58 and x<190:continue
        if y<50:fade=.05
        else:fade=min(1,(y-50)/50)
        im.putpixel((x,y),blend(im.getpixel((x,y)),left,amount*fade))
for y in range(129,H):
    for x in range(W):
        fade=((y-129)/15)**2*.56
        im.putpixel((x,y),blend(im.getpixel((x,y)),rgb('30263e'),fade))

out=Path(__file__).resolve().parents[1]/'assets'/'panorama.png'
im.save(out,optimize=True)
