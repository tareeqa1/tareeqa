"""Scenes for the thumbnails. Usage: python scenes.py <scene> <out.jpg> [--draft]"""
import math, os, random, sys
import kit
from kit import *

def T(x, y, s, size, w=500, fill="#1c2733", anchor="start", extra=""):
    return f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="{size}" font-weight="{w}" fill="{fill}" text-anchor="{anchor}" {extra}>{s}</text>'

def SVG(w, h, body, bg="#fff"):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}"><rect width="{w}" height="{h}" fill="{bg}"/>{body}</svg>'

# ---------------------------------------------------------------- printed matter
def qr_art(size, n=25):
    """QR-looking pattern (random, does not scan to anything)."""
    rnd = random.Random(7); c = size / n; o = ""
    for y in range(n):
        for x in range(n):
            if (x < 8 or x > n - 9) and y < 8 or x < 8 and y > n - 9: continue
            if rnd.random() < .48: o += f'<rect x="{x*c:.1f}" y="{y*c:.1f}" width="{c+.3:.1f}" height="{c+.3:.1f}" fill="#111"/>'
    for x, y in ((0, 0), (n - 7, 0), (0, n - 7)):
        o += f'<rect x="{(x+.5)*c}" y="{(y+.5)*c}" width="{6*c}" height="{6*c}" fill="none" stroke="#111" stroke-width="{c}"/><rect x="{(x+2)*c}" y="{(y+2)*c}" width="{3*c}" height="{3*c}" fill="#111"/>'
    return o

