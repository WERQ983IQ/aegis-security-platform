"""OWP-01 modules A01-A06. Every function returns meshes; F = fixed 270 deg part, R = removable 90 deg sector (-90..0)."""
from geo import *
CUT=(-90.,0.); SEAM=[-90+45*i for i in range(9)]
def RZ(r,a,z): return RO('z',a)@TR(r,0,z)
def D(a): return ((a+90)%360)-90          # angle in [-90,270)
class Split:
    """pair of builders sharing one description"""
    def __init__(s): s.F=P(); s.R=P()
    def of(s,a): return s.R if D(a)<0 else s.F
    def ring(s,O,mat,I=None,mi=None,mc=None,n=144,seams=(),smask=None,Rref=None,only=None,a0=None,**k):
        for p,(t0,t1) in((s.F,(0,270)),(s.R,CUT)):
            if only and p is not getattr(s,only): continue
            mo=[p(x) for x in mat] if isinstance(mat,list) else p(mat); revsec(p,O,I,t0,t1,n,mo,p(mi) if mi else 0,tuple(p(x) for x in(mc or [mat if isinstance(mat,str) else mat[0]])),seams,smask=smask,Rref=Rref,**k)
def rrect(r0,r1,z0,z1,b=.004):
    return [(r0+b,z0),(r1-b,z0),(r1,z0+b),(r1,z1-b),(r1-b,z1),(r0+b,z1),(r0,z1-b),(r0,z0+b)]

# ------------------------------------------------------------------ A01 hull
ZL=(.30,.36); ZK=-2.25; TRK=1.35; ZB=-4.45
DZ=lambda r:1.47+(3.55-r)/2.2*.13                        # cambered deck
_c,_s=spline([(1.80,ZB),(2.55,-4.02),(3.37,-3.15),(4.01,-2.10),(4.385,-1.0),(4.50,-.05),(4.45,.58),(4.20,1.12),(3.86,1.385),(3.55,1.47)],0,((.9,.35),(-1,.059)))
def _tz(z): 
    a,b=_s[0],_s[7]
    for _ in range(50):
        q=(a+b)/2
        if _c(q)[1]<z: a=q
        else: b=q
    return a
def Rhull(z):
    """outer hull radius at height z (vectorised over the wetted range)"""
    t=np.linspace(0,_s[8],900); q=_c(t); return np.interp(z,q[:,1],q[:,0])
def hull_loop():
    g=.0045; gr=[_tz(ZK),_tz(1.0)]; T=[(t,0) for t in np.linspace(0,_s[-1],58)]; key=[_tz(ZL[0]),_tz(ZL[1])]
    for t in key+gr: T=[q for q in T if abs(q[0]-t)>.035]
    T+=[(t,0) for t in key]
    for t in gr: T+=[(t-g,0),(t-.6*g,1),(t+.6*g,1),(t+g,0)]
    T.sort(); B=[(TRK+.02,ZB),(1.58,ZB)]+[tuple(_c(t)) for t,_ in T]; G=[0,0]+[f for _,f in T]
    for r in(3.0,2.4,1.8): B.append((r,DZ(r)));G.append(0)
    B+= [(TRK+.02,DZ(TRK+.02)),(TRK,DZ(TRK)-.02)]+[(TRK,z) for z in np.linspace(DZ(TRK)-.5,ZB+.5,9)]+[(TRK,ZB+.02)]; G+=[0]*(len(B)-len(G))
    B=np.array(B);G=np.array(G); zc=(B[:,1]+np.roll(B[:,1],-1))/2; rc=(B[:,0]+np.roll(B[:,0],-1))/2; mat=[]
    for z,r in zip(zc,rc): mat.append('M_Hull_Interior' if r<TRK+.005 else('M_Hull_Orange' if ZL[0]<z<ZL[1] else('M_Hull_DeepBlue' if ZK<z<=ZL[0] else 'M_Hull_LightGrey')))
    n=pnormal(B); O=B-unit(n)*(.005*G)[:,None]; top=next(k for k,q in enumerate(B) if abs(q[0]-TRK-.02)<1e-6 and q[1]>0); global PAIRS; PAIRS=[(top,top+1),(len(B)-1,0)]; I=inset(B,.10,PAIRS)
    tt=np.array([t for t,_ in T]); dv=unit(_c(tt,1)); I[2:2+len(tt)]=B[2:2+len(tt)]-.10*np.c_[dv[:,1],-dv[:,0]]      # exact spline normals
    sm=(G==0)*np.where(rc<TRK+.05,0.,1.); sm[0]=sm[1]=0; Rr=np.where(rc<TRK+.05,1.4,np.where(zc<ZK,3.2,np.where((zc>1.0)&(rc<4.3),3.3,4.35))); keep=[k for k in range(len(B)) if G[k]==0 and not(G[k-1] or G[(k+1)%len(B)])]; return O,I,mat,sm,Rr,B,keep
HLOOP=hull_loop()
def hull():
    s=Split(); O,I,mat,sm,Rr,B0,KP=HLOOP
    s.ring(O,mat,I,'M_Hull_Interior',['M_GRP_Skin','M_Foam_Core','M_GRP_Skin'],n=160,seams=SEAM,smask=sm,Rref=Rr,base=B0)
    # internal ring frames + stringers (seen in the cutaway)
    st=Split(); In=I[KP]; PAIRS=[(KP.index(a),KP.index(b)) for a,b in globals()['PAIRS']]
    for a in[22.5+45*i for i in range(8)]:
        p=st.of(a)
        if p is st.R: continue
        A=inset(In,-.004,PAIRS); J=inset(In,.24,PAIRS); ribloop(p,A,J,.016,a,p('M_Hull_Interior')); K=inset(J,.012,PAIRS,.008); J3=inset(J,-.003,PAIRS); w=.10; ribloop(p,J3,K,w,a,p('M_Hull_Interior'))
    rin=lambda z:float(np.interp(z,I[2:62,1],I[2:62,0]))
    for z in(-3.1,-1.55,-.35,.75):
        r=rin(z)+.03; q=[(r-.17,z-.007),(r+(rin(z-.007)-rin(z)),z-.007),(r+(rin(z+.007)-rin(z)),z+.007),(r-.17,z+.007)]; st.ring(q,'M_Hull_Interior',only='F',n=120); st.ring(rrect(r-.182,r-.168,z-.05,z+.05,.002),'M_Hull_Interior',only='F',n=120)
    for z in(-2.9,-1.2,.5): st.ring(rrect(TRK+.095,TRK+.26,z-.007,z+.007,.002),'M_Hull_Interior',only='F',n=96)
    # steel coaming rings (deck and keel) with regular bolting
    fl=Split(); zt=DZ(TRK)
    fl.ring([(1.16,zt-.12),(1.349,zt-.12),(1.349,zt+.012),(1.62,zt-.004),(1.62,zt+.030),(1.612,zt+.038),(1.168,zt+.038),(1.16,zt+.030)],'M_Galvanised',n=128); fl.ring([(1.16,ZB-.030),(1.168,ZB-.038),(1.612,ZB-.038),(1.62,ZB-.030),(1.62,ZB+.001),(1.349,ZB+.001),(1.349,ZB+.12),(1.16,ZB+.12)],'M_Galvanised',n=128)
    # sacrificial anodes on the keel cone
    for a in[22.5+45*i for i in range(8)]:
        p=fl.of(a); t=_tz(-3.35); q=_c(t); d=unit(_c(t,1)); X=RO('z',a)@TR(q[0],0,q[1])@np.array([[0,d[0],d[1],0],[1,0,0,0],[0,d[1],-d[0],0],[0,0,0,1.]])
        p.mb.box((.085,.46,.055),(0,0,.062),.018,p('M_Anode_Zinc'),X); [p.mb.box((.035,.10,.012),(0,y,.004),.002,p('M_Galvanised'),X) for y in(-.27,.27)]; [p.mb.box((.035,.012,.05),(0,y,.03),.002,p('M_Galvanised'),X) for y in(-.225,.225)]
    return dict(Shell=s,Frames=st,Flanges=fl)

