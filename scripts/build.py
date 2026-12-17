"""Builds a .docx in exactly the same layout every time (template = assets/template.docx).
Usage: python3 build.py content.py out.docx
content.py defines TITLE, SUBTITLE, BLOCKS (list of (type, text)) and optionally TAGLINE (grey line under the title).
types: H = heading (Heading2), P = paragraph, L = label paragraph (little space after),
       B = bullet, SP = blank line. **bold** becomes bold.
"""
import sys, re, zipfile, shutil, runpy
from xml.sax.saxutils import escape

import os
TPL = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'template.docx')
RPR = ('<w:rPr><w:rFonts w:ascii="Calibri" w:cs="Calibri" w:eastAsia="Calibri" w:hAnsi="Calibri"/>'
       '{b}<w:color w:val="{c}"/><w:sz w:val="{s}"/><w:szCs w:val="{s}"/></w:rPr>')

def run(t, bold=False, color='222222', size=22, italic=False):
    b = ('<w:b/><w:bCs/>' if bold else '') + ('<w:i/><w:iCs/>' if italic else '')
    return '<w:r>' + RPR.format(b=b, c=color, s=size) + f'<w:t xml:space="preserve">{escape(t)}</w:t></w:r>'

def rich(t):
    parts = re.split(r'(\*\*.+?\*\*)', t)
    return ''.join(run(p[2:-2], bold=True) if p.startswith('**') else run(p) for p in parts if p)

def para(ppr, body):
    return f'<w:p><w:pPr>{ppr}</w:pPr>{body}</w:p>'

def build(cfile, out):
    c = runpy.run_path(cfile)
    x = [para('<w:spacing w:after="40"/>', run(c['TITLE'], bold=True, color='B01722', size=40)),
         para('<w:spacing w:after="60"/>', run(c['SUBTITLE'], italic=True, size=24)),
         para('<w:pBdr><w:bottom w:val="single" w:color="B01722" w:sz="12" w:space="6"/></w:pBdr><w:spacing w:after="240"/>',
              run(c.get('TAGLINE','Notes – questions & key points'), color='777777', size=20))]
    for typ, t in c['BLOCKS']:
        if typ == 'H':
            x.append(para('<w:pStyle w:val="Heading2"/>', f'<w:r><w:t xml:space="preserve">{escape(t)}</w:t></w:r>'))
        elif typ == 'P':
            x.append(para('<w:spacing w:after="120"/>', rich(t)))
        elif typ == 'L':
            x.append(para('<w:spacing w:after="60"/>', rich(t)))
        elif typ == 'B':
            x.append(para('<w:pStyle w:val="ListParagraph"/><w:numPr><w:ilvl w:val="0"/><w:numId w:val="2"/></w:numPr><w:spacing w:after="60"/>', rich(t)))
        elif typ == 'SP':
            x.append(para('<w:spacing w:before="160"/>', ''))
    zin = zipfile.ZipFile(TPL)
    doc = zin.read('word/document.xml').decode()
    head = doc[:doc.index('<w:body>') + len('<w:body>')]
    sect = doc[doc.index('<w:sectPr'):]
    new = head + ''.join(x) + sect
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            data = new.encode() if item.filename == 'word/document.xml' else zin.read(item.filename)
            zout.writestr(item, data)
    print('ok', out)

if __name__ == '__main__':
    build(sys.argv[1], sys.argv[2])
