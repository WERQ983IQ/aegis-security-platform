"""Original procedurally synthesised, tileable PBR maps (no third-party pixels)."""
import numpy as np, os, sys
from PIL import Image
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter
OUT=sys.argv[1]; os.makedirs(OUT,exist_ok=True); N=2048
rng=np.random.default_rng(11)
def noise(lo,hi,beta=1.,n=N,sx=1,sy=1):
    f=np.fft.fftfreq(n)*n; fx,fy=np.meshgrid(f*sx,f*sy); r=np.hypot(fx,fy); a=np.where((r>=lo)&(r<=hi),1/np.maximum(r,1)**beta,0)
    x=np.real(np.fft.ifft2(np.fft.fft2(rng.standard_normal((n,n)))*a)); return (x-x.mean())/x.std()
def voro(cnt,k=2,n=N):
    p=rng.random((cnt,2)); t=cKDTree(p,boxsize=1); g=(np.arange(n)+.5)/n; X,Y=np.meshgrid(g,g)
    d,i=t.query(np.c_[X.ravel(),Y.ravel()],k=k,workers=-1); s=np.sqrt(cnt); return (d*s).reshape(n,n,k),i.reshape(n,n,k)
def col(base,*layers):
    o=np.ones((*layers[0][0].shape,3))*np.array(base)
    for l,c in layers: o=o+l[...,None]*np.array(c)
    return o
def save(name,c=None,r=None,h=None,strength=1.,q=86):
    if c is not None: Image.fromarray((np.clip(c,0,1)*255).astype('u1')).save(f'{OUT}/{name}_color.jpg',quality=q,subsampling=0)
    if r is not None: Image.fromarray((np.clip(r,0,1)*255).astype('u1')).save(f'{OUT}/{name}_rough.jpg',quality=76)
    if h is not None:
        dx=(np.roll(h,-1,1)-np.roll(h,1,1))*strength; dy=(np.roll(h,-1,0)-np.roll(h,1,0))*strength
        n=np.stack([-dx,dy,np.ones_like(h)],-1); n/=np.linalg.norm(n,axis=-1,keepdims=True)
        Image.fromarray(((n*.5+.5)*255).astype('u1')).save(f'{OUT}/{name}_normal.jpg',quality=70,subsampling=0)
    print(name,flush=True)
