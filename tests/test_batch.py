import csv,json,unittest,tempfile
from pathlib import Path
from PIL import Image
from factoryvision.batch import run,expand,spreadsheet_safe,write_new_csv,FIELDS
from factoryvision.artifacts import load_artifacts,validate_policy

MODEL=Path("results/review_model.joblib")
POLICY=Path("results/selective_policy.json")

class BatchTests(unittest.TestCase):
    def test_formula_escape(self):
        for val in ("=SUM(A1:A2)"," +cmd","-abc","@name","\tformula"):
            self.assertTrue(spreadsheet_safe(val).startswith("'"))
        self.assertEqual(spreadsheet_safe("ok.png"),"ok.png")
    def test_expand_and_dedupe(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t);(p/"x.png").touch();(p/"ignore.txt").touch()
            self.assertEqual(expand([p,p/"x.png"]),[p/"x.png"])
    def test_protect_existing(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/"report.csv";p.write_text("original")
            with self.assertRaises(FileExistsError):write_new_csv(p,[])
            self.assertEqual(p.read_text(),"original")
    def test_policy_validation(self):
        with self.assertRaises(ValueError):validate_policy({})
        with self.assertRaises(ValueError):validate_policy({"accept":.9,"reject":.95})
    @unittest.skipUnless(MODEL.exists() and POLICY.exists(),"train model and policy first")
    def test_mismatch_rejected_before_load(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/"wrong.json"; data=json.loads(POLICY.read_text());data["model_sha256"]="0"*64;p.write_text(json.dumps(data))
            with self.assertRaisesRegex(ValueError,"SHA-256 mismatch"):load_artifacts(MODEL,p)
    @unittest.skipUnless(MODEL.exists() and POLICY.exists(),"train model and policy first")
    def test_mixed_files(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t); files=[Path("examples/ok_1.png"),Path("examples/scratch_1.png"),p/"blank.png",p/"wrong.png",p/"bad.png",p/"missing.png"]
            Image.new("L",(64,64),30).save(files[2]);Image.new("L",(10,10)).save(files[3]);files[4].write_text("not image")
            report=p/"report.csv"
            result=run(files,MODEL,POLICY,report)
            self.assertEqual(result["total"],6);self.assertEqual(result["counts"]["ERROR"],3)
            self.assertGreaterEqual(result["counts"]["REVIEW"],1)
            with report.open(newline="") as f:rows=list(csv.DictReader(f))
            self.assertEqual(len(rows),6);self.assertEqual(list(rows[0]),list(FIELDS))
            self.assertEqual(rows[2]["decision"],"REVIEW")
            self.assertEqual(rows[3]["reason"],"expected 64x64 image")
            self.assertEqual(rows[4]["reason"],"unreadable image")
            self.assertEqual(rows[5]["reason"],"file not found")
            self.assertEqual(sum(result["counts"].values()),6)
