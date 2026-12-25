#!/usr/bin/env python3
"""Static site generator for Tareeqa (Pakistan government services and how-to guides)."""
import os, json, html, sys, re, glob, shutil, datetime
from urllib.parse import quote
import yaml, markdown as _md

OUT = sys.argv[1]
SITE = "https://tareeqa.netlify.app"
NAME = "Tareeqa"
TAG = "Sarkari Kaam, Asaan Tareeqay Se"
DEFAULT_UPDATED = "2026-12-09"
CSS_VER = "7"
JS_VER = "4"
GA_ID = "G-SCG2G82X4Z"  # Google Analytics 4 measurement ID (public)
GA_VER = "2"
POLICY_UPDATED = "2026-12-23"  # change whenever the privacy policy text changes

CATS = {
    "nadra": ("NADRA & ID Card", "CNIC, NICOP, B-Form and family registration guides with the latest NADRA fees."),
    "passport": ("Passport & Travel", "Pakistani passport fees, documents and step-by-step application guides."),
    "bills": ("Bills & Utilities", "Check and pay electricity, gas and water bills online in Pakistan."),
    "tax": ("Tax & FBR", "FBR, NTN, filer status and income tax return guides in simple words."),
    "overseas": ("Overseas Pakistanis", "Guides for Pakistanis living abroad: passport renewal, POC, PTA phone registration, Roshan Digital Account, sending money and paying bills from abroad."),
    "services": ("Government Services", "Driving licence renewal, vehicle token tax, police character certificate, domicile and BISP 8171 guides."),
}
CAT_SHORT = {"nadra": "NADRA & Identity Cards", "passport": "Passport & Travel", "bills": "Bills & Utilities",
             "tax": "Tax & FBR", "overseas": "Overseas Pakistanis", "services": "Government Services"}

ARTICLES = []
URDU = {}; EXTRA = {}
_HERE = os.path.dirname(os.path.abspath(__file__))

def _render(md_text):
    h = _md.markdown(md_text, extensions=["tables", "sane_lists"])
    h = re.sub(r"<table>", '<div class="scroll"><table>', h)
    h = h.replace("</table>", "</table></div>")
    h = h.replace("<ol>", '<ol class="steps">')
    h = re.sub(r"<blockquote>\s*<p>(.*?)</p>\s*</blockquote>", r'<p class="note">\1</p>', h, flags=re.S)
    h = re.sub(r"<(td|th)>(\s*(?:Rs|\$|PKR)?\s*[\d][\d,.]*[^<]{0,12})</\1>", r'<\1 class="n">\2</\1>', h)
    h = re.sub(r'<a href="(https?://[^"]+)">', r'<a href="\1" target="_blank" rel="noopener nofollow">', h)
    return h

for _f in glob.glob(os.path.join(_HERE, "content", "articles", "*.md")):
    _t = open(_f, encoding="utf-8").read()
    _m = re.match(r"^---\s*\n(.*?)\n---\s*\n?(.*)$", _t, re.S)
    _fm = yaml.safe_load(_m.group(1)) or {}
    if _fm.get("draft"):
        continue
    _slug = os.path.splitext(os.path.basename(_f))[0]
    _faqs, _seen = [], set()
    for x in (_fm.get("faqs") or []):
        if x.get("q") and str(x["q"]) not in _seen:
            _seen.add(str(x["q"])); _faqs.append((str(x["q"]), str(x["a"])))
    ARTICLES.append(dict(slug=_slug, cat=_fm.get("category", "nadra"), title=str(_fm["title"]),
        desc=str(_fm.get("description", "")), summary=str(_fm.get("summary", "")),
        body=_render(_m.group(2)), order=float(_fm.get("order", 9999)),
        updated=str(_fm.get("updated") or DEFAULT_UPDATED), published=str(_fm.get("published") or _fm.get("updated") or DEFAULT_UPDATED), faqs=_faqs,
        sources=[(str(x["title"]), str(x["url"])) for x in (_fm.get("sources") or []) if x.get("url")],
        image=str(_fm.get("image") or ""), image_alt=str(_fm.get("image_alt") or ""), seo_title=str(_fm.get("seo_title") or "")))
    if _fm.get("urdu"):
        URDU[_slug] = str(_fm["urdu"])
ARTICLES.sort(key=lambda x: (x["order"], x["slug"]))
NEWEST = list(reversed(ARTICLES))
UPDATED = max(a["updated"] for a in ARTICLES)

def hdate(d):
    dt = datetime.date.fromisoformat(d); return f"{dt.day} {dt.strftime('%B %Y')}"
def sdate(d):
    dt = datetime.date.fromisoformat(d); return f"{dt.day} {dt.strftime('%b %Y')}"
def esc(s): return html.escape(s, quote=True)
def mins(a): return max(2, round(len(re.sub(r"<[^>]+>", " ", a["body"]).split()) / 200))

ICON = {
 "nadra": '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="2.5" y="5" width="19" height="14" rx="2.5"/><circle cx="8.5" cy="11" r="2.2"/><path d="M5.2 16c.7-1.8 1.9-2.6 3.3-2.6s2.6.8 3.3 2.6M14 10h4.5M14 13h4.5"/></svg>',
 "passport": '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="5" y="2.5" width="14" height="19" rx="2"/><circle cx="12" cy="10.5" r="3.6"/><path d="M8.4 10.5h7.2M12 6.9c1.6 1.6 1.6 5.6 0 7.2M12 6.9c-1.6 1.6-1.6 5.6 0 7.2M9 18h6"/></svg>',
 "bills": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 2.5h14v19l-2.4-1.5-2.3 1.5-2.3-1.5-2.3 1.5-2.3-1.5L5 21.5z"/><path d="M13 6l-3.6 5.4h3l-1.4 4.6 4-6h-3z"/></svg>',
 "tax": '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3.5" y="3.5" width="17" height="17" rx="2.5"/><path d="M8 16l8-8"/><circle cx="8.8" cy="8.8" r="1.5"/><circle cx="15.2" cy="15.2" r="1.5"/></svg>',
 "overseas": '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c3 2.6 3 15.4 0 18M12 3c-3 2.6-3 15.4 0 18"/></svg>',
 "services": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 9.5L12 4l9 5.5zM4 20h16M6 11.5v6M10 11.5v6M14 11.5v6M18 11.5v6"/></svg>',
}
I = {
 "search": '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/></svg>',
 "arrow": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>',
 "chev": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 9l6 6 6-6"/></svg>',
 "sun": '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>',
 "moon": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M20 14.5A8 8 0 019.5 4a8 8 0 1010.5 10.5z"/></svg>',
 "menu": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg>',
 "close": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg>',
 "clock": '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/></svg>',
 "cal": '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3.5" y="5" width="17" height="15" rx="2"/><path d="M3.5 10h17M8 3v4M16 3v4"/></svg>',
 "check": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>',
 "shield": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3l7.5 3v5.5c0 4.6-3.1 8.2-7.5 9.5-4.4-1.3-7.5-4.9-7.5-9.5V6z"/><path d="M8.5 12l2.5 2.5 4.5-5"/></svg>',
 "link": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M10 14a4.5 4.5 0 006.4 0l3-3a4.5 4.5 0 00-6.4-6.4l-1 1"/><path d="M14 10a4.5 4.5 0 00-6.4 0l-3 3a4.5 4.5 0 006.4 6.4l1-1"/></svg>',
 "ext": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M14 4h6v6M20 4l-9 9M18 14v5a1 1 0 01-1 1H5a1 1 0 01-1-1V7a1 1 0 011-1h5"/></svg>',
 "info": '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M12 11v6M12 7.5v.5"/></svg>',
 "list": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9 6h11M9 12h11M9 18h11M4.5 6h.5M4.5 12h.5M4.5 18h.5"/></svg>',
 "wa": '<svg viewBox="0 0 24 24" aria-hidden="true" class="fill"><path d="M12 2.2a9.7 9.7 0 00-8.4 14.6L2.3 21.8l5.1-1.3A9.7 9.7 0 1012 2.2zm0 17.7a8 8 0 01-4.1-1.1l-.3-.2-3 .8.8-2.9-.2-.3A8 8 0 1112 19.9zm4.4-6c-.2-.1-1.4-.7-1.7-.8s-.4-.1-.5.1l-.8.9c-.1.2-.3.2-.5.1a6.5 6.5 0 01-3.2-2.8c-.2-.4.2-.4.7-1.3.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.5-.4h-.5a.9.9 0 00-.7.3 2.8 2.8 0 00-.9 2.1 4.9 4.9 0 001 2.6 11.2 11.2 0 004.3 3.8c1.6.7 2.2.7 3 .6a2.6 2.6 0 001.7-1.2 2.1 2.1 0 00.1-1.2c0-.1-.2-.2-.5-.3z"/></svg>',
 "fb": '<svg viewBox="0 0 24 24" aria-hidden="true" class="fill"><path d="M13.5 21v-7.5H16l.4-3h-2.9V8.6c0-.9.3-1.5 1.5-1.5h1.5V4.4a20 20 0 00-2.3-.1c-2.2 0-3.8 1.4-3.8 3.9v2.3H8v3h2.4V21z"/></svg>',
 "x": '<svg viewBox="0 0 24 24" aria-hidden="true" class="fill"><path d="M17.8 3h3.1l-6.8 7.7L22 21h-6.2l-4.9-6.4L5.3 21H2.2l7.2-8.3L1.8 3h6.4l4.4 5.8zm-1.1 16.2h1.7L7.4 4.7H5.6z"/></svg>',
 "li": '<svg viewBox="0 0 24 24" aria-hidden="true" class="fill"><path d="M4.98 3.5a2.5 2.5 0 11-.02 5 2.5 2.5 0 01.02-5zM3 9.5h4V21H3zM9.5 9.5h3.8v1.6h.1c.5-1 1.8-2 3.8-2 4 0 4.8 2.6 4.8 6V21h-4v-5.2c0-1.2 0-2.8-1.7-2.8s-2 1.3-2 2.7V21h-4z"/></svg>',
}
_MARK = ('<defs><linearGradient id="tqbg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#163d6e"/><stop offset=".55" stop-color="#0b1f3a"/></linearGradient>'
         '<linearGradient id="tqck" x1="0" y1="1" x2="1" y2="0"><stop offset="0" stop-color="#16a46c"/><stop offset="1" stop-color="#6ff0b8"/></linearGradient></defs>'
         '<rect width="48" height="48" rx="14" fill="url(#tqbg)"/>'
         '<path d="M13 14.5h22M24 14.5v14" stroke="#fff" stroke-width="5" stroke-linecap="round"/>'
         '<path d="M24 28.5l5 5L39 21" stroke="url(#tqck)" stroke-width="5" fill="none" stroke-linecap="round" stroke-linejoin="round"/>')