def bill_svg(head="ELECTRICITY BILL", accent="#1b6b4a", sub="", total="5,016", gas=False, qr=False):
    b = f'<rect width="1000" height="150" fill="{accent}"/>' + T(60, 80 if sub else 98, head, 58, 800, "#fff") + T(60, 126, sub, 30, 600, "#ffffffcc") + T(940, 92, "SAMPLE", 30, 700, "#ffffffbb", "end")
    for i, (a, v) in enumerate((("Reference No", "04 1234 5678900"), ("Billing month", "DEC 2026"), ("Due date", "28 DEC 2026"), ("Units used", "312" if total == "14,820" else "186"))):
        y = 215 + i * 56; b += T(60, y, a, 28, 500, "#55606c") + T(420, y, v, 30, 700)
    b += '<rect x="720" y="185" width="220" height="200" rx="10" fill="#eef2ee" stroke="#b9c4bd"/>' + T(830, 240, "METER", 26, 700, "#55606c", "middle") + T(830, 310, "04721", 50, 800, "#1c2733", "middle")
    b += f'<rect x="60" y="430" width="880" height="54" fill="{accent}" opacity=".14"/>' + T(80, 467, "Description", 27, 700) + T(920, 467, "Amount (Rs)", 27, 700, anchor="end")
    rows = (("Gas charges", "1,620"), ("Fixed charges", "600"), ("Meter rent", "40"), ("GST", "407"), ("Arrears", "0"), ("Adjustment", "0")) if gas else \
        (("Energy charges", "3,948"), ("Fixed charges", "0"), ("Fuel adjustment", "214"), ("Electricity duty", "61"), ("GST", "758"), ("TV fee", "35"))
    if total == "14,820": rows = (("Energy charges", "11,640"), ("Fixed charges", "0"), ("Fuel adjustment", "905"), ("Electricity duty", "168"), ("GST", "2,072"), ("TV fee", "35"))
    for i, (a, v) in enumerate(rows):
        y = 530 + i * 54; b += T(80, y, a, 27) + T(920, y, v, 27, 600, anchor="end") + f'<path d="M60 {y+18}h880" stroke="#d5dbe0" stroke-width="2"/>'
    b += f'<rect x="60" y="870" width="880" height="96" fill="{accent}"/>' + T(85, 932, "PAYABLE BY DUE DATE", 34, 800, "#fff") + T(915, 934, f"Rs {total}", 46, 800, "#fff", "end")
    for i, v in enumerate((60, 95, 120, 150, 170, 140, 110, 90, 80, 75, 88, 100)): b += f'<rect x="{80+i*46}" y="{1210-v}" width="30" height="{v}" fill="{accent}" opacity=".65"/>'
    b += T(80, 1020, "Units, last 12 months", 25, 600, "#55606c")
    x = 680
    for i in range(46):
        w = (2, 5, 3, 7, 2, 4)[(i * 7 + i // 3) % 6]; b += f'<rect x="{x}" y="1050" width="{w}" height="140" fill="#111"/>'; x += w + 2.4
    if qr: b += f'<g transform="translate(672 1000)"><rect width="250" height="250" fill="#fbfaf5"/>{qr_art(250)}</g>'
    b += '<path d="M0 1265h1000" stroke="#8a939c" stroke-width="3" stroke-dasharray="14 10"/>' + T(60, 1330, "Bank copy", 30, 700) + T(940, 1330, f"Rs {total}", 34, 800, anchor="end") + T(60, 1380, "Reference No 04 1234 5678900", 26)
    return SVG(1000, 1414, b, "#fbfaf5")

def passport_art(col):
    star = "".join(f"{500+math.cos(math.radians(-90+36*i))*(46 if i%2==0 else 19)+62:.1f},{560+math.sin(math.radians(-90+36*i))*(46 if i%2==0 else 19)-55:.1f} " for i in range(10))
    return (T(500, 235, "PASSPORT", 92, 700, col, "middle", 'letter-spacing="10"')
        + f'<circle cx="500" cy="560" r="185" fill="none" stroke="{col}" stroke-width="9"/><circle cx="500" cy="560" r="163" fill="none" stroke="{col}" stroke-width="4"/>'
        + f'<path d="M548 460a112 112 0 1 0 52 150a92 92 0 1 1-52-150z" fill="{col}"/><polygon points="{star}" fill="{col}"/>'
        + f'<rect x="435" y="1000" width="130" height="84" rx="12" fill="none" stroke="{col}" stroke-width="8"/><circle cx="500" cy="1042" r="22" fill="none" stroke="{col}" stroke-width="8"/><path d="M435 1042h42M523 1042h42" stroke="{col}" stroke-width="8"/>')

def boarding_svg():
    b = '<rect width="1600" height="120" fill="#0f5a3c"/>' + T(50, 80, "BOARDING PASS", 52, 800, "#fff") + T(1560, 80, "SAMPLE", 34, 700, "#ffffffaa", "end")
    b += T(60, 210, "FROM", 28, 600, "#6a7580") + T(60, 320, "LHE", 120, 800) + T(60, 370, "Lahore", 32) + T(620, 210, "TO", 28, 600, "#6a7580") + T(620, 320, "DXB", 120, 800) + T(620, 370, "Dubai", 32)
    b += '<path d="M360 285h200M530 262l34 23-34 23" stroke="#0f5a3c" stroke-width="8" fill="none"/>'
    for i, (a, v) in enumerate((("GATE", "12"), ("SEAT", "14A"), ("BOARDING", "09:40"), ("DATE", "28 DEC"))): b += T(60 + i*260, 460, a, 28, 600, "#6a7580") + T(60 + i*260, 525, v, 54, 800)
    b += '<path d="M1150 130v500" stroke="#9aa4ad" stroke-width="4" stroke-dasharray="12 12"/>' + T(1200, 210, "LHE - DXB", 48, 800); x = 1200
    for i in range(70):
        w = (2, 5, 3, 6, 2)[(i * 5 + i // 4) % 5]; b += f'<rect x="{x}" y="270" width="{w}" height="260" fill="#111"/>'; x += w + 1.6
    return SVG(1600, 620, b, "#fdfdfb")

def ui_svg(title, rows, button="", accent="#16845B", icon="", w=1080, h=2320, sub=""):
    """Generic phone app screen. rows: (label, value) pairs; icon: svg drawn in a 200x200 box."""
    b = T(80, 84, "9:41", 40, 700) + f'<rect y="130" width="1080" height="250" fill="{accent}"/>' + T(80, 280, title, 72, 800, "#fff") + T(80, 342, sub, 38, 500, "#ffffffcc")
    y = 440
    if icon: b += f'<g transform="translate(290 {y}) scale(2.5)">{icon}</g>'; y += 560
    for a, v in rows:
        b += f'<rect x="60" y="{y}" width="960" height="150" rx="30" fill="#eef2f4"/>' + T(105, y + 94, a, 48, 600, "#3c4a57") + T(975, y + 96, v, 52, 800, "#1c2733", "end"); y += 178
    if button: b += f'<rect x="60" y="{y+20}" width="960" height="160" rx="80" fill="{accent}"/>' + T(540, y + 120, button, 60, 800, "#fff", "middle")
    return SVG(1080, 2320, b + '<rect x="380" y="2270" width="320" height="12" rx="6" fill="#1c2733"/>')

def web_svg(title, fields, button, accent="#16845B", side=""):
    """Generic web form for the laptop screen (1600x1000)."""
    b = '<rect width="1600" height="70" fill="#dfe4e8"/>' + "".join(f'<circle cx="{40+i*38}" cy="35" r="12" fill="{c}"/>' for i, c in enumerate(("#ee6a5f", "#f5bd4f", "#61c454")))
    b += f'<rect x="180" y="14" width="1000" height="42" rx="21" fill="#fff"/><rect y="70" width="1600" height="150" fill="{accent}"/>' + T(80, 165, title, 66, 800, "#fff")
    y = 290
    for a, v in fields:
        b += T(80, y, a, 34, 600, "#55606c") + f'<rect x="80" y="{y+18}" width="800" height="84" rx="14" fill="#fff" stroke="#b9c4cc" stroke-width="3"/>' + T(110, y + 74, v, 40, 600); y += 150
    b += f'<rect x="80" y="{y-10}" width="420" height="92" rx="46" fill="{accent}"/>' + T(290, y + 50, button, 42, 800, "#fff", "middle")
    return SVG(1600, 1000, b + f'<g transform="translate(980 280) scale(2.6)">{side}</g>', "#f7f9fa")

CHECK = '<circle cx="100" cy="100" r="82" fill="#16845B"/><path d="M62 102l28 28 50-56" stroke="#fff" stroke-width="18" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
BOLT = '<circle cx="100" cy="100" r="88" fill="#fff3d6"/><path d="M114 28L58 114h36l-10 58 58-88h-38z" fill="#f0a418"/>'
CARD = '<rect x="10" y="40" width="180" height="120" rx="14" fill="#fff" stroke="#16845B" stroke-width="7"/><circle cx="58" cy="88" r="17" fill="#9fb0c3"/><path d="M30 134c5-30 51-30 56 0z" fill="#9fb0c3"/><path d="M106 80h64M106 102h50M106 124h60" stroke="#c3ced8" stroke-width="9"/>'
DOC = '<path d="M40 14h84l38 38v134H40z" fill="#fff" stroke="#16845B" stroke-width="7"/><path d="M62 78h78M62 102h78M62 126h50" stroke="#c3ced8" stroke-width="9"/>'
CAR = '<path d="M16 122l20-10 22-38h74l28 36 24 8v28H16z" fill="#1f63b5"/><path d="M66 82h28v26H50zM102 82h26l18 26h-44z" fill="#dcebfa"/><circle cx="56" cy="146" r="18" fill="#1c2733"/><circle cx="146" cy="146" r="18" fill="#1c2733"/>'
SEND = '<circle cx="100" cy="100" r="88" fill="#e2f3ea"/><path d="M50 100l104-46-34 100-24-38z" fill="#16845B"/>'
FACE = '<rect x="30" y="14" width="140" height="172" rx="12" fill="#dfe6ec"/><circle cx="100" cy="80" r="32" fill="#9fb0c3"/><path d="M46 186c4-74 104-74 108 0z" fill="#9fb0c3"/>'
LOCK = '<rect x="40" y="88" width="120" height="90" rx="14" fill="#16845B"/><path d="M64 88V62a36 36 0 0 1 72 0v26" stroke="#16845B" stroke-width="14" fill="none"/><circle cx="100" cy="130" r="13" fill="#fff"/>'

def sms_svg(num="668", ask="CNIC number (13 digits)", head="SIMs on your CNIC", rows=(("Network 1", 1), ("Network 2", 2), ("Network 3", 0), ("Network 4", 1), ("Network 5", 0)), total=("Total", 4)):
    b = '<rect width="1080" height="300" fill="#e6f3ec"/>' + T(80, 84, "9:41", 40, 700) + '<circle cx="190" cy="215" r="58" fill="#16845B"/>' + T(190, 236, "#", 60, 800, "#fff", "middle") + T(280, 238, num, 70, 800)
    b += '<rect x="200" y="360" width="820" height="150" rx="60" fill="#16845B"/>' + T(610, 455, ask, 52, 700, "#fff", "middle")
    b += f'<rect x="60" y="570" width="900" height="{300+len(rows)*92}" rx="60" fill="#e6eaee"/>' + T(120, 675, head, 60, 800); y = 780
    for a, v in rows: b += T(120, y, a, 52, 500) + T(890, y, v, 54, 800, anchor="end"); y += 92
    b += T(120, y + 26, total[0], 58, 800) + T(890, y + 26, total[1], 62, 800, "#16845B", "end")
    b += '<rect x="60" y="2060" width="820" height="120" rx="60" fill="#eef1f3"/>' + T(120, 2134, "Message", 44, 500, "#8a949e") + '<circle cx="960" cy="2120" r="60" fill="#16845B"/><path d="M932 2092l62 28-62 28 10-28z" fill="#fff"/><rect x="380" y="2270" width="320" height="12" rx="6" fill="#1c2733"/>'
    return SVG(1080, 2320, b)

def cert_svg(title, lines, accent="#1b5e44", seal=True, photo=False):
    b = f'<rect x="36" y="36" width="928" height="1342" fill="none" stroke="{accent}" stroke-width="10"/><rect x="56" y="56" width="888" height="1302" fill="none" stroke="{accent}" stroke-width="3"/>'
    size = min(70, int(1240 / max(len(title), 1)))
    b += f'<circle cx="500" cy="170" r="62" fill="none" stroke="{accent}" stroke-width="8"/>' + T(500, 192, "★", 62, 700, accent, "middle") + T(500, 325, title, size, 800, accent, "middle") + T(500, 378, "SAMPLE", 30, 700, "#98a2ab", "middle", 'letter-spacing="8"')
    y = 480
    for a, v in lines:
        b += T(110, y, a, 32, 500, "#66717c") + T(430, y, v, 36, 700) + f'<path d="M420 {y+16}h{250 if photo and y < 720 else 470}" stroke="#c6ced4" stroke-width="2"/>'; y += 84
    if photo: b += f'<g transform="translate(700 440) scale(1)">{FACE}</g>'
    for i, wd in enumerate((780, 760, 780, 520)): b += f'<rect x="110" y="{y+10+i*36}" width="{wd}" height="11" rx="5" fill="#d3d9dd"/>'
    b += '<path d="M640 1220c30-60 50-60 46-14s30 10 50-16 30 40 70-10 40 20 70 4" stroke="#1a3a8c" stroke-width="6" fill="none"/><path d="M620 1250h280" stroke="#8a949e" stroke-width="3"/>' + T(760, 1290, "Signature", 28, 500, "#66717c", "middle")
    if seal: b += f'<g transform="rotate(-14 250 1190)" fill="none" stroke="#2d4fa8" opacity=".8"><circle cx="250" cy="1190" r="105" stroke-width="8"/><circle cx="250" cy="1190" r="74" stroke-width="4"/></g><g transform="rotate(-14 250 1190)" opacity=".8">' + T(250, 1204, "VERIFIED", 32, 800, "#2d4fa8", "middle") + '</g>'
    return SVG(1000, 1414, b, "#fbf9f1")

def card_svg(title="IDENTITY CARD", c1="#d9efe2", c2="#16845B", rows=(("Name", "SAMPLE NAME"), ("Card number", "00000-0000000-0"), ("Date of birth", "01.01.1990"), ("Expiry", "31.12.2036"))):
    b = f'<defs><linearGradient id="g" x2="1" y2="1"><stop stop-color="#fff"/><stop offset="1" stop-color="{c1}"/></linearGradient></defs><rect width="1000" height="631" fill="url(#g)"/>'
    b += "".join(f'<path d="M0 {150+i*26}c250 -90 420 120 1000 -30" stroke="{c2}" stroke-opacity=".10" stroke-width="3" fill="none"/>' for i in range(18))
    b += f'<rect width="1000" height="120" fill="{c2}"/>' + T(40, 80, title, 54, 800, "#fff") + T(960, 76, "SAMPLE", 30, 700, "#ffffffbb", "end") + f'<g transform="translate(20 165) scale(1.35 1.45)">{FACE}</g>'
    for i, (a, v) in enumerate(rows): b += T(310, 195 + i*104, a, 26, 500, "#5b6873") + T(310, 238 + i*104, v, 40, 700)
    b += '<rect x="800" y="250" width="140" height="110" rx="18" fill="#d9b25a"/><path d="M800 290h50M800 325h50M890 290h50M890 325h50M850 250v110M890 250v110" stroke="#8c6a22" stroke-width="4"/>'
    return SVG(1000, 631, b)

def sim_svg():
    b = '<rect x="250" y="330" width="500" height="430" rx="70" fill="#d9b25a"/>'
    b += '<path d="M250 470h170M250 620h170M580 470h170M580 620h170M420 330v430M580 330v430M420 545h160" stroke="#8c6a22" stroke-width="12"/>'
    return b

# ---------------------------------------------------------------- props
def passport(loc, rot, color="#0d3a27"):
    e = empty(loc, rot); cover = printed("cover", SVG(1000, 1420, passport_art("#d8b265"), color), 1400, .55, foil=SVG(1000, 1420, passport_art("#fff"), "#000"), bump=.35)
    edge = mat("coveredge", (.006, .035, .02), .6); page = mat("pages", (.78, .75, .66), .85, bump=.6, bump_scale=90)
    slab(.88, 1.25, .008, .035, edge, .002, parent=e)
    slab(.86, 1.23, .045, .03, page, .001, loc=(.004, 0, .008), parent=e)
    slab(.88, 1.25, .009, .035, cover, .003, loc=(0, 0, .053), parent=e, side=edge)
    return e

def phone(loc, rot, svg):
    e = empty(loc, rot); W, H = .74, 1.56
    slab(W, H, .078, .10, mat("frame", (.09, .10, .12), .28, 1), .022, parent=e)
    slab(W-.018, H-.018, .004, .092, mat("bezel", (.002, .002, .003), .05, coat=1), .002, loc=(0, 0, .0765), parent=e)
    sc = printed("screen", svg, 1500, .06, emit=.6, coat=1)
    slab(W-.055, H-.055, .0012, .075, sc, 0, loc=(0, 0, .0803), parent=e)
    slab(.075, .075, .0006, .0374, mat("cam", (.002, .002, .002), .05), 0, loc=(0, H/2-.075, .0815), parent=e)
    m = mat("btn", (.09, .10, .12), .3, 1); slab(.012, .16, .03, .005, m, .003, loc=(W/2+.002, .25, .024), parent=e)
    return e

def calculator(loc, rot, shows="5,016"):
    e = empty(loc, rot); W, H = .95, 1.5; keys = "C ± % ÷ 7 8 9 × 4 5 6 − 1 2 3 + 0 00 . =".split()
    body = mat("calc", (.025, .028, .034), .42, bump=.15, bump_scale=160)
    slab(W, H, .10, .07, body, .025, parent=e)
    lcd = '<rect width="800" height="250" fill="#a9b8a4"/>' + T(770, 195, shows, 190, 600, "#1d251d", "end")
    slab(.79, .27, .004, .02, printed("lcd", SVG(800, 270, lcd, "#a9b8a4"), 900, .12, coat=1), .001, loc=(0, .52, .099), parent=e)
    for i, k in enumerate(keys):
        c, r = i % 4, i // 4; op = c == 3
        bg = "#c65a1c" if k == "=" else "#4b535d" if op or r == 0 else "#d9dbd8"; fg = "#fff" if op or r == 0 else "#20262c"
        slab(.165, .135, .055, .03, printed("k" + k, SVG(165, 135, T(82, 96, k, 82, 600, fg, "middle"), bg), 260, .4), .014, loc=(-.3 + c*.2, .22 - r*.195, .085), parent=e)
    return e

def suitcase(loc, rot, color=(.012, .045, .09)):
    e = empty(loc, rot); m = mat("case", color, .35, coat=.4, bump=.2, bump_scale=60)
    slab(3.4, 4.6, 1.9, .4, m, .28, rot=(90, 0, 0), loc=(0, 0, 2.3), parent=e)
    for i in range(9): slab(.14, 4.0, .08, .06, m, .035, rot=(90, 0, 0), loc=(-1.28 + i*.32, -1.88, 2.3), parent=e)
    return e

def simcard(loc, rot, col="#f3f3f0"):
    return slab(.15, .25, .0076, .012, printed("sim", SVG(1000, 1667, f'<g transform="translate(0 250)">{sim_svg()}</g>', col), 500, .35), .001, loc, rot, notch=.035)


def paper(svg, loc=(0, 0, 0), rot=0, curl=1, size=(2.1, 2.97), rough=.75):
    f = lambda x, y: .006 + curl * (.045*abs(y - .1)**1.6 + .035*max(0, x-.3)**2 + .02*max(0, -x-.5))
    return sheet(*size, printed("paper", svg, 2200, rough), f, loc=loc, rot=(0, 0, rot))

def idcard(loc, rot, svg=None):
    return slab(.856, .54, .009, .032, printed("card", svg or card_svg(), 1400, .28, coat=.6), .002, loc, rot)

def bankcard(loc, rot, c="#143c6b"):
    b = '<rect x="80" y="190" width="150" height="115" rx="18" fill="#d9b25a"/>' + T(80, 100, "BANK CARD", 50, 800, "#fff") + T(80, 430, "0000 0000 0000 0000", 66, 600, "#fff") + T(80, 550, "SAMPLE NAME", 40, 600, "#ffffffcc") + '<circle cx="820" cy="530" r="56" fill="#fff" opacity=".45"/><circle cx="885" cy="530" r="56" fill="#fff" opacity=".3"/>'
    return idcard(loc, rot, SVG(1000, 631, b, c))

def laptop(loc, rot, svg, tilt=74):
    e = empty(loc, rot); al = mat("alu", (.55, .56, .58), .32, 1, bump=.05, bump_scale=300)
    slab(3.1, 2.15, .10, .12, al, .02, parent=e); k = mat("key", (.018, .02, .023), .5)
    slab(2.75, 1.0, .002, .04, mat("well", (.05, .05, .055), .6), 0, loc=(0, .42, .1), parent=e)
    for r in range(5):
        for c in range(14): slab(.165, .165, .012, .02, k, .004, loc=(-1.254 + c*.193, .81 - r*.193, .1005), parent=e)
    slab(1.05, .66, .002, .03, mat("pad", (.48, .49, .51), .25, 1), 0, loc=(0, -.55, .1), parent=e)
    lid = empty((0, 1.06, .1), (tilt, 0, 0)); lid.parent = e
    slab(3.1, 2.05, .05, .12, al, .015, loc=(0, 1.03, -.05), parent=lid)
    slab(3.05, 2.0, .003, .10, mat("lb", (.003, .003, .004), .12), 0, loc=(0, 1.03, .0005), parent=lid)
    slab(2.88, 1.80, .001, .03, printed("web", svg, 2000, .25, emit=.8), 0, loc=(0, 1.04, .0045), parent=lid)
    return e

def upright(fn, loc, turn=0, lean=72, *a):
    """Stand a flat prop (phone, passport...) up, leaning back. Its lower edge rests on the table."""
    p = empty(loc, (0, 0, turn)); q = empty((0, 0, 0), (lean, 0, 0)); q.parent = p
    o = fn(*a) if a else fn(); o.parent = q; return p

def glassmat(tint=(1, 1, 1), rough=.0):
    m = mat("glass", tint, rough, trans=1); m.node_tree.nodes["Principled BSDF"].inputs["IOR"].default_value = 1.45; return m

def bulb(loc, rot, glow=6):
    e = empty(loc, rot); r = [(0, 1.0)]
    r += [(.30*math.sin(math.radians(a)), .70 + .30*math.cos(math.radians(a))) for a in range(6, 116, 6)] + [(.225, .5), (.165, .38), (.135, .28), (.13, .22)]
    g = lathe(r, glassmat(), parent=e); s = g.modifiers.new("s", "SOLIDIFY"); s.thickness = .008; g.visible_shadow = False
    th = [(0, -.02), (.05, -.01), (.09, .02)]
    for i in range(9): th += [(.128 if i % 2 else .115, .03 + i*.024)]
    lathe(th + [(.137, .235), (.135, .25), (0, .25)], mat("brass", (.7, .6, .42), .28, 1), parent=e)
    lathe([(0, .25), (.03, .25), (.02, .5), (0, .52)], glassmat(), parent=e)
    f = bpy.data.materials.new("fil"); f.use_nodes = True; b = f.node_tree.nodes["Principled BSDF"]
    b.inputs["Emission Color"].default_value = (1, .55, .18, 1); b.inputs["Emission Strength"].default_value = glow * 4
    for i in range(6):
        a = i * math.pi / 3; lathe([(0, 0), (.006, 0), (.006, .38), (0, .38)], f, loc=(.10*math.cos(a), .10*math.sin(a), .46), seg=10, parent=e)
    if glow:
        ld = bpy.data.lights.new("bl", "POINT"); ld.energy = glow * 2.2; ld.color = (1, .62, .3); ld.shadow_soft_size = .15
        o = bpy.data.objects.new("bl", ld); bpy.context.collection.objects.link(o); o.parent = e; o.location = (0, 0, .66)
    return e

def meter(loc, rot, gas=False):
    e = empty(loc, rot); b = T(500, 130, "GAS METER" if gas else "ELECTRICITY METER", 52, 800, "#2a333b", "middle") + '<rect x="190" y="210" width="620" height="190" rx="18" fill="#15191d"/>'
    for i, d in enumerate("004721"): b += f'<rect x="{214+i*96}" y="232" width="84" height="146" rx="8" fill="{"#a8231c" if i == 5 else "#2b3137"}"/>' + T(256 + i*96, 345, d, 112, 700, "#fff", "middle")
    b += T(500, 470, "m³" if gas else "kWh", 56, 700, "#2a333b", "middle")
    b += '<rect x="190" y="520" width="620" height="60" rx="8" fill="#c9ced2"/><rect x="440" y="520" width="70" height="60" fill="#a8231c"/>' if not gas else '<circle cx="500" cy="610" r="110" fill="#fff" stroke="#2a333b" stroke-width="8"/><path d="M500 610l60-70" stroke="#a8231c" stroke-width="12"/>'
    b += T(500, 800, "230 V   50 Hz   10(60) A" if not gas else "Q max 6 m³/h", 38, 600, "#5b6670", "middle") + "".join(f'<rect x="{330+i*6.6}" y="850" width="{(2,4,3,5)[i%4]}" height="90" fill="#222"/>' for i in range(52))
    slab(1.5, 1.9, .55, .16, mat("mbody", (.60, .62, .62), .45, bump=.1, bump_scale=80), .06, parent=e)
    slab(1.28, 1.28, .012, .05, printed("face", SVG(1000, 1000, b, "#eef0ee"), 1500, .5), .002, loc=(0, .18, .55), parent=e)
    g = slab(1.36, 1.36, .10, .09, glassmat(rough=.02), .03, loc=(0, .18, .60), parent=e); g.visible_shadow = False
    sc = mat("screw", (.6, .6, .6), .3, 1)
    for x in (-.6, .6): lathe([(0, .03), (.05, .025), (.055, 0), (0, 0)], sc, loc=(x, -.78, .55), parent=e)
    return e

def wall(color=(.50, .47, .42)): slab(20, 14, .3, .05, mat("wall", color, .9, bump=.5, bump_scale=9), 0, loc=(0, 0, 0), rot=(0, 0, 0))

def burner(loc=(0, 0, 0)):
    e = empty(loc); iron = mat("iron", (.02, .02, .022), .55, .3, bump=.3, bump_scale=120); al = mat("al", (.45, .45, .46), .35, 1)
    lathe([(0, 0), (.95, 0), (1.0, .03), (.93, .05), (.6, .02), (0, .02)], al, parent=e)
    lathe([(0, .02), (.44, .02), (.44, .2), (.48, .24), (.48, .27), (.40, .32), (0, .34)], iron, parent=e)
    for i in range(4):
        a = 45 + i*90; c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        slab(.75, .07, .09, .02, iron, .015, loc=(.88*c, .88*s, .52), rot=(0, 0, a), parent=e); slab(.09, .07, .55, .02, iron, .015, loc=(1.24*c, 1.24*s, 0), rot=(0, 0, a), parent=e)
    f = bpy.data.materials.new("flame"); f.use_nodes = True; n, l = f.node_tree.nodes, f.node_tree.links; n.clear()
    out, mx, tr, em = (n.new("ShaderNode" + x) for x in ("OutputMaterial", "MixShader", "BsdfTransparent", "Emission"))
    c = n.new("ShaderNodeTexCoord"); sp = n.new("ShaderNodeSeparateXYZ"); rp = n.new("ShaderNodeValToRGB"); al2 = n.new("ShaderNodeValToRGB")
    l.new(c.outputs["Generated"], sp.inputs[0]); l.new(sp.outputs[2], rp.inputs[0]); l.new(sp.outputs[2], al2.inputs[0])
    rp.color_ramp.elements[0].color = (.25, .65, 1, 1); rp.color_ramp.elements[1].color = (.03, .10, 1, 1)
    q = al2.color_ramp.elements; q[0].color = (.75,)*3 + (1,); q[1].color = (.02,)*3 + (1,); em.inputs[1].default_value = 5
    l.new(rp.outputs[0], em.inputs[0]); l.new(al2.outputs[0], mx.inputs[0]); l.new(tr.outputs[0], mx.inputs[1]); l.new(em.outputs[0], mx.inputs[2]); l.new(mx.outputs[0], out.inputs[0])
    for i in range(34):
        a = i * 360 / 34; z = random.uniform(.32, .42); rad = math.radians(a)
        lathe([(0, 0), (.022, .02), (.034, .09), (.026, .2), (.010, z-.05), (0, z)], f, loc=(.46*math.cos(rad), .46*math.sin(rad), .2), rot=(0, 38, a), seg=16, parent=e)
    ld = bpy.data.lights.new("fl", "POINT"); ld.energy = 14; ld.color = (.2, .45, 1); ld.shadow_soft_size = .4
    o = bpy.data.objects.new("fl", ld); bpy.context.collection.objects.link(o); o.location = (loc[0], loc[1], loc[2]+.6)
    return e

def torus(R, r, material, loc, rot, parent=None):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=96, minor_segments=24); t = bpy.context.object
    t.data.materials.append(material); [setattr(p, "use_smooth", True) for p in t.data.polygons]
    if parent: t.parent = parent
    t.location = loc; t.rotation_euler = [math.radians(x) for x in rot]; return t

def magnifier(loc, rot):
    e = empty(loc, rot); s = mat("rim", (.75, .75, .77), .18, 1)
    torus(.5, .035, s, (0, 0, 0), (0, 0, 0), e)
    R = 5.0; pr = [(.49*i/14, math.sqrt(R*R - (.49*i/14)**2) - math.sqrt(R*R - .49**2) + .006) for i in range(15)]
    g = lathe(pr + [(r, -z) for r, z in reversed(pr)], glassmat(), parent=e); g.visible_shadow = False
    lathe([(0, 0), (.035, 0), (.04, .16), (.06, .2), (.065, .85), (.05, .93), (0, .95)], mat("handle", (.03, .012, .006), .3, coat=1), loc=(0, -.52, 0), rot=(90, 0, 0), parent=e)
    return e

def rings(loc):
    g = mat("gold", (.90, .62, .25), .12, 1); torus(.17, .026, g, (loc[0], loc[1], loc[2]+.026), (0, 0, 0)); torus(.19, .03, g, (loc[0]+.20, loc[1]+.05, loc[2]+.085), (0, -22, 20))

def block(ch, loc, rot, c, s=.36):
    m = printed("blk", SVG(200, 200, f'<rect x="14" y="14" width="172" height="172" rx="18" fill="none" stroke="{c}" stroke-width="12"/>' + T(100, 146, ch, 130, 800, c, "middle"), "#ecd2a4"), 500, .5)
    e = empty(loc, (0, 0, rot))
    slab(s, s, s, .02, mat("blkside", (.72, .52, .30), .55), .018, parent=e)
    slab(s*.94, s*.94, .002, .01, m, 0, loc=(0, 0, s), parent=e)
    slab(s*.94, s*.94, .002, .01, m, 0, loc=(0, -s/2, s/2), rot=(90, 0, 0), parent=e); slab(s*.94, s*.94, .002, .01, m, 0, loc=(s/2, 0, s/2), rot=(90, 0, 90), parent=e)
    return e

def prism(pts, width, material, bevel=.03, parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    """Extrude an (x, z) profile along y, centred."""
    bm = bmesh.new(); f = bm.faces.new([bm.verts.new((x, -width/2, z)) for x, z in pts]); g = bmesh.ops.extrude_face_region(bm, geom=[f])
    bmesh.ops.translate(bm, vec=(0, width, 0), verts=[v for v in g["geom"] if isinstance(v, bmesh.types.BMVert)]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bevel: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=4, profile=.5, affect="EDGES")
    o = kit._obj("prism", bm, material); m = o.modifiers.new("n", "WEIGHTED_NORMAL")
    if parent: o.parent = parent
    return kit._place(o, loc, rot)

def car(loc, rot, color=(.55, .02, .02)):
    """Small die-cast style model car, about 15 cm long."""
    e = empty(loc, rot); p = mat("paint", color, .25, coat=1, metal=.2); gl = mat("win", (.01, .012, .016), .05, coat=1); ch = mat("ch", (.8, .8, .8), .15, 1); ty = mat("tyre", (.015, .015, .016), .75)
    prism([(-.78, .13), (.78, .13), (.80, .30), (.74, .38), (.36, .44), (-.52, .45), (-.76, .42), (-.80, .28)], .66, p, .045, e)
    prism([(-.60, .42), (.40, .42), (.12, .66), (-.38, .67)], .57, gl, .035, e)
    prism([(-.40, .645), (.13, .64), (.09, .675), (-.36, .685)], .53, p, .014, e)
    for x in (-.14,): prism([(x-.018, .42), (x+.018, .42), (x+.018, .66), (x-.018, .66)], .585, p, .004, e)
    for x in (-.47, .47):
        for y in (-.30, .30):
            s = 90 if y < 0 else -90
            lathe([(0, .055), (.075, .055), (.085, .045), (.09, .05), (.13, .05), (.145, .035), (.145, -.06), (0, -.06)], [ty], loc=(x, y, .145), rot=(s, 0, 0), parent=e)
            lathe([(0, .062), (.03, .062), (.078, .052), (.082, .04), (0, .04)], ch, loc=(x, y, .145), rot=(s, 0, 0), parent=e)
    li = mat("lamp", (.9, .9, .85), .08, coat=1); rd = mat("tail", (.5, .01, .01), .1, coat=1)
    for y in (-.23, .23): slab(.12, .07, .02, .03, li, .008, loc=(.775, y, .325), rot=(90, 0, 90), parent=e); slab(.13, .06, .02, .02, rd, .008, loc=(-.785, y, .34), rot=(90, 0, -90), parent=e)
    slab(.24, .055, .012, .008, mat("pl", (.8, .8, .75), .5), .002, loc=(.79, 0, .20), rot=(90, 0, 90), parent=e)
    return e

def carkey(loc, rot):
    e = empty(loc, rot); b = mat("fob", (.015, .016, .018), .38, coat=.3); s = mat("steel", (.7, .7, .72), .22, 1)
    slab(.36, .62, .13, .13, b, .04, parent=e); slab(.10, .62, .022, .012, s, .004, loc=(0, .58, .05), parent=e)
    for i in range(5): slab(.03, .05, .022, .004, b, .002, loc=(.045, .42 + i*.09, .051), parent=e)
    for i, c in enumerate(("#c9cfd4", "#c9cfd4", "#c23a2c")): slab(.17, .11, .012, .04, printed("bt", SVG(170, 110, f'<circle cx="85" cy="55" r="20" fill="{c}"/>', "#2a2e33"), 200, .5), .005, loc=(0, .16 - i*.15, .127), parent=e)
    torus(.17, .012, s, (0, -.44, .05), (8, 0, 0), e); return e

def plate(loc, rot, txt="ABC 123"):
    return slab(2.6, .85, .02, .06, printed("plate", SVG(1300, 425, '<rect x="16" y="16" width="1268" height="393" rx="34" fill="none" stroke="#15191d" stroke-width="12"/>' + T(650, 300, txt, 250, 800, "#15191d", "middle", 'letter-spacing="8"'), "#f1f2ee"), 1500, .6), .006, loc, rot)

def house(loc, rot):
    e = empty(loc, rot); w = mat("walls", (.78, .73, .64), .8, bump=.1); r = mat("roof", (.36, .09, .05), .6); d = mat("door", (.22, .10, .04), .5); g = mat("wd", (.05, .10, .15), .08, coat=1)
    prism([(-.5, 0), (.5, 0), (.5, .5), (0, .88), (-.5, .5)], .8, w, .008, e, rot=(0, 0, 0))
    for s in (1, -1): slab(.76, .98, .05, .01, r, .01, loc=(s*.29, 0, .685), rot=(0, s*37.2, 0), parent=e)
    slab(.2, .36, .02, .01, d, .004, loc=(0, -.40, .18), rot=(90, 0, 0), parent=e)
    for x in (-.3, .3): slab(.17, .17, .02, .01, g, .004, loc=(x, -.40, .29), rot=(90, 0, 0), parent=e)
    return e

def globe(loc, rot=0, r=.52):
    land = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "land.path")).read(); grid = "".join(f'<path d="M0 {i*150}h3600M{i*300} 0v1800" stroke="#fff" stroke-opacity=".25" stroke-width="3"/>' for i in range(1, 12))
    m = printed("globe", f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 3600 1800"><rect width="3600" height="1800" fill="#2d6f9e"/><path d="{land}" fill="#d9c48d" stroke="#8a7440" stroke-width="4"/>{grid}</svg>', 3600, .3, coat=.7)
    e = empty(loc); br = mat("brass", (.75, .55, .25), .22, 1); z = r + .32
    t = empty((0, 0, z), (0, 23, 0)); t.parent = e
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=128, ring_count=64); s = bpy.context.object; s.data.materials.append(m); s.parent = t; s.rotation_euler[2] = math.radians(rot); [setattr(p, "use_smooth", True) for p in s.data.polygons]
    h = torus(r + .06, .018, br, (0, 0, z), (90, 0, 0), e); lathe([(0, 0), (.38, 0), (.4, .03), (.36, .07), (.08, .11), (.045, .2), (.04, .29), (0, .29)], mat("stand", (.10, .04, .018), .3, coat=1), parent=e)
    return e

def stamp(loc, rot=(0, 0, 0)):
    e = empty(loc, rot); w = mat("sw", (.30, .11, .04), .28, coat=1)
    lathe([(0, .16), (.25, .16), (.25, .22), (.10, .30), (.075, .45), (.13, .62), (.15, .72), (.10, .83), (0, .86)], w, parent=e); lathe([(0, .03), (.26, .03), (.27, .16), (0, .16)], mat("br", (.7, .5, .25), .25, 1), parent=e); lathe([(0, 0), (.25, 0), (.25, .03), (0, .03)], mat("rub", (.02, .03, .12), .8), parent=e)
    return e

def inkpad(loc, rot):
    e = empty(loc, (0, 0, rot)); slab(1.1, .75, .10, .06, mat("tin", (.05, .06, .08), .35, .6), .02, parent=e); slab(.98, .63, .02, .03, mat("ink", (.010, .018, .10), .85, bump=.5, bump_scale=100), .006, loc=(0, 0, .092), parent=e); return e

def finger_svg():
    b = T(500, 95, "FINGERPRINTS", 54, 800, "#2a333b", "middle"); names = ("Thumb", "Index", "Middle", "Ring", "Little")
    for j in range(2):
        for i in range(5):
            x, y = 40 + i*186, 150 + j*250; b += f'<rect x="{x}" y="{y}" width="176" height="230" fill="none" stroke="#8a949e" stroke-width="3"/>' + T(x + 88, y + 222, names[i], 22, 500, "#66717c", "middle") + f'<g transform="rotate({(i*7+j*5)%17-8} {x+88} {y+100})" fill="none" stroke="#1c2a55" stroke-width="4.2">' + "".join(f'<ellipse cx="{x+88+k*.8}" cy="{y+104-k*1.4}" rx="{8+k*7.4}" ry="{10+k*10.4}" stroke-dasharray="{46+k*9} {3+k%3*2}"/>' for k in range(8)) + '</g>'
    return SVG(1000, 700, b, "#faf8f0")

def candle(loc):
    e = empty(loc); w = mat("wax", (.85, .80, .68), .5); w.node_tree.nodes["Principled BSDF"].inputs["Subsurface Weight"].default_value = .4
    lathe([(0, 0), (.42, 0), (.46, .04), (.44, .06), (.3, .05), (0, .05)], mat("dish", (.6, .45, .22), .25, 1), parent=e); lathe([(0, .05), (.2, .05), (.2, .9), (.18, .93), (.1, .90), (0, .895)], w, parent=e); lathe([(0, .89), (.01, .89), (.008, 1.0), (0, 1.0)], mat("wick", (.01, .01, .01), .9), seg=12, parent=e)
    f = bpy.data.materials.new("cf"); f.use_nodes = True; b = f.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value = (1, .50, .12, 1); b.inputs["Emission Strength"].default_value = 14
    lathe([(0, 0), (.03, .03), (.05, .10), (.04, .19), (.015, .29), (0, .34)], f, loc=(0, 0, .95), seg=32, parent=e).visible_shadow = False
    ld = bpy.data.lights.new("c", "POINT"); ld.energy = 14; ld.color = (1, .6, .28); ld.shadow_soft_size = .08; o = bpy.data.objects.new("c", ld); bpy.context.collection.objects.link(o); o.parent = e; o.location = (0, 0, 1.12); return e

def traffic_light(loc, rot=(0, 0, 0), h=2.6):
    e = empty(loc, rot); b = mat("tl", (.02, .022, .025), .45, bump=.1); lathe([(0, 0), (.42, 0), (.42, .06), (.08, .1), (.07, h - 1.3), (0, h - 1.3)], b, parent=e)
    slab(.62, 1.6, .42, .12, b, .04, rot=(90, 0, 0), loc=(0, .21, h - .55), parent=e)
    for i, (c, s) in enumerate((((1, .03, .02), 7), ((.9, .45, .02), .15), ((.03, .7, .2), .1))):
        m = mat("lens", c, .2, coat=1); q = m.node_tree.nodes["Principled BSDF"].inputs; q["Emission Color"].default_value = (*c, 1); q["Emission Strength"].default_value = s
        z = h - .07 - i*.48; lathe([(0, .07), (.1, .055), (.175, 0), (0, 0)], m, loc=(0, -.21, z), rot=(90, 0, 0), parent=e)
        v = lathe([(.19, 0), (.2, .22)], b, loc=(0, -.21, z), rot=(90, 0, 0), parent=e); v.modifiers.new("s", "SOLIDIFY").thickness = .015
    return e

def coins(loc, stacks=((0, 0, 9), (.29, .05, 6), (.12, -.26, 4), (.44, -.24, 2))):
    for x, y, n in stacks:
        for i in range(n): coin((loc[0] + x + random.uniform(-.012, .012), loc[1] + y + random.uniform(-.012, .012), loc[2] + i*.021), (0, 0, random.uniform(0, 360)), gold=(x*7 + y*3) % 1 < .6)

def envelope(loc, rot, c="#d9c29a"):
    return slab(2.2, 1.1, .02, .01, printed("env", SVG(1100, 550, '<path d="M0 0l550 320L1100 0" stroke="#a98f62" stroke-width="5" fill="#e2cda6"/>', c), 1200, .8), .004, loc, rot)

def easel(svg, loc, turn=0, s=(1.7, 2.4), lean=74):
    """Document on a clipboard, standing up."""
    p = empty(loc, (0, 0, turn)); q = empty((0, 0, 0), (lean, 0, 0)); q.parent = p
    slab(s[0]+.12, s[1]+.2, .03, .06, mat("board", (.20, .10, .045), .5, bump=.15), .008, loc=(0, s[1]/2+.1, 0), parent=q)
    slab(s[0], s[1], .004, .004, printed("doc", svg, 1800, .7), 0, loc=(0, s[1]/2+.05, .031), parent=q)
    slab(.6, .16, .05, .03, mat("clip", (.7, .7, .72), .22, 1), .015, loc=(0, s[1]+.08, .03), parent=q); return p