QC=[-45,45,135,225]; HATCHQ=(-45,135)
def deck():
    """anti-slip pads, coaming seats for hatches and eyes"""
    s=Split()
    for c in QC:
        p=s.of(c); g=14 if c in HATCHQ else 1.2
        for a,b in((c-37,c-g),(c+g,c+37)):
            q=[(r,DZ(r)+dz) for r,dz in((1.80,-.002),(3.36,-.002),(3.36,.003),(3.355,.005),(1.805,.005),(1.80,.003))]; revsec(p,q,None,a,b,144,p('M_Deck_AntiSlip'),mc=(p('M_Deck_AntiSlip'),),Rref=2.6)
    return s
def hatch():
    """A06 flush access hatch: coaming, gasket, dished lid, dogs"""
    p=P();b=p.mb;R=.40
    b.lathe([(R-.03,-.02),(R+.105,-.02),(R+.105,.018),(R+.099,.024),(R+.028,.024),(R+.022,.030),(R+.022,.070),(R+.016,.076),(R-.024,.076),(R-.03,.070)],72,mat=p('M_Galvanised'),closed=True)
    b.lathe([(R-.022,.0755),(R+.012,.0755),(R+.012,.086),(R-.022,.086)],72,mat=p('M_Rubber'),closed=True)
    b.lathe([(0,.086),(R+.030,.086),(R+.036,.092),(R+.036,.104),(R+.030,.110),(R-.045,.112),(R-.075,.122),(R-.16,.140),(.10,.150),(0,.151)],72,mat=p('M_Paint_White'))
    for i in range(24): a=i*15+7.5; b.hexb(.0085,.012,(R+.066,0,.0235),'z',p('M_Steel_Stainless'),RO('z',a))
    for i in range(6):
        if i==3: continue
        X=RO('z',i*60); b.box((.075,.036,.016),(R+.022,0,.118),.004,p('M_Steel_Stainless'),X); b.cyl(.010,.104,(R+.052,0,.02),'z',.001,16,p('M_Steel_Stainless'),X); b.hexb(.014,.016,(R+.052,0,.1255),'z',p('M_Steel_Stainless'),X)
    X=RO('z',180); b.box((.13,.20,.014),(R+.02,0,.117),.004,p('M_Steel_Stainless'),X); b.cyl(.014,.24,(R+.088,-.12,.104),'y',.002,20,p('M_Steel_Stainless'),X); [b.box((.034,.030,.082),(R+.088,y,.062),.004,p('M_Galvanised'),X) for y in(-.075,.075)]
    for s_ in(-1,1): b.sweep(fillet([(s_*.17,-.09,.138),(s_*.17,-.09,.20),(s_*.17,.09,.20),(s_*.17,.09,.138)],.025,5),.008,12,p('M_Steel_Stainless'))
    b.cyl(.052,.012,(0,0,.147),'z',.003,40,p('M_Paint_Orange')); b.cyl(.020,.018,(0,0,.158),'z',.003,6,p('M_Steel_Stainless'),flat=True)
    return p.done('A06_AccessHatch')
def rail(half=33.,R=3.44,H=1.08):
    """A06 curved handrail segment centred on +X, deck mounted"""
    p=P();b=p.mb;g=p('M_Galvanised');o=p('M_Paint_Orange'); th=np.radians(np.linspace(-half,half,34)); z0=DZ(R)
    arc=lambda z,t:np.c_[R*np.cos(t),R*np.sin(t),np.full(len(t),z)]
    e=arc(z0+H,th); r=.09; f=[]
    for q,s_ in((e[0],1),(e[-1],-1)):
        t=np.array([-q[1],q[0],0])/R*s_; f.append([q*[1,1,0]+[0,0,z0+.012]]+[q+t*(r-r*math.cos(k))-np.array([0,0,r-r*math.sin(k)]) for k in np.linspace(0,math.pi/2,9)])
    t_=np.arcsin(r/R); m_=(th>th[0]+t_*1.2)&(th<th[-1]-t_*1.2); b.sweep(np.vstack([f[0],e[m_],f[1][::-1]]),.0212,16,g)
    b.sweep(arc(z0+H*.52,th),.0145,14,g); n=4; ps=np.degrees(np.linspace(th[0],th[-1],n+1))
    for i,a in enumerate(ps):
        X=RZ(R,a,z0); 
        if 0<i<n: b.cyl(.0212,H-.008,(0,0,.012),'z',.001,16,g,X)
        b.box((.13,.11,.018),(0,0,.007),.004,g,X); [b.hexb(.0075,.010,(x,y,.0155),'z',p('M_Steel_Stainless'),X) for x in(-.045,.045) for y in(-.036,.036)]
    p_=[(R-.026,z0+.03),(R-.021,z0+.03),(R-.021,z0+.14),(R-.026,z0+.14)]; revsec(p,p_,None,-half,half,144,g,mc=(g,))
    q=[(R+.0212*1.12*math.cos(k),z0+H+.0212*1.12*math.sin(k)) for k in np.linspace(0,2*math.pi,14)[:-1]]; revsec(p,q,None,-6,6,144,o,mc=(o,),deg=50)
    return p.done('A06_HandrailSegment')
