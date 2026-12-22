"""RCT-05 shape tools on top of lib.MB: rounded-profile lofts with true filleted edges, always closed and outward."""
import math, numpy as np
from lib import *
from scipy.sparse import coo_matrix

class P:
    """mesh builder with named material slots"""
    def __init__(s): s.mb=MB(); s.m=[]
    def __call__(s,n):
        if n not in s.m: s.m.append(n)
        return s.m.index(n)
    def done(s,name): return s.mb.mesh(name,s.m)

def autoN(V,F,deg=40):
    """corner normals: area-weighted average of neighbouring faces within deg"""
    a=V[F]; fn=np.cross(a[:,2]-a[:,0],a[:,3]-a[:,1]); un=unit(fn); nf=len(F); c=F.ravel(); f=np.repeat(np.arange(nf),4)
    A=coo_matrix((np.ones(len(c)),(np.arange(len(c)),c)),shape=(len(c),len(V))).tocsr(); G=(A@A.T).tocoo(); ok=(un[f[G.row]]*un[f[G.col]]).sum(1)>math.cos(math.radians(deg)); r,q=G.row[ok],f[G.col[ok]]
    return unit(np.stack([np.bincount(r,weights=fn[q,i],minlength=len(c)) for i in range(3)],1)).reshape(nf,4,3)

def rpoly(pts,r,d=0.,n=5):
    """CCW polygon offset inwards by d, corners rounded (radius tracks the offset): constant point count"""
    L=np.asarray(pts,float); m=len(L); r=np.broadcast_to(np.asarray(r,float),(m,)); e=unit(np.roll(L,-1,0)-L); no=np.c_[e[:,1],-e[:,0]]; lim=max(.0002,.49*(np.ptp(L,axis=0).min()-2*d)); out=[]
    for i in range(m):
        a,b=no[i-1],no[i]; s=(a+b)/(1+a@b); c=L[i]-s*d; cr=e[i-1][0]*e[i][1]-e[i-1][1]*e[i][0]
        if abs(cr)<1e-6: out+= [c+e[i]*t for t in np.linspace(-.001,.001,n+1)]; continue
        R=min(max(r[i]-d,.0015),lim) if cr>0 else r[i]+d; ang=math.acos(np.clip(a@b,-1,1)); o=c-s*R*(1 if cr>0 else -1)
        for k in range(n+1): t=k/n; q=(math.sin((1-t)*ang)*a+math.sin(t*ang)*b)/math.sin(ang); out.append(o+q*R*(1 if cr>0 else -1))
    return np.array(out)
def rect(x0,x1,z0,z1): return [(x0,z0),(x1,z0),(x1,z1),(x0,z1)]

