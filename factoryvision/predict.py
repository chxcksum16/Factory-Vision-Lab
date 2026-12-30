"""Run inference on one washer image. Load only trusted, locally trained models."""
import argparse,json
from pathlib import Path
import joblib,numpy as np
from PIL import Image,ImageOps
from .features import raw_features,geometry_features,corrected_geometry_features
from .metrics import decide
from .policy import fixture_quality,selective_decide

def predict(image,artifact,policy=None):
    im=ImageOps.exif_transpose(image).convert("L")
    if im.size!=(64,64): raise ValueError("expected 64x64 grayscale image; no automatic cropping")
    a=np.asarray(im)
    # Reject degenerate/blank inputs rather than implying reliable classification.
    if np.percentile(a,95)-np.percentile(a,5)<15:
        return {"decision":"REVIEW","reason":"insufficient image contrast"}
    if policy is not None:
        if policy["feature_type"]!=artifact["feature_type"]: raise ValueError("policy and model feature types differ")
        reason=fixture_quality(a) if policy.get("fixture_gate",True) else None
        if reason: return {"decision":"REVIEW","reason":reason}
    model=artifact["model"]
    feat={"geometry":geometry_features,"raw":raw_features,"corrected":corrected_geometry_features}[artifact["feature_type"]]
    proba=model.predict_proba(feat(a[None]))[0]
    if policy is None:
        label=str(decide(proba[None],model.classes_,artifact["threshold"])[0])
    else:
        label=str(selective_decide(proba[None],model.classes_,policy["accept"],policy["reject"])[0])
    return {"decision":"OK" if label=="ok" else "REVIEW" if label=="review" else "NG","predicted_label":label,
            "scores":{str(k):round(float(p),6) for k,p in zip(model.classes_,proba)},
            "ok_threshold":artifact["threshold"] if policy is None else policy["accept"],"warning":"Synthetic-domain prototype; scores are not calibrated real-world probabilities."}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("image",type=Path); p.add_argument("--model",type=Path,default=Path("results/model.joblib"))
    p.add_argument("--policy",type=Path,help="optional locally generated three-way policy JSON")
    args=p.parse_args()
    artifact=joblib.load(args.model)
    policy=json.loads(args.policy.read_text()) if args.policy else None
    with Image.open(args.image) as im: result=predict(im,artifact,policy)
    print(json.dumps(result,indent=2))

if __name__=="__main__": main()
