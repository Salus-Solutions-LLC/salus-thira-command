"""Minimal synthetic PDF fixtures for page acceptance tests only."""
from salus_pdf import PdfWriter, mapping, N, stream


class Canvas:
    def __init__(self, output):
        self.writer = PdfWriter()
        self.output = output
        self.commands = []

    def drawString(self, x, y, value):
        self.commands.append(f"BT /F1 12 Tf {x} {y} Td <{value.encode('ascii').hex()}> Tj ET")

    def showPage(self):
        page = self.writer.add_blank_page(width=612, height=792)
        font = mapping(Type=N('/Font'), Subtype=N('/Type1'), BaseFont=N('/Helvetica'))
        page[N('/Resources')] = mapping(Font=mapping(F1=font))
        page[N('/Contents')] = stream(self.writer, '\n'.join(self.commands).encode())
        self.commands.clear()

    def save(self):
        if self.commands:
            self.showPage()
        self.writer.write(self.output)
