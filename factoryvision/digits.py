"""Train a compact browser MLP on sklearn's handwritten digits, with split-before-augmentation."""
import argparse, hashlib, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import affine_transform, gaussian_filter
from sklearn.datasets import load_digits
from sklearn.model_selection import train_test_split
from sklearn.neural_network import MLPClassifier
from sklearn.metrics import accuracy_score, confusion_matrix

SIZE=16
SEED=270101
def normalize(im):
    """Crop ink > 0.15, fit into a centered 12x12 region, preserve aspect ratio.
    Pixel-center nearest sampling matches the browser implementation exactly.
    """
    a=np.asarray(im,dtype=float)
    if a.ndim!=2 or not np.isfinite(a).all(): raise ValueError("invalid grayscale")
    yy,xx=np.where(a>.15)
    if len(xx)<2: return None
    crop=a[yy.min():yy.max()+1,xx.min():xx.max()+1]
    h,w=crop.shape; scale=12/max(h,w)
    dw,dh=max(1,int(w*scale+.5)),max(1,int(h*scale+.5))
    xs=np.minimum(w-1,np.floor((np.arange(dw)+.5)*w/dw).astype(int))
    ys=np.minimum(h-1,np.floor((np.arange(dh)+.5)*h/dh).astype(int))
    out=np.zeros((SIZE,SIZE))
    x0=(SIZE-dw)//2; y0=(SIZE-dh)//2
    out[y0:y0+dh,x0:x0+dw]=crop[np.ix_(ys,xs)]
    return out

def base_image(a):
    return np.asarray(Image.fromarray(np.uint8(a/16*255)).resize((64,64),Image.Resampling.BICUBIC))/255

def augment(a,rng):
    angle=rng.uniform(-.30,.30); s=rng.uniform(.8,1.22)
    m=np.array([[np.cos(angle),-np.sin(angle)],[np.sin(angle),np.cos(angle)]])/s
    center=np.array([31.5,31.5])
    a=affine_transform(a,m,offset=center-m@center+rng.uniform(-4,4,2),order=1)
    from scipy.ndimage import maximum_filter, minimum_filter
    if rng.random()<.3: a=maximum_filter(a,size=3)
    if rng.random()<.2: a=minimum_filter(a,size=3)
    return np.clip(gaussian_filter(a,rng.uniform(0,.7)),0,1)

def features(images,indices,repeat,seed):
    rng=np.random.default_rng(seed); rows=[]
    for i in indices:
        a=base_image(images[i])
        rows.append(normalize(a).ravel())
        for _ in range(repeat):
            n=normalize(augment(a,rng))
            rows.append((n if n is not None else normalize(a)).ravel())
    return np.array(rows,dtype=np.float32)

def forward(x,model):
    x=np.asarray(x)
    for k,(w,b) in enumerate(zip(model["weights"],model["biases"])):
        x=x@(np.asarray(w)*model["scale"])+np.asarray(b)*model["scale"]
        if k<len(model["weights"])-1: x=np.maximum(x,0)
    x=np.exp(x-x.max(axis=-1,keepdims=True)); return x/x.sum(axis=-1,keepdims=True)

