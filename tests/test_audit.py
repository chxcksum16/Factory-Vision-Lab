import unittest
import numpy as np
from factoryvision.audit import binomial_interval,class_counts,projection,evaluate

class AuditTests(unittest.TestCase):
    def test_interval_boundary(self):
        zero=binomial_interval(0,100)
        self.assertEqual(zero["ci95"][0],0)
        self.assertGreater(zero["ci95"][1],.03)
        all_=binomial_interval(100,100)
        self.assertEqual(all_["ci95"][1],1)
        self.assertLess(all_["ci95"][0],.97)
        with self.assertRaises(ValueError):binomial_interval(2,1)
        with self.assertRaises(ValueError):binomial_interval(0,0)
    def test_projection_conservation(self):
        y=np.array(["ok","ok","scratch","scratch","offset_hole","offset_hole","missing_hole","missing_hole"])
        p=np.array(["ok","review","ok","scratch","offset_hole","review","missing_hole","missing_hole"])
        c=class_counts(y,p);r=projection(c,.1,total=1000)
        self.assertAlmostEqual(r["expected_auto_accept"]+r["expected_auto_reject"]+r["expected_review"],1000)
        self.assertAlmostEqual(r["expected_escapes"],100/6)
        self.assertEqual(r["expected_false_rejects"],0)
        self.assertAlmostEqual(r["expected_review"],450+100/6)
        only_scratch=projection(c,.1,1000,{"scratch":1,"offset_hole":0,"missing_hole":0})
        self.assertAlmostEqual(only_scratch["expected_escapes"],50)
        with self.assertRaises(ValueError):projection(c,.1,1000,{"scratch":1})
    def test_class_counts(self):
        c=class_counts(["ok","scratch","offset_hole","missing_hole"],["review","ok","scratch","missing_hole"])
        self.assertEqual(c["ok"]["review"]["count"],1)
        self.assertEqual(c["scratch"]["ok"]["count"],1)
        self.assertEqual(c["offset_hole"]["ng"]["count"],1)
        self.assertEqual(c["offset_hole"]["correct_subtype"]["count"],0)
    def test_eval_zero_escapes_not_zero_upper_bound(self):
        y=np.array(["ok","scratch","offset_hole","missing_hole"])
        r=evaluate(y,y)
        self.assertEqual(r["uncertainty"]["escape"]["count"],0)
        self.assertGreater(r["uncertainty"]["escape"]["ci95"][1],0)
