"""Geometry kernel: welded, chamfered primitives with explicit loop normals and metric UVs."""
import bpy, math, numpy as np
from mathutils import Matrix, Vector
from mathutils.geometry import tessellate_polygon

def TR(x=0,y=0,z=0): m=np.eye(4); m[:3,3]=(x,y,z); return m
def RO(ax,deg):
    return np.array(Matrix.Rotation(math.radians(deg),4,ax.upper()))
AX={'z':np.eye(4),'x':RO('y',90),'y':RO('x',-90),'-x':RO('y',-90),'-y':RO('x',90),'-z':RO('x',180)}
def unit(a):
    n=np.linalg.norm(a,axis=-1,keepdims=True); return a/np.where(n<1e-12,1,n)

def _cbox_topo():
    # vertex id = face*4+k, face=(axis,sign)
    P=[];N=[]
    for a in range(3):
        b,c=(a+1)%3,(a+2)%3
        for s in (-1,1):
            for sb,sc in((-1,-1),(1,-1),(1,1),(-1,1)):
                v=[0,0,0]; v[a]=(s,0); v[b]=(sb,1); v[c]=(sc,1); P.append(v)
                n=[0,0,0]; n[a]=s; N.append(n)
    def vid(a,s,signs):
        for i in range(24):
            if i//8==a and P[i][a][0]==s and all(P[i][k][0]==signs[k] for k in range(3)): return i
    Q=[[f*4+k for k in range(4)] for f in range(6)]; T=[]
    for a in range(3):          # edges parallel to a
        b,c=(a+1)%3,(a+2)%3
        for sb in(-1,1):
            for sc in(-1,1):
                def sg(sa): q=[0,0,0];q[a]=sa;q[b]=sb;q[c]=sc;return q
                Q.append([vid(b,sb,sg(-1)),vid(b,sb,sg(1)),vid(c,sc,sg(1)),vid(c,sc,sg(-1))])
    for sx in(-1,1):
        for sy in(-1,1):
            for sz in(-1,1):
                T.append([vid(0,sx,(sx,sy,sz)),vid(1,sy,(sx,sy,sz)),vid(2,sz,(sx,sy,sz))])
    S=np.array([[p[0] for p in v] for v in P],float); I=np.array([[p[1] for p in v] for v in P],float)
    return S,I,np.array(N,float),np.array(Q),np.array(T)
_CB=_cbox_topo()

