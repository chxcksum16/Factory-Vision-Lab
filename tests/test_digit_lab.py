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
