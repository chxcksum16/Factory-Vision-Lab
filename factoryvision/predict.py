"""Run inference on one washer image. Load only trusted, locally trained models."""
import argparse,json
from pathlib import Path
import joblib,numpy as np
from PIL import Image,ImageOps
from .features import raw_features,geometry_features,corrected_geometry_features
from .metrics import decide

def predict(image,artifact):
    im=ImageOps.exif_transpose(image).convert("L")
    if im.size!=(64,64): raise ValueError("expected 64x64 grayscale image; no automatic cropping")
    a=np.asarray(im)
    # Reject degenerate/blank inputs rather than implying reliable classification.
    if np.percentile(a,95)-np.percentile(a,5)<15:
        return {"decision":"REVIEW","reason":"insufficient image contrast"}
    model=artifact["model"]
    feat={"geometry":geometry_features,"raw":raw_features,"corrected":corrected_geometry_features}[artifact["feature_type"]]
    proba=model.predict_proba(feat(a[None]))[0]
    label=str(decide(proba[None],model.classes_,artifact["threshold"])[0])
    return {"decision":"OK" if label=="ok" else "NG","predicted_label":label,
            "scores":{str(k):round(float(p),6) for k,p in zip(model.classes_,proba)},
            "ok_threshold":artifact["threshold"],"warning":"Synthetic-domain prototype; scores are not calibrated real-world probabilities."}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("image",type=Path); p.add_argument("--model",type=Path,default=Path("results/model.joblib"))
    args=p.parse_args()
    artifact=joblib.load(args.model)
    with Image.open(args.image) as im: result=predict(im,artifact)
    print(json.dumps(result,indent=2))

if __name__=="__main__": main()
