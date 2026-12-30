"""Check local artifact provenance before loading a trusted serialized estimator.

A checksum establishes file identity, not trust or authenticity. Never load a
joblib file from an untrusted source, even if a matching checksum is supplied.
"""
import hashlib,json,math
from pathlib import Path
import joblib

def sha256_file(path):
    digest=hashlib.sha256()
    with Path(path).open("rb") as f:
        for chunk in iter(lambda:f.read(1024*1024),b""):digest.update(chunk)
    return digest.hexdigest()

def validate_policy(policy):
    if not isinstance(policy,dict):raise ValueError("policy must be a JSON object")
    for key in ("accept","reject"):
        val=policy.get(key)
        if isinstance(val,bool) or not isinstance(val,(int,float)) or not math.isfinite(val):
            raise ValueError(f"invalid policy {key}")
    if not 0<=policy["reject"]<policy["accept"]<=1:raise ValueError("invalid policy thresholds")
    if policy.get("feature_type") not in ("raw","geometry","corrected"):
        raise ValueError("invalid policy feature_type")
    if policy.get("fixture_gate") is not True:raise ValueError("fixture gate must be enabled")
    h=policy.get("model_sha256")
    if not isinstance(h,str) or len(h)!=64 or any(c not in "0123456789abcdef" for c in h):
        raise ValueError("policy missing a model SHA-256; regenerate with factoryvision.selective")
    return policy

def load_artifacts(model_path,policy_path=None):
    """Only call with trusted locally generated files."""
    policy=validate_policy(json.loads(Path(policy_path).read_text())) if policy_path else None
    model_hash=sha256_file(model_path)
    if policy is not None and model_hash!=policy["model_sha256"]:
        raise ValueError("policy/model SHA-256 mismatch; regenerate the policy for this model")
    artifact=joblib.load(model_path)
    if not isinstance(artifact,dict) or not {"model","feature_type","threshold"}.issubset(artifact):
        raise ValueError("invalid model artifact")
    if policy is not None and policy["feature_type"]!=artifact["feature_type"]:
        raise ValueError("policy and model feature types differ")
    return artifact,policy,model_hash
