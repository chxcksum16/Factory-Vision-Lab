"""Metrics that distinguish a missed defect (escape) from a false reject."""
import numpy as np
from sklearn.metrics import accuracy_score, balanced_accuracy_score, confusion_matrix, f1_score
from .data import LABELS

def summarize(y,p):
    y,p=np.asarray(y),np.asarray(p)
    if y.shape!=p.shape or y.ndim!=1 or len(y)==0:
        raise ValueError("labels must be non-empty, aligned 1D arrays")
    if not set(y).issubset(LABELS) or not set(p).issubset(LABELS):
        raise ValueError("unexpected label")
    defect=y!="ok"; good=~defect
    escapes=int((defect&(p=="ok")).sum())
    rejects=int((good&(p!="ok")).sum())
    return {"n":len(y),"accuracy":float(accuracy_score(y,p)),
            "balanced_accuracy":float(balanced_accuracy_score(y,p)),
            "macro_f1":float(f1_score(y,p,labels=LABELS,average="macro",zero_division=0)),
            "defect_escape_rate":escapes/int(defect.sum()) if defect.any() else None,
            "false_reject_rate":rejects/int(good.sum()) if good.any() else None,
            "escapes":escapes,"false_rejects":rejects,
            "confusion_matrix":confusion_matrix(y,p,labels=LABELS).tolist()}

def decide(proba, classes, threshold):
    """Accept only if estimated P(OK) exceeds the validation-selected threshold."""
    proba=np.asarray(proba)
    if proba.ndim!=2 or proba.shape[1]!=len(classes) or not 0<=threshold<=1:
        raise ValueError("invalid probabilities or threshold")
    if not np.isfinite(proba).all() or (proba<0).any() or (proba>1).any() or not np.allclose(proba.sum(axis=1),1):
        raise ValueError("expected probability distributions")
    cls=np.asarray(classes)
    good=np.flatnonzero(cls=="ok")
    if len(good)!=1 or len(cls)<2: raise ValueError("classes must include ok and a defect")
    defect=np.flatnonzero(cls!="ok")
    return np.where(proba[:,good[0]]>=threshold,"ok",cls[defect[proba[:,defect].argmax(axis=1)]])