class MB:
    def __init__(s): s.V=[];s.Q=[];s.T=[];s.QN=[];s.TN=[];s.QU=[];s.TU=[];s.QM=[];s.TM=[];s.n=0;s.xf=np.eye(4);s.rng=np.random.default_rng(3)
    def add(s,V,Q=None,QN=None,QU=None,T=None,TN=None,TU=None,mat=0,xf=None):
        X=s.xf if xf is None else s.xf@xf
        V=np.asarray(V,float); W=V@X[:3,:3].T+X[:3,3]
        for F,N,U,LF,LN,LU,LM in((Q,QN,QU,s.Q,s.QN,s.QU,s.QM),(T,TN,TU,s.T,s.TN,s.TU,s.TM)):
            if F is None or len(F)==0: continue
            F=np.asarray(F,int); N=unit(np.asarray(N,float)@np.linalg.inv(X[:3,:3])); U=np.asarray(U,float)
            P=W[F]; g=np.cross(P[:,2]-P[:,0],(P[:,3] if F.shape[1]==4 else P[:,1])-P[:,1 if F.shape[1]==4 else 0])
            if F.shape[1]==3: g=-g
            flip=(g*N.mean(1)).sum(1)<0
            F=F.copy();N=N.copy();U=U.copy()
            F[flip]=F[flip][:,::-1];N[flip]=N[flip][:,::-1];U[flip]=U[flip][:,::-1]
            LF.append(F+s.n);LN.append(N);LU.append(U)
            LM.append(np.full(len(F),mat) if np.isscalar(mat) else np.asarray(mat))
        s.V.append(W); s.n+=len(W)
    @staticmethod
    def buv(P,N,off=(0,0)):
        """box projection, metres. P,N: (F,k,3)"""
        a=np.abs(N.mean(1)).argmax(1); U=np.empty(P.shape[:2]+(2,))
        for ax,(i,j) in enumerate(((1,2),(0,2),(0,1))):
            m=a==ax; U[m]=P[m][:,:,(i,j)]
        return U+np.asarray(off)
    def box(s,size,at=(0,0,0),b=.004,mat=0,xf=None,uvr=False):
        """chamfered box; at = centre"""
        S,I,N,Q,T=_CB; h=np.asarray(size,float)/2; b=min(b,h.min()*.45)
        V=S*(h-I*b); off=s.rng.random(2)*7 if uvr else (0,0); C=np.asarray(at,float)
        QN=N[Q];TN=N[T]
        s.add(V+C,Q,QN,s.buv((V+C)[Q],QN,off),T,TN,s.buv((V+C)[T],TN,off),mat,xf)
    def bx(s,x0,x1,y0,y1,z0,z1,b=.004,mat=0,xf=None,uvr=False):
        s.box((x1-x0,y1-y0,z1-z0),((x0+x1)/2,(y0+y1)/2,(z0+z1)/2),b,mat,xf,uvr)
    def lathe(s,prof,seg=32,at=(0,0,0),ax='z',mat=0,closed=False,flat=False,xf=None,phase=0):
        """revolve (r,h) profile; bottom axis -> out -> up -> top axis"""
        P=np.asarray(prof,float); m=len(P); nseg=m if closed else m-1
        d=np.array([P[(i+1)%m]-P[i] for i in range(nseg)]); L=np.linalg.norm(d,axis=1); n=np.stack([d[:,1],-d[:,0]],1)/L[:,None]
        A=n.copy();B=n.copy()
        for i in range(m):
            if not closed and i in(0,m-1): continue
            p,q=(i-1)%nseg,i%nseg; c=np.clip(n[p]@n[q],-1,1); ang=math.degrees(math.acos(c))
            if ang<38: v=unit(n[p]+n[q]); B[p]=v;A[q]=v
            elif ang<62:
                if L[p]<.35*L[q]: B[p]=n[q]
                elif L[q]<.35*L[p]: A[q]=n[p]
        th=phase+np.arange(seg)*2*math.pi/seg; cs,sn=np.cos(th),np.sin(th)
        idx=[];V=[]
        for r,h in P:
            if r<1e-9: idx.append(np.full(seg,len(V)));V.append((0,0,h))
            else: idx.append(np.arange(len(V),len(V)+seg));V+=list(zip(r*cs,r*sn,np.full(seg,h)))
        V=np.array(V); k=np.arange(seg);k2=(k+1)%seg; cum=np.concatenate([[0],np.cumsum(L)])
        Q=[];QN=[];QU=[];T=[];TN=[];TU=[]
        ta=phase+(k+.5)*2*math.pi/seg
        def nn(v,t): return np.stack([v[0]*np.cos(t),v[0]*np.sin(t),np.full(len(t),v[1])],1)
        t0=ta if flat else phase+k*2*math.pi/seg; t1=ta if flat else phase+(k+1)*2*math.pi/seg
        for i in range(nseg):
            j=(i+1)%m; a,b=idx[i],idx[j]; R=max(P[i][0],P[j][0]); cap=abs(n[i][1])>.9
            u0,u1=k*2*math.pi/seg*R,(k+1)*2*math.pi/seg*R; v0,v1=cum[i],cum[i+1]
            def uv(ids,u,v): return V[ids][:,:2] if cap else np.stack([u,np.full(seg,v)],1)
            if P[i][0]<1e-9: T.append(np.stack([a,b[k2],b],1));TN.append(np.stack([nn(A[i],t0),nn(B[i],t1),nn(B[i],t0)],1));TU.append(np.stack([uv(a,u0,v0),uv(b[k2],u1,v1),uv(b,u0,v1)],1))
            elif P[j][0]<1e-9: T.append(np.stack([a,a[k2],b],1));TN.append(np.stack([nn(A[i],t0),nn(A[i],t1),nn(B[i],t0)],1));TU.append(np.stack([uv(a,u0,v0),uv(a[k2],u1,v0),uv(b,u0,v1)],1))
            else:
                Q.append(np.stack([a,a[k2],b[k2],b],1));QN.append(np.stack([nn(A[i],t0),nn(A[i],t1),nn(B[i],t1),nn(B[i],t0)],1))
                QU.append(np.stack([uv(a,u0,v0),uv(a[k2],u1,v0),uv(b[k2],u1,v1),uv(b,u0,v1)],1))
        X=TR(*at)@AX[ax]; X=X if xf is None else xf@X
        c=lambda l:np.concatenate(l) if l else None
        s.add(V,c(Q),c(QN),c(QU),c(T),c(TN),c(TU),mat,X)
    def cyl(s,r,h,at=(0,0,0),ax='z',b=.004,seg=32,mat=0,xf=None,flat=False,phase=0):
        b=min(b,r*.4,h*.4); s.lathe([(0,0),(r-b,0),(r,b),(r,h-b),(r-b,h),(0,h)],seg,at,ax,mat,xf=xf,flat=flat,phase=phase)
    def nozzle(s,r,h,at,ax,mat=0,seg=40,deep=.14):
        """pipe stub with a real open bore"""
        q=r*.86; s.lathe([(0,0),(r,0),(r,h),(q,h),(q,h-deep),(0,h-deep)],seg,at,ax,mat)
    def tube(s,ro,ri,h,at=(0,0,0),ax='z',b=.002,seg=48,mat=0,xf=None):
        b=min(b,(ro-ri)*.3); s.lathe([(ri+b,0),(ro-b,0),(ro,b),(ro,h-b),(ro-b,h),(ri+b,h),(ri,h-b),(ri,b)],seg,at,ax,mat,closed=True,xf=xf)
    def hexb(s,r,h,at,ax='z',mat=0,xf=None):
        """hex head on washer"""
        s.cyl(r*1.45,h*.22,at,ax,b=.0006,seg=16,mat=mat,xf=xf)
        o=np.array(at)+AX[ax][:3,2]*h*.22
        s.cyl(r,h*.78,o,ax,b=r*.12,seg=6,mat=mat,xf=xf,flat=True)
    def flange(s,r,at,ax='z',t=.03,mat=0,bmat=None,n=8,ro=None,xf=None,bore=None,hole=None):
        """bolted flange; bore=None solid (mated), else open ring with inner radius bore"""
        ro=ro or r*1.65
        if bore: s.tube(ro,bore,t,at,ax,b=.003,seg=40,mat=mat,xf=xf)
        else: s.cyl(ro,t,at,ax,b=.003,seg=40,mat=mat,xf=xf)
        R=(ro+r)/2; M=TR(*at)@AX[ax]; br=min((ro-r)*.2,.018)
        back=bore is not None; ra={'x':'-x','-x':'x','y':'-y','-y':'y','z':'-z','-z':'z'}[ax]      # open flange: heads behind, mating face clean
        for i in range(n):
            a=(i+.5)*2*math.pi/n; p=(M@np.array([R*math.cos(a),R*math.sin(a),0 if back else t,1]))[:3]
            s.hexb(br,br*1.3,p,ra if back else ax,bmat if bmat is not None else mat,xf)
            if back and hole is not None: q=(M@np.array([R*math.cos(a),R*math.sin(a),t-.004,1]))[:3]; s.cyl(br*.72,.0044,q,ax,b=.0002,seg=16,mat=hole,xf=xf)
    def sweep(s,path,r,seg=24,mat=0,caps=True,closed=False,xf=None):
        P=np.asarray(path,float); m=len(P)
        t=np.empty_like(P); t[1:-1]=unit(unit(P[2:]-P[1:-1])+unit(P[1:-1]-P[:-2])); t[0]=unit(P[1]-P[0]); t[-1]=unit(P[-1]-P[-2])
        u=np.cross(t[0],[0,0,1]); u=unit(u) if np.linalg.norm(u)>.1 else np.array([1.,0,0])
        th=np.arange(seg)*2*math.pi/seg; V=np.empty((m,seg,3));N=np.empty((m,seg,3)); rr=np.broadcast_to(np.asarray(r,float),(m,))
        for i in range(m):
            u=unit(u-t[i]*(u@t[i])); w=np.cross(t[i],u)
            N[i]=np.outer(np.cos(th),u)+np.outer(np.sin(th),w); V[i]=P[i]+rr[i]*N[i]
        L=np.concatenate([[0],np.cumsum(np.linalg.norm(P[1:]-P[:-1],axis=1))]); R=rr.max()
        i,k=np.meshgrid(np.arange(m-1),np.arange(seg),indexing='ij'); i=i.ravel();k=k.ravel();k2=(k+1)%seg
        Q=np.stack([i*seg+k,i*seg+k2,(i+1)*seg+k2,(i+1)*seg+k],1); VV=V.reshape(-1,3);NN=N.reshape(-1,3)
        a=k*2*math.pi/seg*R;a2=(k+1)*2*math.pi/seg*R
        QU=np.stack([np.stack([a,L[i]],1),np.stack([a2,L[i]],1),np.stack([a2,L[i+1]],1),np.stack([a,L[i+1]],1)],1)
        T=[];TN=[];TU=[]
        if caps:
            c0=len(VV); VV=np.vstack([VV,P[0],P[-1]]); kk=np.arange(seg);kk2=(kk+1)%seg
            for c,base,n in((c0,0,-t[0]),(c0+1,(m-1)*seg,t[-1])):
                T.append(np.stack([np.full(seg,c),base+kk,base+kk2],1));TN.append(np.broadcast_to(n,(seg,3,3)))
                z=np.zeros(seg);TU.append(np.stack([np.stack([z,z],1),R*np.stack([np.cos(th),np.sin(th)],1),R*np.stack([np.cos(th[kk2]),np.sin(th[kk2])],1)],1))
        s.add(VV,Q,NN[Q],QU,np.concatenate(T) if T else None,np.concatenate(TN) if T else None,np.concatenate(TU) if T else None,mat,xf)
    def prism(s,poly,h,at=(0,0,0),ax='z',mat=0,xf=None):
        """extrude simple polygon (x,y) by h, flat normals"""
        P=np.asarray(poly,float); m=len(P); area=.5*sum(P[i][0]*P[(i+1)%m][1]-P[(i+1)%m][0]*P[i][1] for i in range(m))
        if area<0: P=P[::-1]
        V=np.vstack([np.c_[P,np.zeros(m)],np.c_[P,np.full(m,h)]]); k=np.arange(m);k2=(k+1)%m
        Q=np.stack([k,k2,k2+m,k+m],1); d=P[k2]-P[k]; n=unit(np.stack([d[:,1],-d[:,0],np.zeros(m)],1)); QN=np.repeat(n[:,None],4,1)
        L=np.concatenate([[0],np.cumsum(np.linalg.norm(d,axis=1))]); z=np.zeros(m);H=np.full(m,h)
        QU=np.stack([np.stack([L[k],z],1),np.stack([L[k+1],z],1),np.stack([L[k+1],H],1),np.stack([L[k],H],1)],1)
        tr=np.array(tessellate_polygon([[Vector((*p,0)) for p in P]])); T=np.vstack([tr,tr+m]); TN=np.zeros((len(T),3,3)); TN[:len(tr),:,2]=-1;TN[len(tr):,:,2]=1
        X=TR(*at)@AX[ax]; X=X if xf is None else xf@X
        s.add(V,Q,QN,QU,T,TN,V[T][:,:,:2],mat,X)
    def wall(s,w,h,t,ops=(),mat=0,rmat=None,xf=None,extra=(),z0=0,off=(0,0)):
        """solid wall x0..w, front y=0 (-y out), back y=t, rect openings (x0,x1,z0,z1). mat may be fn(x,z)."""
        xs=sorted({0,w,*[round(o[i],5) for o in ops for i in(0,1)],*[e for e in extra]}); zs=sorted({0,h,*[round(o[i],5) for o in ops for i in(2,3)]})
        xs=[x for x in xs if 0<=x<=w];zs=[z for z in zs if 0<=z<=h]
        nx,nz=len(xs)-1,len(zs)-1
        sol=np.ones((nx+2,nz+2),bool); sol[0]=sol[-1]=False;sol[:,0]=sol[:,-1]=False
        for i in range(nx):
            for j in range(nz):
                cx,cz=(xs[i]+xs[i+1])/2,(zs[j]+zs[j+1])/2
                if any(o[0]<cx<o[1] and o[2]<cz<o[3] for o in ops): sol[i+1,j+1]=False
        ids={};V=[]
        def v(i,j,k):
            if(i,j,k) not in ids: ids[i,j,k]=len(V);V.append((xs[i],t*k,zs[j]))
            return ids[i,j,k]
        Q=[];N=[];M=[]; fm=mat if callable(mat) else (lambda x,z:mat); rm=rmat
        for i in range(nx):
            for j in range(nz):
                if not sol[i+1,j+1]: continue
                m=fm((xs[i]+xs[i+1])/2,(zs[j]+zs[j+1])/2); r=m if rm is None else rm
                Q.append([v(i,j,0),v(i+1,j,0),v(i+1,j+1,0),v(i,j+1,0)]);N.append((0,-1,0));M.append(m)
                Q.append([v(i,j,1),v(i+1,j,1),v(i+1,j+1,1),v(i,j+1,1)]);N.append((0,1,0));M.append(r)
                for di,dj,e in((-1,0,((i,j),(i,j+1))),(1,0,((i+1,j),(i+1,j+1))),(0,-1,((i,j),(i+1,j))),(0,1,((i,j+1),(i+1,j+1)))):
                    if not sol[i+1+di,j+1+dj]:
                        a,b=e;Q.append([v(*a,0),v(*b,0),v(*b,1),v(*a,1)]);N.append((di,0,dj));M.append(m)
        V=np.array(V,float);Q=np.array(Q);QN=np.repeat(np.array(N,float)[:,None],4,1)
        s.add(V,Q,QN,s.buv(V[Q],QN,off),mat=np.array(M),xf=xf)
    def mesh(s,name,mats):
        V=np.concatenate(s.V); q=np.concatenate(s.Q) if s.Q else np.zeros((0,4),int); t=np.concatenate(s.T) if s.T else np.zeros((0,3),int)
        c=lambda l,sh:np.concatenate(l) if l else np.zeros(sh)
        mi=np.concatenate([c(s.QM,0),c(s.TM,0)]).astype(int); us,mi=np.unique(mi,return_inverse=True)
        me=bpy.data.meshes.new(name); nl=q.size+t.size; nf=len(q)+len(t)
        me.vertices.add(len(V));me.loops.add(nl);me.polygons.add(nf)
        me.vertices.foreach_set('co',V.ravel()); me.loops.foreach_set('vertex_index',np.concatenate([q.ravel(),t.ravel()]))
        me.polygons.foreach_set('loop_start',np.concatenate([np.arange(len(q))*4,q.size+np.arange(len(t))*3]))
        me.polygons.foreach_set('material_index',mi.ravel())
        for k in us: me.materials.append(bpy.data.materials[mats[k]])
        me.polygons.foreach_set('use_smooth',np.ones(nf,bool))
        uv=me.uv_layers.new(name='UVMap'); uv.data.foreach_set('uv',np.concatenate([c(s.QU,(0,4,2)).ravel(),c(s.TU,(0,3,2)).ravel()]))
        me.update(calc_edges=True)
        nn=np.concatenate([c(s.QN,(0,4,3)).reshape(-1,3),c(s.TN,(0,3,3)).reshape(-1,3)])
        me.normals_split_custom_set(nn.tolist())
        return me

