"""Set print typography in a Pandoc reference document."""
import sys
from docx import Document
from docx.shared import Mm, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

doc = Document(sys.argv[1])
navy = RGBColor.from_string("17334D")
blue = RGBColor.from_string("2C5878")
ink = RGBColor.from_string("202832")
for section in doc.sections:
    section.page_width, section.page_height = Mm(210), Mm(297)
    section.left_margin = section.right_margin = Mm(23)
    section.top_margin, section.bottom_margin = Mm(21), Mm(19)
    section.header_distance, section.footer_distance = Mm(10), Mm(10)
    p = section.header.paragraphs[0]
    p.text = "M  /  REPLAY-VALIDATED MEMORY INHERITANCE"
    f = p.runs[0].font
    f.name, f.size, f.color.rgb = "Liberation Sans", Pt(8), blue
    p = section.footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r = p.add_run("RESEARCH PROPOSAL 0.1   /   ")
    r.font.name, r.font.size, r.font.color.rgb = "Liberation Sans", Pt(8), blue
    field = OxmlElement("w:fldSimple")
    field.set(qn("w:instr"), "PAGE")
    p._p.append(field)

def style(name, face, size, color, bold=False):
    if name in doc.styles:
        s = doc.styles[name]
        s.font.name, s.font.size, s.font.color.rgb, s.font.bold = face, Pt(size), color, bold
        return s

s = style("Normal", "Liberation Serif", 11, ink)
s.paragraph_format.line_spacing = 1.16
s.paragraph_format.space_after = Pt(6)
style("Body Text", "Liberation Serif", 11, ink)
style("First Paragraph", "Liberation Serif", 11, ink)
style("Title", "Liberation Sans", 27, navy, True)
style("Subtitle", "Liberation Sans", 14, blue)
style("Author", "Liberation Sans", 10, blue)
style("Date", "Liberation Sans", 9, blue)
for k in range(1, 10):
    s = style(f"Heading {k}", "Liberation Sans", 16 if k == 1 else 12, blue, True)
    if s is not None:
        s.paragraph_format.space_before = Pt(14 if k == 1 else 10)
        s.paragraph_format.space_after = Pt(5)
        s.paragraph_format.keep_with_next = True
style("Caption", "Liberation Sans", 9, blue)
doc.save(sys.argv[2])
