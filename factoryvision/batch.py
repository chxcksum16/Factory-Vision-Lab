"""Batch washer image inspection; write one CSV row per requested file and a JSON summary."""
import argparse,csv,json,os,tempfile
from collections import Counter
from pathlib import Path
from PIL import Image,UnidentifiedImageError
from .artifacts import load_artifacts
from .predict import predict

EXTENSIONS={".png",".jpg",".jpeg",".bmp",".tif",".tiff",".webp"}
FIELDS=("file","decision","predicted_label","reason","ok_score","score_missing_hole","score_offset_hole","score_scratch")
WARNING="Research prototype on synthetic images only. REVIEW and ERROR require manual follow-up."

def spreadsheet_safe(value):
    """Prevent spreadsheet formula execution from a filename or other text cell."""
    value=str(value)
    return "'"+value if value.lstrip().startswith(("=","+","-","@")) or value.startswith(("\t","\r","\n")) else value

def expand(inputs):
    paths=[]
    for item in inputs:
        p=Path(item)
        if p.is_dir():
            paths.extend(sorted((f for f in p.iterdir() if f.is_file() and f.suffix.lower() in EXTENSIONS),key=lambda x:x.name))
        else:paths.append(p)
    if not paths:raise ValueError("no images found")
    # Preserve first occurrence and order, but avoid duplicate rows for aliases.
    unique={}
    for p in paths: unique.setdefault(p.resolve(),p)
    return list(unique.values())

def inspect_one(path,artifact,policy):
    row=dict.fromkeys(FIELDS,"")
    row["file"]=spreadsheet_safe(path.as_posix())
    try:
        if not path.is_file():
            row.update(decision="ERROR",reason="file not found");return row
        with Image.open(path) as im:
            if im.size!=(64,64):
                row.update(decision="ERROR",reason="expected 64x64 image");return row
            if getattr(im,"n_frames",1)!=1:
                row.update(decision="ERROR",reason="expected single-frame image");return row
            im.load()
            loaded=im.copy()
    except (UnidentifiedImageError,OSError,Image.DecompressionBombError):
        row.update(decision="ERROR",reason="unreadable image");return row
    # Do not swallow errors from model prediction or invalid policy configuration.
    result=predict(loaded,artifact,policy)
    row.update(decision=result["decision"],predicted_label=result.get("predicted_label",""),
               reason=result.get("reason","uncertain model score" if result["decision"]=="REVIEW" else ""))
    scores=result.get("scores",{})
    for name,field in (("ok","ok_score"),("missing_hole","score_missing_hole"),("offset_hole","score_offset_hole"),("scratch","score_scratch")):
        row[field]=scores.get(name,"")
    return row

def write_new_csv(path,rows):
    """Write using a sibling temporary file; never replace an existing report."""
    path=Path(path)
    path.parent.mkdir(parents=True,exist_ok=True)
    if path.exists():raise FileExistsError(f"output already exists: {path}")
    temp=None
    try:
        with tempfile.NamedTemporaryFile(mode="w",encoding="utf-8",newline="",dir=path.parent,delete=False) as f:
            temp=Path(f.name)
            writer=csv.DictWriter(f,fieldnames=FIELDS);writer.writeheader();writer.writerows(rows)
        # Atomic publication, no overwrite (including a concurrent report creation).
        os.link(temp,path)
    finally:
        if temp is not None:temp.unlink(missing_ok=True)

def run(inputs,model_path,policy_path,output):
    artifact,policy,model_hash=load_artifacts(model_path,policy_path)
    if policy is None:raise ValueError("batch inspection requires a three-way policy")
    if Path(output).exists():raise FileExistsError(f"output already exists: {output}")
    paths=expand(inputs)
    rows=[inspect_one(p,artifact,policy) for p in paths]
    write_new_csv(output,rows)
    counts=Counter(r["decision"] for r in rows)
    return {"total":len(rows),"counts":{k:counts[k] for k in ("OK","NG","REVIEW","ERROR")},
            "automatic_coverage":(counts["OK"]+counts["NG"])/len(rows),
            "follow_up_required":counts["REVIEW"]+counts["ERROR"],
            "model_sha256":model_hash,"policy":{"accept":policy["accept"],"reject":policy["reject"]},
            "report":str(output),"warning":WARNING}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("inputs",nargs="+",type=Path,help="files or non-recursive image directories")
    p.add_argument("--model",type=Path,default=Path("results/review_model.joblib"))
    p.add_argument("--policy",type=Path,default=Path("results/selective_policy.json"))
    p.add_argument("--output",type=Path,required=True)
    args=p.parse_args()
    try:summary=run(args.inputs,args.model,args.policy,args.output)
    except (ValueError,OSError) as e:p.error(str(e))
    print(json.dumps(summary,indent=2))
    # Distinguish successful report creation with manual follow-up from a clean automatic run.
    return 3 if summary["follow_up_required"] else 0

if __name__=="__main__":raise SystemExit(main())