def fillet(pts,R,n=8):
    """round polyline corners with true arcs (90 deg or any)"""
    P=[np.asarray(p,float) for p in pts]; out=[P[0]]
    for i in range(1,len(P)-1):
        a=unit(P[i-1]-P[i]);b=unit(P[i+1]-P[i]); ang=math.acos(np.clip(a@b,-1,1)); d=R/math.tan(ang/2)
        c=P[i]+unit(a+b)*R/math.sin(ang/2); s=P[i]+a*d; e=P[i]+b*d; u=s-c; w=e-c; om=math.acos(np.clip(u@w/R/R,-1,1))
        for k in range(n+1): out.append(c+(math.sin((1-k/n)*om)*u+math.sin(k/n*om)*w)/math.sin(om))
    out.append(P[-1]); return np.array(out)

# ---- scene helpers
def coll(name,parent=None):
    c=bpy.data.collections.get(name)
    if not c:
        c=bpy.data.collections.new(name); (parent or bpy.context.scene.collection).children.link(c)
    return c
def ob(name,data,c,loc=(0,0,0),rz=0,parent=None,rot=None):
    o=bpy.data.objects.new(name,data); c.objects.link(o); o.location=loc; o.rotation_euler=rot or (0,0,math.radians(rz)); o.parent=parent; return o
def group(name,parts,c,loc=(0,0,0),rz=0):
    """linked-duplicate module instance: empty root + parts sharing mesh data. parts={suffix:mesh or (mesh,loc,rz)}"""
    r=ob(name,None,c,loc,rz); r.empty_display_size=.4
    for k,m in parts.items():
        if isinstance(m,tuple): ob(f'{name}_{k}',m[0],c,m[1],m[2],r)
        else: ob(f'{name}_{k}',m,c,parent=r)
    return r
