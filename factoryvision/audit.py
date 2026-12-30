"""Frozen-policy audit: class-specific rates, exact intervals, prevalence projections."""
import argparse,json,math
from pathlib import Path
import numpy as np
from scipy.stats import beta
from .data import dataset,LABELS
from .artifacts import load_artifacts
from .selective import scores
from .policy import fixture_quality,selective_decide,selective_summary
from .metrics import decide

PREVALENCES=(.001,.01,.05,.10,.25,.75)
COST={"escape":10,"reject":1,"review":.5}

def binomial_interval(k,n,confidence=.95):
    """Two-sided Clopper-Pearson interval (conservative exact binomial)."""
    if not isinstance(k,(int,np.integer)) or not isinstance(n,(int,np.integer)) or not 0<=k<=n or n<1 or not 0<confidence<1:
        raise ValueError("invalid binomial inputs")
    a=(1-confidence)/2
    low=0. if k==0 else float(beta.ppf(a,k,n-k+1))
    high=1. if k==n else float(beta.ppf(1-a,k+1,n-k))
    return {"count":int(k),"n":int(n),"rate":k/n,"ci95":[low,high]} if confidence==.95 else {"count":int(k),"n":int(n),"rate":k/n,"interval":[low,high],"confidence":confidence}

def class_counts(y,p):
    y,p=np.asarray(y),np.asarray(p)
    if y.shape!=p.shape or y.ndim!=1 or len(y)==0 or not set(y).issubset(LABELS) or not set(p).issubset((*LABELS,"review")):
        raise ValueError("invalid labels")
    result={}
    for label in LABELS:
        mask=y==label
        if not mask.any():raise ValueError("all labels are required")
        pred=p[mask]; n=int(mask.sum())
        n_ok=int((pred=="ok").sum());n_rev=int((pred=="review").sum());n_ng=n-n_ok-n_rev
        result[label]={"n":n,"ok":binomial_interval(n_ok,n),"ng":binomial_interval(n_ng,n),"review":binomial_interval(n_rev,n),
                       "correct_subtype":binomial_interval(int((pred==label).sum()),n)}
    return result

def projection(counts,prevalence,total=10000,defect_mix=None):
    """Expected counts under a hypothetical class mixture, holding conditional rates fixed."""
    if not 0<=prevalence<=1 or total<=0:raise ValueError("invalid prevalence or total")
    defects=LABELS[1:]; mix=defect_mix or {k:1/len(defects) for k in defects}
    if set(mix)!=set(defects) or any(v<0 or not math.isfinite(v) for v in mix.values()) or not math.isclose(sum(mix.values()),1):
        raise ValueError("defect mixture must sum to one")
    weight={"ok":1-prevalence,**{k:prevalence*mix[k] for k in defects}}
    rates={action:sum(weight[k]*counts[k][action]["rate"] for k in LABELS) for action in ("ok","ng","review")}
    escape=sum(weight[k]*counts[k]["ok"]["rate"] for k in defects)
    reject=weight["ok"]*counts["ok"]["ng"]["rate"]
    review=rates["review"]
    return {"prevalence":prevalence,"total":total,"expected_auto_accept":total*rates["ok"],
            "expected_auto_reject":total*rates["ng"],"expected_review":total*review,
            "expected_escapes":total*escape,"expected_false_rejects":total*reject,
            "accepted_defect_fraction":escape/rates["ok"] if rates["ok"] else None,
            "illustrative_cost":total*(COST["escape"]*escape+COST["reject"]*reject+COST["review"]*review)}

def evaluate(y,p):
    counts=class_counts(y,p)
    good=y=="ok"; bad=~good
    return {"summary":selective_summary(y,p),"class_counts":counts,
            "uncertainty":{"escape":binomial_interval(int((bad&(p=="ok")).sum()),int(bad.sum())),
                           "false_reject":binomial_interval(int((good&(p!="ok")&(p!="review")).sum()),int(good.sum())),
                           "review":binomial_interval(int((p=="review").sum()),len(p))},
            "prevalence_scenarios":[projection(counts,v) for v in PREVALENCES]}

