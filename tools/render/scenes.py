"""Scenes for the thumbnails. Usage: python scenes.py <scene> <out.jpg> [--draft]"""
import math, sys
import kit
from kit import *

def T(x, y, s, size, w=500, fill="#1c2733", anchor="start", extra=""):
    return f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="{size}" font-weight="{w}" fill="{fill}" text-anchor="{anchor}" {extra}>{s}</text>'

def SVG(w, h, body, bg="#fff"):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}"><rect width="{w}" height="{h}" fill="{bg}"/>{body}</svg>'

# ---------------------------------------------------------------- printed matter
def bill_svg(head="ELECTRICITY BILL", accent="#1b6b4a"):
    b = f'<rect width="1000" height="150" fill="{accent}"/>' + T(60, 98, head, 58, 800, "#fff") + T(940, 92, "SAMPLE", 30, 700, "#ffffffbb", "end")
    for i, (a, v) in enumerate((("Reference No", "04 1234 5678900"), ("Billing month", "DEC 2026"), ("Due date", "28 DEC 2026"), ("Units used", "186"))):
        y = 215 + i * 56; b += T(60, y, a, 28, 500, "#55606c") + T(420, y, v, 30, 700)
    b += '<rect x="720" y="185" width="220" height="200" rx="10" fill="#eef2ee" stroke="#b9c4bd"/>' + T(830, 240, "METER", 26, 700, "#55606c", "middle") + T(830, 310, "04721", 50, 800, "#1c2733", "middle")
    b += f'<rect x="60" y="430" width="880" height="54" fill="{accent}" opacity=".14"/>' + T(80, 467, "Description", 27, 700) + T(920, 467, "Amount (Rs)", 27, 700, anchor="end")
    for i, (a, v) in enumerate((("Energy charges", "3,948"), ("Fixed charges", "0"), ("Fuel adjustment", "214"), ("Electricity duty", "61"), ("GST", "758"), ("TV fee", "35"))):
        y = 530 + i * 54; b += T(80, y, a, 27) + T(920, y, v, 27, 600, anchor="end") + f'<path d="M60 {y+18}h880" stroke="#d5dbe0" stroke-width="2"/>'
    b += f'<rect x="60" y="870" width="880" height="96" fill="{accent}"/>' + T(85, 932, "PAYABLE BY DUE DATE", 34, 800, "#fff") + T(915, 934, "Rs 5,016", 46, 800, "#fff", "end")
    for i, v in enumerate((60, 95, 120, 150, 170, 140, 110, 90, 80, 75, 88, 100)): b += f'<rect x="{80+i*46}" y="{1210-v}" width="30" height="{v}" fill="{accent}" opacity=".65"/>'
    b += T(80, 1020, "Units, last 12 months", 25, 600, "#55606c")
    x = 680
    for i in range(46):
        w = (2, 5, 3, 7, 2, 4)[(i * 7 + i // 3) % 6]; b += f'<rect x="{x}" y="1050" width="{w}" height="140" fill="#111"/>'; x += w + 2.4
    b += '<path d="M0 1265h1000" stroke="#8a939c" stroke-width="3" stroke-dasharray="14 10"/>' + T(60, 1330, "Bank copy", 30, 700) + T(940, 1330, "Rs 5,016", 34, 800, anchor="end") + T(60, 1380, "Reference No 04 1234 5678900", 26)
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

def sms_svg():
    b = '<rect width="1080" height="250" fill="#f4f6f8"/>' + T(70, 78, "9:41", 40, 700) + '<rect x="930" y="46" width="76" height="36" rx="10" fill="none" stroke="#1c2733" stroke-width="5"/><rect x="938" y="54" width="48" height="20" rx="4" fill="#1c2733"/>'
    b += '<circle cx="190" cy="175" r="48" fill="#16845B"/>' + T(190, 191, "#", 50, 800, "#fff", "middle") + T(265, 192, "668", 56, 800) + '<path d="M80 150l-26 26 26 26" stroke="#16845B" stroke-width="10" fill="none"/>'
    b += '<!--chat-->' + T(540, 330, "Today 9:41", 32, 500, "#8a949e", "middle") + '<rect x="320" y="380" width="620" height="130" rx="50" fill="#16845B"/>' + T(370, 462, "CNIC number (13 digits)", 43, 600, "#fff")
    b += '<rect x="70" y="560" width="760" height="620" rx="50" fill="#e9edf1"/>' + T(125, 645, "SIMs on your CNIC", 48, 800)
    for i, n in enumerate((1, 2, 0, 1, 0)): b += T(125, 740 + i*76, f"Network {i+1}", 42) + T(770, 740 + i*76, n, 44, 800, anchor="end")
    b += '<path d="M125 1080h645" stroke="#c4ccd3" stroke-width="4"/>' + T(125, 1140, "Total", 46, 800) + T(770, 1140, "4", 50, 800, "#16845B", "end")
    b += '<!--foot--><rect x="60" y="2060" width="820" height="120" rx="60" fill="#f0f3f5"/>' + T(120, 2134, "Message", 44, 500, "#8a949e") + '<circle cx="960" cy="2120" r="60" fill="#16845B"/><path d="M932 2092l62 28-62 28 10-28z" fill="#fff"/><rect x="380" y="2270" width="320" height="12" rx="6" fill="#1c2733"/>'
    top, chat = b.split('<!--chat-->'); chat, foot = chat.split('<!--foot-->')
    return SVG(1080, 2320, top + f'<g transform="translate(-70 -90) scale(1.18)">{chat}</g>' + foot)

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

def calculator(loc, rot):
    e = empty(loc, rot); W, H = .95, 1.5; keys = "C ± % ÷ 7 8 9 × 4 5 6 − 1 2 3 + 0 00 . =".split()
    body = mat("calc", (.025, .028, .034), .42, bump=.15, bump_scale=160)
    slab(W, H, .10, .07, body, .025, parent=e)
    lcd = '<rect width="800" height="250" fill="#a9b8a4"/>' + T(770, 195, "5,016", 190, 600, "#1d251d", "end")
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

# ---------------------------------------------------------------- scenes
def bill(o):
    stage("interior.exr", .42, 60)
    fold = lambda x, y: .012 + .05*abs(y - .1)**1.6 + .035*max(0, x-.3)**2 + .02*max(0, -x-.5)
    sheet(2.1, 2.97, printed("bill", bill_svg(), 2400, .75), fold, loc=(-.45, .1, 0), rot=(0, 0, 9))
    calculator((1.28, .25, 0), (0, 0, -14)); pen((-.35, -.98, .115), (0, 85.8, 24))
    for i, (x, y, g) in enumerate(((1.0, -.88, 1), (1.27, -.98, 0), (1.12, -.72, 1))): coin((x, y, 0), (0, 0, 30*i), gold=g)
    coin((1.05, -.86, .021), (0, 0, 50), gold=False); mug((-1.95, 1.75, 0), (0, 0, 200))
    shoot(o, (.35, -4.6, 3.5), (.12, -.02, 0), 58, 9, (.1, -.1, .03), **Q)

def passports(o):
    stage("interior.exr", .42, 100, wood((.62, .42, .25), (.30, .17, .085)))
    sheet(2.03, .82, printed("bp", boarding_svg(), 2000, .5), lambda x, y: .004 + .05*max(0, x-.2)**2, loc=(.62, .36, .0), rot=(0, 0, 17))
    passport((-.55, .28, .0), (0, 0, 24)); passport((-.22, -.1, .064), (0, 0, -7)); pen((.78, -.62, .055), (0, 87.6, 18), (.02, .02, .02))
    suitcase((-1.6, 4.6, 0), (0, 0, 14)); mug((1.75, 1.7, 0), (0, 0, -30), (.05, .16, .12))
    shoot(o, (.35, -3.5, 2.25), (.14, .13, .05), 62, 6.5, (-.15, -.05, .1), **Q)

def mobile(o):
    stage("interior.exr", .4, 200, wood((.36, .22, .13), (.12, .06, .03)))
    phone((-.15, .1, .0), (0, 0, 16), sms_svg())
    simcard((.62, -.12, 0), (0, 0, -20)); simcard((.86, .1, 0), (0, 0, 35), "#e7eef5"); simcard((.58, .32, 0), (0, 0, 70), "#f6efe2")
    pen((-1.35, -.35, .055), (0, 87.6, 62)); mug((1.5, 1.75, 0), (0, 0, 20)); 
    shoot(o, (.25, -2.9, 2.35), (.12, .02, .03), 60, 7, (-.05, .1, .08), **Q)

SCENES = {"bill": bill, "passport": passports, "mobile": mobile}
Q = {}
if __name__ == "__main__":
    if "--draft" in sys.argv: Q = dict(w=800, h=450, samples=40)
    reset(); SCENES[sys.argv[1]](sys.argv[2])
