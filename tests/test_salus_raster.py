import unittest,sys,struct,zlib
from salus_raster import inspect_image, PNG
import pyvips as v
class RasterTest(unittest.TestCase):
    def setUp(self):
        im=v.Image.black(45,29,bands=3)
        self.jpg=im.jpegsave_buffer()
        self.png=im.pngsave_buffer()
    def test_dimensions(self):
        for src in [self.jpg,self.png]:
            self.assertEqual(inspect_image(src),(45,29))
        self.assertEqual(inspect_image(self.png,page=True),(45,29))
        self.assertFalse(any(k.split('.')[0]=='PIL' for k in sys.modules))
    def test_limits(self):
        for src in [self.jpg,self.png]:
            for kwargs in [dict(byte_limit=20),dict(pixel_limit=999),dict(side_limit=42)]:
                with self.assertRaises(ValueError): inspect_image(src,**kwargs)
    def test_no_wrong_format(self):
        for src in [self.jpg,v.Image.black(10,10).pngsave_buffer()]:
            with self.assertRaises(ValueError): inspect_image(src,page=True)
    def test_integrity(self):
        chunk=b'acTL'+struct.pack('>II',2,0)
        animated=self.png[:33]+struct.pack('>I',8)+chunk+struct.pack('>I',zlib.crc32(chunk))+self.png[33:]
        for src in [b'',b'<svg/>',PNG,self.jpg[:-2],self.png[:-1],self.png+b'x',self.png[:28]+b'x'+self.png[29:],animated]:
            with self.assertRaises(ValueError): inspect_image(src)
if __name__=='__main__':unittest.main()
