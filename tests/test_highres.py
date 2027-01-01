import unittest
import numpy as np
from PIL import Image
from factoryvision.highres import render_highres
from factoryvision.data import LABELS

class HighresTests(unittest.TestCase):
    def test_all_classes_and_sizes(self):
        for size in (128,256,512):
            for label in LABELS:
                a=render_highres(label,np.random.default_rng(1),size)
                b=render_highres(label,np.random.default_rng(1),size)
                self.assertEqual(a.shape,(size,size))
                self.assertEqual(a.dtype,np.uint8)
                np.testing.assert_array_equal(a,b)
                self.assertGreater(a.std(),15)
    def test_native_detail(self):
        a=render_highres("ok",np.random.default_rng(12),256)
        low=np.asarray(Image.fromarray(a).resize((64,64)).resize((256,256)))
        self.assertGreater(np.mean(np.abs(a.astype(float)-low)),2)
    def test_invalid_input(self):
        for label,size in (("bad",256),("ok",64)):
            with self.assertRaises(ValueError): render_highres(label,np.random.default_rng(1),size)

class NativeFeatureTests(unittest.TestCase):
    def test_native_feature_pair(self):
        from factoryvision.highres_eval import paired_features
        a=render_highres("scratch",np.random.default_rng(42),256)
        low,high=paired_features(a)
        self.assertEqual(low.shape,(42,))
        self.assertEqual(high.shape,(58,))
        np.testing.assert_array_equal(high[:42],low)
        self.assertTrue(np.isfinite(high).all())


class GalleryTests(unittest.TestCase):
    def test_gallery_assets_and_benchmark(self):
        from pathlib import Path
        from html.parser import HTMLParser
        import json
        root=Path(__file__).resolve().parents[1]
        class Parser(HTMLParser):
            def __init__(self):
                super().__init__();self.images=[];self.local_links=[]
            def handle_starttag(self,tag,attrs):
                a=dict(attrs)
                if tag=="img":self.images.append(a["src"])
                if tag=="a" and not a["href"].startswith(("https:","#")):self.local_links.append(a["href"])
        parser=Parser();parser.feed((root/"web/index.html").read_text())
        self.assertEqual(len(parser.images),4)
        for path in parser.images:
            with Image.open(root/"web"/path) as im:self.assertEqual(im.size,(256,256))
        for path in parser.local_links:self.assertTrue((root/"web"/path).is_file(),path)
        m=json.loads((root/"results/highres_metrics.json").read_text())
        for name,expected in (("64px",(476,117,3,1)),("native256px",(478,120,0,2))):
            d=m["test"][name]
            total=sum(x["n"] for x in d.values())
            correct=sum(round(x["accuracy"]*x["n"]) for x in d.values())
            scratch=sum(round(60*x["scratch_recall"]) for x in d.values())
            escapes=sum(x["defect_escapes"] for x in d.values())
            rejects=sum(x["false_rejects"] for x in d.values())
            self.assertEqual(total,480)
            self.assertEqual((correct,scratch,escapes,rejects),expected)
