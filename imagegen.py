"""Tareeqa image generator: original, topic-specific illustrations for every article.

Runs inside build.py. For each article it makes:
  - a featured image (16:9) with a topic illustration, short headline and key fact,
  - a step-by-step process diagram from the article's numbered steps,
  - a documents checklist graphic from the "documents" section,
  - a fee chart from the first fee table.
All graphics are illustrations, never imitations of real government documents.
Output is WebP (via cairosvg + Pillow) with an SVG fallback when those are missing.
A custom image can be set per article with `image:` in the front matter.
Otherwise the realistic 3D picture `photos/<slug>.jpg` is used when `content/photos.yml` lists it
(made with `tools/render/`); the drawn featured image is only the last fallback.
"""
import hashlib, html, io, os, re, shutil
import yaml

try:
    import cairosvg
    from PIL import Image, ImageOps
    RASTER = True
except Exception:  # pragma: no cover
    RASTER = False

FONT = "Inter, 'Plus Jakarta Sans', Arial, sans-serif"
PAL = {  # bg1, bg2, accent, soft
    "nadra": ("#0d3b2e", "#16845B", "#5ee3a6", "#e6f6ee"),
    "passport": ("#10243A", "#2f5fc4", "#8fb2ff", "#e8eefc"),
    "bills": ("#3a1a0c", "#d0651f", "#ffc183", "#fdf0e4"),
    "tax": ("#24124d", "#6b3fd0", "#c4a9ff", "#f0eafd"),
    "overseas": ("#0b3a48", "#168fa8", "#8ae3f3", "#e3f6fa"),
    "services": ("#10243A", "#1f4f80", "#7fb6ff", "#e8f0fa"),
}

_HERE = os.path.dirname(os.path.abspath(__file__))

def _load_photos():
    path = os.path.join(_HERE, "content", "photos.yml")
    if not os.path.exists(path): return {}
    with open(path, encoding="utf-8") as f: return yaml.safe_load(f) or {}

PHOTOS = _load_photos()  # slug -> alt

def esc(s): return html.escape(str(s), quote=True)

def seed(s): return int(hashlib.md5(s.encode()).hexdigest()[:8], 16)

def wrap(text, width):
    out, line = [], ""
    for w in text.split():
        if len(line) + len(w) + 1 > width and line:
            out.append(line); line = w
        else:
            line = (line + " " + w).strip()
    if line: out.append(line)
    return out

# ------------------------------------------------------------------ motifs (drawn in a 400x400 box)
def m_idcard(a):
    return f'''<rect x="40" y="90" width="320" height="205" rx="22" fill="#fff"/><rect x="40" y="90" width="320" height="48" rx="22" fill="{a}"/><rect x="40" y="118" width="320" height="20" fill="{a}"/>
<circle cx="110" cy="200" r="38" fill="#dfe6ee"/><circle cx="110" cy="190" r="15" fill="#9fb0c3"/><path d="M84 228c6-18 46-18 52 0" fill="#9fb0c3"/>
<rect x="170" y="168" width="150" height="12" rx="6" fill="#cfd8e3"/><rect x="170" y="192" width="120" height="12" rx="6" fill="#dfe6ee"/><rect x="170" y="216" width="135" height="12" rx="6" fill="#dfe6ee"/>
<rect x="70" y="258" width="260" height="10" rx="5" fill="#eef2f6"/><circle cx="330" cy="300" r="34" fill="#16845B"/><path d="M314 300l11 11 21-22" stroke="#fff" stroke-width="8" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'''

def m_family(a):
    return f'''<rect x="70" y="60" width="260" height="300" rx="22" fill="#fff"/><rect x="70" y="60" width="260" height="56" rx="22" fill="{a}"/><rect x="70" y="92" width="260" height="24" fill="{a}"/>
<circle cx="150" cy="180" r="24" fill="#9fb0c3"/><path d="M112 246c8-34 68-34 76 0z" fill="#9fb0c3"/><circle cx="250" cy="180" r="24" fill="#b8c5d3"/><path d="M212 246c8-34 68-34 76 0z" fill="#b8c5d3"/>
<circle cx="200" cy="222" r="17" fill="{a}"/><path d="M172 270c6-26 50-26 56 0z" fill="{a}"/>
<rect x="105" y="290" width="190" height="11" rx="5" fill="#dfe6ee"/><rect x="105" y="312" width="140" height="11" rx="5" fill="#eef2f6"/>'''

