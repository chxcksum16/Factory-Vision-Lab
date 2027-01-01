"""Paired synthetic inspection experiment: 64px baseline vs native 256px features."""
import argparse,json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, binary_fill_holes, label as components
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.metrics import accuracy_score,confusion_matrix
from .data import LABELS
from .highres import render_highres
from .features import corrected_geometry_features

def native_features(image):
    a=np.asarray(image,dtype=float)
    if a.shape!=(256,256): raise ValueError("expected 256x256 image")
    smooth=gaussian_filter(a,4)
    lo,hi=np.percentile(smooth,[20,85])
    mask=smooth>(lo+hi)/2
    cc,n=components(mask);counts=np.bincount(cc.ravel());counts[0]=0
    if n==0 or counts.max()<100:return np.zeros(16)
    metal=cc==counts.argmax();filled=binary_fill_holes(metal)
    y,x=np.indices(a.shape)
    cy,cx=y[filled].mean(),x[filled].mean()
    r=np.sqrt(filled.sum()/np.pi)
    ring=metal&(np.hypot(x-cx,y-cy)>.48*r)&(np.hypot(x-cx,y-cy)<.83*r)
    contrast=max(hi-lo,1)
    if not ring.any():return np.zeros(16)
    features=[]
    for fine,coarse in ((.7,2.5),(1.5,5),(2.5,9),(4,12)):
        res=(gaussian_filter(a,coarse)-gaussian_filter(a,fine))[ring]/contrast
        features.extend([np.percentile(res,95),np.percentile(res,99.5),res.max(),(res>.10).mean()])
    return np.array(features)

def paired_features(image):
    low=np.asarray(Image.fromarray(image).resize((64,64),Image.Resampling.LANCZOS))
    base=corrected_geometry_features([low])[0]
    return base,np.concatenate([base,native_features(image)])

def split(seed,per_class):
    rng=np.random.default_rng(seed);low=[];high=[];labels=[];domains=[]
    for shift in (False,True):
        for label in LABELS:
            for _ in range(per_class):
                a=render_highres(label,rng,256,shift)
                f,g=paired_features(a);low.append(f);high.append(g);labels.append(label);domains.append("shifted" if shift else "nominal")
    return np.array(low),np.array(high),np.array(labels),np.array(domains)

def metrics(model,x,y,d):
    out={}
    for domain in ("nominal","shifted"):
        mask=d==domain;truth=y[mask];pred=model.predict(x[mask])
        out[domain]={"n":len(truth),"accuracy":float(accuracy_score(truth,pred)),"defect_escapes":int(((truth!="ok")&(pred=="ok")).sum()),"false_rejects":int(((truth=="ok")&(pred!="ok")).sum()),"scratch_recall":float((pred[truth=="scratch"]=="scratch").mean()),"confusion":confusion_matrix(truth,pred,labels=LABELS).tolist()}
    return out

def run(output,train_count=100,val_count=35,test_count=60):
    seeds={"train":270120,"validation":270121,"test":270122}
    tr=split(seeds["train"],train_count);print("training features done",flush=True)
    va=split(seeds["validation"],val_count);print("validation features done",flush=True)
    models=[]
    results={"seeds":seeds,"labels":list(LABELS),"train_per_class_per_domain":train_count,"validation_per_class_per_domain":val_count,"test_per_class_per_domain":test_count,"validation":{},"test":{}}
    for idx,name in enumerate(("64px","native256px")):
        candidates=[]
        for leaf in (1,3,6):
            model=ExtraTreesClassifier(n_estimators=160,min_samples_leaf=leaf,random_state=270123,n_jobs=2)
            model.fit(tr[idx],tr[2]);score=accuracy_score(va[2],model.predict(va[idx]));candidates.append((score,leaf,model))
        score,leaf,model=max(candidates,key=lambda v:(v[0],v[1]))
        models.append(model);results["validation"][name]={"accuracy":float(score),"chosen_leaf":leaf,"candidate_accuracy":{str(l):float(s) for s,l,_ in candidates}}
    # Holdout generation and measurement only after candidates are locked.
    te=split(seeds["test"],test_count);print("holdout features done",flush=True)
    for idx,name in enumerate(("64px","native256px")):results["test"][name]=metrics(models[idx],te[idx],te[2],te[3])
    results["limitation"]="Paired synthetic renderer only; no real factory photos, threshold policy or production recommendation. The 64px baseline is retrained here, not the historical model."
    Path(output).write_text(json.dumps(results,indent=2)+"\n")
    print(json.dumps(results,indent=2),flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--output",default="results/highres_metrics.json");p.add_argument("--train",type=int,default=100);p.add_argument("--validation",type=int,default=35);p.add_argument("--test",type=int,default=60);a=p.parse_args();run(a.output,a.train,a.validation,a.test)
