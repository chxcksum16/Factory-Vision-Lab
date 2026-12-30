"""Round 2: train on broader synthetic nuisance variation; use fresh held-out tests."""
import json,time
from pathlib import Path
import joblib,numpy as np
from sklearn.ensemble import RandomForestClassifier, ExtraTreesClassifier, HistGradientBoostingClassifier
from .data import dataset,LABELS
from .features import geometry_features
from .metrics import summarize,decide

def run(output=Path("results"),per_class=500,eval_per_class=250):
    output.mkdir(parents=True,exist_ok=True)
    a,y=dataset("train",per_class)
    b,z=dataset("train_augmented",per_class)
    x=geometry_features(np.concatenate([a,b])); labels=np.concatenate([y,z])
    va,vy=dataset("validation",eval_per_class)
    vb,vz=dataset("validation_shift",eval_per_class)
    xv=geometry_features(va); xs=geometry_features(vb)
    # Three families, all chosen using validation only.
    candidates={
        "augmented_random_forest":RandomForestClassifier(n_estimators=300,min_samples_leaf=2,random_state=16,n_jobs=4,class_weight="balanced"),
        "augmented_extra_trees":ExtraTreesClassifier(n_estimators=300,min_samples_leaf=2,random_state=16,n_jobs=4,class_weight="balanced"),
        "augmented_gradient_boosting":HistGradientBoostingClassifier(max_iter=220,max_leaf_nodes=20,l2_regularization=2,random_state=16)}
    reports={}
    for name,model in candidates.items():
        start=time.perf_counter();model.fit(x,labels)
        reports[name]={"clean":summarize(vy,model.predict(xv)),"shift":summarize(vz,model.predict(xs)),
                       "fit_seconds":round(time.perf_counter()-start,3)}
    selected=max(reports,key=lambda n:(min(reports[n]["clean"]["macro_f1"],reports[n]["shift"]["macro_f1"]),
                                       -reports[n]["shift"]["defect_escape_rate"]))
    model=candidates[selected]
    probs=model.predict_proba(np.concatenate([xv,xs])); yy=np.concatenate([vy,vz])
    threshold_reports=[]
    for t in np.arange(.5,1,.025):
        t=round(float(t),3)
        m=summarize(yy,decide(probs,model.classes_,t))
        threshold_reports.append({"threshold":t,**m})
    policy=min(threshold_reports,key=lambda m:(10*m["escapes"]+m["false_rejects"],-m["macro_f1"]))
    report={"labels":list(LABELS),"train_n":len(labels),"validation_n":len(yy),
            "selected":selected,"validation":reports,"selected_threshold":policy["threshold"],"threshold_search":threshold_reports,
            "evaluation":{},"data_type":"synthetic","warning":"New split seeds; not a real industrial validation."}
    for split in ("final_test","final_shift"):
        im,yt=dataset(split,eval_per_class); xt=geometry_features(im)
        report["evaluation"][split]={"argmax":summarize(yt,model.predict(xt)),
              "quality_policy":summarize(yt,decide(model.predict_proba(xt),model.classes_,policy["threshold"]))}
    (output/"metrics.json").write_text(json.dumps(report,indent=2)+"\n")
    joblib.dump({"model":model,"feature_type":"geometry","threshold":policy["threshold"]},output/"model.joblib")
    print(json.dumps({"selected":selected,"threshold":policy["threshold"],"evaluation":report["evaluation"]},indent=2))

if __name__=="__main__":run()
