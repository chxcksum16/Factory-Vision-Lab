"""Round 3: compare illumination correction with original features on new validation data."""
import json,time
from pathlib import Path
import numpy as np,joblib
from sklearn.ensemble import HistGradientBoostingClassifier
from .data import dataset,LABELS
from .features import geometry_features,corrected_geometry_features
from .metrics import summarize,decide

def run(output=Path("results"),per_class=600,n_eval=250):
    output.mkdir(parents=True,exist_ok=True)
    a,y=dataset("train",per_class);b,z=dataset("train_augmented",per_class)
    im=np.concatenate([a,b]); yy=np.concatenate([y,z])
    va,vy=dataset("review_validation",n_eval);vb,vz=dataset("review_validation_shift",n_eval)
    val=np.concatenate([va,vb]);vlabels=np.concatenate([vy,vz])
    tr=corrected_geometry_features(im); va=corrected_geometry_features(val)
    fitted={}; reports={}
    for name,kind,xt,xv in [("original","geometry",tr[:,:21],va[:,:21]),("illumination_corrected","corrected",tr,va)]:
        model=HistGradientBoostingClassifier(max_iter=220,max_leaf_nodes=20,l2_regularization=2,random_state=16)
        start=time.perf_counter();model.fit(xt,yy)
        probs=model.predict_proba(xv)
        choices=[]
        for t in [.5,.6,.7,.8,.85,.9,.925,.95,.975,.99,.995]:
            pred=decide(probs,model.classes_,t)
            m=summarize(vlabels,pred)
            choices.append({"threshold":t,**m})
        chosen=min(choices,key=lambda m:(10*m["escapes"]+m["false_rejects"],-m["macro_f1"]))
        reports[name]={"policy":chosen,"thresholds":choices,"fit_seconds":round(time.perf_counter()-start,3)}
        fitted[name]=(model,kind)
    selected=min(reports,key=lambda k:(10*reports[k]["policy"]["escapes"]+reports[k]["policy"]["false_rejects"],-reports[k]["policy"]["macro_f1"]))
    model,kind=fitted[selected]; threshold=reports[selected]["policy"]["threshold"]
    previous=joblib.load(output/"model.joblib")
    result={"selected":selected,"selected_threshold":threshold,"train_n":len(yy),"validation_n":len(vlabels),"validation":reports,"evaluation":{},"warning":"Synthetic only; selection on validation. New test seeds."}
    for split in ("review_test","review_shift"):
        test,yt=dataset(split,n_eval); xt=corrected_geometry_features(test)
        prior_kind=previous["feature_type"]
        if prior_kind!="geometry":
            raise ValueError("expected round 2 geometry model; run improve first")
        prior_pred=decide(previous["model"].predict_proba(xt[:,:21]),previous["model"].classes_,previous["threshold"])
        pred=decide(model.predict_proba(xt if kind=="corrected" else xt[:,:21]),model.classes_,threshold)
        result["evaluation"][split]={"round2_paired":summarize(yt,prior_pred),"round3":summarize(yt,pred)}
    (output/"review_metrics.json").write_text(json.dumps(result,indent=2)+"\n")
    joblib.dump({"model":model,"feature_type":kind,"threshold":threshold},output/"review_model.joblib")
    print(json.dumps({"selected":selected,"threshold":threshold,"evaluation":result["evaluation"]},indent=2))

if __name__=="__main__":run()