def m_passport(a):
    return f'''<rect x="105" y="45" width="210" height="300" rx="20" fill="#0f3b2a"/><rect x="117" y="57" width="186" height="276" rx="14" fill="none" stroke="#c9a85a" stroke-width="3"/>
<circle cx="210" cy="170" r="52" fill="none" stroke="#c9a85a" stroke-width="5"/><path d="M158 170h104M210 118c-24 30-24 74 0 104M210 118c24 30 24 74 0 104" stroke="#c9a85a" stroke-width="4" fill="none"/>
<rect x="160" y="258" width="100" height="10" rx="5" fill="#c9a85a"/><rect x="175" y="280" width="70" height="8" rx="4" fill="#c9a85a" opacity=".6"/>
<path d="M300 300l60-26-12 30 28 10-64 18z" fill="{a}"/>'''

def m_meter(a):
    return f'''<rect x="80" y="50" width="240" height="300" rx="30" fill="#fff"/><circle cx="200" cy="165" r="80" fill="#f3f6fa" stroke="#dfe6ee" stroke-width="6"/>
<path d="M140 190a64 64 0 0 1 120 0" stroke="{a}" stroke-width="12" fill="none" stroke-linecap="round"/><path d="M200 175l38-38" stroke="#10243A" stroke-width="8" stroke-linecap="round"/><circle cx="200" cy="175" r="11" fill="#10243A"/>
<rect x="120" y="270" width="160" height="38" rx="9" fill="#10243A"/><text x="200" y="297" font-family="{FONT}" font-size="22" font-weight="700" fill="#7ee2b4" text-anchor="middle" letter-spacing="4">0 4 7 2 1</text>
<path d="M330 70l-34 62h26l-14 52 40-70h-27l17-44z" fill="#ffc83d" stroke="#10243A" stroke-width="4" stroke-linejoin="round"/>'''

def m_flame(a):
    return f'''<rect x="80" y="50" width="240" height="300" rx="30" fill="#fff"/><path d="M200 95c40 48 70 80 70 128a70 70 0 0 1-140 0c0-30 18-50 34-66 0 22 10 36 22 40-10-40 4-70 14-102z" fill="#2f7fe0"/>
<path d="M200 190c18 22 30 36 30 56a30 30 0 0 1-60 0c0-18 14-32 30-56z" fill="#9fd0ff"/><rect x="120" y="300" width="160" height="14" rx="7" fill="#dfe6ee"/>
<path d="M300 300h60v40h-60z" fill="{a}" opacity=".25"/>'''

def m_phone(a):
    return f'''<rect x="120" y="40" width="160" height="310" rx="28" fill="#10243A"/><rect x="132" y="64" width="136" height="250" rx="12" fill="#fff"/><rect x="180" y="50" width="40" height="6" rx="3" fill="#2b4664"/>
<rect x="150" y="90" width="100" height="44" rx="10" fill="{a}" opacity=".25"/><rect x="150" y="150" width="76" height="10" rx="5" fill="#dfe6ee"/><rect x="150" y="170" width="100" height="10" rx="5" fill="#dfe6ee"/>
<path d="M290 200h50l20 20v80h-70z" fill="#e8c35a" stroke="#10243A" stroke-width="4"/><path d="M305 235h40M305 255h40M305 275h40M325 225v70" stroke="#10243A" stroke-width="3"/>
<rect x="150" y="200" width="88" height="34" rx="17" fill="#16845B"/><path d="M174 217l8 8 16-16" stroke="#fff" stroke-width="5" fill="none" stroke-linecap="round"/>'''

