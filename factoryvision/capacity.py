"""Select a capacity-constrained experimental policy; no model fitting or test tuning."""
import argparse,json
from pathlib import Path
import numpy as np
from .data import dataset
from .selective import scores
from .artifacts import load_artifacts
from .policy import fixture_quality,selective_decide,selective_summary

PREVALENCE=.01
REVIEW_CAP=.05
ESCAPE_CAP=.01
WEIGHTS={"escape":1000,"false_reject":1,"review":.5}
ACCEPT=(.65,.7,.75,.8,.85,.9,.925,.95,.975,.99,.995,.999)
REJECT=(.05,.1,.2,.3,.4,.5,.6,.7,.8,.9,.95)

def operational(y,p,prevalence=PREVALENCE):
    if not 0<=prevalence<=1:raise ValueError("invalid prevalence")
    y,p=np.asarray(y),np.asarray(p)
    s=selective_summary(y,p);good=int((y=="ok").sum());bad=len(y)-good
    if not good or not bad:raise ValueError("requires both good and defective samples")
    er=s["escapes"]/bad;fr=s["false_rejects"]/good
    review=(1-prevalence)*s["good_reviews"]/good+prevalence*s["defect_reviews"]/bad
    escape=prevalence*er;reject=(1-prevalence)*fr
    return {"summary":s,"projected_review_rate":review,"projected_escapes_per_10000":10000*escape,
            "projected_false_rejects_per_10000":10000*reject,
            "illustrative_cost_per_10000":10000*(WEIGHTS["escape"]*escape+WEIGHTS["false_reject"]*reject+WEIGHTS["review"]*review)}

def select_thresholds(domains,classes,review_cap=REVIEW_CAP,escape_cap=ESCAPE_CAP):
    if not 0<=review_cap<=1 or not 0<=escape_cap<=1:raise ValueError("invalid limits")
    candidates=[]
    for a in ACCEPT:
        for r in REJECT:
            if r>=a:continue
            metrics={k:operational(y,selective_decide(p,classes,a,r,e)) for k,(y,p,e) in domains.items()}
            candidate={"accept":a,"reject":r,"validation":metrics,
                       "max_review":max(m["projected_review_rate"] for m in metrics.values()),
                       "max_escape":max(m["summary"]["defect_escape_rate"] for m in metrics.values()),
                       "max_cost":max(m["illustrative_cost_per_10000"] for m in metrics.values())}
            candidate["feasible"]=candidate["max_review"]<=review_cap and candidate["max_escape"]<=escape_cap
            candidates.append(candidate)
    feasible=[c for c in candidates if c["feasible"]]
    chosen=min(feasible,key=lambda c:(c["max_cost"],c["max_escape"],c["max_review"])) if feasible else None
    return chosen,candidates

def holdout_checks(result,review_cap=REVIEW_CAP,escape_cap=ESCAPE_CAP):
    return {k:{"review_cap_met":v["capacity"]["projected_review_rate"]<=review_cap,
               "escape_cap_met":v["capacity"]["summary"]["defect_escape_rate"]<=escape_cap} for k,v in result.items()}

def prepare(split,artifact,per_class):
    images,y=dataset(split,per_class)
    return y,scores(images,artifact),np.array([fixture_quality(i) is None for i in images])

def run(output=Path("results"),per_class=500):
    artifact,prior,sha=load_artifacts(output/"review_model.joblib",output/"selective_policy.json")
    classes=artifact["model"].classes_
    val={}
    for split in ("capacity_validation","capacity_validation_shift"):
        val[split]=prepare(split,artifact,per_class)
        print("completed",split,flush=True)
    chosen,candidates=select_thresholds(val,classes)
    result={"prevalence":PREVALENCE,"review_cap":REVIEW_CAP,"conditional_escape_cap":ESCAPE_CAP,
            "weights":WEIGHTS,"model_sha256":sha,"per_class":per_class,"selected":chosen,
            "feasible_candidates":sum(c["feasible"] for c in candidates),"candidate_count":len(candidates),
            "validation_candidates":[{k:v for k,v in c.items() if k!="validation"} for c in candidates],"evaluation":{},"warning":"Exploratory simulated policy; constraints are validation targets, not safety guarantees."}
    if chosen is None and (output/"capacity_policy.json").exists():
        raise RuntimeError("no feasible candidate; existing capacity policy not replaced; use a fresh output directory")
    if chosen is not None:
        for split in ("capacity_test","capacity_shift"):
            y,p,e=prepare(split,artifact,per_class)
            new=selective_decide(p,classes,chosen["accept"],chosen["reject"],e)
            old=selective_decide(p,classes,prior["accept"],prior["reject"],e)
            result["evaluation"][split]={"prior":operational(y,old),"capacity":operational(y,new)}
            print("completed",split,flush=True)
        policy={**prior,"accept":chosen["accept"],"reject":chosen["reject"]}
        (output/"capacity_policy.json").write_text(json.dumps(policy,indent=2)+"\n")
    result["holdout_checks"]=holdout_checks(result["evaluation"])
    (output/"capacity_metrics.json").write_text(json.dumps(result,indent=2)+"\n")
    return result

def report(r,output):
    s=r["selected"]
    lines=["# Capacity-constrained policy experiment","","The model and fixture gate were frozen. A separate two-regime validation set selected thresholds under an illustrative 1% defect prevalence, 5% projected manual-review cap and 1% conditional defect-escape cap in both regimes. Illustrative cost weights were 1000:1:0.5; the constraints are not factory acceptance criteria.",""]
    if s is None:
        lines.append("No candidate met the jointly imposed validation constraints. No new policy was published or tested.")
    else:
        lines.extend([f"Selected accept={s['accept']}, reject={s['reject']}; {r['feasible_candidates']}/{r['candidate_count']} candidates feasible. New independent test images were evaluated after locking this choice.","",
                      "| Domain | Policy | Coverage on balanced test | Conditional escape | Projected review at 1% NG | Expected escapes / 10k | Expected false rejects / 10k |","|---|---|---:|---:|---:|---:|---:|"])
        for split,m in r["evaluation"].items():
            for kind,x in m.items():
                t=x["summary"];lines.append(f"| {split} | {kind} | {t['coverage']:.2%} | {t['defect_escape_rate']:.2%} | {x['projected_review_rate']:.2%} | {x['projected_escapes_per_10000']:.2f} | {x['projected_false_rejects_per_10000']:.2f} |")
        checks=r.get("holdout_checks",holdout_checks(r["evaluation"]))
        failed=[k for k,v in checks.items() if not all(v.values())]
        if failed:lines.extend(["","**Holdout target not met:** "+", ".join(failed)+". The experimental policy is not promoted to the default."])
        lines.extend(["","Validation constraints may fail on holdout data. Review outcomes are not modeled; lowering manual workload can increase automatic errors. Keep the prior policy available and require human approval and representative data for any real deployment."])
    (output/"CAPACITY.md").write_text("\n".join(lines)+"\n")

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--output",type=Path,default=Path("results"));p.add_argument("--per-class",type=int,default=500)
    a=p.parse_args();r=run(a.output,a.per_class);report(r,a.output);print((a.output/"CAPACITY.md").read_text())

if __name__=="__main__":main()
