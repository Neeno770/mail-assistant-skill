"""Builds the demo in docs/demo/ from fake data (sender alex@example.com).

Usage: python docs/demo/make_demo.py
Needs: python-pptx, pillow, and Chrome or Edge (headless screenshots).
Output: docs/demo/{email.txt, slides.pptx, content.py, study-notes.docx,
        email.png, study-notes.png, infographic.png, demo.gif} and docs/demo.png
"""
import html, os, re, runpy, shutil, subprocess, sys, tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.util import Pt

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
RED = "#B01722"

BROWSERS = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    "/usr/bin/google-chrome", "/usr/bin/chromium",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
]

EMAIL = {
    "from": "Alex <alex@example.com>",
    "to": "you",
    "subject": "Study notes for immunology?",
    "body": ("Hi! Can you turn these slides into study notes per learning objective?\n\n"
             "A small infographic would be great too.\n\nThanks!\nAlex"),
    "attachment": "vaccines.pptx",
}

SLIDES = [
    ("What is in a vaccine?",
     "Learning objective 1: explain what a vaccine contains",
     ["A harmless part or weakened form of a pathogen (the antigen)",
      "Sometimes an adjuvant to boost the response",
      "Types: inactivated, live-attenuated, subunit, mRNA"]),
    ("How the immune system responds",
     "Learning objective 2: describe the first immune response",
     ["Antigen-presenting cells show the antigen to T cells",
      "Helper T cells activate B cells",
      "B cells make antibodies that bind the antigen"]),
    ("Memory and herd immunity",
     "Learning objective 3: explain immunological memory",
     ["Memory B and T cells stay after vaccination",
      "Second contact: faster, stronger response",
      "Enough immune people protect those who cannot be vaccinated"]),
]

CONTENT = {
    "TITLE": "1 – How vaccines train the immune system",
    "SUBTITLE": "Study notes from vaccines.pptx (example)",
    "TAGLINE": "Notes – learning objectives & key points",
    "BLOCKS": [
        ("H", "1. What is in a vaccine?"),
        ("P", "A vaccine shows the immune system a **harmless version of a pathogen**, so it can practise without getting sick."),
        ("B", "**Antigen:** the part the immune system recognises (a protein, a weakened or inactivated pathogen, or mRNA that codes for the protein)."),
        ("B", "**Adjuvant:** an extra ingredient that makes the response stronger."),
        ("B", "**Types:** inactivated, live-attenuated, subunit and mRNA vaccines."),
        ("H", "2. How does the immune system respond?"),
        ("B", "**Antigen-presenting cells** pick up the antigen and show it to **helper T cells**."),
        ("B", "Helper T cells activate **B cells**, which make **antibodies** that bind the antigen."),
        ("B", "**Killer T cells** learn to recognise infected cells."),
        ("H", "3. Why does the protection last?"),
        ("B", "**Memory B and T cells** stay in the body after vaccination."),
        ("B", "On real contact the response is **faster and stronger**, often before you feel ill."),
        ("B", "**Herd immunity:** when enough people are immune, the pathogen spreads less, which protects people who cannot be vaccinated."),
        ("SP", ""),
        ("H", "Key points"),
        ("B", "A vaccine is a safe rehearsal with an antigen."),
        ("B", "T cells and B cells learn to recognise it and make antibodies."),
        ("B", "Memory cells give fast protection later; herd immunity protects others."),
    ],
}


def find_browser():
    for b in BROWSERS:
        if os.path.exists(b):
            return b
    for name in ("chrome", "msedge", "chromium", "google-chrome"):
        p = shutil.which(name)
        if p:
            return p
    sys.exit("No Chrome or Edge found for headless screenshots.")


def shot(browser, html_text, out, w, h):
    with tempfile.TemporaryDirectory() as tmp:
        page = Path(tmp) / "page.html"
        page.write_text(html_text, encoding="utf-8")
        subprocess.run([browser, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                        f"--user-data-dir={tmp}/profile", "--force-device-scale-factor=2",
                        f"--window-size={w},{h}", f"--screenshot={out}", page.as_uri()],
                       check=True, capture_output=True, timeout=120)
    print("ok", out.name)