LOGO = f'<svg class="logo" viewBox="0 0 48 48" width="38" height="38" aria-hidden="true">{_MARK}</svg>'
FAVICON = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48">{_MARK}</svg>'

ORG = {"@type": "Organization", "name": NAME, "url": SITE + "/", "logo": SITE + "/favicon.svg", "email": "tareeqaguide@gmail.com"}
POPULAR = [("CNIC Renewal Fee", "cnic renewal fee"), ("Passport Fee", "passport fee"),
           ("Electricity Bill Check", "electricity bill check"), ("FBR Filer Status", "fbr filer status"),
           ("NICOP Application", "nicop")]
SMS_SRC = {"9966": ("https://www.fbr.gov.pk/", "FBR (fbr.gov.pk)"), "668": ("https://www.pta.gov.pk/", "PTA (pta.gov.pk)"),
           "8171": ("https://8171.bisp.gov.pk/", "BISP (8171.bisp.gov.pk)"), "8484": ("https://dirbs.pta.gov.pk/", "PTA DIRBS (dirbs.pta.gov.pk)"),
           "9988": ("https://dgip.gov.pk/updates/sms-passport-tracking-system.php", "DGI&P (dgip.gov.pk)"), "8400": ("https://id.nadra.gov.pk/", "NADRA (nadra.gov.pk)")}
def count(k): return sum(1 for a in ARTICLES if a["cat"] == k)
def guides(n): return f"{n} guide" + ("" if n == 1 else "s")
def chips_html(): return "".join(f'<button type="button" class="chip" data-q="{esc(q)}">{esc(t)}</button>' for t, q in POPULAR)

CAT_INTRO = {
    "nadra": ("Most NADRA work starts with your CNIC: renewing it before it expires, getting a duplicate after a loss, or registering children with a B-Form (CRC). Overseas Pakistanis use the NICOP instead of a CNIC.",
              "Each guide lists the current NADRA fee for normal, urgent and executive service, the documents to bring, and whether you can apply online through Pak ID or must visit a NADRA centre."),
    "passport": ("Pakistani passports are issued by the Directorate General of Immigration and Passports (DGI&P). Fees depend on the number of pages, validity and normal or urgent processing.",
                 "These guides cover the passport fee table, renewal online and from abroad, child passports, a lost passport and tracking your application by SMS 9988 or online.",
                 "Before you apply, check that your CNIC is valid and your details match, because the passport is made from your NADRA record. Children need a B-Form, and a parent must come with them."),
    "bills": ("Every government power company (LESCO, MEPCO, IESCO, FESCO, GEPCO, PESCO, HESCO) prints its bills through PITC, so the duplicate bill is found with the 14-digit reference number. Karachi uses K-Electric, and gas bills come from SNGPL or SSGC.",
              "Pick your company below to see which districts it serves, how to download the duplicate bill, how to pay it online and who to call for complaints."),
    "tax": ("FBR guides in simple words: how to get an NTN on IRIS, how to become a filer, and how to check if you are on the Active Taxpayer List (ATL) by SMS 9966 or online.",
            "Being a filer lowers the withholding tax you pay on property, vehicles, bank withdrawals and more, so it is worth doing even on a small income.",
            "Start with the NTN guide if you are new to FBR. Once you have an NTN, the filer guide explains how to file your yearly income tax return on IRIS before the deadline, usually 30 September, and how your name is added to the ATL after filing.",
            "Salaried people, freelancers, shopkeepers and overseas Pakistanis with income or property in Pakistan can all use these guides. Each one lists the documents you need, the steps on IRIS or the Tax Asaan app, and common mistakes to avoid."),
    "overseas": ("Guides for Pakistanis living abroad: renewing a passport from outside Pakistan, the Pakistan Origin Card (POC) and NICOP, registering a phone with PTA, opening a Roshan Digital Account, sending money home and paying family bills.",
                 "Each guide says what you can do online from abroad and what needs a visit to an embassy, a consulate or an office in Pakistan."),
    "services": ("Provincial and local services that people search for most: driving licence renewal, vehicle token tax, police character certificate, domicile certificate and the BISP 8171 programme.",
                 "Rules differ by province. These guides mostly cover Punjab, and we note the date we last checked each fee."),
}