def m_receipt(a):
    return f'''<path d="M110 40h180v320l-22-14-22 14-22-14-22 14-22-14-22 14-22-14-26 14z" fill="#fff"/><rect x="140" y="80" width="120" height="14" rx="7" fill="{a}"/>
<rect x="140" y="120" width="70" height="10" rx="5" fill="#dfe6ee"/><rect x="230" y="120" width="30" height="10" rx="5" fill="#cfd8e3"/><rect x="140" y="148" width="80" height="10" rx="5" fill="#dfe6ee"/><rect x="230" y="148" width="30" height="10" rx="5" fill="#cfd8e3"/>
<rect x="140" y="176" width="60" height="10" rx="5" fill="#dfe6ee"/><rect x="230" y="176" width="30" height="10" rx="5" fill="#cfd8e3"/><path d="M140 210h120" stroke="#cfd8e3" stroke-width="3" stroke-dasharray="6 6"/>
<circle cx="300" cy="270" r="56" fill="{a}"/><path d="M278 292l44-44" stroke="#fff" stroke-width="9" stroke-linecap="round"/><circle cx="282" cy="252" r="9" fill="#fff"/><circle cx="318" cy="288" r="9" fill="#fff"/>'''

def m_certificate(a):
    return f'''<rect x="70" y="60" width="250" height="300" rx="18" fill="#fff"/><rect x="100" y="100" width="190" height="16" rx="8" fill="#10243A"/><rect x="100" y="140" width="150" height="10" rx="5" fill="#dfe6ee"/>
<rect x="100" y="164" width="170" height="10" rx="5" fill="#dfe6ee"/><rect x="100" y="188" width="120" height="10" rx="5" fill="#dfe6ee"/><circle cx="240" cy="290" r="34" fill="none" stroke="{a}" stroke-width="7"/><path d="M226 322l-6 36 20-12 20 12-6-36" fill="{a}"/>
<path d="M330 80c-30 0-50 22-50 48 0 36 50 84 50 84s50-48 50-84c0-26-20-48-50-48z" fill="#e25c4b"/><circle cx="330" cy="128" r="18" fill="#fff"/>'''

def m_car(a):
    return f'''<path d="M70 250l30-80c6-16 18-24 34-24h132c16 0 28 8 34 24l30 80v60H70z" fill="{a}"/><path d="M120 176h160l22 60H98z" fill="#dff1ff"/><rect x="60" y="246" width="280" height="56" rx="16" fill="{a}"/>
<circle cx="125" cy="306" r="30" fill="#10243A"/><circle cx="125" cy="306" r="12" fill="#cfd8e3"/><circle cx="275" cy="306" r="30" fill="#10243A"/><circle cx="275" cy="306" r="12" fill="#cfd8e3"/>
<rect x="160" y="258" width="80" height="22" rx="5" fill="#fff"/><rect x="250" y="60" width="110" height="70" rx="12" fill="#fff"/><rect x="264" y="76" width="32" height="38" rx="6" fill="#dfe6ee"/><rect x="304" y="80" width="44" height="8" rx="4" fill="#cfd8e3"/><rect x="304" y="98" width="34" height="8" rx="4" fill="#dfe6ee"/>'''

def m_shield(a):
    return f'''<path d="M200 50l120 44v86c0 80-54 136-120 166-66-30-120-86-120-166V94z" fill="#fff"/><path d="M200 82l90 33v66c0 62-40 106-90 130z" fill="{a}" opacity=".35"/>
<path d="M150 200l34 34 66-70" stroke="#16845B" stroke-width="18" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'''

def m_coins(a):
    return f'''<ellipse cx="160" cy="300" rx="80" ry="24" fill="#e0a92f"/><rect x="80" y="250" width="160" height="50" fill="#e0a92f"/><ellipse cx="160" cy="250" rx="80" ry="24" fill="#f6c94d"/>
<ellipse cx="160" cy="220" rx="80" ry="24" fill="#e0a92f"/><rect x="80" y="190" width="160" height="30" fill="#e0a92f"/><ellipse cx="160" cy="190" rx="80" ry="24" fill="#f6c94d"/>
<rect x="230" y="70" width="140" height="190" rx="20" fill="#fff"/><rect x="250" y="96" width="100" height="40" rx="8" fill="{a}" opacity=".3"/><text x="300" y="125" font-family="{FONT}" font-size="26" font-weight="800" fill="#10243A" text-anchor="middle">Rs</text>
<rect x="250" y="156" width="100" height="10" rx="5" fill="#dfe6ee"/><rect x="250" y="178" width="70" height="10" rx="5" fill="#dfe6ee"/><rect x="250" y="214" width="100" height="26" rx="13" fill="#16845B"/>'''