def make_slides(out):
    prs = Presentation()
    for title, objective, bullets in SLIDES:
        s = prs.slides.add_slide(prs.slide_layouts[1])
        s.shapes.title.text = title
        s.shapes.title.text_frame.paragraphs[0].runs[0].font.color.rgb = RGBColor(0xB0, 0x17, 0x22)
        tf = s.placeholders[1].text_frame
        tf.text = objective
        tf.paragraphs[0].runs[0].font.italic = True
        for b in bullets:
            p = tf.add_paragraph()
            p.text = b
            p.level = 1
            p.runs[0].font.size = Pt(20)
    prs.core_properties.author = "mail-assistant"
    prs.core_properties.last_modified_by = "mail-assistant"
    prs.core_properties.title = "How vaccines train the immune system"
    prs.save(out)
    print("ok", out.name)


def make_content(out):
    lines = [f"TITLE = {CONTENT['TITLE']!r}", f"SUBTITLE = {CONTENT['SUBTITLE']!r}",
             f"TAGLINE = {CONTENT['TAGLINE']!r}", "BLOCKS = ["]
    lines += [f" ({t!r}, {x!r})," for t, x in CONTENT["BLOCKS"]]
    lines.append("]")
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")


def rich(t):
    t = html.escape(t)
    return re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)


