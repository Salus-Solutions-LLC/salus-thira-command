"""Text-only synthetic test pages, with explicit PDF coordinates."""
from pypdf import PdfWriter
from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject


class Canvas:
    def __init__(self, output):
        self.output = output
        self.pdf = PdfWriter()
        self.lines = []

    def drawString(self, x, y, text):
        payload = text.encode("cp1252").hex()
        self.lines.append(f"BT /F1 12 Tf {x} {y} Td <{payload}> Tj ET\n")

    def showPage(self):
        page = self.pdf.add_blank_page(width=612, height=792)
        font = DictionaryObject({NameObject(k): NameObject(v) for k,v in (
            ("/Type","/Font"), ("/Subtype","/Type1"), ("/BaseFont","/Helvetica"),
            ("/Encoding","/WinAnsiEncoding"))})
        page[NameObject("/Resources")] = DictionaryObject({
            NameObject("/Font"): DictionaryObject({NameObject("/F1"):font})})
        content = DecodedStreamObject()
        content.set_data("".join(self.lines).encode("ascii"))
        page[NameObject("/Contents")] = self.pdf._add_object(content)
        self.lines.clear()

    def save(self):
        if self.lines:
            self.showPage()
        self.pdf.write(self.output)
