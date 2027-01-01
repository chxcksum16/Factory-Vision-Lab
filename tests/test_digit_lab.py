import hashlib
import json
import subprocess
import unittest
from pathlib import Path
import numpy as np
from PIL import Image
from factoryvision.digits import normalize, forward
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

class DigitTests(unittest.TestCase):
    def test_normalization(self):
        self.assertIsNone(normalize(np.zeros((32,32))))
        a=np.zeros((32,32));a[4:24,10:15]=1
        b=normalize(a);self.assertEqual(b.shape,(16,16))
        self.assertEqual(int(b.sum()),36)
        a=np.roll(a,4,axis=1);np.testing.assert_array_equal(b,normalize(a))
    def test_artifact_and_js_parity(self):
        raw=Path("web/model.json").read_bytes()
        model=json.loads(raw);metrics=json.loads(Path("web/metrics.json").read_text())
        self.assertEqual(hashlib.sha256(raw).hexdigest(),metrics["model_sha256"])
        a=np.zeros((31,27));a[2:28,11:17]=.9;a[2:8,5:16]=1
        py=normalize(a).ravel();scores=forward(py,model)
        script="const d=require('./web/app.js');const m=require('./web/model.json');const a=JSON.parse(process.argv[1]);const n=d.normalize(a,27,31);console.log(JSON.stringify([n,d.forward(n,m)]))"
        result=subprocess.run(["node","-e",script,json.dumps(a.ravel().tolist())],capture_output=True,text=True,check=True)
        n,s=json.loads(result.stdout)
        np.testing.assert_allclose(py,n,atol=1e-12)
        np.testing.assert_allclose(scores,s,atol=1e-12)
        self.assertAlmostEqual(sum(s),1)
        self.assertEqual(sum(map(sum,metrics["confusion_matrix"])),metrics["holdout"])

class StudioPackagingTests(unittest.TestCase):
    def test_native_feature_pair(self):
        from factoryvision.highres_eval import paired_features
        a=render_highres("scratch",np.random.default_rng(42),256)
        low,high=paired_features(a)
        self.assertEqual(low.shape,(42,))
        self.assertEqual(high.shape,(58,))
        np.testing.assert_array_equal(high[:42],low)
        self.assertTrue(np.isfinite(high).all())

    def test_offline_bundle(self):
        from tempfile import TemporaryDirectory
        from factoryvision.offline import build
        from html.parser import HTMLParser
        class Parser(HTMLParser):
            def __init__(self):
                super().__init__();self.images=[];self.scripts=[];self.links=[]
            def handle_starttag(self,tag,attrs):
                a=dict(attrs)
                if tag=="img":self.images.append(a.get("src",""))
                if tag=="script":self.scripts.append(a)
                if tag=="link":self.links.append(a)
        with TemporaryDirectory() as d:
            a=Path(d)/"a.html";b=Path(d)/"b.html"
            build(output=a);build(output=b)
            self.assertEqual(a.read_bytes(),b.read_bytes())
            parser=Parser();parser.feed(a.read_text())
            self.assertEqual(len(parser.images),4)
            self.assertTrue(all(s.startswith("data:image/png;base64,") for s in parser.images))
            self.assertFalse(any("src" in s for s in parser.scripts))
            self.assertTrue(any(s.get("id")=="embedded-model" for s in parser.scripts))
            self.assertFalse(any(s.get("rel")=="stylesheet" for s in parser.links))

class FeedbackTests(unittest.TestCase):
    def test_local_feedback_validation(self):
        from tempfile import TemporaryDirectory
        from factoryvision.feedback import evaluate
        model=json.loads(Path("web/model.json").read_text())
        a=np.zeros((16,16));a[3:13,7:9]=1
        pix=np.rint(a.ravel()*255).astype(int).tolist()
        pred=int(forward(a.ravel(),model).argmax())
        data={"schema_version":1,"input_size":16,"samples":[{"label":pred,"pixels":pix},{"label":pred,"pixels":pix}]}
        with TemporaryDirectory() as d:
            p=Path(d)/"fixture.json";p.write_text(json.dumps(data))
            result=evaluate([p]);self.assertEqual(result["n_unique"],1);self.assertEqual(result["accuracy"],1)
            data["samples"][0]["pixels"][0]=300;p.write_text(json.dumps(data))
            with self.assertRaises(ValueError):evaluate([p])
