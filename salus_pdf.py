"""Letter-size Salus report layout. Only trusted local fonts and template art."""
from dataclasses import dataclass
from html import unescape
from io import BytesIO
from tempfile import NamedTemporaryFile
import os

from fontTools import subset
from fontTools.ttLib import TTFont
from pypdf import PdfWriter
from pypdf.generic import (ArrayObject, DictionaryObject, NameObject as N,
                           NumberObject as I, FloatObject, DecodedStreamObject)


class ParagraphStyle:
    def __init__(self, name, parent=None, **properties):
        self.__dict__.update(dict(spaceAfter=0, spaceBefore=0, alignment=0,
                                  leftIndent=0, firstLineIndent=0, keepWithNext=False,
                                  textColor='#000000') if parent is None else vars(parent))
        self.__dict__.update(properties)
        self.name = name


@dataclass
class Paragraph:
    text: str
    style: ParagraphStyle

    def getPlainText(self):
        return unescape(self.text)


@dataclass
class Table:
    rows: list
    widths: tuple


@dataclass
class Spacer:
    width: float
    height: float


@dataclass
class KeepTogether:
    items: list


class PageBreak:
    pass


def mapping(**entries):
    return DictionaryObject({N('/' + k): v for k, v in entries.items()})


def stream(writer, data, **entries):
    obj = DecodedStreamObject()
    obj.set_data(data)
    obj.update(mapping(**entries))
    return writer._add_object(obj.flate_encode())


class Face:
    def __init__(self, path, key):
        if not path.is_file():
            raise RuntimeError(f"Required embedded report font is missing: {path}")
        self.font = font = TTFont(BytesIO(path.read_bytes()))
        if font['OS/2'].fsType & 0x302:
            raise RuntimeError("Font does not allow subset embedding")
        self.key = key
        self.scale = 1000 / font['head'].unitsPerEm
        self.widths = {chr(c): font['hmtx'][g][0] * self.scale
                       for c, g in font.getBestCmap().items()}
        self.extended = {}
        self.used = set(' ')

    def width(self, text, size):
        return sum(self.widths[c] for c in text) * size / 1000

    def embed(self, writer):
        f = self.font
        name = N('/SALUSF+' + f['name'].getDebugName(6))
        widths = ArrayObject(I(round(self.widths.get(bytes([i]).decode('cp1252','ignore'), 0)))
                             for i in range(32,256))
        box = ArrayObject(I(round(getattr(f['head'], k)*self.scale))
                          for k in ('xMin','yMin','xMax','yMax'))
        options = subset.Options()
        options.retain_gids = bool(self.extended)
        options.drop_tables += ['FFTM','DSIG','meta']
        sub = subset.Subsetter(options)
        sub.populate(text=''.join(sorted(self.used)))
        sub.subset(f)
        data = BytesIO()
        f.save(data)
        descriptor = mapping(Type=N('/FontDescriptor'), FontName=name, Flags=I(32),
            FontBBox=box, ItalicAngle=I(0), Ascent=I(f['hhea'].ascent*self.scale),
            Descent=I(f['hhea'].descent*self.scale), CapHeight=I(getattr(f['OS/2'],'sCapHeight',f['hhea'].ascent)*self.scale),
            StemV=I(80), FontFile2=stream(writer,data.getvalue(),Length1=I(data.tell())))
        self.descriptor = writer._add_object(descriptor)
        self.pdf_name = name
        return writer._add_object(mapping(Type=N('/Font'), Subtype=N('/TrueType'),
            Encoding=N('/WinAnsiEncoding'), BaseFont=name, FirstChar=I(32), LastChar=I(255),
            Widths=widths, FontDescriptor=self.descriptor))


    def encode(self, text):
        try:
            return self.key, text.encode('cp1252').hex()
        except UnicodeEncodeError:
            cmap = self.font.getBestCmap()
            codes = []
            for c in text:
                gid = self.font.getGlyphID(cmap[ord(c)])
                if gid == 0 or self.extended.setdefault(gid,c) != c:
                    raise ValueError('Ambiguous or missing report glyph')
                codes.append(f'{gid:04x}')
            return self.key+'U', ''.join(codes)

    def unicode_resource(self, writer):
        rows = []
        widths = ArrayObject()
        for gid,c in sorted(self.extended.items()):
            widths.extend([I(gid),ArrayObject([I(round(self.widths[c]))])])
            rows.append(f'<{gid:04x}> <{c.encode("utf-16-be").hex()}>')
        lines = ['/CIDInit /ProcSet findresource begin 12 dict begin begincmap',
                 '/CIDSystemInfo << /Registry (Adobe) /Ordering (UCS) /Supplement 0 >> def',
                 '/CMapName /SalusUnicode def /CMapType 2 def',
                 '1 begincodespacerange <0000> <FFFF> endcodespacerange']
        for start in range(0,len(rows),100):
            block = rows[start:start+100]
            lines.extend([f'{len(block)} beginbfchar',*block,'endbfchar'])
        lines.append('endcmap CMapName currentdict /CMap defineresource pop end end')
        from pypdf.generic import TextStringObject
        system = mapping(Registry=TextStringObject('Adobe'),Ordering=TextStringObject('Identity'),
                         Supplement=I(0))
        descendant = mapping(Type=N('/Font'),Subtype=N('/CIDFontType2'),BaseFont=self.pdf_name,
            CIDSystemInfo=system,FontDescriptor=self.descriptor,W=widths,CIDToGIDMap=N('/Identity'))
        return writer._add_object(mapping(Type=N('/Font'),Subtype=N('/Type0'),BaseFont=self.pdf_name,
            Encoding=N('/Identity-H'),DescendantFonts=ArrayObject([writer._add_object(descendant)]),
            ToUnicode=stream(writer,chr(10).join(lines).encode('ascii'))))


