"""Deterministic, procedural images of a fictional metal washer.

Pixels are generated from geometry, lighting and noise; no real factory images.
Independent split seeds prevent image reuse. Domain shift increases nuisance
variation and changes defect severity, not the label rules.
"""
from pathlib import Path
import numpy as np
from PIL import Image

SIZE = 64
LABELS = ("ok", "missing_hole", "offset_hole", "scratch")
SPLIT_SEEDS = {"train": 1601, "validation": 1602, "test": 1603, "shift": 1604, "train_augmented": 1605, "validation_shift": 1606, "final_test": 1607, "final_shift": 1608, "review_validation": 1609, "review_validation_shift": 1611, "review_test": 1612, "review_shift": 1613, "policy_validation": 1614, "policy_validation_shift": 1615, "policy_test": 1616, "policy_shift": 1617, "audit_nominal": 1619, "audit_shift": 1620, "capacity_validation": 1621, "capacity_validation_shift": 1622, "capacity_test": 1623, "capacity_shift": 1624}

def render(label: str, rng: np.random.Generator, shifted=False):
    if label not in LABELS:
        raise ValueError(f"unknown label: {label}")
    y, x = np.mgrid[:SIZE, :SIZE].astype(float)
    cx, cy = 31.5 + rng.uniform(-5, 5, 2) if not shifted else 31.5 + rng.uniform(-8, 8, 2)
    r = rng.uniform(18, 23)
    inner = rng.uniform(6, 9)
    theta = rng.uniform(0, 2*np.pi)
    scale = rng.uniform(.91, 1.09)
    dx, dy = x-cx, y-cy
    u = dx*np.cos(theta)+dy*np.sin(theta)
    v = -dx*np.sin(theta)+dy*np.cos(theta)
    rr = np.hypot(u, v/scale)
    part = rr < r
    if label == "offset_hole":
        angle = rng.uniform(0, 2*np.pi)
        magnitude = rng.uniform(5.0, 8.5) if not shifted else rng.uniform(3.5, 8.5)
        hx, hy = magnitude*np.cos(angle), magnitude*np.sin(angle)
    else:
        hx, hy = rng.uniform(-.7,.7,2)
    hole = np.hypot(u-hx, v/scale-hy) < inner
    if label == "missing_hole":
        hole = np.zeros_like(part)
    metal = part & ~hole
    bg = rng.uniform(25,82) if not shifted else rng.uniform(17,108)
    fg = rng.uniform(142,220) if not shifted else rng.uniform(126,220)
    light = rng.uniform(-.55,.55,2) if not shifted else rng.uniform(-1.0,1.0,2)
    texture = rng.uniform(1, 5)*np.sin(u*rng.uniform(.8,2.0)+rng.uniform(0,6))
    im = np.where(metal,fg+texture,bg) + light[0]*dx + light[1]*dy
    if label == "scratch":
        a = rng.uniform(0,2*np.pi)
        sx, sy = (inner+r-1)/2*np.cos(a), (inner+r-1)/2*np.sin(a)
        direction = a+rng.uniform(.7,2.4)
        q = (u-sx)*np.cos(direction)+(v-sy)*np.sin(direction)
        p = -(u-sx)*np.sin(direction)+(v-sy)*np.cos(direction)
        length = rng.uniform(7,15)
        width = rng.uniform(.7,1.6) if not shifted else rng.uniform(.45,1.3)
        contrast = rng.uniform(50,105) if not shifted else rng.uniform(30,95)
        im -= contrast*np.exp(-.5*(p/width)**2)*(np.abs(q)<length/2)*metal
    # Blur, additive noise and exposure are nuisance factors across all labels.
    from PIL import ImageFilter
    im = Image.fromarray(np.clip(im,0,255).astype(np.uint8))
    im = im.filter(ImageFilter.GaussianBlur(rng.uniform(.0,.75 if not shifted else 1.15)))
    im = np.asarray(im,dtype=float)
    im += rng.normal(0,rng.uniform(2,6 if not shifted else 10), im.shape)
    return np.clip(im,0,255).astype(np.uint8)

def dataset(split, per_class):
    if split not in SPLIT_SEEDS or per_class < 1:
        raise ValueError("invalid split or sample count")
    rng = np.random.default_rng(SPLIT_SEEDS[split])
    pairs=[(render(label,rng,split in {"shift","train_augmented","validation_shift","final_shift","review_validation_shift","review_shift","policy_validation_shift","policy_shift","audit_shift","capacity_validation_shift","capacity_shift"}), label) for label in LABELS for _ in range(per_class)]
    order=rng.permutation(len(pairs))
    return np.stack([pairs[i][0] for i in order]),np.array([pairs[i][1] for i in order])

def export_examples(directory: Path):
    directory.mkdir(parents=True,exist_ok=True)
    rng=np.random.default_rng(1610)
    for label in LABELS:
        for i in range(3):
            Image.fromarray(render(label,rng)).save(directory/f"{label}_{i+1}.png")
