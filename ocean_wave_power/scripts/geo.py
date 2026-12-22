"""OWP-01 geometry helpers on top of lib.MB: sector solids of revolution with cavity, auto split normals, organic solids."""
import bpy, math, numpy as np
from lib import *
from scipy.sparse import coo_matrix
from scipy.interpolate import CubicSpline

class P:
    """mesh builder with named material slots"""
    def __init__(s): s.mb=MB(); s.m=[]
    def __call__(s,n):
        if n not in s.m: s.m.append(n)
        return s.m.index(n)
    def done(s,name): return s.mb.mesh(name,s.m)

def autoN(V,F,deg=32):
    """corner normals: area-weighted average of neighbouring faces within deg"""
    V=np.asarray(V,float);F=np.asarray(F); k=F.shape[1]; a=V[F]
    fn=np.cross(a[:,2]-a[:,0],a[:,3]-a[:,1]) if k==4 else np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0])
    un=unit(fn); nf=len(F); c=F.ravel(); f=np.repeat(np.arange(nf),k); A=coo_matrix((np.ones(len(c)),(np.arange(len(c)),c)),shape=(len(c),len(V))).tocsr(); G=(A@A.T).tocoo()
    ok=(un[f[G.row]]*un[f[G.col]]).sum(1)>math.cos(math.radians(deg)); r,q=G.row[ok],f[G.col[ok]]
    N=np.stack([np.bincount(r,weights=fn[q,i],minlength=len(c)) for i in range(3)],1); return unit(N).reshape(nf,k,3)

def pnormal(L,closed=True):
    """outward mitre normals of a CCW (r,z) loop, scaled so that offsets keep true thickness"""
    d=np.roll(L,-1,0)-L; e=unit(np.c_[d[:,1],-d[:,0]]); a=np.roll(e,1,0); s=a+e; return s/np.maximum((s*e).sum(1,keepdims=True),.35)

def inset(L,d,pairs,bev=.012):
    """offset a CCW loop inwards by d; bevelled corners (index pairs) are rebuilt from the sharp corner so short edges never invert"""
    L=np.asarray(L,float); m=len(L); S=L.copy()
    for i,j in pairs:
        a,b=L[i-1],L[i];c,e=L[(j+1)%m],L[j]; M=np.array([b-a,-(e-c)]).T; t=np.linalg.solve(M,c-a); S[i]=S[j]=a+(b-a)*t[0]
    drop=[j for _,j in pairs]; keep=[k for k in range(m) if k not in drop]; Sh=S[keep]; In=Sh-pnormal(Sh)*d; out=np.empty_like(L); out[keep]=In
    for i,j in pairs: q=out[i].copy(); p0=out[i-1]; k=(j+1)%m; out[j]=q+unit(out[k]-q)*bev; out[i]=q+unit(p0-q)*bev
    return out

