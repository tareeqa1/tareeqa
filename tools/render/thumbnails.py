"""One realistic 3D thumbnail for every article and category.

  python thumbnails.py <slug> [...]     render photos/<slug>.jpg
  python thumbnails.py --missing        render every scene that has no picture yet
  python thumbnails.py --yml            rewrite content/photos.yml (alt texts)
  --draft --out DIR                     quick low quality preview
"""
import os, sys
from scenes import *
import kit

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
Q = {}
OAK = lambda: wood((.62, .42, .25), (.30, .17, .085))
TEAK = lambda: wood()
WALNUT = lambda: wood((.30, .17, .10), (.09, .045, .025))
WHITE = lambda: mat("white", (.72, .71, .69), .35, bump=.05, bump_scale=40)
SLATE = lambda: mat("slate", (.055, .065, .075), .55, bump=.35, bump_scale=14)
SAGE = lambda: mat("sage", (.23, .33, .27), .6, bump=.1, bump_scale=60)
SAND = lambda: mat("sand", (.62, .50, .36), .7, bump=.15, bump_scale=60)
NAVY = lambda: mat("navy", (.03, .06, .13), .55, bump=.12, bump_scale=60)

def desk(surface=TEAK, turn=60, light=.42, **k): stage("interior.exr", light, turn, surface(), **k)
def high(o, t=(.12, 0, 0), c=(.35, -4.6, 3.5), lens=58, f=9): shoot(o, c, t, lens, f, **Q)
def mid(o, t=(.05, .2, .55), c=(.3, -5.4, 2.1), lens=58, f=5, focus=None): shoot(o, c, t, lens, f, focus, **Q)
def close(o, t=(.12, .02, .03), c=(.25, -2.9, 2.35), lens=60, f=7): shoot(o, c, t, lens, f, (t[0]-.15, t[1]+.05, .08), **Q)
def lap(o, t=(.1, .15, .9), c=(.6, -7.6, 3.1), lens=52, f=8): shoot(o, c, (t[0], .15, .92), lens, f, (0, .6, .8), **Q)

S = {}
def scene(slug, alt):
    def deco(fn): S[slug] = (alt, fn); return fn
    return deco

# ================================================================ bills
@scene("lesco-bill-check-online", "Sample LESCO electricity bill with a calculator, pen and coins on a desk")
def _(o):
    desk(); paper(bill_svg(sub="LESCO · Lahore"), (-.45, .1, 0), 9); calculator((1.28, .25, 0), (0, 0, -14)); pen((-.35, -.98, .115), (0, 85.8, 24))
    coins((1.0, -.75, 0), ((0, 0, 1), (.2, -.12, 1), (.28, .08, 2))); mug((-1.95, 1.75, 0), (0, 0, 200)); high(o)

@scene("iesco-bill-check-online", "Laptop open on an electricity bill check page with a sample IESCO bill beside it")
def _(o):
    desk(OAK, 120); laptop((-.55, .55, 0), (0, 0, 8), web_svg("Electricity Bill Check", (("Reference number", "04 1234 5678900"), ("Company", "IESCO"), ("Customer type", "Domestic")), "View bill", "#1f5fa8", BOLT))
    paper(bill_svg(sub="IESCO · Islamabad", accent="#1f5fa8"), (1.95, -.35, 0), -14, size=(1.7, 2.4)); lap(o, (.45, .0, .65))

@scene("mepco-bill-check-online", "Phone showing an electricity bill amount next to a glowing light bulb")
def _(o):
    desk(WALNUT, 200, .3); upright(phone, (-.55, 0, 0), 10, 74, (0, .78, 0), (0, 0, 0), ui_svg("MEPCO bill", (("Units used", "186"), ("Due date", "28 Dec"), ("Amount", "Rs 5,016")), "View bill", "#a8501a", BOLT, sub="Sample screen"))
    bulb((.35, .0, .20), (0, 76, -25), 5); mid(o, (.08, .1, .72), (.25, -4.9, 1.65), 58)

@scene("fesco-bill-check-online", "Sample FESCO electricity bill with a glowing light bulb resting on it")
def _(o):
    desk(SLATE, 60, .28); paper(bill_svg(sub="FESCO · Faisalabad", accent="#b0561a"), (-.35, .1, 0), 6); bulb((1.05, -.65, .22), (0, 78, 78), 5); pen((1.35, .1, .055), (0, 87.6, 80)); high(o)

@scene("gepco-bill-check-online", "Sample GEPCO electricity bill with stacks of coins")
def _(o):
    desk(SAGE, 100); paper(bill_svg(sub="GEPCO · Gujranwala", accent="#7a2e6a"), (-.55, .1, 0), -7); coins((1.0, -.2, 0), ((0, 0, 9), (.32, .1, 6), (.08, -.34, 4), (.45, -.24, 2))); pen((.75, .95, .055), (0, 87.6, -15)); high(o)

@scene("hesco-bill-check-online", "Electricity meter on a wall with a sample HESCO bill in front")
def _(o):
    desk(OAK, 60); slab(16, 9, .2, .05, mat("wall", (.52, .47, .40), .9, bump=.5, bump_scale=6), 0, (0, 1.6, 0), (90, 0, 0)); e = meter((-.72, 1.38, 1.3), (90, 0, 0))
    easel(bill_svg(sub="HESCO · Hyderabad", accent="#1c6f7d"), (.95, .5, 0), -10); mid(o, (.05, .6, 1.2), (.2, -6.2, 1.9), 60, 8)

