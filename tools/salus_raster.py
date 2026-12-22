"""Restricted byte decoders shared by the local workers and dashboard."""
from contextlib import contextmanager
import io
from pathlib import Path
import zlib


class MultipleFrames(ValueError):
    """Animated and compound image formats are outside policy."""


class Metadata(dict):
    def get_ifd(self, key):
        return self[key]


def read_tags(data):
    import exifread
    fields = exifread.process_file(io.BytesIO(data), details=False, strict=True,
                                   extract_thumbnail=False, auto_seek=False)
    tags, gps = Metadata(), {}
    for name, field in fields.items():
        if not name.startswith(("Image ", "GPS ")):
            continue
        value = field.values
        if isinstance(value, list) and len(value) == 1:
            value = value[0]
        (gps if name.startswith("GPS ") else tags)[field.tag] = value
    if gps:
        tags[34853] = gps
    return tags


def _png(data, metadata_limit):
    pos, metadata = 8, 0
    while pos + 12 <= len(data):
        size = int.from_bytes(data[pos:pos+4], "big")
        end = pos + 8 + size
        tag = data[pos+4:pos+8]
        if end + 4 > len(data) or zlib.crc32(data[pos+4:end]) != int.from_bytes(data[end:end+4], "big"):
            raise ValueError("Invalid PNG chunk")
        if tag in (b"acTL", b"fcTL", b"fdAT"):
            raise MultipleFrames("Animated PNG")
        if tag not in (b"IDAT", b"IHDR", b"IEND", b"PLTE"):
            metadata += size
            if metadata > metadata_limit:
                raise ValueError("Excessive PNG metadata")
        pos = end + 4
        if tag == b"IEND" and size == 0 and pos == len(data):
            return metadata
    raise ValueError("Incomplete PNG")


@contextmanager
def open_raster(source, *, max_bytes=16*1024*1024, max_pixels=16_000_000,
                max_dimension=8000, max_metadata=1024*1024, png_only=False):
    import pyvips
    if isinstance(source, bytes):
        data = source
    else:
        with Path(source).open("rb") as stream:
            data = stream.read(max_bytes+1)
    if not 8 <= len(data) <= max_bytes:
        raise ValueError("Invalid source size")
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        size = _png(data, max_metadata)
        loader, kind = pyvips.Image.pngload_buffer, "PNG"
    elif not png_only and data.startswith(b"\xff\xd8\xff") and data.endswith(b"\xff\xd9"):
        if b"MPF\0" in data or b"\xff\xd9\xff\xd8" in data:
            raise MultipleFrames("Compound JPEG")
        size = 0
        loader, kind = pyvips.Image.jpegload_buffer, "JPEG"
    else:
        raise ValueError("Invalid image signature")
    image = loader(data, access="sequential", fail_on="error")
    w, h = image.width, image.height
    if min(w,h) < 1 or max(w,h) > max_dimension or w*h > max_pixels:
        raise ValueError("Image exceeds pixel policy")
    if image.get_typeof("n-pages") and image.get("n-pages") != 1:
        raise MultipleFrames("Multiple frames")
    for key in ("exif-data", "xmp-data", "iptc-data", "icc-profile-data"):
        if image.get_typeof(key):
            size += len(image.get(key))
    if size > max_metadata:
        raise ValueError("Excessive metadata")
    mode = {1:"L", 2:"LA", 3:"RGB", 4:"RGBA"}.get(image.bands)
    if image.interpretation == "cmyk":
        mode = "CMYK"
    if not mode or (png_only and (mode not in ("RGB","RGBA") or data[25] not in (2,6))):
        raise ValueError("Unsupported color model")
    yield image, kind, mode, size, data