def m_globe(a):
    return f'''<circle cx="190" cy="210" r="130" fill="#fff"/><circle cx="190" cy="210" r="130" fill="none" stroke="{a}" stroke-width="6"/><path d="M60 210h260M190 80c-50 50-50 210 0 260M190 80c50 50 50 210 0 260M80 150h220M80 270h220" stroke="{a}" stroke-width="5" fill="none"/>
<path d="M300 70l70 22-24 14 18 40-18 8-26-34-22 14z" fill="#10243A"/><path d="M110 360c80 20 180-10 230-60" stroke="#16845B" stroke-width="5" fill="none" stroke-dasharray="10 10"/>'''

def m_bank(a):
    return f'''<path d="M200 50l150 74H50z" fill="#fff"/><rect x="60" y="130" width="280" height="18" fill="#fff"/><rect x="80" y="160" width="34" height="130" rx="6" fill="#fff"/><rect x="150" y="160" width="34" height="130" rx="6" fill="#fff"/>
<rect x="216" y="160" width="34" height="130" rx="6" fill="#fff"/><rect x="286" y="160" width="34" height="130" rx="6" fill="#fff"/><rect x="50" y="300" width="300" height="26" rx="6" fill="#fff"/><circle cx="200" cy="98" r="14" fill="{a}"/>
<circle cx="330" cy="300" r="44" fill="#16845B"/><text x="330" y="314" font-family="{FONT}" font-size="38" font-weight="800" fill="#fff" text-anchor="middle">$</text>'''

def m_transfer(a):
    return m_globe(a) + f'''<circle cx="96" cy="320" r="40" fill="#f6c94d" stroke="#e0a92f" stroke-width="6"/><text x="96" y="333" font-family="{FONT}" font-size="34" font-weight="800" fill="#7a5410" text-anchor="middle">Rs</text>'''

MOTIFS = [  # keyword regex -> motif (first match wins)
    (r"b-form|crc|family", m_family), (r"sim|668|pta|mobile|phone", m_phone), (r"passport", m_passport),
    (r"electric|bill-check|lesco|iesco|mepco|fesco|gepco|hesco|pesco|k-electric|disco", m_meter),
    (r"gas|sngpl|ssgc", m_flame), (r"bills-from-abroad|pay-pakistan-bills", m_meter), (r"send-money|remit", m_transfer),
    (r"roshan|bank|account", m_bank), (r"bisp|8171|ehsaas", m_coins), (r"police|character", m_shield),
    (r"vehicle|token|driving|licen", m_car), (r"domicile|certificate", m_certificate),
    (r"filer|ntn|fbr|tax|atl", m_receipt), (r"nicop|poc|origin|overseas", m_globe), (r"cnic|nadra|shanakhti", m_idcard),
]
CAT_MOTIF = {"nadra": m_idcard, "passport": m_passport, "bills": m_meter, "tax": m_receipt, "overseas": m_globe, "services": m_certificate}

def pick_motif(a):
    key = (a["slug"] + " " + a["title"]).lower()
    for rx, fn in MOTIFS:
        if re.search(rx, key): return fn
    return CAT_MOTIF.get(a["cat"], m_idcard)

DISCOS = ["LESCO", "IESCO", "MEPCO", "FESCO", "GEPCO", "HESCO", "PESCO", "K-Electric", "SNGPL", "SSGC", "NICOP", "POC", "BISP", "NTN", "PTA"]

def key_fact(a):
    t = a["title"]
    for d in DISCOS:
        if d.lower() in t.lower(): return d
    m = re.search(r"Rs\.?\s?[\d,]+", a.get("summary", "") + " " + t)
    if m: return m.group(0).replace("Rs.", "Rs")
    m = re.search(r"\b(USD|US\$)\s?[\d,]+", a.get("summary", ""))
    if m: return m.group(0)
    return "Step-by-step guide"

def headline(a):
    t = re.split(r"[:(]", a["title"])[0].strip()
    t = re.sub(r"\s+20\d\d$", "", t)
    t = re.sub(r"\s+(in|for|to|and|of|on|by)$", "", t, flags=re.I)
    return t

