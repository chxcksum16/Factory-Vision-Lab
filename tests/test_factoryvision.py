import unittest
import numpy as np
from PIL import Image
from pathlib import Path
from factoryvision.data import dataset, render, LABELS
from factoryvision.features import geometry_features,raw_features,corrected_geometry_features
from factoryvision.metrics import summarize,decide
from factoryvision.predict import predict

class DataTests(unittest.TestCase):
    def test_reproducible_balanced(self):
        a,y=dataset("train",5); b,z=dataset("train",5)
        self.assertTrue(np.array_equal(a,b)); self.assertTrue(np.array_equal(y,z))
        self.assertEqual(a.shape,(20,64,64)); self.assertEqual(a.dtype,np.uint8)
        self.assertEqual(set(y),set(LABELS))
        self.assertTrue(all((y==c).sum()==5 for c in LABELS))
    def test_split_distinct(self):
        sets=[]
        for split in ("train","validation","test","shift","train_augmented","validation_shift","final_test","final_shift","review_validation","review_validation_shift","review_test","review_shift"):
            a,_=dataset(split,5); sets.append({im.tobytes() for im in a})
        for i in range(len(sets)):
            for j in range(i): self.assertFalse(sets[i]&sets[j])
    def test_unknown_label(self):
        with self.assertRaises(ValueError): render("bad",np.random.default_rng(1))
    def test_features_finite(self):
        a,_=dataset("validation",3)
        self.assertEqual(geometry_features(a).shape,(12,21))
        self.assertEqual(raw_features(a).shape,(12,1024))
        self.assertTrue(np.isfinite(geometry_features(a)).all())
        self.assertEqual(corrected_geometry_features(a).shape,(12,42))
        self.assertTrue(np.isfinite(corrected_geometry_features(a)).all())

class MetricTests(unittest.TestCase):
    def test_escape_and_reject(self):
        y=["ok","ok","scratch","offset_hole","missing_hole"]
        p=["ok","scratch","ok","offset_hole","scratch"]
        m=summarize(y,p)
        self.assertAlmostEqual(m["defect_escape_rate"],1/3)
        self.assertEqual(m["false_reject_rate"],.5)
        self.assertEqual(m["escapes"],1)
        self.assertEqual(sum(map(sum,m["confusion_matrix"])),5)
    def test_policy(self):
        classes=["ok","scratch","offset_hole"]
        p=[[.8,.1,.1],[.55,.3,.15],[.2,.1,.7]]
        self.assertEqual(decide(p,classes,.7).tolist(),["ok","scratch","offset_hole"])
        self.assertEqual(decide(p,classes,.9).tolist(),["scratch","scratch","offset_hole"])
    def test_policy_invalid(self):
        with self.assertRaises(ValueError): decide([[2,-1]],["ok","scratch"],.5)
        with self.assertRaises(ValueError): decide([[.2,.8]],["ok","scratch"],1.1)
    def test_blank_review(self):
        self.assertEqual(predict(Image.new("L",(64,64),50),{})["decision"],"REVIEW")
    def test_wrong_size(self):
        with self.assertRaises(ValueError): predict(Image.new("L",(10,10)),{})

class IntegrationTests(unittest.TestCase):
    @unittest.skipUnless(Path("results/model.joblib").exists(),"train first for integration test")
    def test_trained_model(self):
        import joblib
        paths=["results/model.joblib"]
        if Path("results/review_model.joblib").exists(): paths.append("results/review_model.joblib")
        for path in paths:
            model=joblib.load(path)
            for c in LABELS:
                with Image.open(f"examples/{c}_1.png") as im:
                    r=predict(im,model)
                    self.assertIn(r["decision"],["OK","NG"])
                    self.assertAlmostEqual(sum(r["scores"].values()),1,places=5)

if __name__=="__main__": unittest.main()