@scene("pesco-bill-check-online", "Sample PESCO electricity bill with a phone and a cup of tea")
def _(o):
    desk(WALNUT, 160); paper(bill_svg(sub="PESCO · Peshawar", accent="#24508f"), (-.6, .15, 0), 12); phone((1.05, -.2, 0), (0, 0, -9), ui_svg("PESCO bill", (("Units used", "186"), ("Due date", "28 Dec"), ("Amount", "Rs 5,016")), "Download", "#24508f", BOLT)); mug((1.3, 1.5, 0), (0, 0, 20)); high(o)

@scene("k-electric-bill-online", "Laptop with an online electricity bill and a glowing bulb on a dark desk")
def _(o):
    desk(SLATE, 200, .25); laptop((-.4, .5, 0), (0, 0, 10), web_svg("K-Electric Duplicate Bill", (("Account number", "0400000000000"), ("Billing month", "December 2026"), ("Amount payable", "Rs 5,016")), "Download", "#b5401c", BOLT)); bulb((1.45, -.9, .22), (0, 77, 40), 5); lap(o, (.2, 0, .62))

@scene("bijli-ka-bill-check-karne-ka-tarika", "Electricity meter with a phone showing the monthly bill")
def _(o):
    desk(TEAK, 230, .6, key=(420, (1, .97, .93))); slab(16, 9, .2, .05, mat("wall", (.30, .42, .40), .9, bump=.5, bump_scale=6), 0, (0, 1.6, 0), (90, 0, 0)); meter((.72, 1.38, 1.3), (90, 0, 0))
    upright(phone, (-.75, .1, 0), 12, 76, (0, .78, 0), (0, 0, 0), ui_svg("Bijli ka bill", (("Units", "186"), ("Aakhri tareekh", "28 Dec"), ("Raqam", "Rs 5,016")), "Bill dekhein", "#16845B", BOLT)); mid(o, (.05, .5, 1.12), (.1, -5.8, 1.8), 54, 9)

@scene("check-electricity-bill-online", "Laptop and phone both showing an electricity bill check page")
def _(o):
    desk(OAK, 60); laptop((-.35, .6, 0), (0, 0, 6), web_svg("Check Electricity Bill", (("Reference number", "14 digits"), ("Company", "Select your DISCO"), ("Bill month", "December 2026")), "Check bill", "#16845B", BOLT)); phone((1.75, -.75, 0), (0, 0, -16), ui_svg("My bill", (("Units used", "186"), ("Due date", "28 Dec"), ("Amount", "Rs 5,016")), "Pay", "#16845B", BOLT)); lap(o, (.35, 0, .62))

@scene("electricity-bill-too-high-200-units", "Electricity bill with a red total beside a calculator and tall stacks of coins")
def _(o):
    desk(NAVY, 60); paper(bill_svg(accent="#b3261e", total="14,820"), (-.6, .1, 0), 8); calculator((1.15, .45, 0), (0, 0, -12), "14,820"); coins((.85, -.85, 0), ((0, 0, 12), (.3, .06, 8), (.58, 0, 5), (.3, -.26, 3))); high(o)

@scene("electricity-subsidy-qr-code-registration", "Phone scanning the QR code on a sample electricity bill")
def _(o):
    desk(TEAK, 100); paper(bill_svg(accent="#1b6b4a", qr=True), (-.5, .55, 0), 0); e = ui_svg("Scan QR code", (("Status", "Code found"),), "Register", "#16845B", f'<rect x="4" y="4" width="192" height="192" rx="10" fill="#fff"/><g transform="translate(20 20)">{qr_art(160)}</g>')
    phone((1.18, -.1, .0), (0, 0, -13), e); pen((.75, 1.0, .055), (0, 87.6, 10)); high(o, (.2, 0, 0))

@scene("find-electricity-bill-reference-number", "Magnifying glass over the reference number on a sample electricity bill")
def _(o):
    desk(OAK, 60); paper(bill_svg(accent="#24508f"), (0, -.35, 0), 5, size=(2.9, 4.1)); magnifier((.0, .98, .16), (0, 0, 38)); close(o, (.15, .62, .05), (.35, -2.4, 3.1), 58, 9)

@scene("check-gas-bill-online-sngpl-ssgc", "Blue flames burning on a gas stove")
def _(o):
    desk(lambda: mat("hob", (.03, .032, .036), .22, .6), 60, .22); burner((0, 0, 0)); mid(o, (0, 0, .32), (.6, -4.0, 1.75), 60, 5, (0, -.45, .35))

@scene("sngpl-duplicate-bill", "Sample SNGPL gas bill next to a lit gas burner")
def _(o):
    desk(lambda: mat("hob", (.16, .17, .18), .3, .7), 60, .3); burner((1.15, .7, 0)); paper(bill_svg("GAS BILL", "#1f5fa8", "SNGPL · Sui Northern", "2,667", True), (-.75, .0, 0), 10, size=(1.9, 2.7)); high(o, (.2, .1, .1), (.3, -5.0, 3.0))