# ---------------------------------------------------------------- layout
def page(path, title, desc, body, schema=None, depth=0, og_type="website", extra_head="", noindex=False, bodycls=""):
    r = "../" * depth
    canonical = SITE + "/" + ("" if path == "index.html" else path)
    sch = "".join(f'<script type="application/ld+json">{json.dumps(s, ensure_ascii=False)}</script>' for s in (schema or []))
    dd = "".join(f'<a class="ddi" href="{r}category/{k}.html" role="menuitem"><span class="ico c-{k}">{ICON[k]}</span>'
                 f'<span><strong>{esc(CAT_SHORT[k])}</strong><small>{guides(count(k))}</small></span></a>' for k in CATS)
    fcats = "".join(f'<li><a href="{r}category/{k}.html">{esc(CAT_SHORT[k])}</a></li>' for k in CATS)
    fpop = "".join(f'<li><a href="{r}articles/{s}.html">{esc(t)}</a></li>' for s, t in [
        ("cnic-renewal-fee-and-process", "CNIC renewal fee"), ("passport-fee-pakistan", "Passport fee"),
        ("check-electricity-bill-online", "Electricity bill check"), ("check-fbr-active-taxpayer-status", "FBR filer (ATL) status"),
        ("nicop-fee-2026", "NICOP fee"), ("bisp-8171-check-online-cnic", "BISP 8171 check")])
    # Not on the search page: its address and history hold whatever the visitor typed
    ga = "" if path == "search.html" else f'<script src="{r}analytics.js?v={GA_VER}" data-ga="{GA_ID}" data-host="{SITE.split("//")[1]}" defer></script>\n'
    robots = "noindex,follow" if noindex else "index,follow,max-image-preview:large"
    sfx = f" | {NAME}"
    if title.endswith(sfx) and len(title) > 60:
        title = title[:-len(sfx)]  # keep <title> near Google's ~60 char display limit
    return f"""<!DOCTYPE html>
<html lang="en" data-theme="light">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{canonical}">
<meta name="robots" content="{robots}">
<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="{NAME}">
<meta property="og:locale" content="en_PK">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{SITE}/og-image.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{NAME}: {TAG}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(title)}">
<meta name="twitter:description" content="{esc(desc)}">
<meta name="twitter:image" content="{SITE}/og-image.png">
<meta name="theme-color" content="#0b1f3a">
{extra_head}<script>(function(){{try{{var t=localStorage.getItem('theme');if(!t)t=matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light';document.documentElement.setAttribute('data-theme',t)}}catch(e){{}}}})()</script>
<link rel="icon" href="{r}favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Plus+Jakarta+Sans:wght@600;700;800&display=swap">
<link rel="stylesheet" href="{r}style.css?v={CSS_VER}">
<script src="{r}app.js?v={JS_VER}" defer></script>
{ga}{sch}
</head>
<body class="{bodycls}" data-root="{r}">
<a class="skip" href="#main">Skip to content</a>
<header class="hdr" id="top"><div class="wrap hdrin">
<a class="brand" href="{r}index.html" aria-label="{NAME} home">{LOGO}<span class="bname"><span>Taree<span class="q">qa</span></span><small>{TAG}</small></span></a>
<nav class="nav" id="nav" aria-label="Main">
<a class="navl" href="{r}index.html">Home</a>
<div class="dd"><button class="navl ddbtn" aria-expanded="false" aria-haspopup="true" aria-controls="ddmenu">Categories {I['chev']}</button>
<div class="ddmenu" id="ddmenu" role="menu">{dd}<a class="ddall" href="{r}blog.html" role="menuitem">View all {len(ARTICLES)} guides {I['arrow']}</a></div></div>
<a class="navl" href="{r}blog.html">Latest Guides</a>
<a class="navl" href="{r}about.html">About Us</a>
<a class="navl" href="{r}contact.html">Contact</a>
</nav>
<div class="hdract">
<button class="sbtn" data-open-search aria-label="Search guides">{I['search']}<span>Search guides</span><kbd>Ctrl K</kbd></button>
<button class="ibtn" id="theme" aria-label="Switch dark or light mode"><span class="sun">{I['sun']}</span><span class="moon">{I['moon']}</span></button>
<button class="ibtn menu" id="menubtn" aria-label="Open menu" aria-expanded="false" aria-controls="nav">{I['menu']}</button>
</div></div></header>
<main id="main">
{body}
</main>
<section class="news" id="newsletter"><div class="wrap newsin">
<div><span class="eyebrow light">Newsletter</span><h2>Fee badli? Naya rule aaya? Sab se pehle jaanein.</h2>
<p>Get one short email when an important fee or process changes. No spam, unsubscribe any time.</p>
<svg class="nill" viewBox="0 0 320 150" aria-hidden="true"><rect x="40" y="30" width="200" height="120" rx="16" fill="#fff" fill-opacity=".1" stroke="#5ee3a6" stroke-opacity=".5" stroke-width="2"/><path d="M40 46l100 62 100-62" fill="none" stroke="#5ee3a6" stroke-width="3" stroke-linejoin="round"/><circle cx="236" cy="38" r="26" fill="#16845B"/><path d="M224 38l8 8 16-17" stroke="#fff" stroke-width="4" fill="none" stroke-linecap="round" stroke-linejoin="round"/><path d="M262 92l46-18-12 40-12-14z" fill="#fff" fill-opacity=".85"/><path d="M262 92l22 8" stroke="#10243A" stroke-width="2"/><circle cx="20" cy="120" r="5" fill="#5ee3a6" fill-opacity=".6"/><circle cx="296" cy="140" r="4" fill="#fff" fill-opacity=".4"/></svg></div>
<form class="nform" name="newsletter" method="POST" data-netlify="true" netlify-honeypot="company" action="{r}thank-you.html">
<input type="hidden" name="form-name" value="newsletter">
<p class="hp"><label>Company <input name="company" tabindex="-1" autocomplete="off"></label></p>
<label class="sr" for="nemail">Email address</label>
<div class="nrow"><input id="nemail" type="email" name="email" required placeholder="aap@example.com" autocomplete="email"><button type="submit">Subscribe</button></div>
<p class="nmsg" role="status" aria-live="polite"></p>
</form></div></section>
<footer class="ftr"><div class="wrap">
<div class="fgrid">
<div class="fabout"><a class="brand" href="{r}index.html">{LOGO}<span class="bname"><span>Taree<span class="q">qa</span></span><small>{TAG}</small></span></a>
<p>Free, independent step-by-step guides for Pakistani government services: CNIC, passport, bills, FBR tax and more. Every fee is dated and checked against official sources.</p></div>
<div><h3>Categories</h3><ul>{fcats}</ul></div>
<div><h3>Popular guides</h3><ul>{fpop}</ul></div>
<div><h3>{NAME}</h3><ul><li><a href="{r}about.html">About us</a></li><li><a href="{r}contact.html">Contact</a></li><li><a href="{r}blog.html">All guides</a></li><li><a href="{r}privacy-policy.html">Privacy Policy</a></li><li><a href="{r}disclaimer.html">Disclaimer</a></li><li><a href="{r}sitemap.xml">Sitemap</a></li></ul></div>
</div>
<div class="fbot"><p>© 2026 {NAME}. Not a government website. Fees and rules can change, so always confirm on the official website before you pay or apply.</p><a class="totop" href="#top">Back to top ↑</a></div>
</div></footer>
<div class="sov" id="sov" hidden><div class="sbox" role="dialog" aria-modal="true" aria-label="Search guides">
<div class="sfield">{I['search']}<input id="sovq" type="search" placeholder="Search: CNIC fee, passport, bijli bill, filer…" autocomplete="off" aria-label="Search guides" aria-controls="sovres"><button class="ibtn" data-close-search aria-label="Close search">{I['close']}</button></div>
<div class="sres" id="sovres" role="listbox"></div>
<div class="shint"><span>Popular:</span>{chips_html()}</div>
</div></div>
</body>
</html>
"""

import imagegen
IMG = {}
def _imgs():
    for a in ARTICLES:
        IMG[a["slug"]] = imagegen.make_article_images(a, CAT_SHORT[a["cat"]], OUT, None)

def thumb(a, big=False, r="", eager=False):
    k = a["cat"]
    im = IMG.get(a["slug"], {}).get("featured")
    if im:
        src, w, h, alt = im
        sm = IMG[a["slug"]].get("featured_sm")
        ss = f' srcset="{r}{sm} 640w, {r}{src} 1280w" sizes="(max-width:760px) 100vw, {"760px" if big else "400px"}"' if sm else ""
        ld = 'fetchpriority="high"' if eager else 'loading="lazy"'
        return (f'<div class="thumb img t-{k}{" big" if big else ""}"><img src="{r}{src}"{ss} width="{w}" height="{h}" alt="{esc(alt)}" {ld} decoding="async"></div>')
    return (f'<div class="thumb t-{k}{" big" if big else ""}" aria-hidden="true"><span class="tpat"></span>'
            f'<span class="tico">{ICON[k]}</span>' + (f'<span class="tlabel">{esc(CAT_SHORT[k])}</span>' if big else '') + '</div>')

def photo_credit(c, tag="p"):
    """Attribution line for a photo from content/photos.yml (author, source and licence)."""
    if not c: return ""
    lic = f'<a href="{esc(c["license_url"])}" target="_blank" rel="noopener nofollow">{esc(c["license"])}</a>'
    return (f'<{tag} class="pcredit">Photo: <a href="{esc(c["source"])}" target="_blank" rel="noopener nofollow">{esc(c["author"])}</a>, '
            f'{lic}, cropped</{tag}>')

def card(a, r):
    k = a["cat"]
    return (f'<article class="card reveal" data-cat="{k}"><a class="cardlink" href="{r}articles/{a["slug"]}.html">'
            f'{thumb(a, False, r)}<div class="cbody"><div class="cmeta"><span class="pill c-{k}">{esc(CAT_SHORT[k])}</span>'
            f'<time datetime="{a["updated"]}">{sdate(a["updated"])}</time></div>'
            f'<h3>{esc(a["title"])}</h3><p>{esc(a["summary"])}</p><span class="more">Read more {I["arrow"]}</span></div></a></article>')

def rowcard(a, r=""):
    k = a["cat"]
    return (f'<a class="rcard reveal" href="{r}articles/{a["slug"]}.html"><span class="rthumb">{thumb(a, False, r)}</span>'
            f'<span class="rbody"><span class="cmeta"><span class="pill c-{k}">{esc(CAT_SHORT[k])}</span><span class="upd">{I["cal"]}Updated {sdate(a["updated"])}</span></span>'
            f'<strong>{esc(a["title"])}</strong></span></a>')

