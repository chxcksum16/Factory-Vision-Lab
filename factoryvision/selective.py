"""Fit a selective decision policy on independent synthetic validation images."""
import argparse,json
from pathlib import Path
import joblib,numpy as np
from PIL import Image,ImageDraw
from .data import dataset,render,LABELS
from .features import raw_features,geometry_features,corrected_geometry_features
from .metrics import decide
from .policy import fixture_quality,selective_decide,selective_summary
from .artifacts import sha256_file

def scores(images,artifact):
    f={"raw":raw_features,"geometry":geometry_features,"corrected":corrected_geometry_features}[artifact["feature_type"]]
    return artifact["model"].predict_proba(f(images))

def invalid_images(seed,per_kind=40):
    rng=np.random.default_rng(seed); images=[]; categories=[]
    for kind in ("blank","noise","rectangle","cropped","multiple"):
        for _ in range(per_kind):
            bg=int(rng.integers(20,90));fg=int(rng.integers(150,230))
            img=Image.new("L",(64,64),bg);dr=ImageDraw.Draw(img)
            if kind=="noise": img=Image.fromarray(rng.integers(0,256,(64,64),dtype=np.uint8))
            elif kind=="rectangle": dr.rectangle((12,12,52,48),fill=fg)
            elif kind=="cropped": dr.ellipse((-15,8,26,49),fill=fg)
            elif kind=="multiple":
                dr.ellipse((5,5,31,31),fill=fg);dr.ellipse((33,33,60,60),fill=fg)
            a=np.asarray(img).astype(float)+rng.normal(0,2,(64,64))
            images.append(np.clip(a,0,255).astype(np.uint8));categories.append(kind)
    return np.stack(images),np.array(categories)

def run(output=Path("results"),per_class=250):
    artifact=joblib.load(output/"review_model.joblib")
    model=artifact["model"];classes=model.classes_
    a,y=dataset("policy_validation",per_class);b,z=dataset("policy_validation_shift",per_class)
    val=np.concatenate([a,b]); labels=np.concatenate([y,z]); proba=scores(val,artifact)
    eligible=np.array([fixture_quality(i) is None for i in val])
    candidates=[]
    for accept in [.85,.9,.95,.975,.99,.995,.999]:
        for reject in [.01,.025,.05,.10,.15,.2,.3,.4,.5]:
            m=selective_summary(labels,selective_decide(proba,classes,accept,reject,eligible))
            candidates.append({"accept":accept,"reject":reject,"cost":10*m["escapes"]+m["false_rejects"]+.5*m["reviews"],**m})
    # Minimum 90% coverage avoids optimizing by referring nearly every part.
    feasible=[c for c in candidates if c["coverage"]>=.90]
    if not feasible: raise RuntimeError("No validation candidate met 90% coverage")
    selected=min(feasible,key=lambda m:(m["cost"],m["escapes"],-m["coverage"]))
    a,r=selected["accept"],selected["reject"]
    result={"selected":selected,"validation_n":len(labels),"validation_candidates":candidates,
            "cost_weights":{"escape":10,"reject":1,"review":.5},"min_validation_coverage":.90,"evaluation":{},
            "warning":"Synthetic only; review requires human follow-up. Scores not calibrated for production."}
    for split in ("policy_test","policy_shift"):
        im,yt=dataset(split,per_class); p=scores(im,artifact); e=np.array([fixture_quality(i) is None for i in im])
        old=decide(p,classes,artifact["threshold"])
        new=selective_decide(p,classes,a,r,e)
        result["evaluation"][split]={"round3":selective_summary(yt,old),"round4":selective_summary(yt,new),"fixture_flagged":int((~e).sum())}
    invalid,cats=invalid_images(1618)
    ip=scores(invalid,artifact); e=np.array([fixture_quality(i) is None for i in invalid])
    pred=selective_decide(ip,classes,a,r,e)
    result["invalid_challenge"]={k:{"n":int((cats==k).sum()),"reviewed":int(((cats==k)&(pred=="review")).sum()),"fixture_flagged":int(((cats==k)&~e).sum())} for k in sorted(set(cats))}
    (output/"selective_metrics.json").write_text(json.dumps(result,indent=2)+"\n")
    (output/"selective_policy.json").write_text(json.dumps({"accept":a,"reject":r,"fixture_gate":True,"feature_type":artifact["feature_type"],"model_sha256":sha256_file(output/"review_model.joblib")},indent=2)+"\n")
    print(json.dumps({k:v for k,v in result.items() if k!="validation_candidates"},indent=2))

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--output",type=Path,default=Path("results"));p.add_argument("--per-class",type=int,default=250)
    args=p.parse_args();run(args.output,args.per_class)