# ------------------------------------------------------------------ svg builders
def svg_featured(a, catname):
    k = a["cat"]; b1, b2, acc, soft = PAL.get(k, PAL["services"]); s = seed(a["slug"])
    W, H = 1600, 900
    cx = [1200 + (s % 120) - 60, 300 + (s >> 7) % 200]
    rings = "".join(f'<circle cx="{1180 + ((s >> (i * 3)) % 300) - 150}" cy="{150 + ((s >> (i * 4)) % 600)}" r="{30 + (s >> i) % 90}" fill="none" stroke="#fff" stroke-opacity=".07" stroke-width="2"/>' for i in range(5))
    lines = wrap(headline(a), 19)[:4]
    ty = 470 - (len(lines) - 1) * 38
    title = "".join(f'<text x="110" y="{ty + i * 76}" font-family="{FONT}" font-size="66" font-weight="800" fill="#fff" letter-spacing="-1.5">{esc(l)}</text>' for i, l in enumerate(lines))
    fact = key_fact(a)
    fw = 60 + len(fact) * 21
    motif = pick_motif(a)(acc)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{b1}"/><stop offset="1" stop-color="{b2}"/></linearGradient>
<radialGradient id="r" cx="0.78" cy="0.45" r="0.5"><stop offset="0" stop-color="#fff" stop-opacity=".22"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>
<pattern id="d" width="28" height="28" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.6" fill="#fff" fill-opacity=".09"/></pattern>
<filter id="sh" x="-20%" y="-20%" width="140%" height="140%"><feDropShadow dx="0" dy="24" stdDeviation="26" flood-color="#000" flood-opacity=".28"/></filter></defs>
<rect width="{W}" height="{H}" fill="url(#g)"/><rect width="{W}" height="{H}" fill="url(#d)"/><rect width="{W}" height="{H}" fill="url(#r)"/>{rings}
<circle cx="{cx[0]}" cy="450" r="300" fill="#fff" fill-opacity=".06"/>
<g transform="translate({cx[0] - 250} 150) scale(1.5)" filter="url(#sh)">{motif}</g>
<rect x="110" y="{ty - 150}" width="{40 + len(catname) * 15}" height="52" rx="26" fill="#fff" fill-opacity=".14"/>
<text x="{130}" y="{ty - 116}" font-family="{FONT}" font-size="24" font-weight="700" fill="#fff" letter-spacing="1">{esc(catname.upper())}</text>
{title}
<rect x="110" y="{ty + len(lines) * 76 - 14}" width="{fw}" height="64" rx="16" fill="{acc}"/>
<text x="{110 + fw / 2}" y="{ty + len(lines) * 76 + 28}" font-family="{FONT}" font-size="30" font-weight="800" fill="{b1}" text-anchor="middle">{esc(fact)}</text>
<text x="110" y="840" font-family="{FONT}" font-size="26" font-weight="700" fill="#fff" fill-opacity=".85">Tareeqa</text>
<text x="232" y="840" font-family="{FONT}" font-size="24" fill="#fff" fill-opacity=".6">· Sarkari Kaam, Asaan Tareeqay Se · Illustration</text>
</svg>'''

def svg_steps(a, title, steps):
    k = a["cat"]; b1, b2, acc, soft = PAL.get(k, PAL["services"])
    steps = steps[:7]
    rows = [wrap(st, 62)[:2] for st in steps]
    W = 1400; y = 150; parts = []
    for i, lines in enumerate(rows):
        h = 56 + 38 * len(lines)
        parts.append(f'<rect x="60" y="{y}" width="{W - 120}" height="{h}" rx="22" fill="#fff" stroke="#e4e9f0" stroke-width="2"/>')
        parts.append(f'<circle cx="122" cy="{y + h / 2}" r="30" fill="{b2}"/><text x="122" y="{y + h / 2 + 11}" font-family="{FONT}" font-size="30" font-weight="800" fill="#fff" text-anchor="middle">{i + 1}</text>')
        for j, l in enumerate(lines):
            parts.append(f'<text x="182" y="{y + 50 + j * 38}" font-family="{FONT}" font-size="28" font-weight="{600 if j == 0 else 500}" fill="#263445">{esc(l)}{"…" if j == 1 and len(wrap(steps[i], 62)) > 2 else ""}</text>')
        if i < len(rows) - 1:
            parts.append(f'<path d="M122 {y + h / 2 + 32}v{h / 2 + 4}" stroke="{b2}" stroke-width="4" stroke-dasharray="6 8" opacity=".5"/>')
        y += h + 22
    H = y + 50
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<rect width="{W}" height="{H}" rx="36" fill="{soft}"/><rect x="60" y="52" width="8" height="56" rx="4" fill="{b2}"/>
<text x="88" y="92" font-family="{FONT}" font-size="38" font-weight="800" fill="#10243A">{esc(title[:48])}</text>
<text x="{W - 60}" y="92" font-family="{FONT}" font-size="22" font-weight="600" fill="#5b6b80" text-anchor="end">{len(steps)} steps · Tareeqa</text>
{''.join(parts)}</svg>''', W, H