def revsec(p,O,I=None,t0=0,t1=360,n=144,mo=0,mi=0,mc=(0,),seams=(),sd=.005,sw=.0045,smask=None,Rref=None,xf=None,deg=32,base=None):
    """solid of revolution over [t0,t1] deg. O: outer CCW (r,z) loop, I: matching cavity loop (hollow) or None. mc: section materials outer->inner"""
    O=np.asarray(O,float); m=len(O); full=abs(t1-t0-360)<1e-6; k=max(2,int(round(n*(t1-t0)/360)))
    th=[(t,0.) for t in np.linspace(t0,t1,k+1)[:-1 if full else None]]; RM=O[:,0].max(); w=math.degrees(sw/RM)
    for s in seams:
        if not(t0+1<s<t1-1): continue
        th=[q for q in th if abs(q[0]-s)>2.2*w]+[(s-w,0),(s-.6*w,1),(s+.6*w,1),(s+w,0)]
    th=np.array(sorted(th)); a=np.radians(th[:,0]); g=th[:,1]; j=len(a); nrm=unit(pnormal(O)); sm=np.ones(m) if smask is None else np.asarray(smask,float)
    def surf(L,dis,mat,rev):
        R=L[None]-dis*(g[:,None]*sm[None])[...,None]*nrm[None]; V=np.stack([R[...,0]*np.cos(a)[:,None],R[...,0]*np.sin(a)[:,None],R[...,1]],-1).reshape(-1,3)
        J,K=np.meshgrid(np.arange(j if full else j-1),np.arange(m),indexing='ij'); J=J.ravel();K=K.ravel(); J2=(J+1)%j;K2=(K+1)%m
        Q=np.stack([J*m+K,J2*m+K,J2*m+K2,J*m+K2],1); 
        if rev: Q=Q[:,::-1]
        cum=np.r_[0,np.cumsum(np.linalg.norm(np.roll(L,-1,0)-L,axis=1))]; rr=np.broadcast_to(np.asarray(Rref if Rref is not None else np.maximum(L[:,0],np.roll(L[:,0],-1)),float),(m,)); at=np.r_[a,a[0]+2*math.pi]
        u0,u1=at[J]*rr[K],at[J+1]*rr[K]; U=np.stack([np.c_[u0,cum[K]],np.c_[u1,cum[K]],np.c_[u1,cum[K+1]],np.c_[u0,cum[K+1]]],1); U=U[:,::-1] if rev else U
        mm=np.broadcast_to(np.asarray(mat),(m,))[K]; return V,Q,autoN(V,Q,deg),U,mm
    X=xf; Vo,Qo,No,Uo,Mo=surf(O,sd,mo,False)
    if I is None:
        if full: p.mb.add(Vo,Qo,No,Uo,mat=Mo,xf=X); return
        T=np.array(tessellate_polygon([[Vector((*q,0)) for q in O]])); e=np.array([[0,math.sin(a[0]),-math.cos(a[0])],[0,-math.sin(a[-1]),math.cos(a[-1])]])
        nn=[(math.sin(a[0]),-math.cos(a[0]),0),(-math.sin(a[-1]),math.cos(a[-1]),0)]
        TT=np.vstack([T,T+(j-1)*m]); TN=np.repeat(np.array(nn)[:,None],3,1)[np.repeat([0,1],len(T))]; TU=np.vstack([O[T],O[T]])
        # section and skin faces share vertices, so the solid is welded
        p.mb.add(Vo,Qo,No,Uo,TT,TN,TU,mat=0,xf=X); p.mb.QM[-1]=Mo; p.mb.TM[-1]=np.full(len(TT),mc[0]); return
    I=np.asarray(I,float); Vi,Qi,Ni,Ui,Mi=surf(I,0,mi,True); assert not full
    fr=[.10,.90] if len(mc)==3 else []; V=[Vo,Vi];nv=len(Vo)*2; Q=[Qo,Qi+len(Vo)];N=[No,Ni];U=[Uo,Ui];M=[Mo,Mi]
    for e,jj in((-1,0),(1,j-1)):
        A=a[jj]; en=np.array([-math.sin(A),math.cos(A),0])*e; ring=[jj*m+np.arange(m)]; pr=[O]
        for f in fr: L=(O if base is None else base)*(1-f)+I*f; V.append(np.c_[L[:,0]*math.cos(A),L[:,0]*math.sin(A),L[:,1]]); ring.append(nv+np.arange(m)); nv+=m; pr.append(L)
        ring.append(len(Vo)+jj*m+np.arange(m)); pr.append(I); K=np.arange(m);K2=(K+1)%m
        for c in range(len(ring)-1): Q.append(np.stack([ring[c][K],ring[c][K2],ring[c+1][K2],ring[c+1][K]],1)); N.append(np.broadcast_to(en,(m,4,3)).copy()); U.append(np.stack([pr[c][K],pr[c][K2],pr[c+1][K2],pr[c+1][K]],1)); M.append(np.full(m,mc[c]))
    c=np.concatenate; p.mb.add(c(V),c(Q),c(N),c(U),mat=c(M),xf=X)

def ribloop(p,O,I,t,ang,mat):
    """flat plate frame between two matching (r,z) loops, thickness t, standing in the radial plane at ang"""
    m=len(O); X=RO('z',ang); V=np.vstack([np.c_[L[:,0],np.full(m,y),L[:,1]] for y in(-t/2,t/2) for L in(O,I)]); K=np.arange(m);K2=(K+1)%m
    Q=[];N=[];nO=unit(pnormal(O));nI=-unit(pnormal(I)); z=np.zeros((m,1))
    for a,b,n in((0,1,(0,-1,0)),(2,3,(0,1,0))): Q.append(np.stack([a*m+K,a*m+K2,b*m+K2,b*m+K],1));N.append(np.broadcast_to(np.array(n,float),(m,4,3)).copy())
    for a,b,nn in((0,2,nO),(1,3,nI)):
        q=np.c_[nn[:,:1],z,nn[:,1:]]; Q.append(np.stack([a*m+K,a*m+K2,b*m+K2,b*m+K],1)); N.append(np.stack([q[K],q[K2],q[K2],q[K]],1))
    Q=np.concatenate(Q);N=np.concatenate(N); p.mb.add(V,Q,N,MB.buv(V[Q],N),mat=mat,xf=X)

