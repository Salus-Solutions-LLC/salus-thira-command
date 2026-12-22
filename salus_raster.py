"""Private compatibility candidate. Only use with verified image bytes and governed limits."""
import struct
import zlib
from pathlib import Path

PNG = b'\x89PNG\r\n\x1a\n'


def _png(data, limit):
    pos, seen, metadata = 8, set(), 0
    while pos < len(data):
        if len(data) - pos < 12:
            raise ValueError("short PNG")
        n, tag = struct.unpack_from(">I4s", data, pos)
        end = pos + 12 + n
        if end > len(data) or zlib.crc32(data[pos+4:end-4]) != struct.unpack_from(">I", data, end-4)[0]:
            raise ValueError("invalid PNG integrity")
        if pos == 8 and tag != b'IHDR':
            raise ValueError("missing header")
        if tag == b'IHDR':
            if seen or n != 13:
                raise ValueError("invalid header")
            width, height = struct.unpack_from(">II", data, pos+8)
            if not width or not height or width * height > limit:
                raise ValueError("pixel budget")
        if tag in (b'acTL', b'fcTL', b'fdAT', b'iCCP', b'zTXt', b'iTXt'):
            raise ValueError("animation or unsupported metadata")
        if tag != b'IDAT':
            metadata += n + 12
            if metadata > 1048576:
                raise ValueError("metadata budget")
        if tag == b'IEND':
            if n or end != len(data) or b'IDAT' not in seen:
                raise ValueError("invalid PNG end")
            return
        seen.add(tag)
        pos = end
    raise ValueError("incomplete PNG")


def inspect_image(source, *, byte_limit=16777216, pixel_limit=16000000, side_limit=8000, page=False):
    if isinstance(source, (str, Path)):
        with open(source, 'rb') as fp:
            data = fp.read(byte_limit+1)
    else:
        data = source
    if not isinstance(data, bytes) or not 0 < len(data) <= byte_limit:
        raise ValueError("byte budget")
    import pyvips as v
    try:
        if data.startswith(PNG):
            _png(data, pixel_limit)
            if page and data[25] not in (2, 6):
                raise ValueError("RGB page required")
            load = v.Image.pngload_buffer
        elif not page and data.startswith(b'\xff\xd8\xff') and data.endswith(b'\xff\xd9'):
            load = v.Image.jpegload_buffer
        else:
            raise ValueError("unsupported format")
        im = load(data, access='sequential', fail_on='warning')
        w, h = im.width, im.height
        if min(w,h)<1 or max(w,h)>side_limit or w*h>pixel_limit or im.bands>4:
            raise ValueError("dimension limit")
        if im.get_typeof('n-pages') and im.get('n-pages') != 1:
            raise ValueError("multiple pages")
        if page and im.bands not in (3,4):
            raise ValueError("unexpected color mode")
        im.avg()  # Force bounded decoding instead of trusting just the header.
        return w,h
    except v.Error as exc:
        raise ValueError("invalid image") from exc


def animated_png(data):
    pos = 8
    while pos + 12 <= len(data):
        size, kind = struct.unpack_from(">I4s",data,pos)
        if kind == b'acTL':
            return True
        pos += size + 12
    return False


class ExifTags(dict):
    def get_ifd(self, key):
        return self[key]


def read_metadata(data, limit):
    import exifread
    from io import BytesIO
    import pyvips
    loader = pyvips.Image.pngload_buffer if data.startswith(PNG) else pyvips.Image.jpegload_buffer
    image = loader(data, fail_on='warning')
    size = sum(len(image.get(k)) for k in image.get_fields()
               if k in ('exif-data','xmp-data','iptc-data','icc-profile-data'))
    if size > limit:
        raise ValueError("metadata limit")
    result = ExifTags()
    if not image.get_typeof('exif-data'):
        return result, size
    raw = image.get('exif-data')
    if raw.startswith(b'Exif\x00\x00'):
        raw = raw[6:]
    tags = exifread.process_file(BytesIO(raw), details=False, strict=True, extract_thumbnail=False)
    gps = {}
    for name, tag in tags.items():
        if not hasattr(tag, "tag"):
            continue
        value = tag.values
        if isinstance(value, list) and len(value)==1:
            value = value[0]
        if name.startswith("GPS "):
            gps[tag.tag] = value
        elif name.startswith("Image "):
            result[tag.tag] = value
    if gps or 34853 in result:
        result[34853] = gps
    return result, size