def write(path, text):
    full = os.path.join(OUT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(text)

def crumbs(items):
    out = [f'<li><a href="{h}">{esc(n)}</a></li>' if h else f'<li aria-current="page">{esc(n)}</li>' for n, h in items]
    return f'<nav class="crumbs" aria-label="Breadcrumb"><ol>{"".join(out)}</ol></nav>'

def crumb_schema(items):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": u} for i, (n, u) in enumerate(items)]}

# ---------------------------------------------------------------- home
import math as _m
_PK = open(os.path.join(_HERE, "static", "pkmap.path")).read().strip()
def _pkxy(lon, lat):
    k = _m.cos(_m.radians(30)); sx = 360 / ((77.048633 - 60.843359) * k)
    return ((lon - 60.843359) * k * sx, (37.03667 - lat) * sx)
_cities = "".join(f'<g class="city" style="animation-delay:{d}s"><circle cx="{x:.1f}" cy="{y:.1f}" r="9" fill="#5ee3a6" fill-opacity=".18"/><circle cx="{x:.1f}" cy="{y:.1f}" r="3.6" fill="#7ee2b4"/></g>'
    for (x, y), d in [(_pkxy(73.05, 33.68), 0), (_pkxy(74.35, 31.55), .8), (_pkxy(67.0, 24.86), 1.6), (_pkxy(71.5, 34.0), 2.4), (_pkxy(67.0, 30.18), 3.2)])
HERO_SCENE = f"""<svg class="hscene" viewBox="0 0 470 520" aria-hidden="true">
<defs><radialGradient id="mglow" cx="50%" cy="45%" r="55%"><stop offset="0" stop-color="#16845B" stop-opacity=".55"/><stop offset=".6" stop-color="#16845B" stop-opacity=".12"/><stop offset="1" stop-color="#16845B" stop-opacity="0"/></radialGradient>
<linearGradient id="mfill" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5ee3a6" stop-opacity=".30"/><stop offset="1" stop-color="#16845B" stop-opacity=".12"/></linearGradient>
<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#d8f3e6" stop-opacity=".5"/><stop offset="1" stop-color="#d8f3e6" stop-opacity=".12"/></linearGradient></defs>
<ellipse cx="235" cy="215" rx="240" ry="230" fill="url(#mglow)"/>
<g transform="translate(55 30)"><path d="{_PK}" fill="url(#mfill)" stroke="#5ee3a6" stroke-opacity=".75" stroke-width="1.6" stroke-linejoin="round"/>{_cities}</g>
<g class="skyline" fill="url(#sky)">
<rect x="0" y="498" width="470" height="22"/>
<path d="M40 498v-34h4v-8h70v8h4v34z M50 470h6v24h-6z M64 470h6v24h-6z M78 470h6v24h-6z M92 470h6v24h-6z M106 470h6v24h-6z M34 456h96v-5h-96z"/>
<path d="M150 498l4-34h22l4 34z M158 464l3-64h8l3 64z M163 400l2-26 2 26z M146 498h40v-6h-40z"/>
<path d="M205 498l48-62 48 62z M210 498v-66h3v66z M216 432l-1.5-20h3z M293 498v-66h3v66z M299 432l-1.5-20h3z M196 498v-84h3v84z M202 414l-1.5-22h3z M307 498v-84h3v84z M313 414l-1.5-22h3z"/>
<path d="M330 498v-28h120v28z M326 470h128v-6h-128z M340 474h5v22h-5z M354 474h5v22h-5z M368 474h5v22h-5z M382 474h5v22h-5z M396 474h5v22h-5z M410 474h5v22h-5z M424 474h5v22h-5z M380 464v-14h20v14z"/>
</g>
<g transform="translate(322 278) scale(1.12)"><g class="hperson">
<ellipse cx="70" cy="214" rx="66" ry="8" fill="#000" fill-opacity=".25"/>
<path d="M22 214c0-70 10-118 48-126 38 8 48 56 48 126z" fill="#16845B"/>
<path d="M70 92c-14 3-22 12-25 26l25 18 25-18c-3-14-11-23-25-26z" fill="#127550"/>
<path d="M40 214c2-40 6-70 14-90M100 214c-2-40-6-70-14-90" stroke="#0f6646" stroke-width="2" fill="none"/>
<path d="M36 40c0-26 15-42 34-42s34 16 34 42c0 18-6 34-14 46H50c-8-12-14-28-14-46z" fill="#e8f2ec"/>
<ellipse cx="70" cy="44" rx="20" ry="24" fill="#c98e63"/>
<path d="M50 34c2-16 12-24 20-24s18 8 20 24c-6-8-14-11-20-11s-14 3-20 11z" fill="#2b1a12"/>
<path d="M36 40c0-26 15-42 34-42s34 16 34 42c-4-18-16-30-34-30S40 22 36 40z" fill="#d7e8de"/>
<circle cx="63" cy="46" r="2" fill="#2b1a12"/><circle cx="77" cy="46" r="2" fill="#2b1a12"/><path d="M64 57c4 3 8 3 12 0" stroke="#7a4a2e" stroke-width="2" fill="none" stroke-linecap="round"/>
<path d="M44 128c-10 18-8 36 6 44l22-20" fill="none" stroke="#16845B" stroke-width="16" stroke-linecap="round"/>
<path d="M96 128c10 18 8 36-6 44l-22-20" fill="none" stroke="#16845B" stroke-width="16" stroke-linecap="round"/>
<rect x="52" y="118" width="36" height="62" rx="7" fill="#10243A" transform="rotate(-8 70 150)"/>
<rect x="56" y="124" width="28" height="48" rx="4" fill="#fff" transform="rotate(-8 70 150)"/>
<g transform="rotate(-8 70 150)"><rect x="60" y="130" width="10" height="10" rx="3" fill="#16845B"/><path d="M62 135l2.5 2.5 4-4.5" stroke="#fff" stroke-width="1.6" fill="none"/><rect x="60" y="145" width="20" height="3" rx="1.5" fill="#cfd8e3"/><rect x="60" y="152" width="16" height="3" rx="1.5" fill="#dfe6ee"/><rect x="60" y="160" width="20" height="6" rx="3" fill="#16845B"/></g>
<circle cx="56" cy="166" r="8" fill="#c98e63"/><circle cx="86" cy="160" r="8" fill="#c98e63"/>
</g></g>
</svg>"""
hero_visual = f"""<div class="hvis" aria-hidden="true">{HERO_SCENE}
<div class="hcard h1c"><div class="hc-top"><span class="ico c-nadra">{ICON['nadra']}</span><span><strong>CNIC renewal fee</strong><small>NADRA smart card, 2026</small></span></div>
<div class="feerow"><span>Normal</span><b>Rs 400</b></div><div class="feerow"><span>Urgent</span><b>Rs 1,150</b></div><div class="feerow"><span>Executive</span><b>Rs 2,150</b></div></div>
<div class="hcard h2c"><div class="hc-top"><span class="ico c-tax">{ICON['tax']}</span><span><strong>FBR ATL status</strong><small>SMS to 9966</small></span></div>
<div class="sms">ATL &lt;13-digit CNIC&gt;</div><div class="ok">{I['check']} Reply in seconds</div></div>
<div class="hcard h3c"><div class="hc-top"><span class="ico c-passport">{ICON['passport']}</span><span><strong>E-passport, 36 pages</strong><small>5-year validity</small></span></div>
<div class="feerow"><span>Normal</span><b>Rs 9,000</b></div><div class="feerow"><span>Urgent</span><b>Rs 15,000</b></div></div>
<div class="hbadge">{I['shield']}<span>Official sources checked</span></div>
</div>"""

cats_html = "".join(f"""<a class="catcard reveal" href="category/{k}.html"><span class="ico lg c-{k}">{ICON[k]}</span>
<h3>{esc(CAT_SHORT[k])}</h3><p>{esc(v[1])}</p><span class="catfoot"><span>{guides(count(k))}</span>{I['arrow']}</span></a>""" for k, v in CATS.items())
feat = NEWEST[0]
_imgs()
featured_html = f"""<article class="feat reveal"><a class="cardlink" href="articles/{feat['slug']}.html">{thumb(feat, True, '', True)}
<div class="fbody"><div class="cmeta"><span class="pill c-{feat['cat']}">{esc(CAT_SHORT[feat['cat']])}</span><time datetime="{feat['updated']}">{sdate(feat['updated'])}</time><span>{mins(feat)} min read</span></div>
<h3>{esc(feat['title'])}</h3><p>{esc(feat['summary'])}</p><span class="more">Read the full guide {I['arrow']}</span></div></a></article>"""
side_html = "".join(f"""<a class="mini reveal" href="articles/{a['slug']}.html"><span class="mthumb">{thumb(a)}</span><span class="mtxt">
<span class="cmeta"><span class="pill c-{a['cat']}">{esc(CAT_SHORT[a['cat']])}</span><time datetime="{a['updated']}">{sdate(a['updated'])}</time></span>
<strong>{esc(a['title'])}</strong><span class="more">Read more {I['arrow']}</span></span></a>""" for a in NEWEST[1:4])
home_body = f"""
<section class="hero"><div class="hpat" aria-hidden="true"></div><div class="hglow" aria-hidden="true"></div><div class="wrap heroin">
<div class="htext">
<span class="eyebrow">{I['check']} Fees last checked {hdate(UPDATED)}</span>
<h1>Pakistan Ke Sarkari Kaam, <span class="hl">Ab Aur Bhi Aasaan</span></h1>
<p class="lead">CNIC, Passport, NADRA, FBR aur Government Services ke complete step-by-step guides ek hi jagah.</p>
<form class="hsearch" role="search" action="search.html" method="get" autocomplete="off">
<label class="sr" for="hq">Search all guides</label>
<span class="hs-ico">{I['search']}</span>
<input id="hq" name="q" type="search" placeholder="Search CNIC renewal fee, passport, bijli bill…" aria-controls="hsug" aria-autocomplete="list">
<button type="submit">Search</button>
<div class="sug" id="hsug" role="listbox" hidden></div>
</form>
<div class="pop"><span>Popular:</span>{chips_html()}</div>
<div class="hcta"><a class="btn primary" href="#categories">Browse categories {I['arrow']}</a><a class="btn ghost" href="blog.html">Latest updates</a></div>
</div>
{hero_visual}
</div>

</section>

<section class="statband"><div class="wrap"><ul class="scards">
<li class="reveal"><span class="sico c-nadra">{I['list']}</span><div><b>{len(ARTICLES)}+</b><span>Helpful Guides</span></div></li>
<li class="reveal"><span class="sico c-passport">{ICON['services']}</span><div><b>{len(CATS)}</b><span>Main Categories</span></div></li>
<li class="reveal"><span class="sico c-tax">{I['shield']}</span><div><b>Free</b><span>Information Access</span></div></li>
</ul></div></section>

<section class="sec" id="categories"><div class="wrap">
<div class="shead"><div><span class="eyebrow">Categories</span><h2>Kaunsa kaam karna hai?</h2><p>Pick a category to see every guide and fee table in one place.</p></div></div>
<div class="cats">{cats_html}</div></div></section>

<section class="sec alt" id="latest"><div class="wrap">
<div class="shead"><div><span class="eyebrow">Latest guides</span><h2>Naye aur update kiye gaye guides</h2><p>Freshly written and re-checked guides, newest first.</p></div><a class="btn ghost sm" href="blog.html">View all {I['arrow']}</a></div>
<div class="flay">{featured_html}<div class="side">{side_html}</div></div>
</div></section>

<section class="sec" id="popular"><div class="wrap">
<div class="shead"><div><span class="eyebrow">Popular searches</span><h2>Log sab se zyada kya dhoondte hain</h2></div></div>
<div class="psearch">{"".join(f'<a class="pchip reveal" href="search.html?q={esc(q).replace(" ","+")}">{I["search"]}<span>{esc(t)}</span></a>' for t, q in POPULAR + [("Passport Renewal Abroad","passport renewal"),("Domicile Certificate","domicile"),("Vehicle Token Tax","token tax"),("BISP 8171","bisp 8171"),("Roshan Digital Account","roshan digital"),("Driving Licence","driving licence"),("Police Certificate","police certificate")])}</div>
</div></section>

<section class="sec alt" id="recent"><div class="wrap">
<div class="shead"><div><span class="eyebrow">Recently updated</span><h2>Recently updated guides</h2><p>Every guide shows the date its fees and steps were last checked.</p></div></div>
<div class="rlist">{"".join(rowcard(a) for a in sorted(NEWEST[4:], key=lambda x: (x["updated"], x["order"]), reverse=True)[:8])}</div>
<div class="center"><a class="btn primary" href="blog.html">See all {len(ARTICLES)} guides {I['arrow']}</a></div>
</div></section>

<section class="sec"><div class="wrap">
<div class="shead"><div><span class="eyebrow">How it works</span><h2>Teen asaan qadam</h2></div></div>
<ol class="how">
<li class="reveal"><span class="hn">1</span><span class="hico">{I['search']}</span><h3>Apna Topic Search Karein</h3><p>Type what you need in English or Roman Urdu: "shanakhti card fee", "bijli bill", "filer".</p></li>
<li class="reveal"><span class="hn">2</span><span class="hico">{I['list']}</span><h3>Complete Guide Parhein</h3><p>Each guide lists the fee, the documents you need and every click, in order.</p></li>
<li class="reveal"><span class="hn">3</span><span class="hico">{I['check']}</span><h3>Instructions Follow Karein</h3><p>We link the official website and the source for every fee, so you can double-check before you pay.</p></li>
</ol></div></section>

<section class="sec alt" id="why"><div class="wrap">
<div class="shead"><div><span class="eyebrow">Why Tareeqa</span><h2>Why choose Tareeqa</h2><p>Built to make government information simple, honest and easy to act on.</p></div></div>
<div class="why">
<div class="wcard reveal"><span class="sico c-nadra">{I['shield']}</span><h3>Official sources checked</h3><p>Every fee and rule is checked against the official website or a trusted news source, with the date we checked it.</p></div>
<div class="wcard reveal"><span class="sico c-passport">{I['cal']}</span><h3>Dates you can trust</h3><p>Each guide shows when it was last checked, so you know how fresh the information is.</p></div>
<div class="wcard reveal"><span class="sico c-tax">{I['list']}</span><h3>Step by step</h3><p>Fees, documents and every step in order, in simple English and Roman Urdu.</p></div>
<div class="wcard reveal"><span class="sico c-overseas">{I['check']}</span><h3>Free, no sign-up</h3><p>All guides are free to read. No account, no fees, no hidden charges.</p></div>
</div></div></section>

<section class="sec" id="faq"><div class="wrap narrow">
<div class="shead"><div><span class="eyebrow">FAQ</span><h2>Frequently asked questions</h2></div></div>
<div class="faq">
<details class="qa"><summary>Kya Tareeqa ek sarkari website hai?</summary><div class="answer"><p>Nahi. Tareeqa ek independent information website hai. Hum official sources se maloomat check karte hain, lekin hum kisi government department ka hissa nahi hain.</p></div></details>
<details class="qa"><summary>Fees kitni baar check hoti hain?</summary><div class="answer"><p>Har guide par likha hota hai ke us ki fees aur steps aakhri baar kab check kiye gaye. Apply karne se pehle official website par zaroor confirm karein.</p></div></details>
<details class="qa"><summary>Kya guides parhne ke paise lagte hain?</summary><div class="answer"><p>Nahi, saare guides bilkul free hain aur koi sign-up nahi chahiye.</p></div></details>
<details class="qa"><summary>Mujhe apna topic nahi mil raha, kya karoon?</summary><div class="answer"><p>Upar search bar mein English ya Roman Urdu mein likhein, ya <a href="contact.html">contact page</a> se humein bata dein.</p></div></details>
</div></div></section>
"""
home_schema = [{"@context": "https://schema.org", "@type": "WebSite", "name": NAME, "alternateName": TAG, "url": SITE + "/",
                "description": "Step-by-step guides for Pakistani government services: CNIC, passport, bills, FBR and more.", "inLanguage": "en-PK",
                "potentialAction": {"@type": "SearchAction", "target": {"@type": "EntryPoint", "urlTemplate": SITE + "/search.html?q={search_term_string}"}, "query-input": "required name=search_term_string"}},
               dict({"@context": "https://schema.org"}, **ORG),
               {"@context": "https://schema.org", "@type": "ItemList", "name": "Latest guides", "itemListElement": [
                   {"@type": "ListItem", "position": i + 1, "url": f"{SITE}/articles/{a['slug']}.html", "name": a["title"]} for i, a in enumerate(NEWEST[:10])]}]
write("index.html", page("index.html", f"{NAME}: CNIC, NADRA, Passport & FBR Guides Pakistan",
                         "Step-by-step guides for Pakistani government services: CNIC renewal fee, passport fee, electricity bill check, FBR filer status, NICOP and more.",
                         home_body, home_schema, bodycls="home"))

# ---------------------------------------------------------------- articles
for a in ARTICLES:
    path = f"articles/{a['slug']}.html"
    url = f"{SITE}/{path}"
    k = a["cat"]; cname = CAT_SHORT[k]
    heads = []
    def _hid(m):
        t = re.sub('<[^>]+>', '', m.group(1)); hid = re.sub('[^a-z0-9]+', '-', t.lower()).strip('-')[:60] or "section"
        base, n = hid, 2
        while hid in [h for h, _ in heads]: hid = f"{base}-{n}"; n += 1
        heads.append((hid, t)); return f'<h2 id="{hid}">{m.group(1)}</h2>'
    raw = a["body"] + EXTRA.get(a["slug"], "")
    inl = IMG.get(a["slug"], {}).get("inline", {})
    def _fig(t):
        src, w, h, alt = t
        return f'<figure class="afig"><img src="../{src}" width="{w}" height="{h}" alt="{esc(alt)}" loading="lazy" decoding="async"><figcaption>{esc(alt)}</figcaption></figure>'
    if "overview" in inl:
        hs = [mm.start() for mm in re.finditer(r"<h2>", raw)]
        pos = hs[1] if len(hs) > 1 else (hs[0] if hs else 0)
        raw = raw[:pos] + _fig(inl["overview"]) + raw[pos:]
    if "steps" in inl: raw = raw.replace('<ol class="steps">', _fig(inl["steps"]) + '<ol class="steps">', 1)
    if "docs" in inl:
        mm = re.search(r"<h2>[^<]*(?:[Dd]ocument|[Kk]aghzat|[Rr]equired|[Cc]hahiye|[Zz]aroori)[^<]*</h2>(?:(?!<h2>).)*?</ul>", raw, re.S)
        if mm: raw = raw[:mm.end()] + _fig(inl["docs"]) + raw[mm.end():]
    if "fees" in inl and "</table></div>" in raw: raw = raw.replace("</table></div>", "</table></div>" + _fig(inl["fees"]), 1)
    body_html = re.sub(r'<h2>(.*?)</h2>', _hid, raw)
    def _osrc(m):
        blk = m.group(0); txt = re.sub(r"<[^>]+>", "", blk)
        if not re.search(r"\b(sms|send|bhej|bhejein|karein)\b", txt, re.I) or 'class="osrc"' in blk: return blk
        for code, (url, lab) in SMS_SRC.items():
            if re.search(r"\b" + code + r"\b", txt):
                tag = m.group(1)
                return blk[:-len(tag) - 3] + f' <span class="osrc">{I["shield"]}Official source: {lab}</span></{tag}>'
        return blk
    body_html = re.sub(r"<(li|p)>(?:(?!</?\1>).)*?</\1>", _osrc, body_html, flags=re.S)
    def _h2src(m):
        txt = re.sub(r"<[^>]+>", "", m.group(0))
        for code, (url, lab) in SMS_SRC.items():
            if "SMS" in txt.upper() and re.search(r"\b" + code + r"\b", txt):
                return m.group(0) + f'<p><span class="osrc">{I["shield"]}Official source: {lab}</span></p>'
        return m.group(0)
    body_html = re.sub(r"<h2[^>]*>.*?</h2>", _h2src, body_html)
    body_html = re.sub(r'<a [^>]*href="https?://(?!tareeqa\.netlify\.app)[^"]*"[^>]*>(.*?)</a>', r"\1", body_html, flags=re.S)
    if a["faqs"]: heads.append(("faqs", "Frequently asked questions"))
    if a["sources"]: heads.append(("official-links", "Sources we checked"))
    toc_items = "".join(f'<li><a href="#{h}">{esc(html.unescape(t))}</a></li>' for h, t in heads)
    toc = f'<nav class="toc" aria-label="Table of contents"><p class="toct">{I["list"]} On this page</p><ol>{toc_items}</ol></nav>'
    faq_html = "".join(f'<details class="qa"><summary>{esc(q)}<span class="pm" aria-hidden="true"></span></summary><div><p>{esc(ans)}</p></div></details>' for q, ans in a["faqs"])
    def _host(u): return re.sub(r"^https?://(www\.)?", "", u).split("/")[0]
    src_html = "".join(f'<li><span class="srci">{I["shield"]}<span>{esc(t)}<small>{esc(_host(u))}</small></span></span></li>' for t, u in a["sources"])
    ur = URDU.get(a["slug"])
    ur_html = f'<div class="urdu" lang="ur-Latn"><strong>Roman Urdu mein</strong><p>{esc(ur)}</p></div>' if ur else ""
    # Rotate links around each article so every guide gets internal links (not only the newest ones)
    _cat = [o for o in ARTICLES if o["cat"] == k]; _ci = _cat.index(a)
    same = [_cat[(_ci + j) % len(_cat)] for j in range(1, len(_cat))]
    _oth = [o for o in ARTICLES if o["cat"] != k]; _ai = ARTICLES.index(a)
    other = [_oth[(_ai * 3 + j) % len(_oth)] for j in range(len(_oth))]
    rel_html = "".join(card(o, "../") for o in (same[-1:] + other[:2]))
    more_list = "".join(f'<li><a href="{o["slug"]}.html">{esc(o["title"])}</a></li>' for o in same[:5])
    qu, qt = quote(url, safe=""), quote(a["title"], safe="")
    share = (f'<div class="share"><span>Share this guide</span>'
             f'<a class="sh wa" href="https://wa.me/?text={qt}%20{qu}" target="_blank" rel="noopener" aria-label="Share on WhatsApp">{I["wa"]}</a>'
             f'<a class="sh fb" href="https://www.facebook.com/sharer/sharer.php?u={qu}" target="_blank" rel="noopener" aria-label="Share on Facebook">{I["fb"]}</a>'
             f'<a class="sh xx" href="https://twitter.com/intent/tweet?text={qt}&amp;url={qu}" target="_blank" rel="noopener" aria-label="Share on X">{I["x"]}</a>'
             f'<a class="sh li" href="https://www.linkedin.com/sharing/share-offsite/?url={qu}" target="_blank" rel="noopener" aria-label="Share on LinkedIn">{I["li"]}</a>'
             f'<button class="sh cp" type="button" data-copy="{url}" aria-label="Copy link">{I["link"]}<span class="cpt">Copy link</span></button></div>')
    _fee = re.search(r"(?:Rs\.?|USD|US\$|\$)\s?[\d,]+", a["summary"])
    _off = ""
    for _t, _u in a["sources"]:
        _h = _host(_u)
        if re.search(r"\.gov\.pk$|nadra|fbr|pta\.gov|pitc|bisp|sbp\.org\.pk|dgip|punjab\.gov|epay|sngpl|ssgc|ke\.com\.pk|kp\.gov", _h):
            _off = f'<li><span>Official website</span><b>{esc(_h)}</b></li>'; break
    kinfo = (f'<div class="abox kinfo"><p class="toct">{I["info"]} Key information</p><ul>'
             + (f'<li><span>Fee</span><b>{esc(_fee.group(0))}</b></li>' if _fee else '')
             + f'<li><span>Category</span><a href="../category/{k}.html">{esc(cname)}</a></li>'
             + f'<li><span>Last checked</span><b>{sdate(a["updated"])}</b></li><li><span>Reading time</span><b>{mins(a)} min</b></li>'
             + _off + '</ul></div>')
    _nt = re.search(r'<p class="note">(.*?)</p>', body_html, re.S)
    _ntx = re.sub(r"<[^>]+>", "", _nt.group(1)).strip() if _nt else "Fees and rules can change without notice. Always confirm on the official website before you pay or apply."
    knote = f'<div class="abox knote"><p class="toct">{I["shield"]} Important note</p><p>{esc(html.unescape(_ntx))}</p></div>'
    body = f"""
<div class="progress" aria-hidden="true"><span></span></div>
<header class="ahead"><div class="wrap">
{crumbs([("Home", "../index.html"), (cname, f"../category/{k}.html"), (a["title"], None)])}
<span class="pill lg c-{k}">{ICON[k]}{esc(cname)}</span>
<h1>{esc(a['title'])}</h1>
<p class="alead">{esc(a['desc'])}</p>
<div class="ameta"><span>{I['cal']}Last updated <time datetime="{a['updated']}">{hdate(a['updated'])}</time></span><span>{I['clock']}{mins(a)} min read</span><span>{I['shield']}Sources checked</span></div>
</div></header>
<div class="wrap afeat">{thumb(a, True, "../", True)}{photo_credit(IMG[a["slug"]].get("credit"))}</div>
<div class="wrap alay">
<article class="prose" id="article">
<div class="answer"><span class="albl">{I['check']} Short answer</span><p>{esc(a['summary'])}</p></div>
{ur_html}
{body_html}
{('<h2 id="faqs">Frequently asked questions</h2><div class="faq">' + faq_html + '</div>') if a['faqs'] else ''}
{('<h2 id="official-links">Sources we checked</h2><ul class="src">' + src_html + '</ul>') if a['sources'] else ''}
<aside class="disc" role="note">{I['info']}<div><strong>Disclaimer</strong><p>{NAME} is an independent guide and is not linked to NADRA, DGI&amp;P, FBR, any electricity or gas company, or any government office. Fees and rules can change without notice. Always confirm on the official website before you pay or apply. Last checked {hdate(a['updated'])}.</p></div></aside>
{share}
</article>
<aside class="aside"><div class="stick">
<details class="tocd" open><summary>{I['list']} On this page</summary>{toc}</details>
{kinfo}
{knote}
<div class="abox amore"><p class="toct">More in {esc(cname)}</p><ul class="mlist">{more_list or '<li><a href="../blog.html">All guides</a></li>'}</ul><a class="ablink" href="../category/{k}.html">All {esc(cname)} guides {I['arrow']}</a></div>
</div></aside>
</div>
<section class="sec alt"><div class="wrap"><div class="shead"><div><span class="eyebrow">Keep reading</span><h2>Related guides</h2></div><a class="btn ghost sm" href="../category/{k}.html">More {esc(cname)} {I['arrow']}</a></div>
<div class="grid">{rel_html}</div></div></section>
"""
    schema = [
        {"@context": "https://schema.org", "@type": "Article", "headline": a["title"], "description": a["desc"],
         "datePublished": min(a["published"], a["updated"]), "dateModified": a["updated"], "author": ORG, "publisher": ORG,
         "image": ([f"{SITE}/{IMG[a['slug']]['featured'][0]}"] if IMG.get(a["slug"], {}).get("featured") else []) + [SITE + "/og-image.png"], "inLanguage": "en-PK", "articleSection": cname,
         "mainEntityOfPage": {"@type": "WebPage", "@id": url}},
        crumb_schema([("Home", SITE + "/"), (cname, f"{SITE}/category/{k}.html"), (a["title"], url)]),
    ]
    if a["faqs"]:
        schema.append({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": ans}} for q, ans in a["faqs"]]})
    head = f'<meta property="article:modified_time" content="{a["updated"]}">\n<meta property="article:section" content="{esc(cname)}">\n'
    write(path, page(path, (a["seo_title"] or f"{a['title']} | {NAME}"), a["desc"], body, schema, depth=1, og_type="article", extra_head=head, bodycls="art"))

# ---------------------------------------------------------------- categories
for k, (cname_long, cdesc) in CATS.items():
    path = f"category/{k}.html"
    cname = CAT_SHORT[k]
    items = [a for a in NEWEST if a["cat"] == k]
    grid = "".join(card(a, "../") for a in items)
    cb = imagegen.make_article_images({"slug": "category-" + k, "cat": k, "title": cname, "summary": "", "body": ""}, cname, OUT, None)
    cb, cb_credit = cb["featured"], photo_credit(cb.get("credit"))
    others = "".join(f'<a class="ochip" href="{o}.html"><span class="ico c-{o}">{ICON[o]}</span>{esc(CAT_SHORT[o])}</a>' for o in CATS if o != k)
    body = f"""
<header class="phead"><div class="wrap">
{crumbs([("Home", "../index.html"), ("Guides", "../blog.html"), (cname, None)])}
<div class="cathead"><span class="ico xl c-{k}">{ICON[k]}</span><div><h1>{esc(cname)}</h1><p class="alead">{esc(cdesc)}</p>
<p class="cnt">{guides(len(items))} · updated {sdate(max(a['updated'] for a in items))}</p></div></div>
<div class="cbanner"><img src="../{cb[0].replace('articles/category-', 'articles/category-')}" width="1280" height="720" alt="{esc(cb[3])}" fetchpriority="high"></div>{cb_credit}
<div class="bfilter"><label class="bsearch"><span class="sr">Filter guides</span>{I['search']}<input id="bq" type="search" placeholder="Filter {esc(cname)} guides…"></label></div></div></header>
<section class="sec"><div class="wrap"><div class="grid" id="bgrid" data-per="9">{grid}</div><p class="empty" id="bempty" hidden>No guides match. Try another word or <a href="../search.html">search everything</a>.</p><nav class="pager" id="pager" aria-label="Pages"></nav></div></section>
<section class="sec tight"><div class="wrap narrow prose"><h2>About {esc(cname)} guides</h2>{"".join(f"<p>{esc(x)}</p>" for x in CAT_INTRO.get(k, ()))}</div></section>
<section class="sec alt tight"><div class="wrap"><h2 class="h3">Other categories</h2><div class="ochips">{others}</div></div></section>"""
    schema = [{"@context": "https://schema.org", "@type": "CollectionPage", "name": cname, "description": cdesc, "url": f"{SITE}/{path}",
               "mainEntity": {"@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": f"{SITE}/articles/{a['slug']}.html"} for i, a in enumerate(items)]}},
              crumb_schema([("Home", SITE + "/"), ("Guides", SITE + "/blog.html"), (cname, f"{SITE}/{path}")])]
    write(path, page(path, f"{cname_long} Guides Pakistan | {NAME}", cdesc, body, schema, depth=1))

# ---------------------------------------------------------------- blog (all guides)
_filters = f'<button class="fchip on" data-filter="all" aria-pressed="true">All <span>{len(ARTICLES)}</span></button>' + "".join(
    f'<button class="fchip" data-filter="{k}" aria-pressed="false">{esc(CAT_SHORT[k])} <span>{count(k)}</span></button>' for k in CATS)
_bdesc = f"All {NAME} guides: Pakistan how-to guides on NADRA, passport, bills, FBR tax, overseas Pakistanis and government services, newest first."
write("blog.html", page("blog.html", f"All Guides and Blog Posts | {NAME}", _bdesc, f"""
<header class="phead"><div class="wrap">{crumbs([("Home", "index.html"), ("Blog", None)])}
<h1>All guides</h1><p class="alead">Every {NAME} guide in one place, newest first. Filter by category or by keyword.</p>
<div class="bfilter"><div class="fchips" role="group" aria-label="Filter by category">{_filters}</div>
<label class="bsearch"><span class="sr">Filter guides</span>{I['search']}<input id="bq" type="search" placeholder="Filter guides…"></label></div></div></header>
<section class="sec"><div class="wrap"><div class="grid" id="bgrid" data-per="12">{"".join(card(a, "") for a in NEWEST)}</div><p class="empty" id="bempty" hidden>No guides match. Try another word or <a href="search.html">search everything</a>.</p><nav class="pager" id="pager" aria-label="Pages"></nav></div></section>""",
  [{"@context": "https://schema.org", "@type": "CollectionPage", "name": "All guides", "description": _bdesc, "url": f"{SITE}/blog.html"},
   crumb_schema([("Home", SITE + "/"), ("Blog", SITE + "/blog.html")])]))

# ---------------------------------------------------------------- search page
write("search.html", page("search.html", f"Search Guides | {NAME}", f"Search every {NAME} guide: CNIC, passport, bills, FBR, NICOP and more.", f"""
<header class="phead"><div class="wrap">{crumbs([("Home", "index.html"), ("Search", None)])}
<h1>Search guides</h1>
<form class="hsearch big" role="search" action="search.html" method="get" autocomplete="off" id="sform">
<label class="sr" for="sq">Search all guides</label><span class="hs-ico">{I['search']}</span>
<input id="sq" name="q" type="search" placeholder="CNIC renewal fee, passport fee, bijli bill…"><button type="submit">Search</button></form>
<div class="pop"><span>Popular:</span>{chips_html()}</div></div></header>
<section class="sec"><div class="wrap"><p class="rcount" id="rcount" aria-live="polite"></p><div class="results" id="results"></div>
<noscript><p>Search needs JavaScript. You can <a href="blog.html">browse all guides</a> instead.</p></noscript></div></section>""", noindex=True, extra_head='<meta name="referrer" content="origin">\n'))

# ---------------------------------------------------------------- static pages
def simple(path, title, desc, h1, inner, lead=""):
    body = f"""<header class="phead"><div class="wrap">{crumbs([("Home", "index.html"), (h1, None)])}<h1>{h1}</h1>{f'<p class="alead">{lead}</p>' if lead else ''}</div></header>
<section class="sec"><div class="wrap narrow"><div class="prose">{inner}</div></div></section>"""
    write(path, page(path, f"{title} | {NAME}", desc, body, [crumb_schema([("Home", SITE + "/"), (h1, f"{SITE}/{path}")])]))

simple("about.html", "About Us", f"About {NAME}, a free and independent guide to Pakistani government services.", f"About {NAME}", f"""
<p>{NAME} explains everyday Pakistani paperwork in plain words: renewing a CNIC, getting a passport, checking a bill, becoming a tax filer, or handling government work from abroad.</p>
<p>Government websites have the official information, but it is often hard to find or written in difficult language. We collect it in one place, check it against official and news sources, and show the date we last checked.</p>
<h2>Our promise</h2>
<ul><li>Every fee is dated and checked against official and trusted news sources.</li><li>We update guides when rules change.</li><li>We never ask for your CNIC, passwords or payments.</li></ul>
<h2>Why we started</h2>
<p>Government websites in Pakistan have the right information, but it is often spread across many pages, written in difficult language, or out of date on unofficial blogs. Many people end up paying agents for simple work they could do themselves, or travel to an office only to find a document missing. {NAME} puts the fee, the documents and the steps for each service on one clear page, in English with a short Roman Urdu summary.</p>
<h2>How we write and check guides</h2>
<ul><li>We start from the official department's own pages, fee notices and apps.</li><li>We compare them with recent reports in trusted national newspapers to catch new fees and rule changes.</li><li>Every guide shows a "last checked" date, so you know how fresh the information is.</li><li>When a fee or step changes, we update the guide and the date.</li><li>We never invent figures. If something is unclear, we say so and tell you to confirm at the office.</li></ul>
<h2>Who we are for</h2>
<p>Students, workers, families, small business owners and overseas Pakistanis who want to finish their sarkari kaam quickly, safely and without paying extra. All guides are free to read.</p>
<h2>What we cover</h2>
<ul>{"".join(f'<li><a href="category/{k}.html">{esc(CAT_SHORT[k])}</a>: {esc(v[1])}</li>' for k, v in CATS.items())}</ul>
<p class="note">{NAME} is independent and is not part of NADRA, DGI&amp;P, FBR or any government office.</p>""",
  lead=f"{TAG}. Free, independent and checked guides for every Pakistani.")

simple("contact.html", "Contact", f"Contact {NAME} to report a mistake or suggest a new guide.", "Contact us", f"""
<p>Found a mistake, an old fee, or want a guide on a new topic? Send us a message with the form below and we will check it. Most messages are answered within a few days.</p>
<p>You can also email us at <a href="mailto:tareeqaguide@gmail.com">tareeqaguide@gmail.com</a>. Bloggers, journalists and community groups are welcome to quote our <a href="articles/pakistan-government-fees-2026.html">Pakistan government fees 2026</a> table.</p>
<form class="cform" name="contact" method="POST" data-netlify="true" netlify-honeypot="company" action="thank-you.html">
<input type="hidden" name="form-name" value="contact">
<p class="sr"><label>Do not fill this <input name="company"></label></p>
<p><label for="cn">Your name</label><input id="cn" name="name" type="text" required></p>
<p><label for="ce">Your email</label><input id="ce" name="email" type="email" required></p>
<p><label for="ct">Topic</label><select id="ct" name="topic"><option>Report a mistake or old fee</option><option>Suggest a new guide</option><option>Other</option></select></p>
<p><label for="cm">Message</label><textarea id="cm" name="message" rows="6" required></textarea></p>
<p><button class="btn primary" type="submit">Send message</button></p>
</form>
<h2>What to include</h2>
<ul><li>The link of the guide you are writing about.</li><li>What is wrong or out of date, and what the correct fee or step is now.</li><li>Where you saw the new information, for example a notice at the office or a news report.</li></ul>
<h2>What we cannot help with</h2>
<p>{NAME} is not a government office. We cannot check your application status, change your records, issue documents or take payments. For those, please contact the department directly, for example NADRA, the passport office, FBR or your electricity or gas company.</p>
<p class="note">Please do not send your CNIC number, passwords, OTP codes or bank details. We will never ask for them.</p>""",
  lead="Report a mistake or suggest a new guide.")

simple("privacy-policy.html", "Privacy Policy", f"Privacy policy for {NAME}.", "Privacy Policy", f"""
<p>Last updated: {hdate(POLICY_UPDATED)}</p>
<h2>Information we collect</h2><p>{NAME} does not ask you to create an account. If you email us, we receive your email address and message and use them only to reply. If you join our newsletter, we store your email address only to send you updates, and you can ask us to remove it at any time.</p>
<h2>Log files</h2><p>Like most websites, our hosting provider may log IP addresses, browser type, pages visited and time of visit.</p>
<h2 id="analytics">Google Analytics</h2><p>We use Google Analytics to understand which guides are useful and how visitors find us. It tells us things like the pages opened, time spent, the website you came from, your device and browser type, and your approximate location (such as city). We do not use it to identify you, and we have turned off its advertising features. It does not run on our search page, and we remove search words from the page addresses we send to Google.</p>
<p>Google processes this data for us, and may do so on servers outside your country. Read <a href="https://policies.google.com/technologies/partner-sites" target="_blank" rel="noopener nofollow">how Google uses data from sites that use its services</a>.</p>
<ul><li><strong>In the UK and Europe</strong>, we ask first. If your device is set to a European time zone, Google Analytics does not load unless you choose "Allow".</li><li><strong>Everywhere else</strong>, it is on by default and you can turn it off below at any time.</li><li>If your browser sends a Global Privacy Control signal, it stays off unless you turn it on.</li></ul>
<h3>Turn analytics on or off</h3>
<p id="gastatus" role="status">These buttons need JavaScript. Without JavaScript, Google Analytics does not run.</p>
<p class="gactl"><button class="btn ghost sm" type="button" data-analytics="denied">Turn off analytics</button><button class="btn ghost sm" type="button" data-analytics="granted">Allow analytics</button></p>
<p>Your choice applies to this browser only. You can also use Google's <a href="https://tools.google.com/dlpage/gaoptout" target="_blank" rel="noopener nofollow">opt-out browser add-on</a>.</p>
<h2>Cookies and local storage</h2><p>{NAME} does not use advertising cookies. When Google Analytics is on, it sets cookies whose names start with <strong>_ga</strong>, which last up to two years and tell one browser from another. Turning analytics off deletes them. Your browser also remembers your dark or light mode and your analytics choice in local storage on your own device. Our fonts are loaded from Google Fonts. If we add advertising in the future, we will update this policy first and explain how to opt out.</p>
<h2>Contact form</h2><p>If you use our contact form, we receive your name, email address and message. We use them only to reply to you and to fix or improve our guides. We do not sell or share them.</p>
<h2>Third-party services</h2><p>Our share buttons open WhatsApp, Facebook, X or LinkedIn, and our website is hosted on Netlify. These services have their own privacy policies, and we are not responsible for their content or practices.</p>
<h2>Your choices</h2><p>You can ask us to delete any message or email address you have sent us, and you can unsubscribe from the newsletter at any time by replying to any email or writing through our contact page.</p>
<h2>Security</h2><p>{NAME} never asks for your CNIC number, passwords, OTP codes, bank card numbers or payments. If someone asks for these in our name, it is a scam.</p>
<h2>Children</h2><p>We do not knowingly collect information from children under 13.</p>
<h2>Changes</h2><p>We may update this policy. The date at the top shows the latest version.</p>
<h2>Contact</h2><p>Questions about this policy can be sent through our <a href="contact.html">contact page</a>.</p>""")

simple("disclaimer.html", "Disclaimer", f"Disclaimer for {NAME}.", "Disclaimer", f"""
<p>{NAME} is an independent information website. We are not affiliated with NADRA, the Directorate General of Immigration &amp; Passports, FBR, any electricity or gas company or any government body.</p>
<p>We check fees and steps against official and news sources and show the date we checked them, but rules and fees can change without notice. Always confirm on the official website before paying or applying.</p>
<h2>No official documents or services</h2>
<p>We do not issue CNICs, passports, certificates, licences or bills, and we cannot check or change any government record. Photos on this website are for illustration only and are credited under each picture. Diagrams and charts are made by {NAME}. They are not official government images or screenshots.</p>
<h2>Accuracy</h2>
<p>We write each guide carefully from official notices, department websites and trusted newspapers, and show the date we last checked it. Even so, a fee, form or process may change before we update the page, or may differ in your province, district or office. {NAME} is not responsible for any loss caused by relying on information on this website.</p>
<h2>Fees and payments</h2>
<p>We never collect fees or payments. Pay government fees only at the official office, bank, PSID or official app. Be careful of agents and websites that ask for extra money to do a free or simple service.</p>
<h2>Names and trademarks</h2>
<p>Names of departments, companies and apps such as NADRA, DGI&amp;P, FBR, PTA, LESCO or Pak ID are used only to describe their services. They belong to their owners, and their use does not mean that they support or endorse {NAME}.</p>
<h2>Questions</h2>
<p>If you find a mistake, please tell us through our <a href="contact.html">contact page</a> so we can fix it.</p>""")

write("thank-you.html", page("thank-you.html", f"Thank you | {NAME}", "Thanks for subscribing.",
      f'<header class="phead"><div class="wrap"><h1>Shukriya! You are subscribed.</h1><p class="alead">We will email you when an important fee or rule changes.</p><p><a class="btn primary" href="index.html">Back to homepage {I["arrow"]}</a></p></div></header>', noindex=True))

write("404.html", page("404.html", f"Page not found | {NAME}", "This page could not be found.", f"""
<header class="phead"><div class="wrap"><h1>Page not found</h1><p class="alead">This page has moved or does not exist. Search for what you need:</p>
<form class="hsearch big" role="search" action="/search.html" method="get"><label class="sr" for="nq">Search</label><span class="hs-ico">{I['search']}</span><input id="nq" name="q" type="search" placeholder="Search guides…"><button type="submit">Search</button></form>
<p class="mt"><a class="btn ghost" href="/index.html">Go to the homepage</a></p></div></header>""", noindex=True))

# ---------------------------------------------------------------- search index
def plain(h): return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", h))).strip()
idx = []
for a in NEWEST:
    hs = re.findall(r"<h[23][^>]*>(.*?)</h[23]>", a["body"])
    idx.append({"t": a["title"], "s": a["summary"], "c": a["cat"], "n": CAT_SHORT[a["cat"]], "u": f"articles/{a['slug']}.html",
                "d": sdate(a["updated"]), "h": " · ".join(plain(x) for x in hs),
                "k": (URDU.get(a["slug"], "") + " " + " ".join(q for q, _ in a["faqs"]) + " " + plain(a["body"]))[:900]})
write("search-index.json", json.dumps(idx, ensure_ascii=False, separators=(",", ":")))

# ---------------------------------------------------------------- seo files
urls = [("", UPDATED), ("blog.html", UPDATED), ("about.html", UPDATED), ("contact.html", UPDATED), ("privacy-policy.html", POLICY_UPDATED), ("disclaimer.html", UPDATED)] + \
       [(f"category/{k}.html", max(a["updated"] for a in ARTICLES if a["cat"] == k)) for k in CATS] + \
       [(f"articles/{a['slug']}.html", a["updated"]) for a in ARTICLES]
def _smimg(u):
    m = re.match(r"articles/(.+)\.html$", u); im = IMG.get(m.group(1), {}).get("featured") if m else None
    return f"<image:image><image:loc>{SITE}/{im[0]}</image:loc></image:image>" if im else ""
sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n' + \
     "".join(f"  <url><loc>{SITE}/{u}</loc><lastmod>{d}</lastmod>{_smimg(u)}</url>\n" for u, d in urls) + "</urlset>\n"
write("sitemap.xml", sm)
write("robots.txt", f"User-agent: *\nAllow: /\nDisallow: /admin/\n\nSitemap: {SITE}/sitemap.xml\n")
write("favicon.svg", FAVICON)
# Netlify also serves every page without ".html" (/blog and /blog.html), so Google indexed some
# pages twice. Send each extensionless address to the one canonical ".html" URL with a 301.
_rd = []
for _u, _ in urls:
    if _u.endswith(".html"):
        _rd.append(f"/{_u[:-5]} /{_u} 301!")
        _rd.append(f"/{_u[:-5]}/ /{_u} 301!")
write("_redirects", "\n".join(_rd) + "\n")
_llms = [f"# {NAME}\n", f"> {NAME} explains Pakistani government services (NADRA, passport, bills, FBR tax, overseas Pakistanis) in plain English and Roman Urdu, with 2026 fees and official sources. Last updated {UPDATED}.\n"]
for _k, (_cn, _cd) in CATS.items():
    _llms.append(f"\n## {_cn}\n")
    for _a in ARTICLES:
        if _a["cat"] == _k:
            _llms.append(f"- [{_a['title']}]({SITE}/articles/{_a['slug']}.html): {_a['summary']}")
write("llms.txt", "\n".join(_llms) + "\n")
print("built", len(urls), "pages")

# ---------------------------------------------------------------- static files and admin panel
for _p in glob.glob(os.path.join(_HERE, "static", "*")):
    _dst = os.path.join(OUT, os.path.basename(_p))
    if os.path.isdir(_p):
        shutil.copytree(_p, _dst, dirs_exist_ok=True)
    else:
        shutil.copy(_p, _dst)
os.makedirs(os.path.join(OUT, "admin"), exist_ok=True)
for _p in glob.glob(os.path.join(_HERE, "admin", "*")):
    shutil.copy(_p, os.path.join(OUT, "admin", os.path.basename(_p)))
print("built", len(ARTICLES), "articles")