def train(output, metrics_path):
    digits=load_digits(); ix=np.arange(len(digits.target))
    train,other=train_test_split(ix,test_size=.30,random_state=SEED,stratify=digits.target)
    val,test=train_test_split(other,test_size=.5,random_state=SEED+1,stratify=digits.target[other])
    assert not(set(train)&set(val) or set(train)&set(test) or set(val)&set(test))
    xt=features(digits.images,train,5,SEED); yt=np.repeat(digits.target[train],6)
    xv=features(digits.images,val,0,SEED+1); yv=digits.target[val]
    from .stroke_digits import dataset as stroke_dataset
    xs,ys=stroke_dataset(300,SEED+10,0)
    xsv,ysv=stroke_dataset(80,SEED+11,1)
    candidates=[]
    for width,synthetic in ((64,False),(64,True),(96,True)):
        clf=MLPClassifier(hidden_layer_sizes=(width,),random_state=SEED,max_iter=100,batch_size=128,early_stopping=False,alpha=.001)
        clf.fit(np.concatenate([xt,xs]) if synthetic else xt,np.concatenate([yt,ys]) if synthetic else yt)
        scale=.0001
        model={"version":1,"size":SIZE,"scale":scale,"weights":[np.rint(w/scale).astype(int).tolist() for w in clf.coefs_],"biases":[np.rint(b/scale).astype(int).tolist() for b in clf.intercepts_]}
        score=accuracy_score(yv,forward(xv,model).argmax(1))
        stroke_score=accuracy_score(ysv,forward(xsv,model).argmax(1))
        candidates.append(((score+stroke_score)/2,width,synthetic,score,stroke_score,model))
    score,width,synthetic,_,_,model=max(candidates,key=lambda c:(c[0],-c[1]))
    # Validation-only review threshold: at least 85% coverage, maximize selective accuracy.
    pv=forward(np.concatenate([xv,xsv]),model); correct=pv.argmax(1)==np.concatenate([yv,ysv])
    choices=[]
    for t in (.5,.6,.7,.8,.9,.95):
        mask=pv.max(1)>=t
        if mask.mean()>=.85: choices.append((correct[mask].mean(),mask.mean(),t))
    _,_,threshold=max(choices) if choices else (0,1,.5)
    model["threshold"]=threshold
    xhold=features(digits.images,test,0,SEED+2); yhold=digits.target[test]
    pred=forward(xhold,model); hit=pred.argmax(1)==yhold; accepted=pred.max(1)>=threshold
    xshift=features(digits.images,test,2,SEED+3); ys=np.repeat(yhold,3)
    ps=forward(xshift,model)
    # New seed, but same ALT family as validation: repeat-style procedural challenge, not independent writers.
    xst,yst=stroke_dataset(150,SEED+12,1)
    pst=forward(xst,model)
    raw=json.dumps(model,separators=(",",":"))
    Path(output).parent.mkdir(parents=True,exist_ok=True)
    Path(output).write_text(raw,encoding="utf-8")
    metrics={"dataset":"sklearn load_digits (8x8 real handwritten source, resized; not MNIST)","seed":SEED,"train_original":len(train),"train_augmented":len(xt),"validation":len(val),"holdout":len(test),"validation_candidates":[{"width":w,"synthetic_training":syn,"digit_accuracy":float(ds),"stroke_accuracy":float(ss),"selection_score":float(s)} for s,w,syn,ds,ss,_ in candidates],"chosen_width":width,"synthetic_training":synthetic,"stroke_train":len(xs),"stroke_validation":len(xsv),"stroke_challenge_accuracy":float((pst.argmax(1)==yst).mean()),"stroke_challenge_n":len(yst),"holdout_accuracy":float(hit.mean()),"holdout_coverage":float(accepted.mean()),"holdout_selective_accuracy":float(hit[accepted].mean()) if accepted.any() else None,"threshold":threshold,"augmented_holdout_accuracy":float((ps.argmax(1)==ys).mean()),"augmented_holdout_n":len(ys),"confusion_matrix":confusion_matrix(yhold,pred.argmax(1),labels=range(10)).tolist(),"model_sha256":hashlib.sha256(raw.encode()).hexdigest(),"limitations":"8x8 real source; real holdout reused from v1 for comparison, augmented variants correlated. Procedure stroke challenge shares ALT glyph family with validation. No independent canvas writer dataset."}
    Path(metrics_path).parent.mkdir(parents=True,exist_ok=True)
    Path(metrics_path).write_text(json.dumps(metrics,indent=2)+"\n")
    print(json.dumps(metrics,indent=2))
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--output",default="web/model.json");p.add_argument("--metrics",default="results/digits_metrics.json");a=p.parse_args();train(a.output,a.metrics)
