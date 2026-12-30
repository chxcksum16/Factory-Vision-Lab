"""Reproducible training: compare candidates on validation, then evaluate locked choice."""
import argparse,json,time
from pathlib import Path
import joblib,numpy as np
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier, ExtraTreesClassifier
from .data import dataset,export_examples,LABELS
from .features import raw_features,geometry_features
from .metrics import summarize,decide

def run(output:Path, n_train=500,n_eval=180):
    output.mkdir(parents=True,exist_ok=True)
    train,y=dataset("train",n_train); val,yv=dataset("validation",n_eval)
    # Selection never examines test or domain-shift labels.
    xg,xvg=geometry_features(train),geometry_features(val)
    raw=make_pipeline(StandardScaler(),LogisticRegression(max_iter=800,random_state=16, C=.1))
    rf=RandomForestClassifier(n_estimators=180,min_samples_leaf=2,random_state=16,n_jobs=4,class_weight="balanced")
    et=ExtraTreesClassifier(n_estimators=180,min_samples_leaf=2,random_state=16,n_jobs=4,class_weight="balanced")
    candidates=[("pixel_logistic",raw,raw_features(train),raw_features(val),"raw"),
                ("geometry_random_forest",rf,xg,xvg,"geometry"),("geometry_extra_trees",et,xg,xvg,"geometry")]
    reports={}; fitted={}
    for name,model,x,xv,kind in candidates:
        start=time.perf_counter(); model.fit(x,y)
        m=summarize(yv,model.predict(xv))
        m["fit_seconds"]=round(time.perf_counter()-start,3)
        reports[name]=m; fitted[name]=(model,kind,xv)
    # Prioritize validation macro F1, with lower escape rate as tie-breaker.
    selected=max(reports,key=lambda n:(reports[n]["macro_f1"],-reports[n]["defect_escape_rate"]))
    model,kind,xv=fitted[selected]
    probs=model.predict_proba(xv)
    thresholds=[]
    for t in [.5,.6,.7,.8,.9,.95,.98,.99]:
        m=summarize(yv,decide(probs,model.classes_,t))
        thresholds.append({"threshold":t,**m})
    # Cost model is illustrative, not an actual factory cost: 10:1 escape/reject.
    policy=min(thresholds,key=lambda m:(10*m["escapes"]+m["false_rejects"],-m["macro_f1"]))
    feat=geometry_features if kind=="geometry" else raw_features
    evaluations={}
    for split in ("test","shift"):
        ims,ys=dataset(split,n_eval)
        xs=feat(ims)
        evaluations[split]={"argmax":summarize(ys,model.predict(xs)),
                            "quality_policy":summarize(ys,decide(model.predict_proba(xs),model.classes_,policy["threshold"]))}
    report={"labels":list(LABELS),"train_n":len(y),"validation_n":len(yv),"validation":reports,
            "selected":selected,"threshold_search":thresholds,"selected_threshold":policy["threshold"],
            "evaluation":evaluations,"data_type":"synthetic","warning":"Not validated for industrial deployment."}
    (output/"metrics.json").write_text(json.dumps(report,indent=2)+"\n")
    (output/"baseline_metrics.json").write_text(json.dumps(report,indent=2)+"\n")
    joblib.dump({"model":model,"feature_type":kind,"threshold":policy["threshold"]},output/"model.joblib")
    export_examples(output.parent/"examples")
    print(json.dumps({"selected":selected,"threshold":policy["threshold"],"evaluation":evaluations},indent=2))
    return report

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output",type=Path,default=Path("results"))
    p.add_argument("--train-per-class",type=int,default=500)
    p.add_argument("--eval-per-class",type=int,default=180)
    args=p.parse_args()
    if args.train_per_class<10 or args.eval_per_class<10: p.error("at least 10 samples per class")
    run(args.output,args.train_per_class,args.eval_per_class)

if __name__=="__main__": main()