@scene("ssgc-duplicate-bill", "Gas meter with a sample SSGC gas bill on a clipboard")
def _(o):
    desk(SAND, 100); slab(16, 9, .2, .05, mat("wall", (.42, .50, .52), .9, bump=.5, bump_scale=6), 0, (0, 1.6, 0), (90, 0, 0)); meter((.75, 1.38, 1.3), (90, 0, 0), gas=True)
    cu = mat("pipe", (.70, .52, .12), .35, .8); [lathe([(0, 0), (.09, 0), (.09, 3), (0, 3)], cu, (x, 1.2, 2.2), (0, 0, 0)) for x in (.4, 1.1)]
    easel(bill_svg("GAS BILL", "#b0561a", "SSGC · Sui Southern", "2,667", True), (-.95, .5, 0), 10); mid(o, (0, .6, 1.2), (-.1, -6.2, 1.9), 60, 8)

# ================================================================ nadra
@scene("cnic-renewal-fee-and-process", "Two sample identity cards with a pen and coins")
def _(o):
    desk(TEAK, 60); idcard((-.38, .14, 0), (0, 0, 14)); idcard((-.05, -.12, .012), (0, 0, -6)); pen((.35, -.62, .055), (0, 87.6, 30)); coins((.82, .32, 0), ((0, 0, 4), (.25, .1, 2))); close(o)

@scene("lost-cnic-reprint-fee-and-process", "Magnifying glass over a sample identity card on a desk")
def _(o):
    desk(SLATE, 100, .35); idcard((-.05, 0, 0), (0, 0, 10), card_svg(c1="#dbe8f7", c2="#24508f")); magnifier((.24, .06, .12), (0, 0, 48)); close(o, (.15, -.05, .05), (.2, -2.9, 2.6))

@scene("shanakhti-card-renew-karne-ka-tarika", "Phone with an identity card renewal screen beside a sample ID card")
def _(o):
    desk(OAK, 200); phone((-.42, .05, 0), (0, 0, 10), ui_svg("Card Renewal", (("Qadam 1", "Tasveer"), ("Qadam 2", "Fingerprint"), ("Qadam 3", "Fees")), "Shuru karein", "#16845B", CARD)); idcard((.55, .18, 0), (0, 0, -12)); pen((.15, -.62, .055), (0, 87.6, 12)); close(o)

@scene("check-sims-on-cnic-668", "Phone showing an SMS reply from 668 with SIM cards beside it")
def _(o):
    desk(WALNUT, 60); phone((-.15, .1, 0), (0, 0, 16), sms_svg()); simcard((.62, -.12, 0), (0, 0, -20)); simcard((.86, .1, 0), (0, 0, 35), "#e7eef5"); simcard((.58, .32, 0), (0, 0, 70), "#f6efe2"); pen((-1.35, -.35, .055), (0, 87.6, 62)); close(o)

@scene("sim-check-karne-ka-tarika", "SIM cards in front of a sample identity card and a phone")
def _(o):
    desk(SAGE, 60); idcard((-.42, .12, 0), (0, 0, 12)); phone((.62, .1, 0), (0, 0, -14), sms_svg("668", "CNIC bhejein", "Aap ke naam SIMs", total=("Kul", 4)))
    for x, y, r, c in ((-.62, -.5, 20, "#f3f3f0"), (-.36, -.46, -15, "#dfeaf6"), (-.1, -.52, 40, "#f7ecd9")): simcard((x, y, 0), (0, 0, r), c)
    close(o, (.05, -.04, .03))

@scene("b-form-crc-fee-and-process", "Sample child registration certificate with wooden ABC blocks")
def _(o):
    desk(OAK, 60); paper(cert_svg("CHILD REGISTRATION", (("Child", "SAMPLE NAME"), ("Father", "SAMPLE NAME"), ("Mother", "SAMPLE NAME"), ("Date of birth", "01.01.2024")), "#1f6f8a"), (-.5, .1, 0), 8)
    block("A", (.95, .15, 0), 12, "#c0392b"); block("B", (1.4, .05, 0), -14, "#1f6f8a"); block("C", (1.16, .1, .362), 4, "#16845B"); pen((.8, -.75, .055), (0, 87.6, 14)); high(o, (.15, 0, .08))

@scene("birth-certificate-pakistan-online", "Sample birth certificate with coloured wooden baby blocks")
def _(o):
    desk(SAND, 160); easel(cert_svg("BIRTH CERTIFICATE", (("Name", "SAMPLE NAME"), ("Born on", "01.01.2026"), ("Father", "SAMPLE NAME"), ("Mother", "SAMPLE NAME")), "#8a3b6b"), (-.7, .5, 0), 8)
    for i, (c, k) in enumerate(zip("BABY", ("#c0392b", "#1f6f8a", "#d08a1d", "#16845B"))): block(c, (.42 + i*.43, .05 + (i % 2)*.06, 0), (-6, 5, -4, 8)[i], k, .4)
    mid(o, (.2, .3, 1.12), (.2, -6.2, 1.9), 52, 7)