def eye(name='A06_LiftingEye',col='M_Galvanised',s=1.):
    p=P();b=p.mb;g=p(col); b.box((.20*s,.15*s,.022*s),(0,0,.009*s),.005,g)
    a=np.linspace(-.35,math.pi+.35,26); R=.068*s; z=.115*s; o=[(R*math.cos(t),z+R*math.sin(t)) for t in a]; out=[(-.085*s,.018*s)]+[(.085*s,.018*s)]+o; h=.034*s; k=22; ho=[(h*math.cos(t),z+h*math.sin(t)) for t in np.linspace(0,2*math.pi,k,endpoint=False)]
    # plate with true hole: outer sampled radially to hole points
    ang=np.linspace(0,2*math.pi,48,endpoint=False); Ho=np.c_[h*np.cos(ang),z+h*np.sin(ang)]
    def rad(t):
        d=np.array([math.cos(t),math.sin(t)]); c=[]
        P_=np.array(out)-[0,z]; 
        for i in range(len(P_)):
            u,v=P_[i],P_[(i+1)%len(P_)]; M=np.array([d,u-v]).T
            if abs(np.linalg.det(M))<1e-12: continue
            x=np.linalg.solve(M,u)
            if x[0]>0 and -1e-9<=x[1]<=1+1e-9: c.append(x[0])
        return max(c)
    Ou=np.array([np.array([math.cos(t),math.sin(t)])*rad(t)+[0,z] for t in ang]); w=.030*s; n=48
    V=np.vstack([np.c_[L[:,0],np.full(n,y),L[:,1]] for y in(-w/2,w/2) for L in(Ou,Ho)]); K=np.arange(n);K2=(K+1)%n; Q=[]
    for a_,b_,rv in((0,1,0),(2,3,1),(0,2,1),(1,3,0)): q=np.stack([a_*n+K,a_*n+K2,b_*n+K2,b_*n+K],1); Q.append(q[:,::-1] if rv else q)
    Q=np.concatenate(Q); N=autoN(V,Q,35); b.add(V,Q,N,MB.buv(V[Q],N),mat=g)
    for x in(-.078,.078):
        for y in(-.055,.055): b.hexb(.0095*s,.013*s,(x*s,y*s,.0195*s),'z',p('M_Steel_Stainless'))
    return p.done(name)
def ladder():
    """boarding ladder that follows the hull side; local x = radial"""
    p=P();b=p.mb;g=p('M_Galvanised'); zs=np.linspace(-1.35,1.02,22); off=.17; q=np.array([(float(Rhull(z))+off,z) for z in zs]); q=np.vstack([q,[(4.05,1.70),(3.86,2.35)]]); W_=.23
    for y in(-W_,W_):
        pth=fillet([(q[-1,0],y,q[-1,1]),(3.45,y,2.42),(3.40,y,DZ(3.40)+.01)],.10,6); b.sweep(np.vstack([np.c_[q[:-1,0],np.full(len(q)-1,y),q[:-1,1]],pth]),.021,16,g); b.box((.10,.09,.014),(3.40,y,DZ(3.40)+.006),.003,g)
    L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q[:-1],axis=0),axis=1))]
    for s_ in np.arange(.08,L[-1],.28): r,z=np.interp(s_,L,q[:-1,0]),np.interp(s_,L,q[:-1,1]); b.cyl(.014,2*W_,(r,-W_,z),'y',.001,14,g)
    for z in(-1.05,.0,.93):
        r=float(Rhull(z)); d=np.array([float(Rhull(z+.05)-Rhull(z-.05)),.1]); X=TR(r,0,z)@np.array(Matrix.Rotation(math.atan2(d[0],d[1]),4,'Y'))
        for y in(-W_,W_): b.box((.20,.018,.045),(.085,y+(.022 if y<0 else -.022)*0,0),.003,g,X); b.box((.016,.11,.13),(.004,y,0),.003,g,X); [b.hexb(.007,.009,(.0115,y+dy,dz),'x',p('M_Steel_Stainless'),X) for dy in(-.038,.038) for dz in(-.045,.045)]
    return p.done('A01_BoardingLadder')
def vent():
    p=P();b=p.mb;c=p('M_Paint_White'); b.flange(.055,(0,0,-.006),'z',.018,c,p('M_Steel_Stainless'),6,ro=.105); b.sweep(fillet([(0,0,.01),(0,0,.50),(.26,0,.50),(.26,0,.335)],.10,9),.055,28,c); b.lathe([(.052,0),(.074,0),(.078,.004),(.078,.10),(.070,.112),(.052,.112)],32,(.26,0,.30),mat=p('M_Paint_Orange'),closed=True); return p.done('A01_VentGooseneck')

# ------------------------------------------------------------------ A02 power conversion module
RH_=1.05; ZT=3.02; ZN=-7.90; ZI=DZ(TRK)+.0385
def housing():
    s=Split(); W=.030; b=s.ring
    # turret + trunk tube, reducer cone, lower tube: one continuous wall
    o=[(RH_,ZT),(RH_-W,ZT)]; prof=[(.62-W,ZN),(.62,ZN),(.62,-6.02),(.635,-5.93),(.665,-5.85),(1.01,-5.02),(1.04,-4.93),(RH_,-4.84),(RH_,ZT),(RH_-W,ZT),(RH_-W,-4.835),(1.04-W,-4.92),(1.01-W,-5.01),(.665-W,-5.845),(.635-W,-5.925),(.62-W,-6.015)]
    zc=[(prof[i][1]+prof[(i+1)%16][1])/2 for i in range(16)]; m=['M_Paint_White' if i in(7,) else('M_Hull_Interior' if 8<=i<=15 else 'M_Paint_Slate') for i in range(16)]
    # split the long wall at the deck interface so that the turret reads white and the trunk slate
    P1=prof[:8]+[(RH_,ZI)]+prof[8:]; m=['M_Steel_Zinc']+['M_Paint_Slate']*7+['M_Paint_White']+['M_Paint_White']+['M_Hull_Interior']*7; b(P1,m,n=112,mc=['M_Steel_Zinc'])
    st='M_Steel_Stainless'; fz='M_Galvanised'
    b(rrect(RH_-.002,1.60,ZI,ZI+.045,.005),fz,n=128); b(rrect(RH_-.002,1.60,ZB-.0385-.045,ZB-.0385,.005),fz,n=128)                              # structural interface flanges
    
    b(rrect(.618,.80,-6.62,-6.585,.004),fz,n=80); b(rrect(.618,.80,-6.582,-6.547,.004),fz,n=80); b(rrect(.60,.79,-6.5862,-6.5808,.0004),'M_Rubber',n=80); b(rrect(.618,.84,ZN,ZN+.045,.005),fz,n=80)
    b(rrect(RH_-.002,RH_+.10,ZT-.05,ZT,.005),'M_Paint_White',n=112); b([(RH_-.001,2.30),(RH_+.004,2.30),(RH_+.005,2.303),(RH_+.005,2.397),(RH_+.004,2.40),(RH_-.001,2.40)],'M_Paint_Orange',n=112)
    for i in range(32):
        a=5.625+11.25*i; p=s.of(a)
        for zz,ax in((ZI+.044,'z'),(ZB-.0385-.044,'-z')): p.mb.hexb(.020,.028,(1.50,0,zz),ax,p(st),RO('z',a))
        p.mb.hexb(.011,.015,(RH_+.062,0,ZT-.0495),'-z',p(st),RO('z',a))
        g=RO('z',a); w_=TR(1.13,0,0)
        if i%2==0: [p.mb.prism([(RH_-.004,0),(1.36,0),(1.36,.02),(RH_+.03,.20),(RH_-.004,.20)],.014,(0,.007,z_),'-y',p(fz),g@(np.eye(4))) for z_ in(ZI+.044,)]
    for i in range(20):
        a=9+18*i; p=s.of(a); X=RO('z',a); p.mb.hexb(.013,.018,(.755,0,-6.548),'z',p(st),X); p.mb.hexb(.013,.018,(.755,0,-6.619),'-z',p(st),X); p.mb.hexb(.013,.018,(.785,0,ZN+.044),'z',p(st),X)
    for a in(30,90,150,210,-30): p=s.of(a); p.mb.prism([(.612,0),(.75,0),(.75,.02),(.64,.16),(.612,.16)],.012,(0,.006,ZN+.044),'-y',p(fz),RO('z',a))
    # inspection covers on the turret
    return s