def svg_docs(a, title, items):
    k = a["cat"]; b1, b2, acc, soft = PAL.get(k, PAL["services"])
    items = items[:8]
    W = 1400; y = 160; parts = []
    for it in items:
        l = wrap(it, 58)[0] + ("…" if len(wrap(it, 58)) > 1 else "")
        parts.append(f'<rect x="460" y="{y}" width="880" height="72" rx="18" fill="#fff" stroke="#e4e9f0" stroke-width="2"/>')
        parts.append(f'<rect x="484" y="{y + 18}" width="36" height="36" rx="10" fill="#16845B"/><path d="M492 {y + 36}l8 8 14-15" stroke="#fff" stroke-width="5" fill="none" stroke-linecap="round" stroke-linejoin="round"/>')
        parts.append(f'<text x="540" y="{y + 46}" font-family="{FONT}" font-size="27" font-weight="600" fill="#263445">{esc(l)}</text>')
        y += 88
    H = max(y + 40, 440)
    folder = f'''<g transform="translate(70 {H / 2 - 190})"><path d="M20 70h120l30 34h150v226H20z" fill="{b2}"/><rect x="50" y="40" width="250" height="250" rx="14" fill="#fff" transform="rotate(-6 175 165)"/>
<rect x="80" y="80" width="180" height="14" rx="7" fill="#cfd8e3" transform="rotate(-6 175 165)"/><rect x="80" y="112" width="140" height="12" rx="6" fill="#dfe6ee" transform="rotate(-6 175 165)"/>
<path d="M10 140h330l-24 200H34z" fill="{b1}"/><circle cx="290" cy="300" r="50" fill="#16845B"/><path d="M268 300l15 15 28-30" stroke="#fff" stroke-width="9" fill="none" stroke-linecap="round" stroke-linejoin="round"/></g>'''
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<rect width="{W}" height="{H}" rx="36" fill="{soft}"/>
<text x="460" y="100" font-family="{FONT}" font-size="38" font-weight="800" fill="#10243A">{esc(title[:40])}</text>
<text x="460" y="134" font-family="{FONT}" font-size="22" font-weight="500" fill="#5b6b80">Checklist · keep originals and copies ready</text>
{folder}{''.join(parts)}</svg>''', W, H

def svg_fees(a, title, rows):
    k = a["cat"]; b1, b2, acc, soft = PAL.get(k, PAL["services"])
    rows = rows[:7]; mx = max(v for _, v, _ in rows) or 1
    W = 1400; y = 160; parts = []
    for lab, v, raw in rows:
        bw = max(14, int(760 * v / mx))
        parts.append(f'<text x="60" y="{y + 36}" font-family="{FONT}" font-size="26" font-weight="600" fill="#263445">{esc(wrap(lab, 26)[0])}</text>')
        parts.append(f'<rect x="440" y="{y + 6}" width="780" height="44" rx="12" fill="#fff"/><rect x="440" y="{y + 6}" width="{bw}" height="44" rx="12" fill="{b2}"/>')
        parts.append(f'<text x="{1340}" y="{y + 38}" font-family="{FONT}" font-size="26" font-weight="800" fill="#10243A" text-anchor="end">{esc(raw[:16])}</text>')
        y += 70
    H = y + 70
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<rect width="{W}" height="{H}" rx="36" fill="{soft}"/><rect x="60" y="52" width="8" height="56" rx="4" fill="{b2}"/>
<text x="88" y="92" font-family="{FONT}" font-size="38" font-weight="800" fill="#10243A">{esc(title[:46])}</text>
{''.join(parts)}
<text x="60" y="{H - 34}" font-family="{FONT}" font-size="21" fill="#5b6b80">Fees as listed in this guide. Always confirm on the official website before paying.</text></svg>''', W, H