def rgb(color):
    return ' '.join(f'{int(color[i:i+2],16)/255:.5f}' for i in (1,3,5))


def logo_resource(writer, logo):
    import pyvips
    image = pyvips.Image.pngload_buffer(logo, fail_on='error').colourspace('srgb')
    if image.hasalpha():
        image = image.flatten(background=[255]*3)
    w,h = image.width,image.height
    scale = min(118.8/w,18/h)
    ref = stream(writer,bytes(image.cast('uchar').write_to_memory()), Type=N('/XObject'),
                 Subtype=N('/Image'), Width=I(w), Height=I(h), BitsPerComponent=I(8),
                 ColorSpace=N('/DeviceRGB'))
    return ref, f'q {w*scale:f} 0 0 {h*scale:f} {106.2-w*scale/2:f} {27-h*scale/2:f} cm /Logo Do Q'


class Layout:
    def __init__(self, font_dir, receipt):
        self.faces = {name:Face(font_dir / file, f'F{i}') for i,(name,file) in enumerate(
            [('SalusBody','times.ttf'),('SalusHeader','arial.ttf'),('SalusHeader-Bold','arialbd.ttf')])}
        self.receipt = receipt
        self.left = 63.6 if receipt else 56.4
        self.width = 612 - 2*self.left
        self.top = 746.4 if receipt else 735.6
        self.bottom = 52.8
        self.pages = []
        self.new_page()

    def new_page(self):
        if self.receipt and self.pages:
            raise RuntimeError('Scope receipt exceeds one page; revise the scope with Salus')
        self.page = []
        self.pages.append(self.page)
        self.y = self.top
        self.after = 0

    def put(self, text, x, y, face='SalusBody', size=8, color='#000000', align=0):
        font = self.faces[face]
        x -= align * font.width(text,size)
        font.used.update(text)
        key, encoded = font.encode(text)
        self.page.append(f'BT {rgb(color)} rg /{key} {size} Tf {x:f} {y:f} Td <{encoded}> Tj ET')

    def wrap(self, item, width):
        s = item.style
        font = self.faces[s.fontName]
        lines = []
        limit = width - s.leftIndent - s.firstLineIndent
        line = ''
        for word in item.getPlainText().split():
            combined = line + ' ' + word if line else word
            if font.width(combined,s.fontSize) <= limit:
                line = combined
                continue
            if line:
                lines.append(line)
                limit = width - s.leftIndent
            line = ''
            for c in word:
                if font.width(line+c,s.fontSize) > limit:
                    lines.append(line)
                    line = ''
                    limit = width - s.leftIndent
                line += c
        return lines + ([line] if line else [])

    def line(self, text, s, x, y, width, first):
        offset = s.leftIndent + (s.firstLineIndent if first else 0)
        self.put(text,x + (width/2 if s.alignment else offset),y-s.fontSize,
                 s.fontName,s.fontSize,s.textColor,.5 if s.alignment else 0)

    def table_rows(self, table):
        pad = 3 if self.receipt else 5
        for i,row in enumerate(table.rows):
            cells = [(cell.style,w,self.wrap(cell,w-2*pad))
                     for cell,w in zip(row,table.widths,strict=True)]
            vertical = 2 if self.receipt else (4 if i else 5)
            height = max(len(lines)*s.leading for s,w,lines in cells)+2*vertical
            yield i,cells,height,pad,vertical

    def row(self, row):
        i,cells,height,pad,vertical = row
        x = self.left if self.receipt else 306-sum(w for s,w,lines in cells)/2
        for s,w,lines in cells:
            fill = ('#E7EEF3' if self.receipt else '#17365D') if not i else (
                '#FFFFFF' if self.receipt or i%2 else '#F5F8FA')
            self.page.append(f'q {rgb(fill)} rg {rgb("#D9E1E8")} RG .35 w '
                             f'{x:f} {self.y-height:f} {w:f} {height:f} re '
                             + ('f Q' if self.receipt else 'B Q'))
            dy = vertical if i or self.receipt else (height-len(lines)*s.leading)/2
            for j,line in enumerate(lines):
                self.line(line,s,x+pad,self.y-dy-j*s.leading,w-2*pad,j==0)
            x += w
        self.y -= height
        if self.receipt and not i:
            self.page.append(f'q {rgb("#17365D")} RG .5 w {self.left} {self.y:f} m {x:f} {self.y:f} l S Q')

    def flow(self, story):
        for index,item in enumerate(story):
            if isinstance(item,PageBreak):
                self.new_page()
                continue
            if isinstance(item,KeepTogether):
                need = sum(p.style.spaceBefore+len(self.wrap(p,self.width))*p.style.leading+
                           p.style.spaceAfter for p in item.items)
                if self.y-need < self.bottom and self.y < self.top:
                    self.new_page()
                self.flow(item.items)
                continue
            if isinstance(item,Paragraph):
                s = item.style
                lines = self.wrap(item,self.width)
                gap = max(self.after,s.spaceBefore) if self.y < self.top else 0
                need = min(2,len(lines))*s.leading
                if s.keepWithNext and index+1<len(story):
                    nxt = story[index+1]
                    need = len(lines)*s.leading+s.spaceAfter
                    if isinstance(nxt,Table):
                        need += sum(r[2] for r in list(self.table_rows(nxt))[:2])
                    elif isinstance(nxt,Paragraph):
                        need += min(2,len(self.wrap(nxt,self.width)))*nxt.style.leading
                if self.y-gap-need < self.bottom and self.y < self.top:
                    self.new_page()
                else:
                    self.y -= gap
                for j,line in enumerate(lines):
                    if self.y-s.leading < self.bottom or (len(lines)-j == 2 and self.y-2*s.leading < self.bottom):
                        self.new_page()
                    self.line(line,s,self.left,self.y,self.width,j==0)
                    self.y -= s.leading
                self.after = s.spaceAfter
                continue
            self.y -= self.after
            self.after = 0
            if isinstance(item,Spacer):
                self.y -= item.height
                continue
            rows = list(self.table_rows(item))
            header = rows[0]
            if self.y-sum(r[2] for r in rows[:2]) < self.bottom:
                self.new_page()
            self.row(header)
            for row in rows[1:]:
                if self.y-row[2] < self.bottom:
                    self.new_page()
                    self.row(header)
                if self.y-row[2] < self.bottom:
                    raise ValueError('Table row exceeds page')
                self.row(row)

    def write(self, path, logo):
        writer = PdfWriter()
        writer.add_metadata({'/Author':'Salus Solutions','/Title':'Scope receipt' if self.receipt
                             else 'Protection Advisor Scope and Readiness Report'})
        resources = mapping()
        if not self.receipt:
            ref, paint = logo_resource(writer,logo)
            resources[N('/ExtGState')] = mapping(Watermark=mapping(ca=FloatObject(0.07)))
            resources[N('/XObject')] = mapping(Logo=ref)
            if len(self.pages)<3 or self.pages[1]:
                raise ValueError('Cover or blank separator overflow')
        for n,page in enumerate(self.pages,1):
            self.page = page
            total = f'page {n} of {len(self.pages)}'
            if self.receipt:
                self.put('Salus Solutions | Confidential',57.6,28.8)
                self.put(total,554.4,28.8,align=1)
            elif n != 2:
                if n>=3:
                    self.put('CONFIDENTIAL — SALUS PROTECTED INFORMATION',306,761.76,
                             'SalusHeader',7.5,'#7A1F1F',.5)
                    page.append('q /Watermark gs .707107 .707107 -.707107 .707107 306 396 cm')
                    self.put('CONFIDENTIAL',0,0,'SalusHeader-Bold',46,'#666666',.5)
                    page.append('Q')
                page.append(paint)
                self.put('+1-888-496-6668',198,21.6)
                self.put('www.Salus.Solutions',303.84,21.6)
                self.put(total,565.2,21.6,align=1)
        resources[N('/Font')] = DictionaryObject({N('/'+f.key): f.embed(writer)
                                                  for f in self.faces.values() if len(f.used)>1})
        for f in self.faces.values():
            if f.extended:
                resources[N('/Font')][N('/'+f.key+'U')] = f.unicode_resource(writer)
        for commands in self.pages:
            page = writer.add_blank_page(width=612,height=792)
            page[N('/Resources')] = resources if commands else mapping()
            page[N('/Contents')] = stream(writer,'\n'.join(commands).encode('ascii'))
        with NamedTemporaryFile(dir=path.parent,delete=False) as out:
            try:
                writer.write(out)
                out.close()
                os.replace(out.name,path)
            finally:
                out.close()
                if os.path.exists(out.name):
                    os.unlink(out.name)


def render_story(destination,story,font_dir,logo=None,receipt=False):
    layout = Layout(font_dir,receipt)
    layout.flow(story)
    layout.write(destination,logo)
