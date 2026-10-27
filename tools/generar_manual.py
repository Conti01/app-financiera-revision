"""Genera el PDF de entrega desde el manual Markdown y capturas sintéticas."""
import re
from html import escape
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.utils import ImageReader
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, KeepTogether, PageBreak

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'output' / 'pdf'
OUT.mkdir(parents=True, exist_ok=True)
# Fuentes: Windows Segoe UI si está disponible, DejaVu Sans en Linux.
windows = Path('C:/Windows/Fonts')
fonts = (windows / 'segoeui.ttf', windows / 'segoeuib.ttf') if (windows / 'segoeui.ttf').exists() else (Path('/usr/share/fonts/TTF/DejaVuSans.ttf'), Path('/usr/share/fonts/TTF/DejaVuSans-Bold.ttf'))
if not fonts[0].exists():
    from reportlab.rl_config import TTFSearchPath
    for folder in TTFSearchPath:
        match = Path(folder) / 'DejaVuSans.ttf'
        if match.exists():
            fonts = (match, match.parent / 'DejaVuSans-Bold.ttf')
            break
if not all(font.exists() for font in fonts):
    raise RuntimeError('No se encontraron fuentes DejaVu Sans. Instale ttf-dejavu en CachyOS.')
pdfmetrics.registerFont(TTFont('Balance', str(fonts[0])))
pdfmetrics.registerFont(TTFont('BalanceBold', str(fonts[1])))
pdfmetrics.registerFontFamily('Balance', normal='Balance', bold='BalanceBold', italic='Balance', boldItalic='BalanceBold')
styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name='BodyBalance', fontName='Balance', fontSize=10, leading=15, textColor=colors.HexColor('#20352c'), spaceAfter=9, allowWidows=0, allowOrphans=0))
styles.add(ParagraphStyle(name='TitleBalance', fontName='BalanceBold', fontSize=25, leading=32, textColor=colors.HexColor('#174333'), spaceAfter=18))
styles.add(ParagraphStyle(name='SectionBalance', fontName='BalanceBold', fontSize=14, leading=19, textColor=colors.HexColor('#174333'), spaceBefore=14, spaceAfter=9, keepWithNext=True))
styles.add(ParagraphStyle(name='CaptionBalance', fontName='Balance', fontSize=8, leading=11, textColor=colors.HexColor('#53695d'), spaceAfter=15))
styles.add(ParagraphStyle(name='ListBalance', parent=styles['BodyBalance'], leftIndent=12, firstLineIndent=-10, spaceAfter=5))
story = []


def inline(text):
    return escape(text).replace('`', '')


def footer(canvas, doc):
    canvas.saveState()
    canvas.setStrokeColor(colors.HexColor('#d8e2db'))
    canvas.line(46, 40, A4[0]-46, 40)
    canvas.setFont('Balance', 8)
    canvas.setFillColor(colors.HexColor('#53695d'))
    canvas.drawString(46, 27, 'BALANCE | Manual de usuario | 27/10/2026')
    canvas.drawRightString(A4[0]-46, 27, str(doc.page))
    canvas.restoreState()


def main():
    text = (ROOT / 'docs' / 'MANUAL_USUARIO.md').read_text(encoding='utf-8')
    for block in re.split(r'\n\s*\n', text.strip()):
        if block.startswith('# '):
            story.append(Paragraph(inline(block[2:]), styles['TitleBalance']))
        elif block.startswith('## '):
            story.append(Paragraph(inline(block[3:]), styles['SectionBalance']))
        elif block.startswith('!['):
            match = re.fullmatch(r'!\[(.*?)\]\((.*?)\)', block)
            if not match:
                raise ValueError('Imagen de manual inválida: '+block)
            caption, target = match.groups()
            path = ROOT / target
            width, height = ImageReader(str(path)).getSize()
            max_height = 300 if '01-login' in target else 260
            scale = min(490/width, max_height/height)
            image = Image(str(path), width=width*scale, height=height*scale)
            image.hAlign = 'CENTER'
            story.append(KeepTogether([Spacer(1,8), image, Spacer(1,7), Paragraph(inline(caption)+' (datos de prueba).', styles['CaptionBalance'])]))
        elif block.startswith('- ') or re.match(r'^\d+\. ', block):
            items=[]
            for line in block.splitlines():
                items.append(Paragraph(inline(line), styles['ListBalance']))
            story.append(KeepTogether(items))
        else:
            story.append(Paragraph(inline(' '.join(block.splitlines())), styles['BodyBalance']))
    doc=SimpleDocTemplate(str(OUT/'Manual_de_usuario_Balance.pdf'), pagesize=A4, rightMargin=46, leftMargin=46,
                          topMargin=46, bottomMargin=55, title='Balance - Manual de usuario', author='Proyecto Balance')
    doc.build(story, onFirstPage=footer, onLaterPages=footer)
    print(OUT/'Manual_de_usuario_Balance.pdf')


if __name__=='__main__':
    main()
