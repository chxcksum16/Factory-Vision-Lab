"""Selective inspection: uncertain or out-of-fixture images require human review."""
import numpy as np
from scipy.ndimage import gaussian_filter,binary_fill_holes,label
from .metrics import decide
from .data import LABELS

def fixture_quality(image):
    """Heuristic fixture check; calibrated only on procedural images, not a certified detector."""
    a=np.asarray(image,dtype=float)
    if a.shape!=(64,64) or not np.isfinite(a).all():
        return "invalid dimensions or values"
    if np.percentile(a,95)-np.percentile(a,5)<15:
        return "insufficient image contrast"
    yy,xx=np.indices(a.shape)
    border=(xx<3)|(xx>60)|(yy<3)|(yy>60)
    X=np.stack([np.ones_like(xx),xx-31.5,yy-31.5],axis=-1)
    p=np.linalg.lstsq(X[border],a[border],rcond=None)[0]
    residual=a[border]-X[border]@p
    keep=np.abs(residual-np.median(residual))<max(3,3*1.4826*np.median(np.abs(residual-np.median(residual))))
    if keep.sum()>20:p=np.linalg.lstsq(X[border][keep],a[border][keep],rcond=None)[0]
    smooth=gaussian_filter(a-X@p,1)
    lo,hi=np.percentile(smooth,[20,85])
    if hi-lo<12:return "insufficient foreground/background separation"
    cc,n=label(smooth>(lo+hi)/2)
    counts=np.bincount(cc.ravel());counts[0]=0
    if n==0:return "no foreground component"
    largest=cc==counts.argmax()
    fill=binary_fill_holes(largest);area=int(fill.sum())
    if not 700<=area<=1900:return "unexpected component area"
    if fill[0,:].any() or fill[-1,:].any() or fill[:,0].any() or fill[:,-1].any():
        return "component touches image boundary"
    if (counts>150).sum()>1:return "multiple foreground components"
    centroid=np.array([yy[fill].mean(),xx[fill].mean()])
    if np.max(np.abs(centroid-31.5))>11:return "component outside fixture center"
    rows,cols=np.where(fill); h=rows.max()-rows.min()+1; w=cols.max()-cols.min()+1
    if not .62<=area/(h*w)<=.88 or not .77<=h/w<=1.30:return "unexpected component silhouette"
    return None

def selective_decide(proba,classes,accept,reject,eligible=None):
    """Three outcomes: OK, best defect category, or REVIEW (abstention)."""
    if not 0<=reject<accept<=1:raise ValueError("require 0<=reject<accept<=1")
    p=np.asarray(proba)
    base=decide(p,classes,accept)
    ok=np.asarray(classes)=="ok"; good=p[:,ok][:,0]
    out=np.where((good>reject)&(good<accept),"review",base)
    if eligible is not None:
        eligible=np.asarray(eligible,dtype=bool)
        if eligible.shape!=(len(p),):raise ValueError("eligible mask must match rows")
        out=np.where(eligible,out,"review")
    return out

def selective_summary(y,p):
    y,p=np.asarray(y),np.asarray(p)
    if y.shape!=p.shape or y.ndim!=1 or not len(y) or not set(y).issubset(LABELS) or not set(p).issubset((*LABELS,"review")):
        raise ValueError("invalid labels")
    good=y=="ok"; bad=~good; auto=p!="review"
    escapes=int((bad&(p=="ok")).sum())
    rejects=int((good&auto&(p!="ok")).sum())
    true_review=int((~auto).sum())
    # Accuracy is conditional on coverage; abstentions are not counted as successes.
    return {"n":len(y),"coverage":float(auto.mean()),"review_rate":float((~auto).mean()),
            "selective_accuracy":float((p[auto]==y[auto]).mean()) if auto.any() else None,
            "defect_escape_rate":escapes/int(bad.sum()) if bad.any() else None,
            "false_reject_rate":rejects/int(good.sum()) if good.any() else None,
            "escapes":escapes,"false_rejects":rejects,"reviews":true_review,
            "good_reviews":int((good&~auto).sum()),"defect_reviews":int((bad&~auto).sum())}
