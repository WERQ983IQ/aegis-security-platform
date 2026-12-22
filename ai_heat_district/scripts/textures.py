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
# brick 1.5 m tile: 6 x 20
row=np.floor(Y*20).astype(int); xx=(X*6+.5*(row%2))%6; cx=np.floor(xx).astype(int); wob=noise(20,200,.8)*.0009
fx=np.minimum(xx%1,1-xx%1)*.25+wob; fy=np.minimum((Y*20)%1,1-(Y*20)%1)*.075+wob
e=np.clip((np.minimum(fx,fy)-.005)/.0035,0,1); e=e*e*(3-2*e)
v=rng.standard_normal((20,6))[row,cx]; v2=rng.standard_normal((20,6))[row,cx]; flash=(rng.random((20,6))>.86)[row,cx]
b=col((.345,.190,.130),(v,(.045,.022,.016)),(v2,(.012,.012,.014)),(mid,(.022,.014,.011)),(fine,(.016,.011,.009)),(flash*1.,(-.10,-.045,-.025)))
m=col((.47,.45,.42),(mid,(.025,)*3),(fine,(.03,)*3)); save('brick',b*e[...,None]+m*(1-e[...,None]),.82+.05*fine-.05*e,e*5+mid*.18*e+fine*.22+v*.25*e,.55)
# precast concrete 3 m
d,_=voro(2600,1); pin=np.clip(1-d[...,0]/.06,0,1)*(noise(3,30,.5)>.3)
save('concrete',col((.60,.595,.575),(big,(.016,.016,.016)),(mid,(.014,.014,.013)),(fine,(.012,)*3),(pin,(-.14,)*3)),.74+.03*mid+.03*fine,mid*.25+fine*.25-pin*4,.35)
# render / plaster 1.5 m
save('plaster',col((.80,.765,.68),(big,(.010,)*3),(mid,(.010,)*3),(fine,(.018,)*3)),.88+.03*fine,noise(60,350,.4)*.9+grain*.2,.55)
# asphalt 2 m
d,i=voro(42000); st=rng.random(42000)[i[...,0]]; ed=np.clip((d[...,1]-d[...,0])/.25,0,1)
save('asphalt',col((.095,.096,.10),((st-.5)*ed,(.10,.10,.098)),(big,(.007,)*3),(mid,(.006,)*3)),.86-.12*st*ed+.03*mid,ed*(.6+st)*2.0+mid*.3,.55)
# crushed sub-base 1.5 m (light)
d,i=voro(9000); st=rng.random(9000)[i[...,0]]; s2=rng.random(9000)[i[...,0]]; ed=np.clip((d[...,1]-d[...,0])/.3,0,1)**.6
save('subbase',col((.17,.16,.145),(ed,(.33,.325,.30)),((st-.5)*ed,(.24,.23,.21)),((s2-.5)*ed,(.05,.01,-.03)),(fine,(.02,)*3)),.9-.1*ed,ed*(5+4*st)+fine*.4,.6)
# earth 3 m with occasional stones
d,i=voro(1500); sid=rng.random(1500)[i[...,0]]; stone=np.clip((.05+.30*(sid-.8)/.2+.05*noise(8,60,.6)-d[...,0])/.05,0,1)*(sid>.80); d2,_=voro(24000); cl=np.clip(d2[...,1]-d2[...,0],0,1)
s=col((.175,.118,.075),(mid,(.030,.021,.014)),(fine,(.022,.016,.011)),(cl,(.045,.032,.02)),(noise(1,14,1.,sx=.2,sy=1),(.016,.011,.006)))
sc=col((.27,.235,.195),((rng.random(1500)[i[...,0]]-.5),(.12,.11,.10)),(fine,(.02,)*3)); save('earth',s*(1-stone[...,None])+sc*stone[...,None],.93-.12*stone,cl*4+mid*.8+fine*.5+stone*6,.5)
# bedding sand 1.5 m
save('sand',col((.60,.49,.34),(big,(.02,.018,.014)),(mid,(.015,.013,.01)),(grain,(.045,.04,.03))),.93+.02*mid,noise(4,30,1)*3+grain*.5,.4)
# turf soil under grass 3 m
save('turf',col((.105,.135,.05),(mid,(.022,.026,.010)),(fine,(.03,.033,.014)),(big,(.014,.012,.004))),.95+0*fine,fine*2+mid,.6)
# paving 1.8 m: 3 x 6 slabs 600x300
row=np.floor(Y*6).astype(int); xx=(X*3+.5*(row%2))%3; cx=np.floor(xx).astype(int); fx=np.minimum(xx%1,1-xx%1)*.6; fy=np.minimum((Y*6)%1,1-(Y*6)%1)*.3
e=np.clip((np.minimum(fx,fy)-.0025)/.004,0,1); v=rng.standard_normal((6,3))[row,cx]
save('paving',col((.16,.155,.15),(e,(.30,.297,.285)),(v*e,(.022,.021,.02)),(fine,(.024,)*3),(mid,(.012,)*3)),.8+.04*fine,e*7+fine*.35+v*e*.5,.5)
# PUR foam .25 m
d,i=voro(26000); st=rng.random(26000)[i[...,0]]; ed=np.clip((d[...,1]-d[...,0])/.35,0,1)
save('foam',col((.66,.59,.42),(ed,(.10,.10,.08)),(st*ed,(.05,.05,.05)),(big,(.02,.02,.02))),.85+.05*ed,-ed*3.5,.5)
# generic coated-metal micro surface 1 m (roughness + orange peel)
sm=noise(2,40,1.3); save('coat',None,.5+.045*sm+.02*fine+.05*np.clip(noise(3,60,1.,sx=1,sy=.12),0,3),noise(120,420,.2)*.3,.16)
# galvanised spangle 1 m
d,i=voro(3200); st=rng.random(3200)[i[...,0]]; save('galv',col((.50,.51,.52),((st-.5),(.10,.10,.10)),(mid,(.012,)*3)),.40+.16*(st-.5)+.03*mid,fine*.1,.3)
# roof membrane 4 m w/ welded laps
lap=np.exp(-((((Y*4)%1)-.5)/.012)**2); save('membrane',col((.235,.24,.245),(big,(.014,)*3),(mid,(.012,)*3),(fine,(.010,)*3),(lap,(-.045,)*3)),.80+.04*mid,mid*.5+fine*.3+np.where((Y*4)%1>.5,1.8,0),.4)
# epoxy floor 4 m
save('epoxy',col((.47,.48,.485),(big,(.012,)*3),(mid,(.007,)*3)),.30+.045*sm+.02*fine,noise(6,40,1)*.5,.12)
# bark 1 m
bk=noise(6,220,.9,sx=.25,sy=1); save('bark',col((.21,.17,.135),(bk,(.055,.046,.036)),(fine,(.02,)*3)),.92+0*bk,bk*4,.55)
# perforation mask 72 x 62.35 mm, hex pitch 9 mm / hole 6.2 mm
n=1024; gx,gy=np.meshgrid((np.arange(n)+.5)/n*72,(np.arange(n)+.5)/n*62.354); best=np.full((n,n),99.)
for r in range(-1,10):
    for c in range(-1,10): best=np.minimum(best,np.hypot(gx-(c+.5*(r%2))*9,gy-r*7.794))
Image.fromarray((np.clip((best-3.1)/.12+.5,0,1)*255).astype('u1')).save(f'{OUT}/perforation_mask.png')
# own studio HDRI: soft grey dome + overhead, side strips
from numpy import float32
W,H=2048,1024; az,el=np.meshgrid((np.arange(W)+.5)/W*360-180,90-(np.arange(H)+.5)/H*180); im=np.zeros((H,W,3),float32)
base=.34+.30*np.clip((el+10)/100,0,1)+.0; im+=base[...,None]*np.array([.97,1,1.04]); im[el<0]*=.75
def soft(a,e,wa,we,c,k):
    global im
    da=np.abs((az-a+180)%360-180); w=1/(1+np.exp((da-wa)/1.2))/(1+np.exp((np.abs(el-e)-we)/1.2)); im+=(w*k)[...,None]*np.array(c,float32)
soft(-140,42,26,16,(1,.965,.91),5.0); soft(50,34,14,24,(.90,.96,1.05),2.6); soft(150,55,30,10,(1,1,1),2.2); soft(-50,28,5,26,(1,1,1),2.4)
np.save(f'{OUT}/studio.npy',im.astype(float32)); print('done')