def spline(pts,n,ends=None):
    q=np.asarray(pts,float); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]
    bc='natural' if ends is None else ((1,np.array(ends[0],float)),(1,np.array(ends[1],float))); c=CubicSpline(s,q,bc_type=bc); return c,s
def resample(q,step):
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; t=np.linspace(0,s[-1],max(3,int(s[-1]/step)+1)); return np.stack([np.interp(t,s,q[:,i]) for i in range(3)],1)
def frame(a,b,up=(0,0,1)):
    """matrix: x axis from a to b, origin at a"""
    a=np.array(a,float);x=unit(np.array(b,float)-a); y=np.cross(up,x); y=unit(y) if np.linalg.norm(y)>1e-3 else np.array([0,1.,0]); m=np.eye(4); m[:3,0]=x;m[:3,1]=y;m[:3,2]=np.cross(x,y);m[:3,3]=a; return m
def beam(p,a,b,w,h,mat,bev=.012,up=(0,0,1)):
    L=np.linalg.norm(np.array(b,float)-np.array(a,float)); p.mb.bx(0,L,-w/2,w/2,-h/2,h/2,bev,mat,frame(a,b,up))

def cubesphere(n):
    g=np.tan(np.linspace(-1,1,n+1)*math.pi/4); key={};V=[];Q=[]
    def vid(q):
        k=tuple(np.round(q,6))
        if k not in key: key[k]=len(V);V.append(q)
        return key[k]
    for ax in range(3):
        for s in(-1,1):
            G=np.empty((n+1,n+1),int)
            for i in range(n+1):
                for j in range(n+1): q=np.zeros(3);q[ax]=s;q[(ax+1)%3]=g[i]*s;q[(ax+2)%3]=g[j];G[i,j]=vid(q)
            for i in range(n):
                for j in range(n): Q.append((G[i,j],G[i+1,j],G[i+1,j+1],G[i,j+1]))
    return unit(np.array(V,float)),np.array(Q)
_CS={}
def cs(n):
    if n not in _CS: _CS[n]=cubesphere(n)
    return _CS[n]
def rock(p,rng,size,mat,n=30):
    """bedded slate outcrop: planar joints + ledges along a dipping bedding plane"""
    D,Q=cs(n); r=np.full(len(D),1.)
    for _ in range(13):
        q=unit(rng.normal(size=3)); d=rng.uniform(.62,.95); c=D@q; r=np.minimum(r,np.where(c>.05,d/np.maximum(c,.05),9))
    V=D*r[:,None]*np.array(size); b=unit(np.array([rng.uniform(-.38,.38),rng.uniform(-.38,.38),1])); h=V@b; pr=V-np.outer(h,b)
    ed=np.cumsum(rng.uniform(.05,.17,60))-3; k=np.searchsorted(ed,h); of_=rng.uniform(.80,1.04,64); wd=1.3*max(size)*1.5/n; lo=ed[np.clip(k-1,0,59)]; q=np.clip((h-lo)/wd,0,1); q=q*q*(3-2*q); off=of_[np.maximum(k-1,0)]*(1-q)+of_[k]*q; w=np.zeros(len(V))
    for i in range(7): q=rng.normal(size=3)*rng.uniform(1.5,7); w+=np.sin(V@q+rng.uniform(0,6))*.011
    V=pr*(off*(1+w))[:,None]+np.outer(h+w*.25,b); N=autoN(V,Q,30)
    p.mb.add(V,Q,N,MB.buv(V[Q],N,rng.random(2)*3),mat=mat); return V
def pebble(p,rng,c,s,mat,n=2):
    D,Q=cs(n); r=1+.16*np.sin(D@rng.normal(size=3)*2.2+rng.uniform(0,6)); R=np.array(Matrix.Rotation(rng.uniform(0,6.28),3,'Z')); V=D*r[:,None]*np.array([1,rng.uniform(.6,.95),rng.uniform(.4,.7)])*s@R.T+c
    N=autoN(V,Q,80); p.mb.add(V,Q,N,MB.buv(V[Q],N,rng.random(2)*3),mat=mat)
