import unittest
import numpy as np
from factoryvision.capacity import operational,select_thresholds,holdout_checks

class CapacityTests(unittest.TestCase):
    def test_rare_prevalence_weights(self):
        y=np.array(["ok","ok","scratch","scratch"])
        p=np.array(["review","scratch","ok","scratch"])
        r=operational(y,p,.01)
        self.assertAlmostEqual(r["projected_review_rate"],.495)
        self.assertAlmostEqual(r["projected_escapes_per_10000"],50)
        self.assertAlmostEqual(r["projected_false_rejects_per_10000"],4950)
    def test_feasible_thresholds(self):
        y=np.array(["ok","scratch"])
        p=np.array([[.9999,.0001],[.001,.999]])
        chosen,records=select_thresholds({"nominal":(y,p,[True,True]),"shift":(y,p,[True,True])},["ok","scratch"])
        self.assertIsNotNone(chosen);self.assertTrue(chosen["feasible"]);self.assertEqual(chosen["max_review"],0)
        self.assertGreater(len(records),1)
    def test_no_feasible_policy(self):
        y=np.array(["ok","scratch"])
        p=np.array([[.9999,.0001],[.001,.999]])
        chosen,records=select_thresholds({"shift":(y,p,[False,False])},["ok","scratch"])
        self.assertIsNone(chosen);self.assertFalse(any(c["feasible"] for c in records))
    def test_missing_class_and_limits(self):
        with self.assertRaises(ValueError):operational(["ok"],["ok"])
        with self.assertRaises(ValueError):select_thresholds({},["ok","scratch"],review_cap=1.1)

    def test_holdout_failure(self):
        r={"shift":{"capacity":{"projected_review_rate":.0517,"summary":{"defect_escape_rate":.0087}}}}
        self.assertEqual(holdout_checks(r),{"shift":{"review_cap_met":False,"escape_cap_met":True}})
