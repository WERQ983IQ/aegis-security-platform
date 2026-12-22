"""python build.py <tex dir> <out.blend>  -> OWP01_Ocean_Wave_Power.blend"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,materials
from geo import *
TEX,OUT=sys.argv[1],sys.argv[2]; bpy.ops.wm.read_factory_settings(use_empty=True); materials.make(TEX); W=materials.world(TEX)
import modules as m
sc=bpy.context.scene; sc.name='Integrated_Cutaway'; sc.world=W; sc.unit_settings.system='METRIC'; ZS=-25.; rng=np.random.default_rng(11)
C={n:coll(n) for n in('01_Buoy','02_PowerModule','03_SeabedFoundation','04_Electrical','05_Seafloor','06_Water','07_Lighting','08_Cameras')}
def sub(n,p): return coll(n,C[p])
def put(name,p,c,**k): return ob(name,p.done(name) if isinstance(p,P) else p,c,**k)
def split(name,s,cf,cr):
    for p,c,t in((s.F,cf,''),(s.R,cr,'_Sector')):
        if p.mb.n: put(name+t,p,c)
# ---------------------------------------------------------------- 01 buoy (origin: axis at still water level)
B=sub('01_Hull_Fixed','01_Buoy');BR=sub('01_Hull_Sector_Removable','01_Buoy'); h=m.hull(); split('BUOY_Hull_Shell',h['Shell'],B,BR); split('BUOY_Hull_Frames',h['Frames'],B,BR); split('BUOY_Hull_Flanges',h['Flanges'],B,BR); split('BUOY_Deck_AntiSlip',m.deck(),B,BR)
HATCH,RAIL,EYE,NAV,CONN,SLEEVE,COVER=m.hatch(),m.rail(),m.eye(),m.navlight(),m.connector(),m.bendsleeve(),m.cover()
q=lambda a:BR if m.D(a)<0 else B
tilt=math.atan(.13/2.2)
def ondeck(name,me,r,a,dz=0,spin=0):
    M=Matrix(m.RZ(r,a,m.DZ(r)+dz))@Matrix.Rotation(tilt,4,'Y')@Matrix.Rotation(math.radians(spin),4,'Z'); o=ob(name,me,q(a)); o.matrix_world=M; return o
for i,a in enumerate(m.HATCHQ): ondeck(f'BUOY_AccessHatch_{i+1}',HATCH,2.58,a,.012)
for i,a in enumerate(m.QC): ob(f'BUOY_Handrail_{i+1}',RAIL,q(a),(0,0,0),a)
for i,a in enumerate((0.01,90,180,270-7)): ondeck(f'BUOY_LiftingEye_{i+1}',EYE,1.98 if i<3 else 1.98,a if i else 4,0,90)
ob('BUOY_BoardingLadder',m.ladder(),B,(0,0,0),264)
V_=m.vent(); [ondeck(f'BUOY_Vent_{i+1}',V_,3.02,a,0,sp) for i,(a,sp) in enumerate(((90,0),(180,0)))]
# ---------------------------------------------------------------- 02 power conversion module
PF=sub('02_Module_Fixed','02_PowerModule');PC=sub('02_Housing_Cover_Removable','02_PowerModule');PR=sub('02_Rod_and_Tendon','02_PowerModule')
split('PCM_Housing',m.housing(),PF,PC); put('PCM_TurretLid',m.lid(),PF); ZL_=m.ZT+.004
for k,me in m.internals().items(): put('PCM_'+k,me,PF)
split('PCM_TensionCylinder',m.cylinder_(),PF,PC); put('PCM_MainRod',m.rod(),PR); ZF=ZS+m.ZHUB; put('PCM_Tendon',m.tendon(ZF),PR)
def onlid(name,me,r,a,z,spin=0): return ob(name,me,PF,tuple(m.RZ(r,a,0)[:3,3]+[0,0,z]),a+spin)
onlid('PCM_NavigationLight',NAV,0,0,ZL_+.2325); 
for i,a in enumerate((45,135,225,315)): o=ob(f'PCM_LidEye_{i+1}',EYE,PF); r=.86; z=ZL_+np.interp(r,[.70,.96],[.165,.075]); o.matrix_world=Matrix(m.RZ(r,a,z-.004))@Matrix.Rotation(math.atan(.09/.26),4,'Y')@Matrix.Rotation(math.radians(90),4,'Z')
for i,a in enumerate((-45,75,195)): ob(f'PCM_InspectionCover_{i+1}',COVER,PC if a<0 else PF,(m.RH_*math.cos(math.radians(a)),m.RH_*math.sin(math.radians(a)),2.02+.0),a)
# ---------------------------------------------------------------- 05 seafloor
comp=[(rng.uniform(5,17),rng.uniform(0,2*math.pi),rng.uniform(0,6.28)) for _ in range(9)]; BX=np.array([7.2,-11.8]); YAW=math.atan2(BX[1],BX[0])
sst=lambda e0,e1,x:(lambda t:t*t*(3-2*t))(np.clip((x-e0)/(e1-e0),0,1))
def hs(x,y):
    """seabed relief relative to ZS: broad undulation, sharp-crested wave ripples, scour collar at the foundation"""
    x=np.asarray(x,float);y=np.asarray(y,float); b=sum(.042*l/11*np.sin(2*math.pi/l*(x*math.cos(a)+y*math.sin(a))+p) for l,a,p in comp)
    ph=2*math.pi/.86*(x*.93+y*.37+.34*np.sin(x*.31+y*.62)+.22*np.sin(y*.83-x*.21+1.3)+.07*np.sin(y*2.3+x*.6)); am=.020+.010*np.sin(x*.27+1)*np.sin(y*.23+.4); rp=am*(1.25*(1-np.abs(np.sin(ph/2)))**1.25*2-1.1)
    R=np.hypot(x,y); u=np.array([math.cos(YAW),math.sin(YAW)]); lx=(x-BX[0])*u[0]+(y-BX[1])*u[1]; ly=-(x-BX[0])*u[1]+(y-BX[1])*u[0]; Rb=np.maximum(np.abs(lx)-1.35,0)**2+np.maximum(np.abs(ly)-.95,0)**2; k=sst(3.15,5.6,R)*sst(0,1.5,np.sqrt(Rb))
    return (b+rp)*k-.07*np.exp(-((R-3.9)/.5)**2)+.03*np.exp(-((R-3.3)/.3)**2)
H=20.; n=400; g=np.linspace(-H,H,n+1); X,Y=np.meshgrid(g,g,indexing='ij'); Z=ZS+hs(X,Y); p=P(); G=np.arange((n+1)**2).reshape(n+1,n+1)
V=[np.stack([X,Y,Z],-1).reshape(-1,3)]; Qt=np.stack([G[:-1,:-1],G[1:,:-1],G[1:,1:],G[:-1,1:]],-1).reshape(-1,4); per=np.r_[G[:-1,0],G[-1,:-1],G[:0:-1,-1],G[0,:0:-1]]; np_=len(per); T0=V[0][per]
f=np.r_[1-np.cumsum(np.r_[0,np.full(34,1/34)])][1:-1]; f=np.unique(np.r_[f,[.095,.105,.255,.265,.395,.405,.635,.645,.795,.805]])[::-1]; ZB_=-29.5; ang=np.arange(np_)/np_*2*math.pi
def pn(seed,k0,k1): r=np.random.default_rng(seed); return sum(r.uniform(.4,1)*np.sin(ang*k+r.uniform(0,6.28)) for k in r.integers(k0,k1,14))/5
lay=lambda v:np.select([v<.10,v<.26,v<.40,v<.64,v<.80],[.02,.10,.05,.16,.11],.07); out=[]
nx_=np.zeros((np_,2)); o_=T0[:,:2]; nx_[np.abs(o_[:,1]+H)<1e-9]+=(0,-1); nx_[np.abs(o_[:,0]-H)<1e-9]+=(1,0); nx_[np.abs(o_[:,1]-H)<1e-9]+=(0,1); nx_[np.abs(o_[:,0]+H)<1e-9]+=(-1,0)
rows=[per]; cnt=len(V[0])
for v in f: d=lay(v)+.030*pn(int(v*1000)//60,20,190)+.022*pn(3+int(v*997)//17,60,420); d=np.clip(d,.0,.3)*min(1,(1-v)/.05); z=ZB_+(T0[:,2]-ZB_)*v; V.append(np.c_[T0[:,:2]-nx_*d[:,None],z]); rows.append(cnt+np.arange(np_)); cnt+=np_
V.append(np.c_[T0[:,:2],np.full(np_,ZB_)]); rows.append(cnt+np.arange(np_)); cnt+=np_; V.append(np.array([[0,0,ZB_]])); V=np.concatenate(V); K=np.arange(np_);K2=(K+1)%np_
Qs=np.concatenate([np.stack([b_[K],b_[K2],a_[K2],a_[K]],1) for a_,b_ in zip(rows,rows[1:])]); Tb=np.stack([np.full(np_,cnt),rows[-1][K2],rows[-1][K]],1)
NT_=autoN(V,Qt,60);NS=autoN(V,Qs,50); per_u=np.arange(np_+1)*(2*H/n); US=np.concatenate([np.stack([np.c_[per_u[:-1],V[b_[K],2]],np.c_[per_u[1:],V[b_[K2],2]],np.c_[per_u[1:],V[a_[K2],2]],np.c_[per_u[:-1],V[a_[K],2]]],1) for a_,b_ in zip(rows,rows[1:])]); US[...,1]-=ZB_
p.mb.add(V,np.vstack([Qt,Qs]),np.concatenate([NT_,NS]),np.concatenate([V[Qt][:,:,:2],US]),Tb,np.broadcast_to([0,0,-1.],(np_,3,3)),V[Tb][:,:,:2],mat=0); p.mb.QM[-1]=np.r_[np.full(len(Qt),p('M_Sand')),np.full(len(Qs),p('M_Strata'))]; p.mb.TM[-1]=np.full(np_,p('M_Strata')); put('SEA_Seafloor_Block',p,C['05_Seafloor'])
p=P(); p.mb.box((40.7,40.7,.36),(0,0,ZB_-.17),.02,p('M_Plinth_Dark')); put('SEA_Plinth',p,C['05_Seafloor'])
# ---------------------------------------------------------------- 03 foundation / 04 electrical
for k,me in m.foundation().items(): put('FND_'+k,me,C['03_SeabedFoundation'],loc=(0,0,ZS))
for i in range(4): a=math.radians(22.5+22.5+90*i); ob(f'FND_LiftingEye_{i+1}',EYE,C['03_SeabedFoundation'],(2.86*math.cos(a),2.86*math.sin(a),ZS+.452),math.degrees(a)+90,rot=None).rotation_euler=(Matrix.Rotation(a,4,'Z')@Matrix.Rotation(math.atan(.24/.57),4,'Y')@Matrix.Rotation(math.pi/2,4,'Z')).to_euler()
EL=C['04_Electrical']; SX=m.subsea(); group('ELE_Module',{k:v for k,v in SX.items()},EL,(BX[0],BX[1],ZS),math.degrees(YAW)); BM=TR(BX[0],BX[1],ZS)@RO('z',math.degrees(YAW)); loc=lambda x,y,z:(BM@np.array([x,y,z,1]))[:3]
RC=.055
def mate(name,M): 
    for t,me in(('Connector',CONN),('BendSleeve',SLEEVE)): o=ob(f'{name}_{t}',me,EL); o.matrix_world=Matrix(M@(TR(-.185,0,0) if t=='BendSleeve' else np.eye(4)))
mate('ELE_Umbilical_Top',TR(.36,-.36,m.ZN-.0455)@RO('y',-90)); mate('ELE_Umbilical_End',BM@TR(-1.2555,-.36,m.ZP)); mate('ELE_Link_End',BM@TR(-1.2555,0,m.ZP)); mate('ELE_Export_Start',BM@TR(1.2555,0,m.ZP)@RO('z',180)); mate('ELE_Link_Start',TR(2.05+.3245,0,ZS+1.10)@RO('z',180))
u=np.array([math.cos(YAW),math.sin(YAW)]); w=np.array([-u[1],u[0]])
def cable(name,pts,col=EL):
    q_=np.array(pts,float); c,s=spline(q_,0); t=np.linspace(0,s[-1],900); q_=c(t); fl=ZS+hs(q_[:,0],q_[:,1])+RC*.72; q_[:,2]=np.maximum(q_[:,2],fl); q_=resample(q_,.11); k=np.array([1,2,1.])/4
    for _ in range(3): q_[1:-1]=(q_[:-2]+2*q_[1:-1]+q_[2:])/4
    p=P(); p.mb.sweep(q_,RC,20,p('M_PE_Jacket')); put(name,p,col); return q_
gz=lambda x,y:ZS+float(hs(x,y))+RC*.7
def gp(s_,o_): x,y=u*s_+w*o_; return (x,y,gz(x,y))
def up(s_,o_,z): x,y=u*s_+w*o_; return (x,y,z)
L=float(np.linalg.norm(BX)); e1=loc(-1.254-.17,-.36,m.ZP);e2=loc(-2.15,-.36,m.ZP-.03)
um=cable('ELE_Umbilical',[(.36,-.36,m.ZN-.21),(.36,-.36,m.ZN-.95),up(.62,.05,-11.4),up(1.75,.2,-15.7),up(3.25,.25,-17.75),up(4.9,.1,-16.7),up(6.5,-.2,-18.7),up(7.7,-.45,-22.0),up(8.5,-.65,-24.35),gp(9.2,-.75),gp(9.9,-.72),gp(L-3.1,-.50),tuple(e2),tuple(e1)])
f1=np.array([2.373+.17,0,ZS+1.10]); d1=loc(-1.254-.17,0,m.ZP);d2=loc(-2.15,0,m.ZP-.03); s3=loc(-3.3,.25,0)
cable('ELE_LinkCable',[tuple(f1),(3.35,0,ZS+1.06),(4.35,-.10,ZS+.42),(5.3,-.55,gz(5.3,-.55)),(6.35,-1.9,gz(6.35,-1.9)),(6.75,-4.,gz(6.75,-4.)),(6.45,-6.4,gz(6.45,-6.4)),(s3[0],s3[1],gz(*s3[:2])),tuple(d2),tuple(d1)])
x1=loc(1.254+.17,0,m.ZP);x2=loc(2.15,0,m.ZP-.03);x3=loc(3.3,.1,0); ex=cable('ELE_ExportCable',[tuple(x1),tuple(x2),(x3[0],x3[1],gz(*x3[:2])),(10.1,-16.2,gz(10.1,-16.2)),(10.7,-17.9,gz(10.7,-17.9)),(10.85,-19.,gz(10.85,-19.)),(10.85,-20.35,gz(10.85,-19.9))])
p=P();b=p.mb;Xc=frame(ex[-1],ex[-1]+(ex[-1]-ex[-2])); Xc=Xc@TR(-.004,0,0); b.cyl(.049,.045,(0,0,0),'x',.001,40,p('M_Steel_Zinc'),Xc); b.cyl(.043,.085,(0,0,0),'x',.001,40,p('M_Rubber'),Xc)
for i in range(3): X_=Xc@RO('x',120*i)@TR(0,.0215,0); b.cyl(.0185,.125,(0,0,0),'x',.001,28,p('M_XLPE'),X_); b.cyl(.0105,.165,(0,0,0),'x',.001,20,p('M_Copper'),X_)
put('ELE_ExportCable_SectionEnd',p,EL)
def along(q_,s_):
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q_,axis=0),axis=1))]; f_=lambda t:np.array([np.interp(t,s,q_[:,i]) for i in range(3)]); return frame(f_(s_-.10),f_(s_+.10)),f_(s_)
def place(me,q_,s_,name,off=0): M,c=along(q_,s_); M=M.copy(); M[:3,3]=c-M[:3,0]*off; o=ob(name,me,EL); o.matrix_world=Matrix(M)
sL=np.r_[0,np.cumsum(np.linalg.norm(np.diff(um,axis=0),axis=1))]; ds=um[:,:2]@u; FL=m.floatmod(RC);HS=m.halfshell(RC); s0=sL[np.argmax(ds>4.0)]; [place(FL,um,s0+.92*i,f'ELE_CableFloat_{i+1}') for i in range(6)]
sa,sb=sL[np.argmax(ds>7.9)],sL[np.argmax(ds>10.5)]; NH=int((sb-sa)/.335); [place(HS,um,sa+.335*i,f'ELE_CableProtection_{i+1:02d}',.165) for i in range(NH)]
print('segments',NH)
# rocks, gravel, plants
RK=[]; paths=np.vstack([um[um[:,2]<ZS+2.5],ex])[:,:2]; lk=bpy.data.objects['ELE_LinkCable'].data; lv=np.empty(len(lk.vertices)*3); lk.vertices.foreach_get('co',lv); paths=np.vstack([paths,lv.reshape(-1,3)[::20,:2]])
for i,sz in enumerate(((1.25,.95,.62),(1.0,.75,.70),(.80,.66,.42),(.55,.42,.34),(.36,.30,.22))): p=P(); rock(p,np.random.default_rng(40+i),sz,p('M_Slate'),(46,38,30,22,14)[i]); RK.append(p.done(f'A05_SlateRock_{i+1}'))
cl=[(-12.5,-13.5,1.),(13.2,8.5,1.1),(-13.,9.,1.),(1.2,-15.6,.72),(-6.8,-8.,.55),(16.2,-3.2,.75),(6.5,13.5,.9)]; pos=[]; k_=0; RB=[.95,.8,.62,.42,.28]
def clear(x,y,r): return max(abs(x),abs(y))<H-.7-r and math.hypot(x,y)>4.2+r and np.min(np.hypot(*(paths-[x,y]).T))>r+.55 and np.hypot(*(BX-[x,y]))>2.3+r
for cx,cy,s_ in cl:
    for i,(ki,off) in enumerate(((0,0),(1,1.35),(2,1.7),(3,1.75),(3,2.1),(4,1.6),(4,2.2),(4,2.5))):
        for _ in range(40):
            a=rng.uniform(0,6.28); x,y=cx+off*s_*math.cos(a),cy+off*s_*math.sin(a); sc_=s_*rng.uniform(.9,1.2)
            if clear(x,y,RB[ki]*sc_) and all(math.hypot(x-a_,y-b_)>.86*(RB[ki]*sc_+r_) for a_,b_,r_ in pos): break
        else: continue
        o=ob(f'SEA_SlateRock_{k_:03d}',RK[ki],C['05_Seafloor'],(x,y,ZS+float(hs(x,y))+(.10,.16,.06,.05,.03)[ki]*sc_),math.degrees(rng.uniform(-.5,.5)+(0 if i%2 else 3.14))); o.scale=(sc_,)*3; pos.append((x,y,RB[ki]*sc_)); k_+=1
print('rocks',k_); gc=[(c_[0]+rng.uniform(-1.5,1.5),c_[1]+rng.uniform(-1.5,1.5)) for c_ in cl for _ in range(2)]+[(13.2,-15.),(-2,-6.4),(9.6,-10.4)]
for i,(cx,cy) in enumerate(gc):
    p=P();mt=p('M_Gravel');n_=0
    while n_<170:
        r_=abs(rng.normal())*1.0;a=rng.uniform(0,6.28);x,y=cx+r_*math.cos(a)*1.4,cy+r_*math.sin(a); s_=min(.085,.018+rng.exponential(.016)); n_+=1
        if max(abs(x),abs(y))>H-.2 or math.hypot(x,y)<3.6 or np.min(np.hypot(*(paths-[x,y]).T))<.16+s_ or np.hypot(*(BX-[x,y]))<1.9: continue
        pebble(p,rng,np.array([x,y,ZS+float(hs(x,y))+s_*.18]),s_,mt,3 if s_>.05 else 2)
    if p.mb.n: put(f'SEA_Gravel_{i+1:02d}',p,C['05_Seafloor'])
def plant(seed,mat,n_,hh):
    r=np.random.default_rng(seed); p=P(); mt=p(mat)
    for _ in range(n_):
        a=r.uniform(0,6.28);L_=hh*r.uniform(.55,1.1);w0=r.uniform(.014,.030)*hh/.8; t=np.linspace(0,1,14); le=r.uniform(.15,.55)*L_; ph=r.uniform(0,6.28); d=np.array([math.cos(a),math.sin(a),0]);e=np.array([-d[1],d[0],0]); tw=r.uniform(-1.6,1.6)
        c=np.outer(le*t**1.8+.04*np.sin(t*7+ph)*t,d)+np.outer(L_*t*(1-.18*t),[0,0,1])+np.array([r.normal(0,.05),r.normal(0,.05),-.03]); wd=w0*np.sin(np.pi*np.clip(t*.93+.07,0,1))**.6*(1+.18*np.sin(t*24+ph)); s_=np.outer(np.cos(tw*t),e)+np.outer(np.sin(tw*t),d)
        nn=unit(np.cross(np.gradient(c,axis=0),s_)); v=np.stack([c-s_*wd[:,None],c+nn*wd[:,None]*.25,c+s_*wd[:,None]],1).reshape(-1,3); i_=np.arange(13)*3; Q=np.vstack([np.stack([i_+j,i_+j+1,i_+j+4,i_+j+3],1) for j in(0,1)]); N=autoN(v,Q,80); U=np.stack([np.stack([(Q[:,j]%3)*w0,(Q[:,j]//3)/13*L_],1) for j in range(4)],1); p.mb.add(v,Q,N,U,mat=mt)
    return p.done(f'VEG_Algae_{seed}')
PL=[plant(1,'M_Algae_Olive',16,.75),plant(2,'M_Algae_Brown',11,1.05),plant(3,'M_Algae_Olive',22,.42)]; k_=0
for x,y,r_ in pos:
    for _ in range(rng.integers(0,3)):
        a=rng.uniform(0,6.28); xx,yy=x+r_*1.02*math.cos(a),y+r_*1.02*math.sin(a)
        if clear(xx,yy,.1): ob(f'VEG_Plant_{k_:03d}',PL[rng.integers(3)],C['05_Seafloor'],(xx,yy,ZS+float(hs(xx,yy))),math.degrees(rng.uniform(0,6.28))).scale=(rng.uniform(.7,1.15),)*3; k_+=1
print('plants',k_)
# ---------------------------------------------------------------- 06 water
wr=np.random.default_rng(5); wv=[]
for i in range(110): l=1.3*(38/1.3)**(wr.random()**1.05); a=math.radians(28)+wr.normal(0,.30+.55*(1.3/l)**.3); wv.append((l,a,wr.uniform(0,6.28),.0040*l**.90))
def eta(x,y,sp=0.):
    z=np.full(np.broadcast(x,y).shape,-.26)
    for l,a,ph,A in wv: t=2*math.pi/l*(x*math.cos(a)+y*math.sin(a))+ph; z=z+A*(np.sin(t)+.18*np.sin(2*t+1.57))*(1-sst(.12,.33,np.asarray(sp)/l))
    return z
def water(name,mat,t0,t1,nth,rb,nr,bottom,amp=1.,pw=1.):
    """closed water body; its inner boundary follows the hull skin, so no water enters the dry interior"""
    full=t1-t0>=360; th=np.radians(np.unique(np.round(np.r_[np.linspace(t0,t1,nth+1)[:-1 if full else None],[a for a in(45,135,225,315) if t0<a<t1]],6))); c_,s_=np.cos(th),np.sin(th); Rb=rb(th); j=len(th)
    r=np.full(j,4.48)
    for _ in range(12): z=eta(r*c_,r*s_)*amp; r=m.Rhull(z)-.02
    f=np.linspace(0,1,nr); sg=[]
    if pw==1: rad=r+(Rb-r)*(f[:,None]**1.35)
    else: rad=r*(Rb/r)**f[:,None]
    sp=np.maximum(np.gradient(rad,axis=0),rad*(th[1]-th[0])); Zs=eta(rad*c_,rad*s_,sp)*amp; Zs[0]=z; rows=[(rad[i],Zs[i]) for i in range(nr)]; k0=nr
    fb=np.linspace(0,1,24 if not full else 2); rl=.05
    for v in fb: q_=Rb*(1-v)+rl*v; rows.append((q_,bottom(q_*c_,q_*s_)))
    lo=[(.05,m.ZN-.03),(.605,m.ZN-.03),(.605,-6.02),(.65,-5.85),(.995,-5.02),(1.035,-4.84),(1.035,m.ZB-.07),(1.58,m.ZB-.07),(1.58,m.ZB+.02)]; rows+=[(np.full(j,a),np.full(j,b)) for a,b in lo]
    zz=np.linspace(m.ZB+.06,0,34)[:-1]
    for z_ in zz: v=(z_-zz[0])/(0-zz[0]); zq=zz[0]+(z-zz[0])*v; rows.append((m.Rhull(zq)-.02,zq))
    M_=len(rows); Vw=np.stack([np.stack([a*c_,a*s_,b],1) for a,b in rows],1).reshape(-1,3); J,K_=np.meshgrid(np.arange(j if full else j-1),np.arange(M_),indexing='ij');J=J.ravel();K_=K_.ravel();J2=(J+1)%j;K3=(K_+1)%M_
    Q=np.stack([J*M_+K_,J2*M_+K_,J2*M_+K3,J*M_+K3],1)[:,::-1]; N=autoN(Vw,Q,50); p=P(); mt=p(mat); T=TN=TU=None
    if not full:
        T=[];TN=[]
        for jj,e_ in((0,(math.sin(th[0]),-math.cos(th[0]),0)),(j-1,(-math.sin(th[-1]),math.cos(th[-1]),0))): L_=[Vector((float(a[jj]),float(b[jj]),0)) for a,b in rows]; t=np.array(tessellate_polygon([L_])); T.append(t+jj*M_); TN.append(np.broadcast_to(e_,(len(t),3,3)))
        T=np.vstack(T);TN=np.concatenate(TN); TU=MB.buv(Vw[T],TN)
    U=MB.buv(Vw[Q],N); p.mb.add(Vw,Q,N,U,T,TN,TU,mat=mt); me=p.done(name); at=me.attributes.new('foam','FLOAT','POINT'); fo=np.zeros((j,M_)); R_=np.stack([a for a,_ in rows],1); fo[:,:nr]=np.exp(-((R_[:,:nr]-R_[:,:1])/.30))*.55; at.data.foreach_set('value',fo.ravel()); return me
sq=lambda t:19.975/np.maximum(np.abs(np.cos(t)),np.abs(np.sin(t))); wd=sub('06_Water_Diorama','06_Water'); ws=sub('06_Water_OpenSea','06_Water')
put('WATER_Diorama_Section',water('WATER_Diorama_Section','M_Water_Diorama',0,270,300,sq,90,lambda x,y:ZS+hs(x,y)-.03-2e-5*(x*x+y*y)),wd); put('WATER_OpenSea',water('WATER_OpenSea','M_Water_Sea',0,360,420,lambda t:np.full(len(t),3500.),330,lambda x,y:np.full(np.shape(x),-70.),1.15,2),ws); wc=sub('06_Water_Underwater_View','06_Water'); o=ob('WATER_OpenSea_ClearView',bpy.data.objects['WATER_OpenSea'].data,wc); o.material_slots[0].link='OBJECT'; o.material_slots[0].material=bpy.data.materials['M_Water_Clear']

# ---------------------------------------------------------------- 07 lighting / 08 cameras / scenes
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'studio.py')).read())
bpy.data.orphans_purge(do_recursive=True); bpy.ops.file.pack_all(); bpy.context.preferences.filepaths.save_version=0; bpy.ops.wm.save_as_mainfile(filepath=OUT,compress=True)
print('OBJECTS',len(bpy.data.objects),'MESHES',len(bpy.data.meshes),'MB',round(os.path.getsize(OUT)/1e6,1))