def run(output=Path("results"),per_class=1000):
    artifact,policy,sha=load_artifacts(output/"review_model.joblib",output/"selective_policy.json")
    classes=artifact["model"].classes_; result={"model_sha256":sha,"policy":{"accept":policy["accept"],"reject":policy["reject"]},
        "per_class":per_class,"audit":{},"assumptions":["Independent procedural seed splits; no new fitting or threshold selection.",
        "Two-sided Clopper-Pearson 95% intervals are exact under an identical independent binomial model. Per-class intervals use homogeneous synthetic labels; pooled stratified intervals are descriptive approximations, not exact coverage guarantees.",
        "Prevalence scenarios hold estimated class-conditional rates and equal defect subtype proportions fixed.",
        "Expected counts may be fractional and are not forecasts or guarantees. Synthetic-domain results only."],"cost_weights":COST}
    checkpoint=output/"audit_checkpoint.json"
    if checkpoint.exists():
        prior=json.loads(checkpoint.read_text())
        if any(prior.get(k)!=result[k] for k in ("model_sha256","policy","per_class","assumptions","cost_weights")):raise ValueError("audit checkpoint configuration mismatch")
        result["audit"]=prior["audit"]
    for split in ("audit_nominal","audit_shift"):
        if split in result["audit"]:continue
        im,y=dataset(split,per_class);p=scores(im,artifact);eligible=np.array([fixture_quality(i) is None for i in im])
        binary=decide(p,classes,artifact["threshold"])
        sel=selective_decide(p,classes,policy["accept"],policy["reject"],eligible)
        result["audit"][split]={"binary":evaluate(y,binary),"selective":evaluate(y,sel),"fixture_flagged":int((~eligible).sum())}
        tmp=checkpoint.with_suffix(".tmp");tmp.write_text(json.dumps(result,indent=2)+"\n");tmp.replace(checkpoint)
        print(f"Completed {split}: {len(y)} images",flush=True)
    (output/"audit_metrics.json").write_text(json.dumps(result,indent=2)+"\n")
    return result

def report(result,output=Path("results")):
    lines=["# Frozen-policy audit","", "Fresh synthetic test seeds; no thresholds or model parameters were changed. The nominal 95% binomial intervals are per sample, not simultaneous confidence intervals or real-world guarantees. Pooled stratified results are descriptive approximations.","",
           "| Domain | Policy | Coverage | Selective accuracy | Defect escapes (95% CI) | False rejects (95% CI) |","|---|---|---:|---:|---:|---:|"]
    def interval(m):
        lo,hi=m["ci95"];return f'{m["count"]}/{m["n"]} ({m["rate"]:.3%}; {lo:.3%}–{hi:.3%})'
    for split,regime in result["audit"].items():
        for kind in ("binary","selective"):
            r=regime[kind];s=r["summary"];u=r["uncertainty"]
            lines.append(f'| {split} | {kind} | {s["coverage"]:.2%} | {s["selective_accuracy"]:.2%} | {interval(u["escape"])} | {interval(u["false_reject"])} |')
    lines.extend(["","## Hypothetical production prevalence — shifted audit, selective policy","",
        "Expected counts per 10,000 images, conditional rates and equal defect subtype mix held fixed. These are illustrative projections, not observed factory data.","",
        "| NG prevalence | Escaped defects | False rejects | Manual reviews | Fraction of accepted parts defective |","|---:|---:|---:|---:|---:|"])
    for s in result["audit"]["audit_shift"]["selective"]["prevalence_scenarios"]:
        lines.append(f'| {s["prevalence"]:.1%} | {s["expected_escapes"]:.2f} | {s["expected_false_rejects"]:.2f} | {s["expected_review"]:.2f} | {s["accepted_defect_fraction"]:.4%} |')
    lines+=["","## Limitations",""]
    lines+=["- "+s for s in result["assumptions"]]
    lines += ["- Unknown real defect mixture, lighting and camera changes can invalidate the conditional-rate assumptions. REVIEW outcomes require people; their eventual decisions are not modeled.","- The 10:1:0.5 cost weights are illustrative only. No deployment or purchasing decision should be based on them.",""]
    (output/"AUDIT.md").write_text("\n".join(lines))

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--output",type=Path,default=Path("results"));p.add_argument("--per-class",type=int,default=1000)
    args=p.parse_args(); report(run(args.output,args.per_class),args.output)
    print((args.output/"AUDIT.md").read_text())

if __name__=="__main__":main()