def email_html():
    body = "".join(f"<p>{html.escape(p).replace(chr(10), '<br>')}</p>" for p in EMAIL["body"].split("\n\n"))
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
body{{margin:0;background:#f1f1f1;font-family:'Segoe UI',Calibri,Arial,sans-serif;color:#222}}
.bar{{background:{RED};color:#fff;padding:18px 28px;font-size:20px;font-weight:600}}
.card{{background:#fff;margin:28px;border-radius:12px;box-shadow:0 2px 10px rgba(0,0,0,.08);padding:28px 32px}}
h1{{font-size:26px;margin:0 0 18px}}
.meta{{display:flex;gap:14px;align-items:center;border-bottom:1px solid #eee;padding-bottom:18px;margin-bottom:8px}}
.av{{width:48px;height:48px;border-radius:50%;background:{RED};color:#fff;display:flex;align-items:center;justify-content:center;font-size:22px;font-weight:700}}
.who b{{font-size:17px}} .who div{{color:#777;font-size:14px;margin-top:2px}}
p{{font-size:18px;line-height:1.55;margin:16px 0}}
.att{{display:inline-flex;gap:12px;align-items:center;border:1px solid #ddd;border-radius:10px;padding:12px 16px;margin-top:10px}}
.ic{{width:36px;height:44px;background:#D24726;color:#fff;border-radius:4px;font-size:12px;font-weight:700;display:flex;align-items:center;justify-content:center}}
.att small{{color:#888;display:block}}
</style></head><body><div class="bar">Inbox</div><div class="card">
<h1>{html.escape(EMAIL['subject'])}</h1>
<div class="meta"><div class="av">A</div><div class="who"><b>{html.escape(EMAIL['from'])}</b><div>to {EMAIL['to']}</div></div></div>
{body}
<div class="att"><div class="ic">PPT</div><div><b>{EMAIL['attachment']}</b><small>3 slides</small></div></div>
</div></body></html>"""


def notes_html():
    """HTML view of page 1 of the docx, same layout as scripts/build.py + the template."""
    parts = []
    for typ, t in CONTENT["BLOCKS"]:
        if typ == "H":
            parts.append(f"<h2>{html.escape(t)}</h2>")
        elif typ == "P":
            parts.append(f"<p>{rich(t)}</p>")
        elif typ == "L":
            parts.append(f"<p class='l'>{rich(t)}</p>")
        elif typ == "B":
            parts.append(f"<li>{rich(t)}</li>")
        elif typ == "SP":
            parts.append("<div style='height:11px'></div>")
    body = re.sub(r"((?:<li>.*?</li>)+)", r"<ul>\1</ul>", "".join(parts))
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
body{{margin:0;background:#fff;font-family:Calibri,Carlito,Arial,sans-serif;color:#222}}
.page{{width:794px;height:1123px;box-sizing:border-box;padding:67px;overflow:hidden}}
.t{{color:{RED};font-weight:700;font-size:26.7px;margin-bottom:3px}}
.s{{font-style:italic;font-size:16px;margin-bottom:4px}}
.g{{color:#777;font-size:13.3px;border-bottom:2px solid {RED};padding-bottom:8px;margin-bottom:16px}}
h2{{font-size:16px;font-weight:700;margin:13px 0 7px}}
p{{font-size:14.7px;line-height:1.35;margin:0 0 8px}}
ul{{margin:0;padding-left:24px}} li{{font-size:14.7px;line-height:1.35;margin-bottom:4px}}
</style></head><body><div class="page">
<div class="t">{html.escape(CONTENT['TITLE'])}</div><div class="s">{html.escape(CONTENT['SUBTITLE'])}</div>
<div class="g">{html.escape(CONTENT['TAGLINE'])}</div>{body}</div></body></html>"""


def infographic_html():
    steps = [
        ("1", "The vaccine", "A harmless antigen is shown to the body: a protein, a weakened pathogen or mRNA."),
        ("2", "Alarm", "Antigen-presenting cells show the antigen to helper T cells."),
        ("3", "Antibodies", "Helper T cells activate B cells, which make antibodies against the antigen."),
        ("4", "Memory", "Memory B and T cells stay. Real contact? A fast, strong response."),
    ]
    cards = "".join(f"""<div class="step"><div class="n">{n}</div><div><h3>{h}</h3><p>{p}</p></div></div>"""
                    for n, h, p in steps)
    people = "".join(f"<span class='p {'on' if i % 5 else ''}'></span>" for i in range(1, 41))
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
body{{margin:0;background:#fff;font-family:Calibri,'Segoe UI',Arial,sans-serif;color:#222}}
.page{{width:794px;height:1123px;box-sizing:border-box;padding:56px 60px;display:flex;flex-direction:column}}
.top{{background:{RED};color:#fff;border-radius:18px;padding:34px 38px}}
.top small{{letter-spacing:2px;font-size:14px;opacity:.85}} .top h1{{font-size:44px;margin:8px 0 6px;line-height:1.05}}
.top p{{font-size:19px;margin:0;opacity:.95}}
.steps{{margin-top:34px;display:flex;flex-direction:column;gap:18px}}
.step{{display:flex;gap:22px;align-items:center;border:2px solid #f0d6d8;border-radius:16px;padding:20px 24px}}
.n{{flex:none;width:62px;height:62px;border-radius:50%;background:{RED};color:#fff;font-size:30px;font-weight:700;display:flex;align-items:center;justify-content:center}}
h3{{margin:0 0 4px;font-size:24px;color:{RED}}} .step p{{margin:0;font-size:18px;line-height:1.35}}
.herd{{margin-top:30px;background:#faf1f2;border-radius:16px;padding:24px 28px;display:flex;gap:26px;align-items:center}}
.grid{{display:grid;grid-template-columns:repeat(10,18px);gap:7px;flex:none}}
.p{{width:18px;height:18px;border-radius:50%;background:#d9d9d9}} .p.on{{background:{RED}}}
.herd h3{{color:#222}} .herd p{{margin:0;font-size:17px;line-height:1.35}}
.foot{{margin-top:auto;text-align:center;color:#888;font-size:14px}}
</style></head><body><div class="page">
<div class="top"><small>INFOGRAPHIC</small><h1>How vaccines train<br>the immune system</h1><p>A safe rehearsal, so your body is ready for the real thing.</p></div>
<div class="steps">{cards}</div>
<div class="herd"><div class="grid">{people}</div><div><h3>Herd immunity</h3><p>When most people are immune, the pathogen spreads less. That protects people who cannot be vaccinated.</p></div></div>
<div class="foot">Example made with mail-assistant · fictional request</div>
</div></body></html>"""


def font(size, bold=False):
    for f in (["calibrib.ttf", "arialbd.ttf", "DejaVuSans-Bold.ttf"] if bold else ["calibri.ttf", "arial.ttf", "DejaVuSans.ttf"]):
        try:
            return ImageFont.truetype(f, size)
        except OSError:
            continue
    return ImageFont.load_default()


def fit(img, h):
    return img.resize((round(img.width * h / img.height), h), Image.LANCZOS)


def framed(img, h):
    """Scaled panel with a thin border and soft shadow."""
    im = fit(img.convert("RGB"), h)
    out = Image.new("RGB", (im.width + 16, im.height + 16), "white")
    d = ImageDraw.Draw(out)
    d.rounded_rectangle((6, 8, im.width + 12, im.height + 14), 10, fill="#e2e2e2")
    out.paste(im, (4, 4))
    d.rectangle((4, 4, im.width + 3, im.height + 3), outline="#d0d0d0", width=2)
    return out


def arrow(d, x, y, w):
    d.line((x, y, x + w - 22, y), fill=RED, width=8)
    d.polygon([(x + w, y), (x + w - 30, y - 20), (x + w - 30, y + 20)], fill=RED)


def make_composite(panels, labels, out):
    H, gap, top, pad = 900, 130, 120, 60
    fr = [framed(p, H) for p in panels]
    W = pad * 2 + sum(f.width for f in fr) + gap * (len(fr) - 1)
    canvas = Image.new("RGB", (W, top + H + 16 + pad), "white")
    d = ImageDraw.Draw(canvas)
    x = pad
    for i, (f, lab) in enumerate(zip(fr, labels)):
        tw = d.textlength(lab, font=font(50, True))
        d.text((x + (f.width - tw) / 2, 36), lab, fill="#222", font=font(50, True))
        canvas.paste(f, (x, top))
        if i < len(fr) - 1:
            arrow(d, x + f.width + 25, top + H // 2, gap - 50)
        x += f.width + gap
    canvas.save(out, optimize=True)
    print("ok", out.name)
    return canvas


def make_gif(panels, labels, composite, out):
    W, H = 1200, 900
    frames = []
    for i, (p, lab) in enumerate(zip(panels, labels)):
        fr = Image.new("RGB", (W, H), "white")
        d = ImageDraw.Draw(fr)
        title = f"{i + 1}. {lab}"
        tw = d.textlength(title, font=font(46, True))
        d.text(((W - tw) / 2, 24), title, fill=RED, font=font(46, True))
        im = framed(p, H - 110)
        fr.paste(im, ((W - im.width) // 2, 92))
        frames.append(fr)
    overview = fit(composite, int(composite.height * W / composite.width) if composite.width > W else composite.height)
    if overview.width > W:
        overview = overview.resize((W, round(overview.height * W / overview.width)), Image.LANCZOS)
    last = Image.new("RGB", (W, H), "white")
    last.paste(overview, ((W - overview.width) // 2, (H - overview.height) // 2))
    frames.append(last)
    pal = [f.quantize(colors=128, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE) for f in frames]
    pal[0].save(out, save_all=True, append_images=pal[1:], duration=2000, loop=0, optimize=True)
    print("ok", out.name)


def main():
    browser = find_browser()
    (HERE / "email.txt").write_text(
        f"From: {EMAIL['from']}\nTo: {EMAIL['to']}\nSubject: {EMAIL['subject']}\n"
        f"Attachment: {EMAIL['attachment']}\n\n{EMAIL['body']}\n", encoding="utf-8")
    make_slides(HERE / "slides.pptx")
    make_content(HERE / "content.py")
    subprocess.run([sys.executable, str(ROOT / "scripts" / "build.py"),
                    str(HERE / "content.py"), str(HERE / "study-notes.docx")], check=True)
    shot(browser, email_html(), HERE / "email.png", 794, 1123)
    shot(browser, notes_html(), HERE / "study-notes.png", 794, 1123)
    shot(browser, infographic_html(), HERE / "infographic.png", 794, 1123)
    labels = ["Email", "Study notes", "Infographic"]
    panels = [Image.open(HERE / f) for f in ("email.png", "study-notes.png", "infographic.png")]
    comp = make_composite(panels, labels, ROOT / "docs" / "demo.png")
    make_gif(panels, labels, comp, HERE / "demo.gif")


if __name__ == "__main__":
    main()