@scene("death-certificate-cnic-cancellation-pakistan", "A lit candle beside a sample death certificate")
def _(o):
    desk(WALNUT, 200, .2, key=(170, (1, .9, .78))); paper(cert_svg("DEATH CERTIFICATE", (("Name", "SAMPLE NAME"), ("Date", "01.12.2026"), ("Informant", "SAMPLE NAME"), ("Office", "Union Council")), "#3b4650"), (-.4, .1, 0), 8); candle((1.12, .1, 0)); high(o, (.2, .2, .22), (.35, -4.9, 2.9))

@scene("frc-family-registration-certificate-nadra", "Sample family registration certificate with four identity cards")
def _(o):
    desk(TEAK, 100); paper(cert_svg("FAMILY REGISTRATION", (("Applicant", "SAMPLE NAME"), ("Spouse", "SAMPLE NAME"), ("Child 1", "SAMPLE NAME"), ("Child 2", "SAMPLE NAME"))), (-.6, .1, 0), 6)
    for i, c in enumerate((("#d9efe2", "#16845B"), ("#dbe8f7", "#24508f"), ("#f7e6d9", "#a8501a"), ("#ecdff5", "#5f3a94"))): idcard((1.05 + (i % 2)*.1, .85 - i*.52, .004*i), (0, 0, (-9, 6, -4, 10)[i]), card_svg(c1=c[0], c2=c[1]))
    high(o)

@scene("nadra-marriage-registration-certificate", "Two gold wedding rings on a sample marriage certificate")
def _(o):
    desk(WALNUT, 60); paper(cert_svg("MARRIAGE CERTIFICATE", (("Bride", "SAMPLE NAME"), ("Groom", "SAMPLE NAME"), ("Date", "25.12.2026"), ("Registered at", "Union Council")), "#8a5a1c"), (0, .1, 0), 7, .6); rings((.25, -.30, .02)); pen((.62, .15, .075), (0, 87.6, 62)); close(o, (.12, .12, .03), (.3, -3.0, 2.5), 52, 9)

@scene("nicop-fee-2026", "Sample overseas identity card in front of a globe with coins")
def _(o):
    desk(OAK, 200); globe((-.75, .75, 0), 200); upright(idcard, (.35, -.1, 0), -8, 70, (0, .27, 0), (0, 0, 0), card_svg("OVERSEAS ID CARD", "#dbe8f7", "#1f5fa8")); coins((1.05, .2, 0), ((0, 0, 8), (.28, .05, 5), (.12, -.27, 3))); mid(o, (.08, .2, .66), (.25, -4.4, 1.6), 54, 6, (.3, -.1, .3))

# ================================================================ passport
@scene("passport-fee-pakistan", "Green passport with stacks of coins and a calculator")
def _(o):
    desk(OAK, 60); passport((-.5, .05, 0), (0, 0, 12)); calculator((.75, .45, 0), (0, 0, -16), "9,000"); coins((.32, -.5, 0), ((0, 0, 7), (.28, .04, 4), (.54, -.05, 2))); close(o, (.12, .02, .04), (.25, -3.5, 2.8))

@scene("passport-renewal-online-pakistan", "Laptop with an online passport renewal form and two green passports")
def _(o):
    desk(TEAK, 160); laptop((-.4, .6, 0), (0, 0, 7), web_svg("Passport Renewal", (("CNIC number", "00000-0000000-0"), ("Old passport number", "AB0000000"), ("Delivery", "Home address")), "Continue", "#0f5a3c", DOC)); passport((1.55, -.85, 0), (0, 0, -18)); passport((1.85, -.55, .064), (0, 0, 8)); lap(o, (.3, 0, .62))

@scene("passport-tracking-pakistan", "Phone showing passport tracking status next to a green passport")
def _(o):
    desk(WALNUT, 60); phone((.42, .05, 0), (0, 0, -10), sms_svg("9988", "Token number", "Passport status", (("Applied", "✓"), ("Processing", "✓"), ("Printing", "✓")), ("Ready", "✓"))); passport((-.6, .08, 0), (0, 0, 14)); close(o, (-.02, 0, .03), (.15, -3.2, 2.6))

@scene("e-passport-pakistan", "Close-up of a green e-passport with a gold chip symbol")
def _(o):
    desk(SLATE, 60, .35); passport((-.3, .2, 0), (0, 0, 22)); passport((.12, -.02, .064), (0, 0, -12)); close(o, (.02, -.08, .08), (.4, -1.9, 1.35), 50, 6)

@scene("child-passport-pakistan", "Green passport with wooden ABC blocks and a small globe")
def _(o):
    desk(SAND, 200); passport((-.25, -.12, 0), (0, 0, 14)); block("A", (.55, .12, 0), 14, "#c0392b"); block("B", (.98, .02, 0), -12, "#1f6f8a"); block("C", (.76, .08, .362), 3, "#16845B"); globe((-.75, 1.05, 0), 200, .42); close(o, (.12, .15, .36), (.25, -3.9, 2.0), 52, 7)

@scene("lost-passport-pakistan", "Magnifying glass lying over a green passport beside a report form")
def _(o):
    desk(TEAK, 60); paper(cert_svg("POLICE REPORT", (("Item lost", "Passport"), ("Date", "01.12.2026"), ("Place", "SAMPLE"), ("Station", "SAMPLE")), "#24395c", False), (.5, .15, 0), -10); passport((-.75, -.1, 0), (0, 0, 15)); magnifier((-.62, .02, .16), (0, 0, -35)); high(o, (0, -.05, .04), (.2, -4.0, 3.2))