def lid():
    """turret lid, gland end plate"""
    p=P();b=p.mb; w=p('M_Paint_White'); b.lathe([(0,0),(RH_+.10,0),(RH_+.105,.005),(RH_+.105,.035),(RH_+.10,.040),(RH_-.02,.044),(RH_-.09,.075),(.70,.165),(.35,.215),(0,.232)],112,(0,0,ZT+.004),mat=w)
    b.lathe([(RH_-.05,0),(RH_+.08,0),(RH_+.08,.0055),(RH_-.05,.0055)],96,(0,0,ZT-.0005),mat=p('M_Rubber'),closed=True)
    for i in range(32): b.hexb(.011,.015,(RH_+.062,0,ZT+.0435),'z',p('M_Steel_Stainless'),RO('z',5.625+11.25*i))
    return p.done('A02_TurretLid')
def internals():
    s={}; st='M_Steel_Stainless'
    # floor plates bolted to wall brackets
    p=P();b=p.mb;c=p('M_Paint_White'); R=RH_-.032
    for z,ri in((1.74,.04),(-.66,.13),(-4.30,.22)):
        b.tube(R,ri,.030,(0,0,z),'z',.004,96,c)
        for i in range(8):
            a=22.5+45*i; X=RO('z',a); b.hexb(.012,.016,(R-.06,0,z+.029),'z',p(st),X)
            if a>270: continue
            b.box((.10,.10,.012),(R-.052,0,z-.006),.002,p('M_Galvanised'),X); b.box((.10,.010,.10),(R-.052,0,z-.060),.002,p('M_Galvanised'),X)
    b.lathe([(0,1.72),(.0398,1.72),(.0398,1.7703),(.072,1.7703),(.072,1.782),(.05,1.80),(0,1.80)],40,mat=p('M_Rubber')); s['Decks']=p.done('A02_InternalDecks')
    # electrical cabinet on upper dry deck
    p=P();b=p.mb;c=p('M_Paint_White');X=RO('z',-45)@TR(-.30,0,1.7704); h=.98; w=1.10; d=.42
    b.box((d+.02,w+.02,.07),(0,0,.035),.004,p('M_Paint_Graphite'),X); b.box((d,w,h-.07),(0,0,.07+(h-.07)/2),.006,c,X)
    for y in(-w/4,w/4):
        b.box((.022,w/2-.012,h-.10),(d/2+.013,y,.07+(h-.07)/2),.005,c,X); b.box((.004,w/2-.13,.12),(d/2+.0255,y,.19),.001,p('M_Paint_Graphite'),X)
        for k in range(6): b.box((.010,w/2-.16,.008),(d/2+.028,y,.145+k*.018),.002,c,X)
        yy=y+(.20 if y<0 else -.20); b.box((.020,.028,.15),(d/2+.034,yy,.56),.005,p('M_Plastic_Dark'),X)
        for z in(.20,.84): b.cyl(.008,.055,(d/2+.026,y-(w/4-.012)*(1 if y<0 else -1),z),'z',.001,14,p(st),X)
    b.box((.008,.20,.13),(d/2+.027,-w/4,.78),.003,p('M_Plastic_Dark'),X); b.box((.004,.17,.10),(d/2+.0305,-w/4,.78),.001,p('M_Screen_Off'),X)
    for k in range(3): b.cyl(.010,.010,(d/2+.024,w/4-.05+k*.05,.82),'x',.002,16,p('M_LED_Green' if k==0 else 'M_Plastic_Dark'),X)
    s['Cabinet']=p.done('A02_ElectricalCabinet')
    # generator shell: finned stator, end bells, terminal box, wall arms
    p=P();b=p.mb;c=p('M_Paint_Blue');g=p('M_Galvanised'); z0,z1=.52,1.38
    b.lathe([(.20,z0-.15),(.40,z0-.15),(.60,z0-.10),(.665,z0-.045),(.672,z0-.03),(.672,z0-.004),(.60,z0-.002),(.60,z1+.002),(.672,z1+.004),(.672,z1+.03),(.665,z1+.045),(.60,z1+.10),(.40,z1+.15),(.20,z1+.15)],112,mat=c,closed=True)
    for i in range(72):
        a=5*i
        if 128<a<142: continue
        b.box((.070,.007,z1-z0-.012),(.633,0,(z0+z1)/2),.0025,c,RO('z',a+2.5))
    for i in range(24): X=RO('z',15*i+7.5); b.hexb(.010,.013,(.645,0,z1+.029),'z',p(st),X) if 0 else None; b.hexb(.009,.012,(.30,0,z1+.1495),'z',p(st),X)
    b.lathe([(.17,z1+.10),(.27,z1+.10),(.27,z1+.19),(.262,z1+.198),(.17,z1+.198)],64,mat=g,closed=True)
    X=RO('z',135); b.box((.15,.30,.36),(.72,0,.95),.008,c,X); b.box((.014,.27,.33),(.80,0,.95),.004,p('M_Paint_Graphite'),X); [b.hexb(.006,.007,(.8065,y,z),'x',p(st),X) for y in(-.115,.115) for z in(.81,1.09)]
    for a in(30,105,165,240):
        X=RO('z',a); 
        for zz in(z0-.017,z1+.017): b.box((.36,.13,.030),(.838,0,zz),.004,g,X); b.box((.018,.20,.16),(1.008,0,zz),.003,g,X); [b.hexb(.010,.012,(.9985,y,zz+dz),'-x',p(st),X) for y in(-.075,.075) for dz in(-.05,.05)]
    s['Generator']=p.done('A02_GeneratorShell')
    # coupling housing between guide frame and generator
    p=P();b=p.mb;c=p('M_Paint_Slate'); b.lathe([(.13,-.630),(.50,-.630),(.505,-.625),(.505,-.598),(.50,-.593),(.40,-.590),(.375,-.565),(.34,-.20),(.34,.12),(.355,.20),(.40,.235),(.44,.240),(.445,.245),(.445,.264),(.44,.269),(.13,.269)],80,mat=c,closed=True)
    b.lathe([(.12,.268),(.27,.268),(.27,.3695),(.12,.3695)],56,mat=p('M_Steel_Zinc'),closed=True)
    for i in range(12): X=RO('z',30*i+15); b.hexb(.012,.016,(.455,0,-.594),'z',p(st),X); b.prism([(.335,0),(.44,0),(.44,.02),(.36,.32),(.335,.32)],.014,(0,.007,-.592),'-y',c,X) if i%2 else None
    X=RO('z',-45); b.cyl(.115,.045,(.325,0,-.02),'x',.004,40,p('M_Galvanised'),X); [b.hexb(.007,.009,(.369,.09*math.cos(k*math.pi/3),-.02+.09*math.sin(k*math.pi/3)),'x',p(st),X) for k in range(6)]
    s['Coupling']=p.done('A02_CouplingHousing')
    # guide columns, carriage, shaft
    p=P();b=p.mb
    for i in range(4):
        X=RO('z',45*2*i); b.cyl(.050,3.42,(.70,0,-4.172),'z',.004,40,p('M_Steel_Polished'),X)
        for zz,ax in((-4.272,'z'),(-.659,'-z')): b.lathe([(.045,0),(.105,0),(.105,.022),(.075,.030),(.070,.10),(.045,.10)],36,(.70,0,zz),ax,p('M_Galvanised'),closed=True,xf=X); [b.hexb(.0075,.010,(.70+.088*math.cos(k*math.pi/2+.785),.088*math.sin(k*math.pi/2+.785),zz+(.0215 if ax=='z' else -.0215)),ax,p(st),X) for k in range(4)]
    s['GuideFrame']=p.done('A02_GuideColumns')
    p=P();b=p.mb;c=p('M_Paint_Orange'); z=-2.35
    # four-arm carriage: hub, arms, bushings
    b.lathe([(.10,z-.14),(.27,z-.14),(.28,z-.13),(.28,z+.13),(.27,z+.14),(.10,z+.14)],64,mat=p('M_Paint_Slate'),closed=True)
    for i in range(4): X=RO('z',90*i); [b.box((.40,.028,.17),(.435,y,z),.005,c,X) for y in(-.055,.055)]; b.box((.36,.13,.022),(.44,0,z),.004,c,X); b.tube(.105,.052,.28,(.70,0,z-.14),'z',.005,44,p('M_Paint_Slate'),X); [b.tube(.082,.0525,.03,(.70,0,zz),'z',.003,40,p('M_Rubber'),X) for zz in(z+.139,z-.169)]
    for i in range(8): b.hexb(.011,.014,(.225,0,z+.1395),'z',p(st),RO('z',45*i+22.5))
    s['Carriage']=p.done('A02_Carriage')
    p=P();b=p.mb; b.cyl(.085,2.929,(0,0,-2.489),'z',.004,48,p('M_Steel_Polished')); b.cyl(.118,1.42,(0,0,.20),'z',.004,48,p('M_Steel_Satin')); b.lathe([(.1655,-2.60),(.19,-2.60),(.20,-2.59),(.20,-2.4905),(.1655,-2.4905)],48,mat=p('M_Steel_Zinc'),closed=True)
    s['Shaft']=p.done('A02_CentralShaft')
    return s
