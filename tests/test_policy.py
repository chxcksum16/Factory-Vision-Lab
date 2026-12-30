import unittest
import numpy as np
from PIL import Image
from pathlib import Path
from factoryvision.policy import selective_decide,selective_summary,fixture_quality
from factoryvision.selective import invalid_images
from factoryvision.predict import predict

class PolicyTests(unittest.TestCase):
    def test_three_way(self):
        p=[[.99,.01],[.5,.5],[.02,.98],[.99,.01]]
        self.assertEqual(selective_decide(p,["ok","scratch"],.95,.1,[True,True,True,False]).tolist(),["ok","review","scratch","review"])
    def test_boundaries_and_bad_mask(self):
        self.assertEqual(selective_decide([[.9,.1],[.1,.9]],["ok","scratch"],.9,.1).tolist(),["ok","scratch"])
        with self.assertRaises(ValueError): selective_decide([[.9,.1]],["ok","scratch"],.1,.9)
        with self.assertRaises(ValueError): selective_decide([[.9,.1]],["ok","scratch"],.9,.1,[1,0])
    def test_abstentions_not_correct(self):
        m=selective_summary(["ok","ok","scratch","scratch"],["review","scratch","ok","review"])
        self.assertEqual(m["coverage"],.5);self.assertEqual(m["selective_accuracy"],0)
        self.assertEqual(m["defect_escape_rate"],.5);self.assertEqual(m["false_reject_rate"],.5)
        self.assertEqual(m["reviews"],2)
        self.assertIsNone(selective_summary(["ok"],["review"])["selective_accuracy"])
    def test_blank_and_cropped(self):
        self.assertIsNotNone(fixture_quality(np.zeros((64,64))))
        images,y=invalid_images(1700,2)
        for a,c in zip(images,y):
            if c in ("blank","cropped","rectangle","multiple"):
                self.assertIsNotNone(fixture_quality(a),c)
    @unittest.skipUnless(Path("results/selective_policy.json").exists(),"generate policy first")
    def test_inference(self):
        import joblib,json
        artifact=joblib.load("results/review_model.joblib")
        policy=json.loads(Path("results/selective_policy.json").read_text())
        for name in ("ok_1.png","scratch_1.png"):
            with Image.open(Path("examples")/name) as im:
                self.assertIn(predict(im,artifact,policy)["decision"],["OK","NG","REVIEW"])
        self.assertEqual(predict(Image.new("L",(64,64),40),artifact,policy)["decision"],"REVIEW")
