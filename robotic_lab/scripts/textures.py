"""Original procedurally synthesised tileable PBR maps + own studio light dome (no third-party pixels)."""
import numpy as np, os, sys
from PIL import Image
OUT=sys.argv[1]; os.makedirs(OUT,exist_ok=True); N=2048; rng=np.random.default_rng(5)
def noise(lo,hi,beta=1.,sx=1,sy=1,n=N):
    f=np.fft.fftfreq(n)*n; fx,fy=np.meshgrid(f*sx,f*sy); r=np.hypot(fx,fy); a=np.where((r>=lo)&(r<=hi),1/np.maximum(r,1)**beta,0); x=np.real(np.fft.ifft2(np.fft.fft2(rng.standard_normal((n,n)))*a)); return (x-x.mean())/x.std()
def save(name,c=None,r=None,h=None,k=1.):
    if c is not None: Image.fromarray((np.clip(c,0,1)*255).astype('u1')).convert('RGB').save(f'{OUT}/{name}_color.jpg',quality=88)
    if r is not None: Image.fromarray((np.clip(r,0,1)*255).astype('u1')).save(f'{OUT}/{name}_rough.jpg',quality=86)
    if h is not None:
        dx=(np.roll(h,-1,1)-np.roll(h,1,1))*k; dy=(np.roll(h,-1,0)-np.roll(h,1,0))*k; n=np.stack([-dx,dy,np.ones_like(h)],-1); n/=np.linalg.norm(n,axis=-1,keepdims=True); Image.fromarray(((n*.5+.5)*255).astype('u1')).save(f'{OUT}/{name}_normal.jpg',quality=86,subsampling=0)
    print(name,flush=True)
soft=noise(2,30,1.2); fine=noise(60,900,.2)
save('powder',None,.5+.05*soft+.05*fine,noise(150,520,.1),.10)                                   # powder coat orange peel, 0.5 m tile
br=noise(30,1000,.15,sx=90,sy=1); br2=noise(8,300,.4,sx=30,sy=1)
save('brushed',.955+.012*br+.008*br2,.5+.09*br+.05*br2,br*.7+br2*.3,.055)            # satin grain along U, 0.5 m tile
sp=noise(90,700,.2); save('epoxy',.965+.008*noise(1,8,1.2)+.010*noise(20,200,.6)+.010*np.clip(sp-1.6,0,2),.5+.07*noise(2,40,1.1)+.03*fine,noise(3,40,1.3)+.05*fine,.05)  # self-levelling floor, 3 m tile
save('grain',None,.5+.06*soft+.06*fine,noise(120,700,.0),.22)                                       # rubber / polymer, 0.25 m tile
# neutral studio dome: soft gradient + rectangular soft boxes with feathered edges
H,W=512,1024; v=(np.arange(H)+.5)/H*np.pi; u=(np.arange(W)+.5)/W*360-180; U,V=np.meshgrid(u,90-np.degrees(v)); a=(.72+.12*np.clip(V/90,-.6,1))[...,None]*np.array([.94,.985,1.03])
def soft_(u0,w,v0,h,e,c=(1,1,1),f=5):
    d=(U-u0+180)%360-180; m=1/(1+np.exp((abs(d)-w/2)/f*4))/(1+np.exp((abs(V-v0)-h/2)/f*4)); a[:]+=m[...,None]*e*np.array(c)
soft_(-50,46,42,34,6.5); soft_(75,30,30,46,4.,(.93,.97,1)); soft_(170,60,35,20,3.); soft_(0,360,88,18,3.5)
np.save(f'{OUT}/dome.npy',a.astype('f4')); print('dome')