def loft(p,rows,mat,ring=False,xf=None,deg=40,cap=None):
    """skin equal-length loops; planar end caps. mat: slot or per-row list"""
    A=np.asarray(rows,float); k,m=A.shape[:2]; V=A.reshape(-1,3); nr=k if ring else k-1
    I,J=np.meshgrid(np.arange(nr),np.arange(m),indexing='ij'); I=I.ravel();J=J.ravel();I2=(I+1)%k;J2=(J+1)%m
    Q=np.stack([I*m+J,I*m+J2,I2*m+J2,I2*m+J],1); T=None
    if not ring:
        T=[]
        for e in(0,k-1):
            L=A[e]; c=L.mean(0); n=sum(np.cross(L[i]-c,L[(i+1)%m]-c) for i in range(m)); n=n/np.linalg.norm(n); u=unit(L[m//3]-L[0]); w=np.cross(n,u)
            t=np.array(tessellate_polygon([[Vector((float((q-c)@u),float((q-c)@w),0)) for q in L]])); g=np.cross(L[t[:,1]]-L[t[:,0]],L[t[:,2]]-L[t[:,0]])@n; t[g<0]=t[g<0][:,::-1]
            T.append((t if e else t[:,::-1])+e*m)
        T=np.concatenate(T)
    C=V.mean(0); q=V[Q]-C; vol=np.einsum('ij,ij->',q[:,0],np.cross(q[:,1],q[:,2]))+np.einsum('ij,ij->',q[:,0],np.cross(q[:,2],q[:,3]))
    if T is not None: t_=V[T]-C; vol+=np.einsum('ij,ij->',t_[:,0],np.cross(t_[:,1],t_[:,2]))
    if vol<0: Q=Q[:,::-1]; T=None if T is None else T[:,::-1]
    ex=np.ptp(V,axis=0); sw=(lambda u:u[...,::-1]) if ex[2]>1.8*max(ex[0],ex[1]) else (lambda u:u)      # grain follows long upright members
    N=autoN(V,Q,deg); mm=np.asarray(mat)[I] if not np.isscalar(mat) else mat; kw={}
    if T is not None:
        g=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); TN=np.repeat(unit(g)[:,None],3,1); kw=dict(T=T,TN=TN,TU=sw(MB.buv(V[T],TN)))
    p.mb.add(V,Q,N,sw(MB.buv(V[Q],N)),mat=mm,xf=xf,**kw)
    if T is not None: p.mb.TM[-1]=np.full(len(T),(mat if np.isscalar(mat) else mat[0]) if cap is None else cap)

def yl(L,y): return np.c_[L[:,0],np.full(len(L),y),L[:,1]]
def pslab(p,pts,r,y0,y1,b,mat,xf=None,n=5,K=3,emat=None,grooves=(),flat=None):
    """plate: xz polygon (CCW) extruded y0..y1, fillet b on both faces; grooves: (y,width,depth) shadow lines round the edge"""
    if isinstance(pts,tuple) and callable(pts[0]): off=pts[0]
    else: off=lambda d: rpoly(pts,r,d,n)
    q=off(0); ext=np.ptp(q,axis=0).min(); b=min(b,(y1-y0)*.45,ext*.2); f=min(flat or min(.012,b*4),ext*.15); th=[math.pi/2*k/K for k in range(K+1)]
    R=[yl(off(b+f),y0)]+[yl(off(b*(1-math.sin(t))),y0+b*(1-math.cos(t))) for t in th]
    for g,w,d in grooves: R+=[yl(off(0),g-w/2),yl(off(d),g-w/2+.0002),yl(off(d),g+w/2-.0002),yl(off(0),g+w/2)]
    R+=[yl(off(b*(1-math.sin(t))),y1-b*(1-math.cos(t))) for t in th[::-1]]+[yl(off(b+f),y1)]
    m=mat if emat is None else [mat]+[emat]*(len(R)-3)+[mat]; loft(p,R,m,xf=xf)
def slab(p,x0,x1,y0,y1,z0,z1,r,b,mat,**k): pslab(p,rect(x0,x1,z0,z1),np.minimum(r,.49*min(x1-x0,z1-z0)),y0,y1,b,mat,**k)
def window(p,o,ro,i,ri,y0,y1,b,mat,xf=None,n=5,K=3,rev=None):
    """plate with a rounded opening. o,i: (x0,x1,z0,z1)"""
    b=min(b,(y1-y0)*.45); O=lambda d:rpoly(rect(*o),ro,d,n); I=lambda d:rpoly(rect(*i),ri,-d,n); th=[math.pi/2*k/K for k in range(K+1)]
    R=[yl(O(b*(1-math.sin(t))),y0+b*(1-math.cos(t))) for t in th]+[yl(O(b*(1-math.sin(t))),y1-b*(1-math.cos(t))) for t in th[::-1]]
    R+=[yl(I(b*(1-math.sin(t))),y1-b*(1-math.cos(t))) for t in th]+[yl(I(b*(1-math.sin(t))),y0+b*(1-math.cos(t))) for t in th[::-1]]
    loft(p,R,mat,ring=True,xf=xf)
def pane(p,x0,x1,z0,z1,y,t,r,xf=None): slab(p,x0,x1,y-t/2,y+t/2,z0,z1,r,.0012,p('M_Glass_Clear'),xf=xf,K=1,emat=p('M_Glass_Edge'))
def screw(p,at,ax,r=.0045,mat='M_Steel_Polished',xf=None):
    """button-head socket screw sunk 0.3 mm into its seat"""
    p.mb.lathe([(0,-.0003),(r,-.0003),(r,r*.22),(r*.80,r*.52),(r*.52,r*.60),(r*.46,r*.12),(0,r*.12)],16,at,ax,p(mat),xf=xf)
def capsule(c0,r0,c1,r1,n=40):
    """offsettable convex outline of two circles in xz"""
    c0,c1=np.array(c0,float),np.array(c1,float); d=c1-c0; L=np.linalg.norm(d); a=math.atan2(d[1],d[0]); g=math.acos((r0-r1)/L)
    t1=np.linspace(a-g,a+g,n+1); t0=np.linspace(a+g,a+2*math.pi-g,n+1)
    def off(q): return np.vstack([c1+(r1-q)*np.c_[np.cos(t1),np.sin(t1)],c0+(r0-q)*np.c_[np.cos(t0),np.sin(t0)]])
    return (off,)
def foot(p,x,y,h,r=.022,xf=None):
    """levelling foot: rubber pad, steel stem, lock nut; pad on z=0, stem top at h"""
    p.mb.lathe([(0,0),(r,0),(r,.006),(r*.92,.009),(0,.009)],28,(x,y,0),mat=p('M_Rubber'),xf=xf); p.mb.lathe([(0,.0088),(r*.86,.0088),(r*.80,.014),(r*.35,.019),(.0055,.021),(.0055,h+.004),(0,h+.004)],24,(x,y,0),mat=p('M_Steel_Satin'),xf=xf); p.mb.cyl(.011,.007,(x,y,h-.0075),b=.001,seg=6,mat=p('M_Steel_Satin'),flat=True,xf=xf)
def pull(p,x,z0,z1,y,w=.018,d=.028,mat='M_Anthracite',xf=None):
    """vertical bar pull standing off the face y (towards -y)"""
    slab(p,x-w/2,x+w/2,y-d-.010,y-d,z0,z1,.006,.003,p(mat),xf=xf)
    for z in(z0+.045,z1-.045): p.mb.cyl(.006,d+.001,(x,y+.0005,z),'-y',.0005,20,p(mat),xf)
def perf(p,x0,z0,nx,nz,pitch,r,y0,y1,mat):
    """perforated sheet with real round holes, one welded mesh"""
    a=np.radians(15+30*np.arange(12)); q=np.stack([np.cos(a),np.sin(a)],1); sq=q/np.abs(q).max(1,keepdims=True)*pitch/2; ho=q*r; key={};V=[];Q=[];N=[]
    def v(x,y,z):
        k=(round(x,6),y,round(z,6))
        if k not in key: key[k]=len(V); V.append((x,y,z))
        return key[k]
    for i in range(nx):
        for j in range(nz):
            c=np.array([x0+(i+.5)*pitch,z0+(j+.5)*pitch]); A,B=c+sq,c+ho; f=[v(x,y0,z) for x,z in A];g=[v(x,y0,z) for x,z in B];F=[v(x,y1,z) for x,z in A];G=[v(x,y1,z) for x,z in B]
            for k in range(12):
                l=(k+1)%12; Q+=[(f[k],f[l],g[l],g[k]),(F[k],F[l],G[l],G[k]),(g[k],g[l],G[l],G[k])]; n0,n1=(-q[k][0],0,-q[k][1]),(-q[l][0],0,-q[l][1]); N+=[[(0,-1,0)]*4,[(0,1,0)]*4,[n0,n1,n1,n0]]
                for t,ed,n in((1,0,(-1,0,0)),(1,nx-1,(1,0,0)),(0,0,(0,0,-1)),(0,nz-1,(0,0,1))):
                    if (i if t else j)==ed:
                        s=(0 if t else 1); m=n[0]+n[2]
                        if abs(sq[k][s]-m*pitch/2)<1e-9 and abs(sq[l][s]-m*pitch/2)<1e-9: Q.append((f[k],f[l],F[l],F[k])); N.append([n]*4)
    V=np.array(V);Q=np.array(Q);N=np.array(N,float); p.mb.add(V,Q,N,MB.buv(V[Q],N),mat=mat)