@scene("married-women-passport-father-name", "Green passport with two gold rings on its cover and a marriage certificate")
def _(o):
    desk(SAGE, 60); paper(cert_svg("MARRIAGE CERTIFICATE", (("Bride", "SAMPLE NAME"), ("Groom", "SAMPLE NAME"), ("Date", "25.12.2026"), ("Registered at", "Union Council")), "#8a5a1c"), (.55, .35, 0), -9); passport((-.4, -.05, .02), (0, 0, 13)); rings((.35, -.35, .03)); close(o, (.1, .06, .05), (.25, -3.3, 2.7))

@scene("new-passport-pakistan-first-time", "Application form with a sample photo, a green passport and a pen")
def _(o):
    desk(OAK, 160); paper(cert_svg("PASSPORT APPLICATION", (("Name", "SAMPLE NAME"), ("Age", "25"), ("City", "Lahore"), ("Type", "First time")), "#0f5a3c", False, True), (-.45, .1, 0), 7); passport((1.15, .2, 0), (0, 0, -13)); pen((-.05, -.95, .1), (0, 86.4, 26)); high(o)

@scene("pakistani-passport-visa-free-countries", "Globe with a green passport and a boarding pass")
def _(o):
    desk(TEAK, 60); globe((-.7, .7, 0), 200); upright(passport, (.45, .05, 0), -10, 74, (0, .63, 0), (0, 0, 0)); sheet(2.03, .82, printed("bp", boarding_svg(), 2000, .5), lambda x, y: .004, loc=(.55, -.65, 0), rot=(0, 0, 8)); mid(o, (.0, .2, .66), (.2, -5.0, 1.8), 60, 7, (.4, .1, .6))

@scene("passport-banane-ka-tarika", "Two green passports with a boarding pass on a wooden table")
def _(o):
    desk(OAK, 100); sheet(2.03, .82, printed("bp", boarding_svg(), 2000, .5), lambda x, y: .004 + .05*max(0, x-.2)**2, loc=(.62, .36, 0), rot=(0, 0, 17)); passport((-.55, .28, 0), (0, 0, 24)); passport((-.22, -.1, .064), (0, 0, -7)); pen((.78, -.62, .055), (0, 87.6, 18), (.02, .02, .02)); close(o, (.14, .13, .05), (.35, -3.5, 2.25), 62, 6.5)

# ================================================================ overseas
@scene("lost-pakistani-passport-abroad", "Suitcase with a green passport and a phone in front")
def _(o):
    desk(SAND, 200); suitcase((-.9, 2.3, 0), (0, 0, 10)); upright(passport, (-.55, 0, 0), 8, 74, (0, .63, 0), (0, 0, 0)); upright(phone, (.6, .05, 0), -12, 74, (0, .78, 0), (0, 0, 0), ui_svg("Embassy help", (("Step 1", "Police report"), ("Step 2", "Embassy"), ("Step 3", "New passport")), "Call now", "#a8281e", DOC)); mid(o, (0, .1, .74), (.2, -5.0, 1.6), 60, 5, (0, .1, .7))

@scene("nicop-first-time-apply-online", "Laptop with an overseas ID card application page and a small globe")
def _(o):
    desk(OAK, 100); laptop((-.5, .5, 0), (0, 0, 9), web_svg("Overseas ID Card", (("Full name", "SAMPLE NAME"), ("Country of stay", "United Kingdom"), ("Application type", "First time")), "Apply", "#1f5fa8", CARD)); globe((1.75, .15, 0), 200, .5); idcard((1.35, -1.05, 0), (0, 0, -12), card_svg("OVERSEAS ID CARD", "#dbe8f7", "#1f5fa8")); lap(o, (.3, 0, .65))

@scene("pakistan-origin-card-poc-fee", "Sample origin card with a globe behind it")
def _(o):
    desk(WALNUT, 60); globe((.75, .7, 0), 200); upright(idcard, (-.4, -.1, 0), 9, 68, (0, .27, 0), (0, 0, 0), card_svg("ORIGIN CARD", "#f3e3cf", "#8a5a1c")); passport((-1.15, .6, 0), (0, 0, 30)); mid(o, (.12, .2, .66), (.1, -4.4, 1.6), 54, 6, (-.3, 0, .3))

@scene("pakistan-passport-renewal-from-abroad", "Suitcase, globe and green passports ready for travel")
def _(o):
    desk(TEAK, 60); suitcase((1.0, 2.5, 0), (0, 0, -8), (.18, .05, .02)); globe((-.85, .45, 0), 200); passport((.35, -.15, 0), (0, 0, 16)); passport((.62, -.05, .064), (0, 0, -9)); mid(o, (.05, .2, .62), (.2, -5.0, 2.0), 58, 7, (.2, 0, .3))

@scene("pakistani-id-card-fee-in-saudi-arabia", "Sample overseas ID card with coins and a globe turned to Arabia")
def _(o):
    desk(SAND, 100); globe((-.8, .7, 0), 200); idcard((.35, -.18, 0), (0, 0, 10), card_svg("OVERSEAS ID CARD", "#dff0dc", "#2c7a3f")); coins((.92, .35, 0), ((0, 0, 9), (.29, .02, 6), (.12, -.27, 3))); mid(o, (.05, .15, .58), (.25, -4.3, 2.0), 52, 7, (.3, 0, .15))

