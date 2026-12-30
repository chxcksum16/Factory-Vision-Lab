"""Interpretable features designed around washer geometry and surface texture."""
import numpy as np
from scipy.ndimage import gaussian_filter, binary_fill_holes, label as components

def raw_features(images):
    x=np.asarray(images,dtype=np.float32)
    if x.ndim!=3 or x.shape[1:]!=(64,64):
        raise ValueError("expected [N, 64, 64] grayscale images")
    return x[:,::2,::2].reshape(len(x),-1)/255

def geometry_one(image):
    im=np.asarray(image,dtype=float)
    if im.shape!=(64,64) or not np.isfinite(im).all():
        raise ValueError("expected finite 64x64 grayscale image")
    smooth=gaussian_filter(im,1)
    lo,hi=np.percentile(smooth,[20,85])
    mask=smooth>(lo+hi)/2
    # Keep largest connected bright region; holes are inside the outer silhouette.
    cc,n=components(mask)
    counts=np.bincount(cc.ravel()); counts[0]=0
    if n==0 or counts.max()<20:
        return np.zeros(21,dtype=float)
    metal=cc==counts.argmax()
    filled=binary_fill_holes(metal)
    yy,xx=np.indices(im.shape)
    cy,cx=yy[filled].mean(),xx[filled].mean()
    area=filled.sum()
    radius=np.sqrt(area/np.pi)
    interior=(np.hypot(xx-cx, yy-cy)<radius*.82)&filled
    hole=filled&~metal
    nh=hole.sum()
    off=np.hypot(xx[hole].mean()-cx,yy[hole].mean()-cy)/radius if nh else 0.
    # Dark residuals in the metal identify local texture disruptions, including scratches.
    res=gaussian_filter(im,2.6)-gaussian_filter(im,.65)
    usable=metal&interior
    rv=res[usable]
    if rv.size==0: rv=np.array([0.])
    # Normalize against estimated foreground/background contrast.
    contrast=max(float(hi-lo),1)
    rv=rv/contrast
    grad=np.hypot(*np.gradient(gaussian_filter(im,.65)))[usable]/contrast
    if grad.size==0: grad=np.array([0.])
    # Ring residuals away from the expected hole and the outer contour.
    dist=np.hypot(xx-cx,yy-cy)/radius
    ring=(dist>.50)&(dist<.80)&metal
    rr=(res[ring]/contrast) if ring.any() else np.array([0.])
    return np.array([nh/area,off,area/4096,metal.sum()/area,
        np.percentile(rv,90),np.percentile(rv,95),np.percentile(rv,99),rv.max(),rv.std(),
        (rv>.08).mean(),(rv>.14).mean(),(rv>.20).mean(),
        np.percentile(grad,90),np.percentile(grad,98),grad.max(),grad.mean(),
        np.percentile(rr,90),np.percentile(rr,99),rr.max(),(rr>.1).mean(),rr.std()])

def geometry_features(images):
    return np.stack([geometry_one(im) for im in images])

def corrected_geometry_features(images):
    """Remove an estimated background illumination plane before feature extraction.

    A three-pixel border is expected to be background in this fixture. Robust
    least squares limits the influence of image noise and part near the border.
    """
    y,x=np.indices((64,64))
    design=np.stack([np.ones_like(x),x-31.5,y-31.5],axis=-1)
    border=(x<3)|(x>60)|(y<3)|(y>60)
    def corrected(im):
        a=np.asarray(im,dtype=float)
        X=design[border]; z=a[border]
        params=np.linalg.lstsq(X,z,rcond=None)[0]
        residual=z-X@params
        keep=np.abs(residual-np.median(residual))<max(3,3*1.4826*np.median(np.abs(residual-np.median(residual))))
        if keep.sum()>20: params=np.linalg.lstsq(X[keep],z[keep],rcond=None)[0]
        plane=design@params
        normalized=a-plane+params[0]
        return np.concatenate([geometry_one(a),geometry_one(normalized)])
    return np.stack([corrected(im) for im in images])
