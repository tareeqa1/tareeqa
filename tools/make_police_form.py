"""Builds the printable Punjab police character certificate form pack (PDF + preview image).

Run: python3 tools/make_police_form.py
Output: static/downloads/punjab-police-character-certificate-form.pdf
        static/downloads/punjab-police-character-certificate-form-preview.webp
The pack is Tareeqa's own preparation sheet and letter templates. It is clearly
labelled as unofficial and does not copy any government form or logo.
"""
import os, subprocess, tempfile
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor, white
from reportlab.pdfgen import canvas

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "static", "downloads")
PDF = os.path.join(OUT, "punjab-police-character-certificate-form.pdf")
W, H = A4
GREEN, INK, MUTED, LINE, SOFT = HexColor("#0f8a5a"), HexColor("#10243A"), HexColor("#5b6b7c"), HexColor("#b9c4cf"), HexColor("#eef6f1")
M = 42

def header(c, title, sub, page):
    c.setFillColor(GREEN); c.rect(0, H - 78, W, 78, stroke=0, fill=1)
    c.setFillColor(white); c.setFont("Helvetica-Bold", 17); c.drawString(M, H - 38, title)
    c.setFont("Helvetica", 10); c.drawString(M, H - 58, sub)
    c.setFont("Helvetica-Bold", 10); c.drawRightString(W - M, H - 38, f"Page {page} of 3")
    c.setFont("Helvetica", 8.5); c.drawRightString(W - M, H - 58, "tareeqa.netlify.app")

def footer(c):
    c.setStrokeColor(LINE); c.line(M, 46, W - M, 46)
    c.setFillColor(MUTED); c.setFont("Helvetica", 7.6)
    c.drawString(M, 34, "Unofficial preparation form by Tareeqa (independent guide website). Not issued by Punjab Police. The character certificate")
    c.drawString(M, 24, "itself is issued only at a Police Khidmat Markaz (PKM), where staff enter your details on computer. Confirm fee and documents at the counter.")

def section(c, y, text):
    c.setFillColor(SOFT); c.roundRect(M, y - 6, W - 2 * M, 20, 4, stroke=0, fill=1)
    c.setFillColor(GREEN); c.setFont("Helvetica-Bold", 10.5); c.drawString(M + 8, y, text.upper())
    return y - 26

def field(c, x, y, w, label):
    c.setFillColor(MUTED); c.setFont("Helvetica", 8.2); c.drawString(x, y + 12, label)
    c.setStrokeColor(LINE); c.setLineWidth(.8); c.line(x, y - 2, x + w, y - 2)

def boxes(c, x, y, n, label):
    c.setFillColor(MUTED); c.setFont("Helvetica", 8.2); c.drawString(x, y + 14, label)
    c.setStrokeColor(LINE)
    for i in range(n): c.rect(x + i * 14, y - 4, 13, 14, stroke=1, fill=0)

def tick(c, x, y, label):
    c.setStrokeColor(INK); c.rect(x, y - 1, 9, 9, stroke=1, fill=0)
    c.setFillColor(INK); c.setFont("Helvetica", 9); c.drawString(x + 14, y, label)

def para(c, x, y, lines, size=10, lead=15, font="Helvetica"):
    c.setFillColor(INK); c.setFont(font, size)
    for ln in lines: c.drawString(x, y, ln); y -= lead
    return y