@scene("pay-pakistan-bills-from-abroad", "Bank card, phone and sample electricity bill beside a globe")
def _(o):
    desk(OAK, 200); paper(bill_svg(accent="#16845B"), (-.75, .1, 0), 10, size=(1.8, 2.55)); phone((.55, -.2, 0), (0, 0, -8), ui_svg("Pay bill", (("Bill", "Electricity"), ("Pay from", "Abroad"), ("Amount", "Rs 5,016")), "Pay now", "#16845B", SEND)); bankcard((1.35, -.55, 0), (0, 0, 14)); globe((1.35, .75, 0), 200, .42); high(o, (.25, .2, .30), (.35, -5.2, 3.0), 54)

@scene("pta-mobile-registration-overseas-pakistanis", "Two new phones with a green passport and a boarding pass")
def _(o):
    desk(SLATE, 60, .35); sheet(2.03, .82, printed("bp", boarding_svg(), 2000, .5), lambda x, y: .004, loc=(-.4, .75, 0), rot=(0, 0, 9)); passport((-.72, -.05, .01), (0, 0, 14)); phone((.42, .0, 0), (0, 0, -9), ui_svg("Register phone", (("Device", "IMEI 1"), ("Visitor", "120 days"), ("Status", "Free")), "Register", "#1f5fa8", CHECK)); simcard((1.02, -.1, 0), (0, 0, 25)); simcard((1.1, .28, 0), (0, 0, -30), "#dfeaf6"); close(o, (.08, .05, .03), (.2, -3.5, 2.8))

@scene("roshan-digital-account-how-to-open", "Phone with a bank account screen, bank cards and coins")
def _(o):
    desk(NAVY, 60); phone((-.35, .05, 0), (0, 0, 12), ui_svg("Digital Account", (("Account", "Active"), ("Currency", "USD / PKR"), ("Profit", "Monthly")), "Open account", "#1f6f8a", LOCK)); bankcard((.52, .22, 0), (0, 0, -14)); bankcard((.6, -.12, .010), (0, 0, 6), "#16845B"); coins((1.0, .62, 0), ((0, 0, 6), (.27, -.05, 3))); close(o, (.15, .03, .03), (.25, -3.1, 2.5))

@scene("send-money-to-pakistan-free", "Phone with a money transfer screen, an envelope and coins")
def _(o):
    desk(TEAK, 200); envelope((.45, .55, 0), (0, 0, 9)); phone((-.45, -.02, 0), (0, 0, 12), ui_svg("Send money", (("To", "Pakistan"), ("Fee", "Rs 0"), ("Arrives", "Today")), "Send", "#16845B", SEND)); coins((.45, -.3, 0), ((0, 0, 8), (.29, .06, 5), (.55, -.02, 3), (.2, -.26, 2))); close(o, (.12, .06, .04), (.25, -3.4, 2.7))

# ================================================================ tax
@scene("check-fbr-active-taxpayer-status", "Phone showing an active taxpayer SMS reply beside a calculator")
def _(o):
    desk(OAK, 60); phone((-.4, .02, 0), (0, 0, 12), sms_svg("9966", "ATL (space) CNIC", "Taxpayer status", (("Name", "SAMPLE"), ("Tax year", "2026")), ("Status", "Active"))); calculator((.78, .15, 0), (0, 0, -12), "0"); pen((-1.5, -.45, .055), (0, 87.6, 78)); close(o, (.1, 0, .03), (.25, -3.6, 2.8))

@scene("how-to-become-filer-pakistan", "Sample tax return form with a calculator, pen and coins")
def _(o):
    desk(WALNUT, 60); paper(cert_svg("TAX RETURN 2026", (("Name", "SAMPLE NAME"), ("CNIC", "00000-0000000-0"), ("Income", "Salary"), ("Status", "Filer")), "#5b3aa6", False), (-.5, .1, 0), 8); calculator((1.2, .35, 0), (0, 0, -13), "0"); pen((-.2, -.95, .1), (0, 86.4, 24)); coins((1.0, -.8, 0), ((0, 0, 5), (.28, .04, 3))); high(o)

@scene("ntn-registration-fbr-iris", "Laptop with a tax registration form, a calculator and a sample ID card")
def _(o):
    desk(SAGE, 160); laptop((-.45, .55, 0), (0, 0, 8), web_svg("Tax Registration", (("CNIC number", "00000-0000000-0"), ("Mobile number", "0300 0000000"), ("Email", "name@example.com")), "Register", "#5b3aa6", DOC)); calculator((1.65, -.45, 0), (0, 0, -14), "0"); idcard((.45, -1.05, 0), (0, 0, 8)); lap(o, (.3, 0, .6))

