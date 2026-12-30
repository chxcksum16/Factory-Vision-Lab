"""Generate a mixed test batch and run the real inspection CLI recipe."""
import argparse,json
from pathlib import Path
from PIL import Image
from .batch import run

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output",type=Path,default=Path("results/batch_demo.csv"))
    args=p.parse_args()
    demo=Path("results/demo_inputs")
    demo.mkdir(parents=True,exist_ok=True)
    # Never overwrite user data; create only if the demo file is absent.
    for name,size in (("blank.png",(64,64)),("wrong_size.png",(16,16))):
        path=demo/name
        if not path.exists():Image.new("L",size,40).save(path)
    corrupt=demo/"corrupt.png"
    if not corrupt.exists():corrupt.write_text("intentional invalid image for a test\n")
    missing=demo/"missing.png"
    if missing.exists():raise FileExistsError("demo expects missing.png not to exist")
    summary=run([Path("examples"),demo/"blank.png",demo/"wrong_size.png",corrupt,missing],
                Path("results/review_model.joblib"),Path("results/selective_policy.json"),args.output)
    print(json.dumps(summary,indent=2))
    return 3 if summary["follow_up_required"] else 0

if __name__=="__main__":raise SystemExit(main())
