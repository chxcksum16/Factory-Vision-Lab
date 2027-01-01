"""Evaluate voluntarily exported digit samples locally; never trains or uploads."""
import argparse,hashlib,json
from pathlib import Path
import numpy as np
from .digits import forward

def evaluate(paths,model_path="web/model.json"):
    raw=Path(model_path).read_bytes();model=json.loads(raw);fingerprint=hashlib.sha256(raw).hexdigest()
    rows=[];sessions=[];previous=set()
    for path in paths:
        p=Path(path)
        if p.stat().st_size>2_000_000:raise ValueError("feedback export too large")
        data=json.loads(p.read_text(encoding="utf-8"))
        if data.get("schema_version")!=1 or data.get("input_size")!=16 or not isinstance(data.get("samples"),list) or len(data["samples"])>500:
            raise ValueError("invalid feedback format")
        hits=[];accepted=[];legacy_model=data.get("model_sha256")!=fingerprint
        for sample in data["samples"]:
            label=sample.get("label");pixels=sample.get("pixels")
            if type(label) is not int or not 0<=label<=9 or not isinstance(pixels,list) or len(pixels)!=256 or any(type(v) is not int or not 0<=v<=255 for v in pixels):raise ValueError("invalid sample")
            key=tuple(pixels)
            if key in previous:continue
            previous.add(key)
            if max(pixels)==0:raise ValueError("blank sample")
            score=forward(np.array(pixels)/255,model);pred=int(score.argmax());top=float(score.max());hit=pred==label
            hits.append(hit);accepted.append(top>=model["threshold"]);rows.append((label,pred,top))
        sessions.append({"n_unique":len(hits),"correct":int(sum(hits)),"accepted":int(sum(accepted)),"recorded_with_different_model":legacy_model})
    if not rows:raise ValueError("no unique labeled samples")
    a=np.asarray(rows);correct=a[:,0]==a[:,1];accept=a[:,2]>=model["threshold"]
    return {"model_sha256":fingerprint,"n_unique":len(rows),"accuracy":float(correct.mean()),"coverage":float(accept.mean()),"selective_accuracy":float(correct[accept].mean()) if accept.any() else None,"sessions":sessions,"per_digit":{str(i):{"n":int((a[:,0]==i).sum()),"correct":int((correct&(a[:,0]==i)).sum())} for i in range(10)},"limitations":"Feedback is convenience-sampled and sessions need not represent separate writers. Do not train and test on these same samples; obtain independent writers before using as a generalization benchmark."}

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("exports",nargs="+");p.add_argument("--model",default="web/model.json");a=p.parse_args()
    print(json.dumps(evaluate(a.exports,a.model),indent=2))