# ================================================================ services
@scene("bisp-8171-check-online-cnic", "Phone showing an eligibility SMS from 8171 with coins and an envelope")
def _(o):
    desk(SAND, 60); envelope((.55, .5, 0), (0, 0, -8), "#cfe0d3"); phone((-.4, .02, 0), (0, 0, 13), sms_svg("8171", "CNIC number", "BISP status", (("Registration", "Done"), ("Payment", "Sent")), ("Eligible", "Yes"))); coins((.45, -.2, 0), ((0, 0, 10), (.29, .05, 7), (.13, -.27, 4), (.45, -.24, 2))); close(o, (.1, .04, .04), (.25, -3.3, 2.6))

@scene("domicile-certificate-punjab-fee-process", "Sample domicile certificate with a small model house")
def _(o):
    desk(TEAK, 60); easel(cert_svg("DOMICILE CERTIFICATE", (("Name", "SAMPLE NAME"), ("District", "Lahore"), ("Province", "Punjab"), ("Resident since", "2001")), "#1b5e44", True, True), (-.75, .5, 0), 9); house((.95, .35, 0), (0, 0, -18)); mid(o, (.1, .3, 1.14), (.2, -6.2, 2.0), 52, 7)

@scene("driving-license-renewal-punjab", "Sample driving licence with car keys")
def _(o):
    desk(SLATE, 60, .35); idcard((-.35, .05, 0), (0, 0, 10), card_svg("DRIVING LICENCE", "#dbe8f7", "#24508f", (("Name", "SAMPLE NAME"), ("Licence number", "LHR-00-0000"), ("Vehicle type", "Car, motorcycle"), ("Expiry", "31.12.2031")))); carkey((.45, .0, 0), (0, 0, -28)); close(o, (.05, .0, .04), (.25, -2.7, 2.1))

@scene("learner-driving-licence-punjab-online", "Red model car with a learner permit on a clipboard")
def _(o):
    desk(OAK, 200); easel(cert_svg("LEARNER PERMIT", (("Name", "SAMPLE NAME"), ("Vehicle", "Car"), ("Test after", "42 days"), ("Status", "Learner")), "#a8281e", False, True), (-.8, .6, 0), 9, (1.5, 2.1)); car((.85, .05, 0), (0, 0, -145)); mid(o, (.1, .25, 1.0), (.2, -5.9, 2.0), 53, 7, (.4, 0, .4))

@scene("pakistan-government-fees-2026", "Green passport, sample ID card, calculator and coins on a desk")
def _(o):
    desk(TEAK, 160); passport((-.85, .2, 0), (0, 0, 14)); idcard((.12, .42, 0), (0, 0, -7)); calculator((1.05, .3, 0), (0, 0, -12), "0"); coins((-.05, -.35, 0), ((0, 0, 9), (.29, .04, 6), (.14, -.27, 3), (.55, -.06, 2))); high(o, (.08, .02, .05), (.25, -3.9, 3.0))

@scene("police-character-certificate-punjab", "Sample character certificate with fingerprints and an ink pad")
def _(o):
    desk(WALNUT, 60); paper(cert_svg("CHARACTER CERTIFICATE", (("Name", "SAMPLE NAME"), ("District", "Lahore"), ("Purpose", "Travel"), ("Result", "No record")), "#24395c", True, True), (-.6, .1, 0), 7); paper(finger_svg(), (1.05, -.45, 0), -9, .3, (1.5, 1.05)); inkpad((1.15, .75, 0), -14); high(o)

@scene("pta-mobile-register-karne-ka-tarika", "Phone with a device registration screen and SIM cards")
def _(o):
    desk(SAGE, 200); upright(phone, (-.45, .1, 0), 14, 72, (0, .78, 0), (0, 0, 0), ui_svg("Mobile Register", (("IMEI", "15 digits"), ("PSID", "Tayyar"), ("Status", "Approved")), "Register", "#16845B", CHECK)); upright(phone, (.5, .35, 0), -12, 72, (0, .78, 0), (0, 0, 0), sms_svg("8484", "IMEI number", "Device status", (("IMEI", "Valid"), ("PTA", "Approved")), ("Status", "OK"))); simcard((.1, -.65, 0), (0, 0, 25)); simcard((.4, -.7, 0), (0, 0, -20), "#dfeaf6"); mid(o, (.03, .1, .72), (.15, -4.8, 1.7), 60, 6, (-.3, 0, .8))

@scene("punjab-e-challan-check-online", "Red traffic light behind a model car and a phone showing an e-challan")
def _(o):
    desk(lambda: mat("road", (.06, .062, .066), .85, bump=.6, bump_scale=50), 60, .35); slab(9, .05, .002, .01, mat("line", (.7, .7, .68), .7), 0, (0, -.35, 0)); traffic_light((-1.05, .7, 0), h=1.95); car((-.2, .15, 0), (0, 0, -28), (.75, .75, .76)); upright(phone, (1.05, -.05, 0), -12, 74, (0, .78, 0), (0, 0, 0), ui_svg("E-Challan", (("Vehicle", "ABC 123"), ("Violation", "Red light"), ("Status", "Unpaid")), "Pay now", "#b3261e", CAR)); mid(o, (0, .1, .97), (.1, -5.6, 1.9), 54, 7, (.3, 0, .6))

@scene("vehicle-token-tax-punjab-online", "Blue model car with a number plate and stacks of coins")
def _(o):
    desk(OAK, 100); plate((-.1, -.72, 0), (0, 0, 4)); car((-.4, .35, 0), (0, 0, -28), (.02, .10, .38)); coins((.7, .25, 0), ((0, 0, 11), (.29, .05, 7), (.13, -.27, 4), (.45, -.22, 2))); mid(o, (.05, -.1, .24), (.25, -4.4, 2.3), 56, 8, (0, -.1, .2))