ZR=-10.55
def cylinder_():
    """inner tension cylinder (split) around the main rod"""
    s=Split(); s.ring(rrect(.36,.41,-7.80,-4.36,.004),'M_Steel_Satin',n=72); s.ring(rrect(.36,.56,-4.36,-4.302,.004),'M_Galvanised',n=72); s.ring(rrect(.409,.586,-7.86,-7.80,.004),'M_Galvanised',n=72); s.ring(rrect(.409,.588,-5.95,-5.925,.003),'M_Galvanised',n=72)
    return s
def rod():
    p=P();b=p.mb;st=p('M_Steel_Stainless')
    b.cyl(.165,8.0795,(0,0,ZR-.02),'z',.006,56,p('M_Steel_Polished')); 
    b.lathe([(.16,0),(.345,0),(.352,.008),(.352,.040),(.345,.048),(.352,.056),(.352,.090),(.345,.098),(.16,.098)],64,(0,0,-6.4),mat=p('M_Steel_Zinc'),closed=True)      # piston
    b.lathe([(.168,ZN-.09),(.36,ZN-.09),(.368,ZN-.082),(.368,ZN-.045),(.80,ZN-.045),(.806,ZN-.039),(.806,ZN-.001),(.168,ZN-.001)],80,mat=p('M_Galvanised'),closed=True)   # gland plate
    for i in range(20): b.hexb(.013,.018,(.785,0,ZN-.0445),'-z',st,RO('z',9+18*i))
    for i in range(10): b.hexb(.011,.014,(.33,0,ZN-.0895),'-z',st,RO('z',36*i))
    pr=[(.170,ZN-1.02),(.235,ZN-1.02),(.235,ZN-.975)]; n=11                                                                                                             # bellows
    for i in range(n): z=ZN-.955+i*.073; pr+=[(.215,z),(.285,z+.020),(.290,z+.030),(.285,z+.040),(.215,z+.060)]
    pr+=[(.235,ZN-.125),(.235,ZN-.088),(.170,ZN-.088)]; b.lathe(pr,64,mat=p('M_Rubber'),closed=True); [b.tube(.245,.232,.022,(0,0,z),'z',.002,56,st) for z in(ZN-1.008,ZN-.118)]
    b.lathe([(.077,ZR-.56),(.17,ZR-.56),(.20,ZR-.53),(.30,ZR-.36),(.31,ZR-.33),(.31,ZR-.12),(.36,ZR-.115),(.366,ZR-.109),(.366,ZR-.071),(.36,ZR-.065),(.25,ZR-.06),(.22,ZR-.03),(.21,ZR+.10),(.20,ZR+.112),(.160,ZR+.112)],72,mat=p('M_Paint_Slate'),closed=True)
    b.lathe([(.306,ZR-.30),(.313,ZR-.30),(.313,ZR-.21),(.306,ZR-.21)],72,mat=p('M_Paint_Orange'),closed=True); [b.hexb(.012,.016,(.336,0,ZR-.0675),'z',st,RO('z',30*i)) for i in range(12)]
    return p.done('A02_MainRod')