g=(np.arange(N)+.5)/N; X,Y=np.meshgrid(g,g)
fine=noise(80,900,.3); mid=noise(8,120,1.); big=noise(1,10,1.2); grain=noise(200,1000,0)
# precast concrete 3 m
d,_=voro(2600,1); pin=np.clip(1-d[...,0]/.06,0,1)*(noise(3,30,.5)>.3)
save('concrete',col((.60,.595,.575),(big,(.016,.016,.016)),(mid,(.014,.014,.013)),(fine,(.012,)*3),(pin,(-.14,)*3)),.74+.03*mid+.03*fine,mid*.25+fine*.25-pin*4,.35)
# generic coated-metal micro surface 1 m (roughness + orange peel)
sm=noise(2,40,1.3); save('coat',None,.5+.045*sm+.02*fine+.05*np.clip(noise(3,60,1.,sx=1,sy=.12),0,3),noise(120,420,.2)*.3,.16)
# loose marine sand 2 m: fine grain, sparse shell grit
d,i=voro(9000); sid=rng.random(9000)[i[...,0]]; grit=np.clip((.20-d[...,0])/.06,0,1)*(sid>.93)
save('sand',col((.47,.405,.305),(big,(.003,.003,.002)),(mid,(.014,.012,.010)),(grain,(.040,.036,.030)),(grit*(sid-.94)*16,(.16,.16,.15))),.90+.03*mid,noise(4,40,1)*2.2+grain*.45+grit*2.5,.42)
# gelcoat hull laminate, 4K, 4 m tile, neutral (tinted in shader)
N0=N; n4=4096
def nz(lo,hi,b): return noise(lo,hi,b,n=n4)
a=nz(1,9,1.2);b_=nz(10,160,1.);c_=nz(200,1100,.2); wip=np.clip(noise(3,90,1.,n=n4,sx=1,sy=.10),0,3)
save('gelcoat',np.repeat((.90+.010*a+.008*b_+.004*c_)[...,None],3,2),.36+.030*a+.022*b_+.030*wip,b_*.35+c_*.08,.10,q=88)
# vertical run-off streaks + chip mask (R streak, G chips, B fine soil) 3 m
st=noise(4,300,.75,sx=1,sy=.045); chips=((noise(20,260,.75)+.55*noise(3,16,1))>2.62)*1.
Image.fromarray((np.clip(np.stack([.32+.24*st,gaussian_filter(chips,.8,mode='wrap'),.45+.2*mid+.06*fine],-1),0,1)*255).astype('u1')).save(f'{OUT}/wear_masks.jpg',quality=90,subsampling=0); print('wear')
# marine growth: algae film + barnacle spots 1.5 m
d,i=voro(5200); sid=rng.random(5200)[i[...,0]]; bar=np.clip((.30-d[...,0])/.08,0,1)*(sid>.80); pit=np.clip((.09-d[...,0])/.04,0,1)*(sid>.80)
g_=col((.105,.115,.065),(mid,(.022,.022,.012)),(fine,(.018,.018,.011))); bc=col((.46,.44,.38),(fine,(.03,)*3),(pit,(-.30,)*3))
save('growth',g_*(1-bar[...,None])+bc*bar[...,None],.86-.1*bar+.03*fine,bar*7-pit*6+mid*.9+fine*.5,.55)
Image.fromarray((np.clip(.5+.20*noise(3,60,.9)+.10*fine,0,1)*255).astype('u1')).save(f'{OUT}/growth_mask.jpg',quality=88)
# slate 2 m: cleavage bands along u
ly=noise(5,240,.8,sx=.12,sy=1); fr=noise(4,60,1.1); save('slate',col((.155,.165,.170),(ly,(.028,.029,.028)),(fr,(.016,.015,.013)),(fine,(.012,)*3),(np.clip(noise(3,20,1.)-1,0,2),(.05,.035,.015))),.70+.05*fr-.03*ly,ly*2.6+fr*1.5+fine*.5,.6)
# sediment section 10 m x 4.5 m; v is height (top of image = top of bed)
yy=1-(np.arange(N)+.5)/N; Yh=np.repeat(yy[:,None],N,1); und=noise(1,5,1.2)[N//2][None]*.008+noise(2,14,1.)[N//3][None]*.004; q=Yh+und
L=[(0,.10,(.17,.165,.155)),(.10,.26,(.27,.235,.19)),(.26,.40,(.215,.195,.17)),(.40,.64,(.33,.285,.215)),(.64,.80,(.29,.245,.185)),(.80,2,(.41,.355,.27))]
cs=np.zeros((N,N,3)); 
for lo,hi,cc_ in L: w=1/(1+np.exp(-(q-lo)/.0035))-1/(1+np.exp(-(q-hi)/.0035)); w=w if lo else 1-1/(1+np.exp(-(q-hi)/.0035)); cs+=w[...,None]*np.array(cc_)
lam=noise(12,300,.7,sx=.05,sy=1); d,i=voro(5200); sid=rng.random(5200)[i[...,0]]; peb=np.clip((.12+.30*sid*((q<.27)&(q>.09))-d[...,0]+.04*noise(10,80,.6))/.06,0,1)*(sid>np.where((q<.27)&(q>.09),.35,.93)); pc=col((.30,.28,.25),((rng.random(5200)[i[...,0]]-.5),(.20,.19,.17)),(fine,(.02,)*3))
cs+=lam[...,None]*np.array((.016,.014,.011))+mid[...,None]*np.array((.014,.012,.010))+grain[...,None]*.018; save('strata',cs*(1-peb[...,None])+pc*peb[...,None],.92-.06*peb,peb*6+lam*1.6+mid*.8+grain*.4,.55)
# anti-slip deck coating 0.8 m
save('antislip',col((.235,.245,.255),(grain,(.028,)*3),(mid,(.010,)*3),(big,(.008,)*3)),.82+.03*fine,noise(110,420,0)*1.7,.5)
# capillary water ripples 12 m tile
save('ripple',None,None,noise(5,26,1.7)*17+noise(24,140,1.45)*9+noise(120,600,1.1)*2.2,.10,q=90)
Image.open(f'{OUT}/ripple_normal.jpg').save(f'{OUT}/ripple_normal.jpg',quality=88)
# own studio HDRI: soft grey dome + overhead, side strips
from numpy import float32
W,H=2048,1024; az,el=np.meshgrid((np.arange(W)+.5)/W*360-180,90-(np.arange(H)+.5)/H*180); im=np.zeros((H,W,3),float32)
base=.34+.30*np.clip((el+10)/100,0,1)+.0; im+=base[...,None]*np.array([.97,1,1.04]); im[el<0]*=.75
def soft(a,e,wa,we,c,k):
    global im
    da=np.abs((az-a+180)%360-180); w=1/(1+np.exp((da-wa)/1.2))/(1+np.exp((np.abs(el-e)-we)/1.2)); im+=(w*k)[...,None]*np.array(c,float32)
soft(-140,42,26,16,(1,.965,.91),5.0); soft(50,34,14,24,(.90,.96,1.05),2.6); soft(150,55,30,10,(1,1,1),2.2); soft(-50,28,5,26,(1,1,1),2.4)
np.save(f'{OUT}/studio.npy',im.astype(float32)); print('done')