@scene("vehicle-transfer-punjab-online", "Car keys on a sample vehicle transfer deed with a model car")
def _(o):
    desk(TEAK, 60); paper(cert_svg("VEHICLE TRANSFER", (("Vehicle", "ABC 123"), ("Seller", "SAMPLE NAME"), ("Buyer", "SAMPLE NAME"), ("Biometric", "Done")), "#24508f"), (-.6, .1, 0), 8); carkey((.35, -.62, .02), (0, 0, 40)); car((1.1, .4, 0), (0, 0, -50), (.03, .22, .12)); high(o, (.15, 0, .08), (.35, -4.6, 3.1))

@scene("vehicle-verification-punjab-online", "Magnifying glass on a sample number plate with a model car behind")
def _(o):
    desk(SLATE, 60, .35); plate((0, -.1, 0), (0, 0, 6)); magnifier((.45, -.02, .15), (0, 0, 30)); car((-.45, .85, 0), (0, 0, -20), (.6, .32, .02)); high(o, (.08, .22, .18), (.25, -4.3, 2.4), 54)

# ================================================================ category banners
@scene("category-nadra", "Sample identity cards on a wooden desk")
def _(o):
    desk(OAK, 60)
    for i, c in enumerate((("#d9efe2", "#16845B"), ("#dbe8f7", "#24508f"), ("#f3e3cf", "#8a5a1c"))): idcard((-.93 + i*.93, .02 + (i % 2)*.12, 0), (0, 0, (10, -6, 9)[i]), card_svg(c1=c[0], c2=c[1]))
    close(o, (.0, .05, .03), (.15, -2.9, 2.6), 52)

@scene("category-passport", "Green passports with a globe on a desk")
def _(o):
    desk(TEAK, 200); globe((.95, .7, 0), 200); passport((-.85, .1, 0), (0, 0, 18)); passport((-.35, 0, .064), (0, 0, -8)); mid(o, (.05, .2, .52), (.15, -4.6, 2.2), 52, 8, (-.2, 0, .2))

@scene("category-bills", "Electricity bill, calculator and glowing light bulb")
def _(o):
    desk(WALNUT, 60, .35); paper(bill_svg(accent="#b0561a"), (-.7, .1, 0), 8); calculator((.85, .15, 0), (0, 0, -8)); bulb((1.55, -.35, .22), (0, 78, 70), 5); high(o, (.15, .02, .05))

@scene("category-tax", "Calculator, coins and a sample tax form")
def _(o):
    desk(SAGE, 60); paper(cert_svg("TAX RETURN", (("Name", "SAMPLE NAME"), ("CNIC", "00000-0000000-0"), ("Tax year", "2026"), ("Status", "Filer")), "#5b3aa6", False), (-.95, .1, 0), 10); calculator((.45, .1, 0), (0, 0, -10), "0"); coins((1.25, .1, 0), ((0, 0, 12), (.3, .05, 8), (.13, -.3, 5), (.45, -.25, 3))); high(o, (.15, .02, .05))

@scene("category-overseas", "Globe, suitcase and green passport ready for travel")
def _(o):
    desk(OAK, 60); suitcase((-1.6, 2.6, 0), (0, 0, 10)); globe((.95, .5, 0), 200); upright(passport, (-.25, .05, 0), 6, 74, (0, .63, 0), (0, 0, 0)); mid(o, (.05, .2, .72), (.15, -5.2, 1.7), 56, 6, (0, .1, .6))

@scene("category-services", "Model car, small house and a sample certificate on a desk")
def _(o):
    desk(SAND, 60); easel(cert_svg("CERTIFICATE", (("Name", "SAMPLE NAME"), ("District", "Lahore"), ("Issued", "2026"), ("Status", "Approved"))), (0, .8, 0), 0, (1.5, 2.1)); car((-1.25, .1, 0), (0, 0, -30)); house((1.3, .3, 0), (0, 0, -16)); mid(o, (0, .3, .9), (.1, -6.2, 2.0), 50, 7, (0, .2, .6))

if __name__ == "__main__":
    a = sys.argv[1:]; out = a[a.index("--out") + 1] if "--out" in a else os.path.join(ROOT, "photos")
    if "--draft" in a: Q.update(w=480, h=270, samples=24)
    os.makedirs(out, exist_ok=True)
    if "--yml" in a:
        with open(os.path.join(ROOT, "content", "photos.yml"), "w", encoding="utf-8") as f:
            f.write("# Written by tools/render/thumbnails.py --yml. Pictures are photos/<slug>.jpg.\n")
            for k in sorted(S): f.write(f'{k}:\n  alt: "{S[k][0]}"\n')
        sys.exit()
    todo = [s for s in S if not os.path.exists(os.path.join(out, s + ".jpg"))] if "--missing" in a else [x for x in a if x in S]
    for s in todo:
        try: reset(); S[s][1](os.path.join(out, s + ".jpg")); print("DONE", s, flush=True)
        except Exception as e: print("FAIL", s, repr(e), flush=True)