def tendon(zf):
    """tension tendon from rod coupling to foundation hub (end fitting height zf)"""
    p=P();b=p.mb;zt=ZR-.56; b.cyl(.075,zt-zf+.10,(0,0,zf-.05),'z',.004,40,p('M_PE_Jacket'))
    def stiff(z,ax):
        pr=[(.074,0),(.165,0),(.165,.10)]
        for i in range(12): t=.12+i*.085; r=.160-.0062*i; pr+=[(r,t),(r,t+.055),(r-.018,t+.064),(r-.018,t+.079)]
        pr+=[(.086,1.16),(.074,1.16)]; b.lathe(pr,48,(0,0,z),ax,p('M_Rubber'),closed=True); b.tube(.178,.160,.05,(0,0,z+(.02 if ax=='z' else -.02)),ax,.003,48,p('M_Steel_Stainless'))
    stiff(zt-.0004,'-z'); stiff(zf+.0004,'z')
    for z in(-14.,-17.5): b.tube(.092,.074,.30,(0,0,z),'z',.006,40,p('M_Sub_Yellow'))
    return p.done('A02_Tendon')
def cover():
    """A06 inspection cover, back on local x=0, facing +x"""
    p=P();b=p.mb;c=p('M_Paint_White'); w,h=.44,.56
    def rr(w,h,r,n=8):
        q=[]
        for cx,cz,a0 in((w/2-r,h/2-r,0),(-w/2+r,h/2-r,90),(-w/2+r,-h/2+r,180),(w/2-r,-h/2+r,270)): q+=[(cx+r*math.cos(math.radians(a0+90*k/n)),cz+r*math.sin(math.radians(a0+90*k/n))) for k in range(n+1)]
        return q
    X=np.array([[0,0,1,0],[1,0,0,0],[0,1,0,0],[0,0,0,1.]])
    b.prism(rr(w+.05,h+.05,.085),.045,(0,0,-.030),'z',p('M_Galvanised'),X); b.prism(rr(w+.02,h+.02,.075),.004,(0,0,.0148),'z',p('M_Rubber'),X); b.prism(rr(w,h,.07),.014,(0,0,.0186),'z',c,X); b.prism(rr(w-.13,h-.13,.04),.008,(0,0,.0324),'z',c,X)
    P_=[(x,z) for x in(-w/2+.032,w/2-.032) for z in np.linspace(-h/2+.075,h/2-.075,4)]+[(x,z) for x in(-.065,.065) for z in(-h/2+.032,h/2-.032)]
    for x,z in P_: b.cyl(.0135,.004,(x,z,.0322),'z',.0008,20,p('M_Paint_Graphite'),X); b.hexb(.0085,.010,(x,z,.036),'z',p('M_Steel_Stainless'),X)
    return p.done('A06_InspectionCover')
def navlight():
    p=P();b=p.mb;g=p('M_Galvanised'); b.flange(.05,(0,0,-.004),'z',.016,g,p('M_Steel_Stainless'),6,ro=.11); b.cyl(.030,1.02,(0,0,.008),'z',.002,28,g); 
    for i in range(3): X=RO('z',120*i+60); b.prism([(.026,0),(.085,0),(.085,.01),(.032,.14),(.026,.14)],.008,(0,.004,.011),'-y',g,X)
    b.lathe([(0,1.02),(.075,1.02),(.082,1.027),(.082,1.050),(.070,1.060),(.070,1.10),(0,1.10)],48,mat=p('M_Paint_Orange')); b.lathe([(0,1.0995),(.050,1.0995),(.050,1.235),(0,1.235)],40,mat=p('M_Lamp_Amber'))
    q=[(.058,1.0995),(.0675,1.0995)]
    for i in range(9): z=1.105+i*.0145; q+=[(.0675,z),(.0715,z+.005),(.0675,z+.0125)]
    q+=[(.0675,1.236),(.058,1.236)]; b.lathe(q,48,mat=p('M_Lens_Clear'),closed=True)
    b.lathe([(0,1.2355),(.078,1.2355),(.084,1.241),(.084,1.262),(.072,1.275),(.02,1.292),(0,1.293)],48,mat=p('M_Paint_Orange')); b.cyl(.004,.13,(0,0,1.29),'z',.001,10,p('M_Steel_Stainless'))
    b.sweep(fillet([(.030,0,.93),(.06,0,.93),(.06,0,1.024)],.02,5),.007,10,p('M_PE_Jacket')); return p.done('A06_NavigationLight')

# ------------------------------------------------------------------ connectors
def connector():
    """A06 cable-end connector: mates at x=0, cable leaves towards -x"""
    p=P();b=p.mb;s=p('M_Steel_Stainless'); b.lathe([(.05,0),(.098,0),(.102,.004),(.102,.030),(.098,.034),(.080,.036),(.080,.050),(.092,.054),(.094,.058),(.094,.135),(.090,.140),(.074,.146),(.070,.20),(.05,.20)],48,(0,0,0),'-x',s,closed=True)
    for i in range(16): b.box((.070,.010,.006),(-.0965,0,.0945),.002,s,RO('x',22.5*i))
    b.lathe([(.099,.012),(.105,.012),(.105,.022),(.099,.022)],48,(0,0,0),'-x',p('M_Paint_Orange'),closed=True); return p.done('A06_CableConnector')
def bendsleeve(rc=.055):
    """A06 ribbed bend-protection sleeve, starts at x=0 and tapers towards -x"""
    p=P();b=p.mb; pr=[(rc-.001,0),(.094,0),(.097,.003),(.097,.05)]
    for i in range(11): t=.062+i*.056; r=.092-.0028*i; pr+=[(r,t),(r,t+.034),(r-.013,t+.040),(r-.013,t+.050)]
    pr+=[(rc+.006,.70),(rc-.001,.70)]; b.lathe(pr,44,(0,0,0),'-x',p('M_Rubber'),closed=True); return p.done('A06_BendSleeve')

