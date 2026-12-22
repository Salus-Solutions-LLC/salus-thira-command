"""Local fictional samples only."""
import unittest
from unittest.mock import patch

import pyvips as vips
from tools.salus_raster import open_raster, read_tags, MultipleFrames


class RasterPolicy(unittest.TestCase):
    def test_recognition_mode_survives_rgb_validation(self):
        import json
        from pathlib import Path
        from subprocess import CompletedProcess
        from tempfile import TemporaryDirectory
        from salcapa_pdf_page_rendering import _recognize_rendered_page

        def verify(args, **options):
            request = json.loads(Path(args[-1]).read_text(encoding="utf-8"))
            self.assertEqual(request["mode"], "Handwritten text")
            return CompletedProcess(args, 0, b'{"ok":true,"segments":[]}', b"")

        with TemporaryDirectory() as folder, patch("subprocess.run", side_effect=verify):
            page = Path(folder) / "page.png"
            page.write_bytes(self.png)
            result = _recognize_rendered_page(page, "0"*64, "Handwritten text", {"timeout_seconds": 1})
            self.assertEqual(result["mode"], "Handwritten text")

    def setUp(self):
        self.image = vips.Image.black(10, 20, bands=3).copy(interpretation="srgb")
        self.png = self.image.pngsave_buffer(strip=True)
        self.jpg = self.image.jpegsave_buffer(strip=True)

    def reject(self, payload, **policy):
        with self.assertRaises(ValueError), open_raster(payload, **policy):
            self.fail("Input escaped its limit")

    def test_format_specific_loaders(self):
        with patch.object(vips.Image, "new_from_buffer", side_effect=AssertionError):
            for data, expected in [(self.png, "PNG"), (self.jpg, "JPEG")]:
                with open_raster(data) as (im, kind, mode, _, _):
                    self.assertEqual((kind, mode, im.width, im.height), (expected, "RGB", 10, 20))
                    self.assertEqual(im.avg(), 0)
        self.reject(b"<svg xmlns='http://www.w3.org/2000/svg'/>")
        self.reject(self.jpg, png_only=True)

    def test_bounds(self):
        for data in (self.png, self.jpg):
            self.reject(data, max_bytes=len(data)-1)
            self.reject(data, max_dimension=19)
            self.reject(data, max_pixels=199)
            self.reject(data[:-1])
        self.reject(self.png[:23]+b"\x01"+self.png[24:])
        self.reject(self.png+self.png)
        with self.assertRaises(MultipleFrames), open_raster(self.jpg+self.jpg):
            self.fail("Compound JPEG")

    def test_metadata_and_clean_copy(self):
        tagged = self.image.copy()
        tagged.set_type(vips.GValue.gstr_type, "exif-ifd0-Make", "Fictional camera")
        for data in (tagged.jpegsave_buffer(), tagged.pngsave_buffer()):
            self.reject(data, max_metadata=5)
            with open_raster(data) as (im, _, _, size, raw):
                self.assertGreater(size, 5)
                self.assertEqual(read_tags(raw)[271], "Fictional camera")
                normalized = im.autorot().colourspace("b-w").extract_band(0).pngsave_buffer(strip=True)
                self.assertFalse(read_tags(normalized))
                self.reject(normalized, png_only=True)