def page1(c):
    header(c, "Punjab Police Character Certificate: Application Form", "Fill this before you visit a Police Khidmat Markaz. Take it with your original documents.", 1)
    y = H - 110
    y = section(c, y, "1. Purpose of the certificate")
    for i, t in enumerate(["Visa / immigration", "Job", "Study / scholarship", "Driver registration", "Other"]):
        tick(c, M + 4 + i * 103, y, t)
    y -= 28; field(c, M, y, W - 2 * M, "Country or organisation it is for (for example Saudi Arabia, UAE, UK, a bank)")
    y -= 34
    y = section(c, y, "2. Applicant details (as written on CNIC)")
    field(c, M, y - 6, 250, "Full name"); field(c, M + 262, y - 6, W - 2 * M - 262, "Father's / husband's name")
    y -= 40; boxes(c, M, y, 13, "CNIC number (13 digits)"); field(c, M + 200, y - 2, 140, "Date of birth (DD-MM-YYYY)"); field(c, M + 352, y - 2, W - 2 * M - 352, "Gender")
    y -= 40; field(c, M, y, 250, "Passport number (needed for visa cases)"); field(c, M + 262, y, W - 2 * M - 262, "Passport expiry date")
    y -= 38; field(c, M, y, 250, "Mobile number"); field(c, M + 262, y, W - 2 * M - 262, "Email (optional)")
    y -= 38; field(c, M, y, W - 2 * M, "Present address")
    y -= 34; field(c, M, y, W - 2 * M, "Permanent address (as on CNIC)")
    y -= 34; field(c, M, y, 250, "District / police station of present address"); field(c, M + 262, y, W - 2 * M - 262, "Years lived at this address")
    y -= 38; field(c, M, y, W - 2 * M, "Other places lived in Pakistan (with years), and stay abroad if any")
    y -= 34
    y = section(c, y, "3. Applying for someone abroad (fill only if a relative applies)")
    field(c, M, y - 6, 250, "Relative's name"); field(c, M + 262, y - 6, 120, "Relation"); field(c, M + 394, y - 6, W - 2 * M - 394, "Relative's CNIC")
    y -= 40
    y = section(c, y, "4. Document checklist (originals + photocopies)")
    items = ["Original CNIC / B-Form + copy", "Original passport + copy", "Affidavit on stamp paper (page 3)", "Recent photographs",
             "Authority letter if you are abroad (page 2)", "Fee for PKM counter (Rs 500 as reported)"]
    for i, t in enumerate(items):
        tick(c, M + 4 + (i % 2) * 260, y - (i // 2) * 18, t)
    y -= 66
    y = section(c, y, "5. Declaration")
    y = para(c, M, y - 2, ["I confirm that the information above is correct and that I have no criminal case pending against me,", "to the best of my knowledge."], size=9.2, lead=13)
    y -= 18; field(c, M, y, 200, "Signature / thumb impression"); field(c, M + 262, y, W - 2 * M - 262, "Date")
    footer(c)

def page2(c):
    header(c, "Authority Letter Template (applicant living abroad)", "Print, fill and sign. Get it stamped by the embassy or attested by two witnesses.", 2)
    y = H - 118
    c.setFillColor(INK); c.setFont("Helvetica", 10)
    y = para(c, M, y, ["To,", "The In-charge,", "Police Khidmat Markaz, ______________________ (district), Punjab", "",
        "Subject: Authority letter for collection of my police character certificate", "", "Respected Sir / Madam,", ""], lead=16)
    y = para(c, M, y, [
        "I, ____________________________ son / daughter / wife of ____________________________,",
        "holder of CNIC / NICOP No. _______________________ and Passport No. ____________________,",
        "am currently living in ____________________ (country) since ______________ (month / year),",
        "a total of about ______ years.", "",
        "I need a police character certificate for ______________________________ (purpose).",
        "I hereby authorise my ______________ (relation) Mr / Ms ____________________________,",
        "holder of CNIC No. _______________________, to apply for and collect my police character",
        "certificate on my behalf, and to sign any related papers.", "",
        "Copies of my CNIC / NICOP and passport are attached.", "",
        "Yours faithfully,"], lead=17)
    y -= 26
    field(c, M, y, 220, "Signature of applicant"); field(c, M + 262, y, W - 2 * M - 262, "Date")
    y -= 38; field(c, M, y, 220, "Address abroad"); field(c, M + 262, y, W - 2 * M - 262, "Phone / WhatsApp")
    y -= 40
    y = section(c, y, "Attestation (choose one)")
    c.setFillColor(INK); c.setFont("Helvetica", 9.2)
    c.drawString(M, y, "A) Stamp of the Pakistani Embassy / Consulate:")
    c.setStrokeColor(LINE); c.setDash(4, 3); c.roundRect(M, y - 92, 220, 80, 6, stroke=1, fill=0); c.setDash()
    c.drawString(M + 262, y, "B) Two witnesses who know the applicant:")
    yy = y - 30
    for n in (1, 2):
        field(c, M + 262, yy, W - 2 * M - 262, f"Witness {n}: name, CNIC and signature"); yy -= 34
    y -= 118
    y = para(c, M, y, ["Your relative takes this letter, their own original CNIC, your CNIC and passport copies and the affidavit to the PKM."], size=8.6, lead=12)
    footer(c)

def page3(c):
    header(c, "Affidavit Template (type on stamp paper)", "Ask the PKM or stamp vendor for the stamp paper value. Attest it if asked.", 3)
    y = H - 118
    c.setFillColor(INK)
    c.setFont("Helvetica-Bold", 12); c.drawCentredString(W / 2, y, "AFFIDAVIT"); y -= 30
    y = para(c, M, y, [
        "I, ____________________________ son / daughter / wife of ____________________________,",
        "CNIC No. _______________________, resident of ______________________________________,",
        "do hereby solemnly affirm and declare as under:", ""], lead=17)
    pts = ["That I am a citizen of Pakistan and the above particulars are correct.",
           "That I have lived at the above address since ______________ (year).",
           "That no criminal case, FIR or court proceeding is pending against me in Pakistan,",
           "   to the best of my knowledge.",
           "That I have never been convicted by any court of law.",
           "That I need a police character certificate for ______________________ (purpose / country).",
           "That if any statement above is found false, I shall be liable under the law."]
    n = 1
    for p in pts:
        lab = f"{n}.  " if not p.startswith("   ") else "     "
        if not p.startswith("   "): n += 1
        y = para(c, M, y, [lab + p.strip()], lead=19)
    y -= 10
    y = para(c, M, y, ["Verification: Verified on oath at ______________ on this ____ day of ____________, 20____,",
                       "that the contents of this affidavit are true and correct to the best of my knowledge and belief."], lead=17)
    y -= 34
    field(c, W - M - 220, y, 220, "DEPONENT: signature / thumb impression")
    y -= 40; field(c, W - M - 220, y, 220, "CNIC No.")
    y -= 50
    y = section(c, y, "Quick reminders")
    y = para(c, M, y - 2, ["- Apply at any Police Khidmat Markaz in Punjab. You do not need to go to your own district.",
        "- The certificate is usually ready in about 3 working days. Some counters take longer.",
        "- Pay only at the PKM counter and keep the receipt. Do not pay agents.",
        "- Full guide: tareeqa.netlify.app/articles/police-character-certificate-punjab.html"], size=9.2, lead=15)
    footer(c)

def main():
    os.makedirs(OUT, exist_ok=True)
    c = canvas.Canvas(PDF, pagesize=A4)
    c.setTitle("Punjab Police Character Certificate Form (printable) - Tareeqa")
    c.setAuthor("Tareeqa"); c.setSubject("Application sheet, authority letter and affidavit templates")
    for f in (page1, page2, page3): f(c); c.showPage()
    c.save()
    with tempfile.TemporaryDirectory() as td:
        subprocess.run(["pdftoppm", "-png", "-r", "110", "-f", "1", "-l", "1", PDF, os.path.join(td, "p")], check=True)
        from PIL import Image
        png = [f for f in os.listdir(td) if f.endswith(".png")][0]
        im = Image.open(os.path.join(td, png)).convert("RGB")
        im.thumbnail((900, 1300))
        im.save(os.path.join(OUT, "punjab-police-character-certificate-form-preview.webp"), "WEBP", quality=80)
        print("preview", im.size)
    print("wrote", PDF, os.path.getsize(PDF))

if __name__ == "__main__":
    main()