# ------------------------------------------------------------------ A03 foundation (origin on seabed)
ZHUB=2.12
def foundation():
    out={}; st='M_Steel_Stainless'
    p=P(); k=math.pi/8; R=3.25/math.cos(k); c=p('M_Concrete_Submerged'); q=lambda r,z:[(r/math.cos(k)*math.cos(k+2*k*i),r/math.cos(k)*math.sin(k+2*k*i),z) for i in range(8)]
    lv=[(3.21,-.60),(3.25,-.56),(3.25,.22),(3.19,.32),(2.62,.56),(2.56,.58),(.96,.58),(.92,.55),(.92,.38)]; V=np.array([v for r,z in lv for v in q(r,z)]+[(0,0,-.60),(0,0,.38)]); m=8;L=len(lv);K=np.arange(8);K2=(K+1)%8
    Q=np.concatenate([np.stack([i*m+K,i*m+K2,(i+1)*m+K2,(i+1)*m+K],1) for i in range(L-1)]); T=np.concatenate([np.stack([np.full(8,L*m),K2,K],1),np.stack([np.full(8,L*m+1),(L-1)*m+K,(L-1)*m+K2],1)]); N=autoN(V,Q,20);TN=autoN(V,T,20); p.mb.add(V,Q,N,MB.buv(V[Q],N),T,TN,MB.buv(V[T],TN),c)
    out['ConcreteBase']=p.done('A03_ConcreteBase')
    p=P();b=p.mb;s=p('M_Sub_Slate');g=p('M_Sub_Galv');y=p('M_Sub_Yellow'); R1=2.05
    b.lathe([(R1-.12,.60),(R1+.12,.60),(R1+.12,.622),(R1+.009,.628),(R1+.009,.816),(R1+.12,.822),(R1+.12,.844),(R1-.12,.844),(R1-.12,.822),(R1-.009,.816),(R1-.009,.628),(R1-.12,.622)],96,mat=s,closed=True)   # I-section ring
    for i in range(8):
        a=22.5+45*i; X=RO('z',a); b.box((.52,.46,.034),(R1,0,.588),.006,g,X)                                                                                                       # base plates grouted on concrete
        for dx in(-.19,.19):
            for dy in(-.17,.17): b.hexb(.026,.036,(R1+dx,dy,.604),'z',p(st),X); b.cyl(.015,.075,(R1+dx,dy,.63),'z',.002,16,p(st),X)
        b.box((.105,.014,.186),(R1+.063,0,.722),.002,s,X); b.box((.105,.014,.186),(R1-.063,0,.722),.002,s,X)
    for i in range(4):
        a=45+90*i-22.5+22.5-45; X=RO('z',a+0); A=(R1,0,.93); B=(.44,0,1.62); beam(p,A,B,.20,.24,s,.022) if 0 else p.mb.bx(0,np.linalg.norm(np.array(B)-A),-.10,.10,-.12,.12,.022,s,X@frame(A,B))
        b.box((.44,.30,.028),(R1,0,.857),.005,s,X); [b.prism([(-.21,0),(.16,0),(.13,.04),(-.17,.24)],.016,(R1,yy+.008,.868),'-y',s,X) for yy in(-.112,.112)]; b.box((.30,.022,.20),(.55,0,1.42),.004,s,X)
        [b.hexb(.014,.019,(R1+dx,dy,.8705),'z',p(st),X) for dx in(-.18,.18) for dy in(-.125,.125)]
    b.lathe([(.12,1.10),(.40,1.10),(.41,1.11),(.41,1.14),(.36,1.15),(.36,1.76),(.41,1.77),(.41,1.80),(.40,1.81),(.12,1.81)],80,mat=s,closed=True)
    b.lathe([(.10,1.812),(.46,1.812),(.466,1.818),(.466,1.857),(.46,1.863),(.33,1.866),(.31,1.88),(.23,2.06),(.21,2.10),(.19,ZHUB),(.08,ZHUB)],80,mat=g,closed=True)
    b.lathe([(.358,1.30),(.370,1.30),(.374,1.304),(.374,1.396),(.370,1.40),(.358,1.40)],80,mat=y,closed=True)
    for i in range(16): b.hexb(.017,.023,(.425,0,1.8625),'z',p(st),RO('z',22.5*i+11.25)); b.hexb(.013,.017,(.385,0,1.1005),'-z',p(st),RO('z',22.5*i+11.25))
    for i in range(4):                                                                                                                                                   # yellow guard hoops between legs
        X=RO('z',90*i+45); pt=[(2.05,-.62,.84),(2.05,-.62,1.24),(2.05,.62,1.24),(2.05,.62,.84)]; b.sweep(fillet(pt,.14,8),.036,20,y,xf=X); [b.box((.15,.15,.016),(2.05,yy,.849),.003,g,X) for yy in(-.62,.62)]
    out['SteelFrame']=p.done('A03_SteelFrame')
    # electrical entry
    p=P();b=p.mb;c=p('M_Sub_Blue'); X=RO('z',0)@TR(2.05,0,0); b.box((.50,.62,.44),(.0,0,1.115),.03,c,X); b.box((.46,.58,.05),(0,0,1.355),.018,c,X); [b.hexb(.010,.013,(sx*.195,sy,1.3795),'z',p(st),X) for sx in(-1,1) for sy in(-.24,0,.24)]
    b.box((.30,.20,.040),(0,0,.878),.004,g:=p('M_Sub_Galv'),X); b.lathe([(.05,0),(.125,0),(.13,.005),(.13,.025),(.10,.03),(.10,.075),(.05,.075)],48,(.249,0,1.10),'x',p(st),closed=True,xf=X); [b.hexb(.007,.009,(.273,.114*math.cos(k*math.pi/4+.39),1.10+.114*math.sin(k*math.pi/4+.39)),'x',p(st),X) for k in range(8)]
    out['ElectricalEntry']=p.done('A03_ElectricalEntry'); return out

