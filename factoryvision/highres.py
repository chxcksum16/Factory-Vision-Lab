"""Native-resolution fictional washer render; separate from the legacy 64px benchmark."""
import argparse
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter
from .data import LABELS

def render_highres(label, rng, size=256, shifted=False):
    if label not in LABELS or size not in (128, 256, 512):
        raise ValueError("expected known label and size 128, 256 or 512")
    y, x = np.indices((size, size), dtype=np.float32)
    x, y = (x+.5)*64/size-32, (y+.5)*64/size-32
    dx, dy = rng.uniform(-7 if shifted else -4, 7 if shifted else 4, 2)
    x, y = x-dx, y-dy
    angle = rng.uniform(0, 2*np.pi)
    u = x*np.cos(angle)+y*np.sin(angle)
    v = (-x*np.sin(angle)+y*np.cos(angle))/rng.uniform(.91, 1.09)
    radius, inner = rng.uniform(18,23), rng.uniform(6,9)
    r = np.hypot(u,v)
    hx,hy = rng.uniform(-.7,.7,2)
    if label == "offset_hole":
        a = rng.uniform(0,2*np.pi); d = rng.uniform(3.5 if shifted else 5,8.5)
        hx,hy = d*np.cos(a),d*np.sin(a)
    h = np.hypot(u-hx,v-hy)
    edge = 64/size
    outside = np.clip((radius-r)/edge+.5,0,1)
    inside = np.clip((h-inner)/edge+.5,0,1) if label != "missing_hole" else np.ones_like(h)
    mask = outside*inside
    bg = rng.uniform(35,85)
    fg = rng.uniform(145,210)
    phase = rng.uniform(0,2*np.pi)
    # Fine concentric machining marks and brushed grain at the actual pixel resolution.
    grooves = 5*np.sin(r*22+phase)+3*np.sin(r*47+phase*.7)
    brushing = 2*np.sin(u*34+v*.5+phase)
    directional = 17*np.cos(np.arctan2(v,u)-phase)
    rim = 30*np.exp(-((r-radius+.35)/.32)**2)
    inner_rim = -32*np.exp(-((h-inner-.25)/.26)**2) if label != "missing_hole" else 0
    metal = fg+grooves+brushing+directional+rim+inner_rim
    if label == "scratch":
        a=rng.uniform(0,2*np.pi)
        sx,sy=(inner+radius)/2*np.cos(a),(inner+radius)/2*np.sin(a)
        t=a+rng.uniform(.9,2.2)
        q=(u-sx)*np.cos(t)+(v-sy)*np.sin(t)
        p=-(u-sx)*np.sin(t)+(v-sy)*np.cos(t)
        length=rng.uniform(8,16); width=rng.uniform(.16,.48)
        taper=np.clip(1-(2*q/length)**4,0,1)
        metal -= rng.uniform(38,90)*np.exp(-.5*(p/width)**2)*taper
        metal += 13*np.exp(-.5*((p-width*1.6)/(.6*width))**2)*taper
    light=rng.uniform(-.8,.8,2) * (1.5 if shifted else 1)
    shadow=10*np.exp(-((r-radius-1)/1.4)**2)
    im=(bg-shadow)*(1-mask)+metal*mask+light[0]*x+light[1]*y
    im += rng.normal(0,3 if not shifted else 6,im.shape)
    return np.asarray(Image.fromarray(np.uint8(np.clip(im,0,255))).filter(ImageFilter.GaussianBlur(.35 if shifted else .18)))

def export(directory, size=256, seed=270101):
    directory=Path(directory); directory.mkdir(parents=True,exist_ok=True)
    for i,label in enumerate(LABELS):
        image=render_highres(label,np.random.default_rng(seed+i),size)
        Image.fromarray(image).save(directory/f"{label}.png")

if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",default="web/assets")
    parser.add_argument("--size",type=int,choices=(128,256,512),default=256)
    parser.add_argument("--seed",type=int,default=270101)
    args=parser.parse_args(); export(args.output,args.size,args.seed)