def svg_overview(a, catname):
    k = a["cat"]; b1, b2, acc, soft = PAL.get(k, PAL["services"])
    W, H = 1400, 620
    host = ""
    for _t, u in a.get("sources") or []:
        hh = re.sub(r"^https?://(www\.)?", "", u).split("/")[0]
        if re.search(r"\.gov\.pk$|\.gob\.pk$|nadra|fbr|pta\.gov|pitc|bisp|sbp\.org\.pk|dgip|punjab\.gov|epay|sngpl|ssgc|ke\.com\.pk|psca|kp\.gov", hh):
            host = hh; break
    import datetime
    mny = re.search(r"(?:Rs\.?|USD|US\$)\s?[\d,]+", a.get("summary", ""))
    facts = [("Topic", headline(a)), ("Fee", mny.group(0)) if mny else ("Category", catname)]
    if host: facts.append(("Official website", host))
    try:
        dt = datetime.date.fromisoformat(a.get("updated", "")); facts.append(("Last checked", f"{dt.day} {dt.strftime('%B %Y')}"))
    except ValueError: pass
    rows = []
    y = 190
    for lab, val in facts:
        v = wrap(val, 34)[0] + ("…" if len(wrap(val, 34)) > 1 else "")
        rows.append(f'<text x="640" y="{y}" font-family="{FONT}" font-size="22" font-weight="700" fill="#5b6b80" letter-spacing="1">{esc(lab.upper())}</text>')
        rows.append(f'<text x="640" y="{y + 40}" font-family="{FONT}" font-size="32" font-weight="800" fill="#10243A">{esc(v)}</text>')
        y += 100
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{b1}"/><stop offset="1" stop-color="{b2}"/></linearGradient>
<filter id="sh" x="-20%" y="-20%" width="140%" height="140%"><feDropShadow dx="0" dy="18" stdDeviation="20" flood-color="#000" flood-opacity=".25"/></filter></defs>
<rect width="{W}" height="{H}" rx="36" fill="{soft}"/><rect x="40" y="40" width="540" height="540" rx="30" fill="url(#g)"/>
<circle cx="310" cy="310" r="210" fill="#fff" fill-opacity=".07"/><g transform="translate(70 70) scale(1.2)" filter="url(#sh)">{pick_motif(a)(acc)}</g>
<text x="640" y="110" font-family="{FONT}" font-size="40" font-weight="800" fill="#10243A">At a glance</text>
<rect x="640" y="128" width="80" height="6" rx="3" fill="{b2}"/>{''.join(rows)}</svg>''', W, H

# ------------------------------------------------------------------ writing
def save(svg, out_dir, name, w, h, quality=82):
    os.makedirs(out_dir, exist_ok=True)
    if RASTER:
        png = cairosvg.svg2png(bytestring=svg.encode(), output_width=w, output_height=h)
        im = Image.open(io.BytesIO(png)).convert("RGB")
        im.save(os.path.join(out_dir, name + ".webp"), "WEBP", quality=quality, method=6)
        return name + ".webp"
    with open(os.path.join(out_dir, name + ".svg"), "w") as f: f.write(svg)
    return name + ".svg"

def save_photo(slug, out_dir):
    """Write the 1280 and 640 wide versions of a picture. Returns (large, small) names."""
    src = os.path.join(_HERE, "photos", slug + ".jpg")
    os.makedirs(out_dir, exist_ok=True)
    if not RASTER:
        shutil.copy(src, os.path.join(out_dir, "photo.jpg"))
        return "photo.jpg", None
    with Image.open(src) as f: im = f.convert("RGB")
    for name, size, q in (("photo", (1280, 720), 80), ("photo-640", (640, 360), 76)):
        ImageOps.fit(im, size, Image.LANCZOS).save(os.path.join(out_dir, name + ".webp"), "WEBP", quality=q, method=6)
    return "photo.webp", "photo-640.webp"

def plain(s): return html.unescape(re.sub(r"<[^>]+>", "", s)).strip()

def money(s):
    m = re.search(r"(?:Rs\.?|PKR|USD|US\$|\$)\s?([\d,]+(?:\.\d+)?)", s)
    if not m: return None
    try: return float(m.group(1).replace(",", ""))
    except ValueError: return None

def make_article_images(a, catname, out_root, cache):
    """Return dict: featured (path, w, h, alt) and inline list [(anchor_kind, html_fragment)]."""
    slug = a["slug"]; d = os.path.join(out_root, "images", "articles", slug); rel = f"images/articles/{slug}/"
    key = hashlib.md5((a["title"] + a["summary"] + a["body"]).encode()).hexdigest()[:10]
    res = {"inline": {}}
    if a.get("image"):
        res["featured"] = (a["image"].lstrip("/"), 1600, 900, a.get("image_alt") or f"{a['title']}: featured image")
    elif slug in PHOTOS and os.path.exists(os.path.join(_HERE, "photos", slug + ".jpg")):
        fn, sm = save_photo(slug, d)
        res["featured"] = (rel + fn, 1280, 720, PHOTOS[slug]["alt"])
        if sm: res["featured_sm"] = rel + sm
    else:
        fn = save(svg_featured(a, catname), d, "featured", 1280, 720)
        save(svg_featured(a, catname), d, "featured-640", 640, 360, quality=78)
        res["featured"] = (rel + fn, 1280, 720, f"Illustration for {headline(a)}: {key_fact(a)}, {catname} guide on Tareeqa")
        res["featured_sm"] = rel + fn.replace("featured", "featured-640")
    body = a["body"]
    if body:
        svg, w, h = svg_overview(a, catname)
        fn = save(svg, d, "overview", w, h)
        res["inline"]["overview"] = (rel + fn, w, h, f"At a glance: {headline(a)}, {key_fact(a)}")
    # process diagram from first ordered list
    m = re.search(r"<h2>([^<]*)</h2>(?:(?!<h2>).)*?<ol[^>]*>(.*?)</ol>", body, re.S)
    if m:
        steps = [plain(x) for x in re.findall(r"<li>(.*?)</li>", m.group(2), re.S)]
        steps = [re.sub(r"\s+", " ", s) for s in steps if s]
        steps = [(re.match(r"^(.{6,70}?[.!?:])\s", s + " ").group(1).rstrip(".:") if re.match(r"^(.{6,70}?[.!?:])\s", s + " ") else s) for s in steps]
        if len(steps) >= 3:
            svg, w, h = svg_steps(a, plain(m.group(1)), steps)
            fn = save(svg, d, "steps", w, h)
            res["inline"]["steps"] = (rel + fn, w, h, f"Step-by-step diagram: {plain(m.group(1))} ({len(steps)} steps)")
    # documents checklist
    m = re.search(r"<h2>([^<]*(?:[Dd]ocument|[Kk]aghzat|[Rr]equired|[Cc]hahiye|[Zz]aroori)[^<]*)</h2>(?:(?!<h2>).)*?<ul>(.*?)</ul>", body, re.S)
    if m:
        items = [re.sub(r"\s+", " ", plain(x)) for x in re.findall(r"<li>(.*?)</li>", m.group(2), re.S)]
        if len(items) >= 2:
            svg, w, h = svg_docs(a, plain(m.group(1)), items)
            fn = save(svg, d, "documents", w, h)
            res["inline"]["docs"] = (rel + fn, w, h, f"Checklist illustration: {plain(m.group(1))}")
    # fee chart from first table with money values
    for tm in re.finditer(r"(?:<h2>([^<]*)</h2>(?:(?!<h2>).)*?)?<table>(.*?)</table>", body, re.S):
        rows = []
        for tr in re.findall(r"<tr>(.*?)</tr>", tm.group(2), re.S):
            cells = [plain(c) for c in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", tr, re.S)]
            if len(cells) < 2: continue
            for c in cells[1:]:
                v = money(c)
                if v: rows.append((cells[0], v, c)); break
        if len(rows) >= 2:
            ttl = plain(tm.group(1) or "") or "Fee at a glance"
            svg, w, h = svg_fees(a, ttl if re.search(r"fee|charge|cost|amount|rate|tax", ttl, re.I) else "Fee at a glance", rows)
            fn = save(svg, d, "fees", w, h)
            res["inline"]["fees"] = (rel + fn, w, h, f"Fee chart: {ttl}")
            break
    return res