# ------------------------------------------------------------------ A04 subsea electrical module (origin on seabed, long axis x)
PORTS=[(-1,.0),(-1,-.36),(1,.0)]           # (side, y)
XP=1.10+.155; ZP=.66
def subsea():
    o={}; st='M_Steel_Stainless'; p=P();b=p.mb;c=p('M_Sub_Blue');g=p('M_Sub_Galv');y=p('M_Sub_Yellow_Low')
    for yy in(-.62,.62): b.box((2.5,.34,.06),(0,yy,.02),.018,g); [b.box((.16,.10,.20),(x,yy*.80,.145),.006,g) for x in(-.8,0,.8)]; b.box((2.3,.10,.10),(0,yy*.80,.285),.010,g); [b.hexb(.014,.018,(x+dx,yy+.09*np.sign(yy),.0495),'z',p(st)) for x in(-.8,0,.8) for dx in(-.07,.07)]
    for yy in(-.79,.79): b.box((.62,.05,.07),(0,yy,.105),.018,p('M_Anode_Zinc')); [b.box((.04,.03,.06),(x,yy,.075),.003,g) for x in(-.27,.27)]
    o['Skid']=p.done('A04_Skid')
    p=P();b=p.mb;c=p('M_Sub_Blue');g=p('M_Sub_Galv')
    b.box((2.20,1.16,.56),(0,0,.615),.045,c); b.box((2.30,1.26,.05),(0,0,.912),.014,c); b.box((2.26,1.22,.012),(0,0,.942),.002,p('M_Rubber')); b.box((2.30,1.26,.060),(0,0,.977),.018,c)
    V=[];lv=[(1.06,.545,1.004),(1.03,.515,1.060),(.98,.465,1.098),(.90,.385,1.112)]                                                                                             # heavy crowned cover
    def rr(a,b_,r,n=7): return [(sx*(a-r)+r*math.cos(t),sy*(b_-r)+r*math.sin(t)) for sx,sy,t0 in((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)) for t in np.radians(np.linspace(t0,t0+90,n+1))]
    for i,(a,b_,z) in enumerate(lv): V+=[(*q,z) for q in rr(a,b_,.16-.02*i)]
    n=32;V=np.array(V);K=np.arange(n);K2=(K+1)%n;Q=np.concatenate([np.stack([i*n+K,i*n+K2,(i+1)*n+K2,(i+1)*n+K],1) for i in range(3)]); V=np.vstack([V,(0,0,1.004),(0,0,1.112)]); T=np.concatenate([np.stack([np.full(n,4*n),K2,K],1),np.stack([np.full(n,4*n+1),3*n+K,3*n+K2],1)])
    F=np.vstack([T,np.array([[0,0,0]])[:0]]); N=autoN(V,Q,45);TN=np.zeros((len(T),3,3));TN[:n,:,2]=-1;TN[n:,:,2]=1; b.add(V,Q,N,MB.buv(V[Q],N),T,TN,V[T][:,:,:2],c)
    for x in np.linspace(-1.02,1.02,8): [ (b.cyl(.028,.004,(x,yy,1.0055),'z',.001,24,p('M_Rubber')),b.hexb(.0165,.020,(x,yy,1.009),'z',p(st))) for yy in(-.587,.587)]
    for yy in np.linspace(-.38,.38,4): [ (b.cyl(.028,.004,(x,yy,1.0055),'z',.001,24,p('M_Rubber')),b.hexb(.0165,.020,(x,yy,1.009),'z',p(st))) for x in(-1.105,1.105)]
    for yy in(-1,1):
        for x in(-.62,0,.62): b.box((.09,.03,.44),(x,yy*.590,.635),.010,c)
    for s_,yy in PORTS:
        ax='x' if s_>0 else '-x'; b.box((.05,.30,.34),(s_*1.115,yy,ZP),.010,p('M_Sub_Yellow_Low')); b.lathe([(.05,0),(.135,0),(.14,.005),(.14,.026),(.135,.031),(.108,.034),(.104,.06),(.104,.112),(.108,.116),(.05,.116)],52,(s_*1.139,yy,ZP),ax,p(st),closed=True); [b.hexb(.0075,.009,(s_*1.1695,yy+.122*math.cos(k*math.pi/4+.39),ZP+.122*math.sin(k*math.pi/4+.39)),ax,p(st)) for k in range(8)]
    yy=.36; b.box((.05,.30,.34),(-1.115,yy,ZP),.010,p('M_Sub_Yellow_Low')); b.lathe([(0,0),(.135,0),(.14,.005),(.14,.026),(.135,.031),(.11,.034),(.11,.075),(.10,.085),(0,.085)],52,(-1.139,yy,ZP),'-x',p('M_Rubber'))   # blanked spare port
    o['Enclosure']=p.done('A04_Enclosure')
    p=P();b=p.mb;y=p('M_Sub_Yellow_Low')
    for yy in(-.86,.86): b.sweep(fillet([(-1.08,yy,.04),(-1.08,yy,1.22),(1.08,yy,1.22),(1.08,yy,.04)],.20,9),.042,24,y); b.sweep([(-1.079,yy,.62),(1.079,yy,.62)],.032,20,y)
    for x in(-.62,.62): b.sweep([(x,-.86,1.22),(x,.86,1.22)],.036,20,y)
    for x in(-1.08,1.08): [b.box((.20,.17,.024),(x,yy*.80,.060),.005,p('M_Sub_Galv')) for yy in(-1.03,1.03)]
    o['ProtectiveRails']=p.done('A04_ProtectiveRails'); return o
def halfshell(rc):
    """articulated cable protection segment along +x, pitch .30"""
    p=P();b=p.mb;q=[(rc+.002,0),(rc+.045,0),(rc+.055,.012),(rc+.055,.055),(rc+.030,.075),(rc+.026,.235),(rc+.034,.250),(rc+.034,.318),(rc+.028,.326),(rc+.002,.326)]; b.lathe(q,28,(0,0,0),'x',p('M_Sub_Float'),closed=True)
    for s_ in(-1,1): b.box((.13,.040,.028),(.15,s_*(rc+.036),0),.005,p('M_Sub_Float')); [b.hexb(.007,.009,(.15+dx,s_*(rc+.043),.0135),'z',p('M_Steel_Stainless')) for dx in(-.04,.04)]
    return p.done('A04_CableProtectionSegment')
def floatmod(rc):
    p=P();b=p.mb; R=.24; b.lathe([(rc+.001,-.30),(R-.06,-.30),(R-.015,-.285),(R,-.24),(R,-.022),(R-.018,-.008),(R-.018,.008),(R,.022),(R,.24),(R-.015,.285),(R-.06,.30),(rc+.001,.30)],48,ax='x',mat=p('M_Sub_Float'),closed=True); [b.tube(R+.006,R-.004,.045,(x,0,0),'x',.002,48,p('M_Rubber')) for x in(-.17,.125)]
    [b.box((.05,.03,.025),(x,0,R+.012),.004,p('M_Steel_Stainless')) for x in(-.1475,.1475)]; return p.done('A04_CableFloat')
