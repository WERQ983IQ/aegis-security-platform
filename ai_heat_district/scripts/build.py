"""AI HEAT DISTRICT - scene assembly.  python build.py <texdir> <out.blend>"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy, math, numpy as np, random
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
import materials, modules as m
from modules import P
from lib import *
TEX,OUT=sys.argv[1],sys.argv[2]
sc=bpy.context.scene; sc.name='AI_Heat_District'; sc.unit_settings.system='METRIC'
materials.make(TEX); W=materials.world(TEX); sc.world=W; rnd=random.Random(4)
C={n:coll(n) for n in('01_DataCenter','02_HeatRecovery','03_DistrictNetwork','04_Residential','05_Ground','06_Overlay','07_Studio','08_Cameras')}
def sub(n,p): return coll(n,C[p])
DCs=sub('DC_Shell','01_DataCenter');DCf=sub('DC_FrontFacade_Removable','01_DataCenter');DCr=sub('DC_Roof_Removable','01_DataCenter');DCi=sub('DC_Interior','01_DataCenter')
HRs=sub('HR_Shell','02_HeatRecovery');HRf=sub('HR_FrontFacade_Removable','02_HeatRecovery');HRr=sub('HR_Roof_Removable','02_HeatRecovery');HRe=sub('HR_Equipment','02_HeatRecovery');HRp=sub('HR_Piping','02_HeatRecovery');HRt=sub('HR_ThermalStore','02_HeatRecovery')
Gf=sub('G_Terrain_Fixed','05_Ground');Gc=sub('G_Terrain_Section_Removable','05_Ground');Gl=sub('G_Landscape','05_Ground')
def put(name,p,c,**k): return ob(name,p.done(name),c,**k)

# =============================================================== 05 GROUND
X0,X1,Y0,Y1=-48,48,-32,32; NX=-24; NY=-28
Lp=[(X0,Y0),(NX,Y0),(NX,NY),(X1,NY),(X1,Y1),(X0,Y1)]
def strata(name,poly,z0,z1,mat,c):
    p=P();p.mb.prism(poly,z1-z0,(0,0,z0),'z',p(mat));return put(name,p,c)
strata('G_Earth',Lp,-4,-.65,'M_Earth',Gf); strata('G_Subbase',Lp,-.6499,-.1501,'M_Subbase',Gf)
R=lambda a,b,c,d:[(a,c),(b,c),(b,d),(a,d)]
strata('G_TrenchFloor',R(NX+.001,X1,Y0,NY-.001),-4,-2.7501,'M_Earth',Gf)
p=P(); n=145; xs=np.linspace(NX+.001,X1,n); ys=np.linspace(Y0,NY-.001,9); rg=np.random.default_rng(2)    # sand bed, gently levelled
zt=-2.40+rg.normal(0,.006,(9,n)); zt[:,0]=zt[:,-1]=-2.40; zt[0]=zt[-1]=-2.40
V=[(x,y,zt[j,i]) for j,y in enumerate(ys) for i,x in enumerate(xs)]; id_=lambda j,i:j*n+i
Q=[[id_(j,i),id_(j,i+1),id_(j+1,i+1),id_(j+1,i)] for j in range(8) for i in range(n-1)]; V=np.array(V);Q=np.array(Q); f=len(V)
per=[id_(0,i) for i in range(n)]+[id_(j,n-1) for j in range(1,9)]+[id_(8,i) for i in range(n-2,-1,-1)]+[id_(j,0) for j in range(7,0,-1)]
VB=V[per].copy();VB[:,2]=-2.75; k=len(per); q2=np.array([[per[i],per[(i+1)%k],f+(i+1)%k,f+i] for i in range(k)]); VV=np.vstack([V,VB,[[12,-30,-2.75]]])
nt=np.array([(0,-1,0)]*(n-1)+[(1,0,0)]*8+[(0,1,0)]*(n-1)+[(-1,0,0)]*8,float); p.mb.add(VV,np.vstack([Q,q2]),np.vstack([np.tile((0,0,1.),(len(Q),4,1)),np.repeat(nt[:,None],4,1)]),np.vstack([V[Q][:,:,:2],MB.buv(VV[q2],np.repeat(nt[:,None],4,1))]),
   np.array([[f+i,f+(i+1)%k,f+k] for i in range(k)]),np.tile((0,0,-1.),(k,3,1)),VV[np.array([[f+i,f+(i+1)%k,f+k] for i in range(k)])][:,:,:2],p('M_Sand')); put('G_SandBed',p,Gf)
p=P(); b=p.mb; b.bx(X0-.7,X1+.7,Y0-.7,Y1+.7,-4.55,-4.10,.03,p('M_Plinth_Dark')); b.bx(X0+.25,X1-.25,Y0+.25,Y1-.25,-4.101,-3.999,.005,p('M_Alu_Anodised')); put('G_DisplayPlinth',p,Gf)
# 1 m paint map -> merged rectangular slabs
gw,gh=96,60; Gm=np.full((gh,gw),'L')
def paint(x0,x1,y0,y1,t): Gm[y0-NY:y1-NY,x0-X0:x1-X0]=t
paint(-48,48,-28,-27,'P');paint(-48,48,-27,-21,'A');paint(-48,48,-21,-19,'P')
paint(-46,-10,-19,11,'V');paint(-45,-11,-18,10,'C');paint(-14,-11,-19,-18,'P');paint(-10,-6,-21,16,'A');paint(-46,-6,12,16,'A');paint(-11,-10,-19,11,'V')
paint(-6,10,-19,13,'P');paint(-5,9,-18,-1,'C');paint(5,9,-1,4,'C');paint(10,13,-19,32,'P');paint(13,48,10,14,'P');paint(28,32,-19,10,'P');paint(26,34,-4,5,'P')
paint(14,25,-8,7,'C');paint(35,46,-8,7,'C');paint(15,30,16,27,'C');paint(31,46,16,27,'C');paint(21,24,14,16,'P');paint(37,40,14,16,'P');paint(13,14,-2,1,'P');paint(46,48,-2,1,'P');paint(21,24,27,29,'P');paint(37,40,27,29,'P');paint(13,48,29,30,'P')
MT={'L':'M_Turf','P':'M_Paving','A':'M_Asphalt','V':'M_Subbase','C':'M_Concrete_Plinth'}; NM={'L':'Lawn','P':'Paving','A':'Asphalt','V':'GravelStrip','C':'FoundationPads'}
def rects(G):
    done=np.zeros(G.shape,bool);out=[]
    for j in range(G.shape[0]):
        for i in range(G.shape[1]):
            if done[j,i]: continue
            t=G[j,i];w=1
            while i+w<G.shape[1] and G[j,i+w]==t and not done[j,i+w]: w+=1
            h=1
            while j+h<G.shape[0] and (G[j+h,i:i+w]==t).all() and not done[j+h,i:i+w].any(): h+=1
            done[j:j+h,i:i+w]=True;out.append((t,i,i+w,j,j+h))
    return out
B={t:P() for t in MT}; e=.0004; TOP=.12
def slab(p,t,x0,x1,y0,y1):
    top=0. if t=='A' else (.08 if t=='V' else TOP); 
    if t=='A' or (y0>=-21 and y1<=-19) or True:
        if y0==-21 and t!='A': y0=-20.85
        if y1==-27 and t!='A': y1=-27.15
    p.mb.bx(x0+e,x1-e,y0+e,y1-e,-.15,top,.0015,p(MT[t]))
for t,a,b_,c_,d_ in rects(Gm): slab(B[t],t,a+X0,b_+X0,c_+NY,d_+NY)
slab(B['P'],'P',X0,NX,-29,NY); slab(B['L'],'L',X0,NX,Y0,-29)
for t in MT: put('G_Surface_'+NM[t],B[t],Gf)
# granite road kerbs, driveway crossings dropped; lawn edging
p=P();b=p.mb;g=p('M_Concrete_Precast'); 
for y in(-20.925,-27.075):
    for x in range(-48,48):
        low=y>-21 and -10<=x<-6; b.box((.992,.149,.30 if not low else .20),(x+.5,y,-.0+(-.005 if not low else -.075)),.012,g,uvr=True)
put('G_RoadKerbs',p,Gf)
p=P();b=p.mb;g=p('M_Concrete_Plinth')
for j in range(gh):
    for i in range(gw):
        x,y=i+X0,j+NY
        if i+1<gw and (Gm[j,i]=='L')!=(Gm[j,i+1]=='L') and 'C' not in(Gm[j,i],Gm[j,i+1]) : b.box((.06,.988,.20),(x+1,y+.5,.055),.006,g,uvr=True)
        if j+1<gh and (Gm[j,i]=='L')!=(Gm[j+1,i]=='L') and 'C' not in(Gm[j,i],Gm[j+1,i]) : b.box((.988,.06,.20),(x+.5,y+1,.055),.006,g,uvr=True)
        if i+1<gw and (Gm[j,i]=='A')!=(Gm[j,i+1]=='A') and y>=-19: b.box((.12,.992,.27),(x+1,y+.5,.005),.010,g,uvr=True)
put('G_LawnEdging',p,Gf)
p=P();b=p.mb;w=p('M_RoadPaint')
for x in range(-46,47,6):
    if not -13<x<15: b.bx(x,x+3,-24.06,-23.94,-.001,.003,.001,w)
for i in range(9): b.bx(10.3,13.2,-26.75+i*.65,-26.4+i*.65,-.001,.003,.001,w)
for y0,y1,x in((-26.8,-24.2,9.),(-23.8,-21.2,14.4)): b.bx(x-.2,x+.2,y0,y1,-.001,.003,.001,w)
for i in range(6): b.bx(-44+i*2.6,-43.9+i*2.6,12.4,15.6,-.001,.003,.001,w)
z=p('M_Steel_Carbon')
for x,y in((-30,-25.4),(-1.5,-25.4),(24,-22.6),(37,-25.4)): b.cyl(.36,.006,(x,y,-.001),mat=z,seg=40,b=.002); [b.box((.5-.06*abs(k),.03,.004),(x,y+k*.09,.0065),.001,z) for k in range(-3,4)]
put('G_RoadMarkings',p,Gf)
# removable terrain section (closed state)
strata('G_Section_Earth',R(NX+.002,X1,Y0,NY-.002),-2.37,-.65,'M_Earth',Gc); strata('G_Section_Subbase',R(NX+.002,X1,Y0,NY-.002),-.6499,-.1501,'M_Subbase',Gc)
p=P();slab(p,'P',NX,X1,-29,NY);put('G_Section_Paving',p,Gc); p=P();slab(p,'L',NX,X1,Y0,-29);put('G_Section_Lawn',p,Gc)
# grass
gr=[m.grass(i) for i in(1,2)]; TG=[['L']*0]
def lawn(G,x0,y0,c):
    k=0
    for j in range(0,G.shape[0]-1,2):
        for i in range(0,G.shape[1]-1,2):
            q=G[j:j+2,i:i+2]
            if (q=='L').all():
                r=rnd.randrange(4); d=[(0,0),(2,0),(2,2),(0,2)][r]; ob(f'VEG_GrassTile_{c.name[2:]}_{k:03d}',gr[k%2],c,(x0+i+d[0],y0+j+d[1],TOP-.002),r*90); k+=1
            else:
                for a in(0,1):
                    for bb in(0,1):
                        if q[a,bb]=='L': o=ob(f'VEG_GrassTile_{c.name[2:]}_{k:03d}',gr[k%2],c,(x0+i+bb,y0+j+a,TOP-.002)); o.scale=(.5,.5,.85); k+=1
VG=coll('G_Grass',Gl); lawn(Gm,X0,NY,VG)
VL=coll('G_Grass_FrontLeft',Gl); lawn(np.full((2,24),'L'),X0,-32,VL); lawn(np.full((2,24),'L')[:1],X0,-30,VL)
VS=coll('G_Grass_Section',Gc); lawn(np.full((2,72),'L'),NX,-32,VS)
for c0,xa in((VL,X0),(VS,NX)):
    for i in range(24 if c0 is VL else 72): o=ob(f'VEG_GrassStrip_{c0.name[8:]}_{i:03d}',gr[i%2],c0,(xa+i,-30,TOP-.002)); o.scale=(.5,.5,.85)
# trees, hedges, furniture
TR3=[m.tree(1,8.6),m.tree(2,7.6,'M_Leaf_B',28000),m.tree(3,9.4)]; 
tp=[(-44,20),(-37,24),(-30,20),(-23,25),(-16,20),(-9,25),(-3,20),(4,24),(-41,29),(-26,29.5),(-12,29.5),(7.5,19),(26,-15.5),(34.5,-15.5),(17,-15),(44.5,-15.5),(27.,7.5),(33.2,7.7),(27.,-7.),(33.,-7.3),(30.5,20),(8,29)]
for i,(x,y) in enumerate(tp):
    if(x,y)in((30.5,20),): continue
    o=group(f'VEG_Tree_{i:02d}',TR3[i%3],Gl,(x,y,TOP-.02),rnd.uniform(0,360)); s=rnd.uniform(.82,1.08); s*=.72 if x in(27.,33.2,33.) or x==-47 else 1; o.scale=(s,s,s)
HD=[m.hedge(1),m.hedge(2)]; hp=[(x,-18.3,0) for x in(15,17,19,21,23,36,38,40,42,44)]+[(x,31.2,0) for x in range(-44,-6,2)]+[(-47.2,y,90) for y in range(-16,10,2)]
for i,(x,y,r) in enumerate(hp): group(f'VEG_Hedge_{i:02d}',HD[i%2],Gl,(x,y,TOP-.01),r)
LM=m.lamp(); 
for i,(x,y,r) in enumerate([(-40,-20.4,0),(-26,-20.4,0),(-12.5,-20.4,0),(9.5,-20.4,0),(24,-20.4,0),(38,-20.4,0),(28.35,-15,90),(31.65,1.5,-90),(12.7,8,90),(20,13.6,0),(40,13.6,0)]): ob(f'ST_Lamp_{i:02d}',LM,Gl,(x,y,TOP),r)
BN=m.bench(); 
for i,(x,y,r) in enumerate([(26.8,2.6,-90+180),(26.8,-1.6,90),(33.2,2.6,-90),(33.2,-1.6,-90),(18,12.9,0),(43,12.9,0)]): ob(f'ST_Bench_{i:02d}',BN,Gl,(x,y,TOP),r)
BK=m.bikerack(); ob('ST_BikeStands_00',BK,Gl,(10.9,10,TOP),90); ob('ST_BikeStands_01',BK,Gl,(32.8,13.3,TOP),0)
p=P();b=p.mb;t=p('M_Timber');s=p('M_Paint_Graphite');so=p('M_Sand'); b.bx(-1.5,1.5,-1.5,-1.44,0,.26,.006,t);b.bx(-1.5,1.5,1.44,1.5,0,.26,.006,t);b.bx(-1.5,-1.44,-1.44,1.44,0,.26,.006,t);b.bx(1.44,1.5,-1.44,1.44,0,.26,.006,t);b.bx(-1.438,1.438,-1.438,1.438,.0,.17,.01,so); put('ST_SandPlay',p,Gl,loc=(30,2.4,TOP))

# =============================================================== 01 DATA CENTRE
FL=.15; HT=8.9; RF=.75
def dcwall(name,w,nb,types,c,ends=(0,0)):
    """returns parts dict in wall-local coords"""
    bw=w/nb; pn=P();b=pn.mb;cp=pn('M_Concrete_Precast'); inn=P(); ops=[]; J=.011; parts=[]
    for i in range(nb):
        for r,(z0,z1) in enumerate(((.12,4.69),(4.712,HT))):
            t=types.get((i,r)); a,q=i*bw+J,(i+1)*bw-J; o=[]
            if t=='L': o=[((q-a)/2-1.5,(q-a)/2+1.5,1.0 if r else 1.2,3.4 if r else 3.6)]
            if t=='D': o=[((q-a)/2-.525,(q-a)/2+.525,-1,FL-z0+2.2)]
            if t=='G': o=[((q-a)/2-1.5,(q-a)/2+1.5,-1,FL-z0+2.6)]
            if o: b.wall(q-a,z1-z0,.14,o,cp,xf=TR(a,0,z0),off=(rnd.random()*3,rnd.random()*3))
            else: b.box((q-a,.14,z1-z0),((a+q)/2,.07,(z0+z1)/2),.008,cp,uvr=True)
            if o:
                x0=a+o[0][0]; parts.append((t,x0,z0+o[0][2] if t=='L' else FL)); 
                if t!='L': ops.append((x0,x0+(1.05 if t=='D' else 3.),0,FL-.12+(2.2 if t=='D' else 2.6)))
                if t=='L': pass
    g=pn('M_Rubber'); b.wall(w,HT-.12,.028,ops,g,xf=TR(0,.141,.12)); inn.mb.wall(w-ends[0]-ends[1],HT-.12,.20,[(o[0]-ends[0],o[1]-ends[0],o[2],o[3]) for o in ops],inn('M_InteriorWhite'),xf=TR(ends[0],.17,.12))
    sk=pn('M_Paint_Graphite'); xs=[0]+[v for o in sorted(ops) for v in(o[0]-.02,o[1]+.02)]+[w]
    for a,q in zip(xs[::2],xs[1::2]): b.bx(a+.002,q-.002,-.03,-.001,.10,.42,.005,sk)
    return {'Panels':pn.done(name+'_Panels'),'Structure':inn.done(name+'_Structure')},parts
LV=m.louvre(3.,2.4); DR=m.pdoor(); GD=m.pdoor(.998,2.6,glazed=True)
def putwall(name,w,nb,types,c,loc,rz,ends=(0,0)):
    d,parts=dcwall(name,w,nb,types,c,ends); 
    for i,(t,x,z) in enumerate(parts):
        if t=='L': d[f'Louvre_{i:02d}']=(LV,(x,.002,z),0)
        if t=='D': d[f'Door_{i:02d}']=(DR,(x,0,z),0)
        if t=='G':
            for k in range(3): d[f'Entrance_{i:02d}_{k}']=(GD,(x+k*1.0+.001,0,z),0)
            p=P();b=p.mb;g=p('M_Paint_Graphite'); b.bx(-.5,3.5,-1.8,-.002,2.78,2.94,.01,g); b.bx(-.4,3.4,-1.7,-.1,2.772,2.781,.002,p('M_Paint_LightGrey')); [b.bx(xx-.05,xx+.05,-1.6,-.002,2.94,3.06,.006,g) for xx in(.2,2.8)]; [b.cyl(.06,.012,(xx,-.9,2.762),mat=p('M_Lamp_Lens'),seg=24,b=.002) for xx in(.3,1.5,2.7)]
            d['Canopy']=(p.done(name+'_Canopy'),(x,0,z),0)
    return group(name,d,c,loc,rz)
putwall('DC_Wall_Front',34,8,{(0,1):'L',(1,1):'L',(3,1):'L',(4,1):'L',(6,1):'L',(5,0):'D',(7,0):'G',(0,0):'L',(1,0):'L',(3,0):'L'},DCf,(-45,-18,0),0,(.37,.37))
putwall('DC_Wall_Back',34,8,{**{(i,1):'L' for i in(0,1,2,4,5,6)},(7,0):'D',(3,0):'D',(1,0):'L',(5,0):'L'},DCs,(-11,10,0),180,(.37,.37))
putwall('DC_Wall_Left',28-.28-.02,7,{(1,1):'L',(2,1):'L',(4,1):'L',(5,1):'L',(3,0):'D'},DCs,(-45,10-.15,0),-90,(.02,.02)); putwall('DC_Wall_Right',28-.28-.02,7,{(1,1):'L',(2,1):'L',(4,1):'L',(5,1):'L',(2,0):'D',(5,0):'L'},DCs,(-11,-18+.15,0),90,(.02,.02))
p=P();b=p.mb; b.bx(-44.6,-11.4,-17.6,9.6,.1201,FL,.003,p('M_Epoxy_Floor')); put('DC_FloorSlab',p,DCs)
p=P();b=p.mb; b.wall(27.2,7.6,.16,[(24.6,27.1,2.9,4.1),(12.2,13.4,3.05,3.5),(8.6,9.65,-1,2.85)],p('M_InteriorWhite'),xf=TR(-20.0,-17.6,FL)@RO('z',90)); o_=put('DC_Partition',p,DCi); ob('DC_Partition_Door',DR,DCi,(-20.0,-17.6+8.6,FL+.60),90)
# roof
p=P();b=p.mb;g=p('M_Paint_Graphite'); b.bx(-44.629,-11.371,-17.629,9.629,7.9,8.12,.01,p('M_RoofMembrane'))
for y in(-17.82,9.82): b.box((34.12,.48,.07),(-28,y,HT+.036),.012,g)
for x in(-44.82,-11.18): b.box((.48,27.16-.006,.07),(x,-4,HT+.036),.012,g)
put('DC_Roof_Deck',p,DCr)
p=P();b=p.mb;s=p('M_Paint_LightGrey'); I=[(-.15,0),(.15,0),(.15,.018),(.008,.024),(.008,.476),(.15,.482),(.15,.5),(-.15,.5),(-.15,.482),(-.008,.476),(-.008,.024),(-.15,.018)]
for i in range(7): b.prism(I,27.256,(-28+(i-3)*4.25+.0,9.628,7.399),'-y',s)
put('DC_Roof_Beams',p,DCr)
def cooler():
    p=P();b=p.mb;l=p('M_Paint_LightGrey');d=p('M_Paint_Graphite');z=p('M_Galvanised');k=p('M_Interior_Dark');al=p('M_Alu_Anodised'); L=6.
    for x in(-2.8,-1,1,2.8):
        for y in(-1,1): b.box((.08,.08,.6),(x,y,.3),.003,z); b.box((.2,.2,.02),(x,y,.01),.003,z)
    b.bx(-3,3,-1.1,1.1,.6,.72,.006,l);b.bx(-3,3,-1.1,1.1,1.56,1.68,.006,l); b.bx(-2.94,2.94,-1.0,1.0,.72,1.56,.005,k)
    for x in(-3,-1.5,0,1.5,2.94): 
        for y in(-1.1,1.04): b.bx(x,x+.06,y,y+.06,.721,1.559,.003,l)
    for sy in(-1,1):
        for i in range(150): 
            x=-2.9+i*.039
            if min(abs(x-q) for q in(-1.47,.03,1.53))>.045: b.box((.004,.05,.83),(x,sy*1.045,1.14),.0008,al)
    for i in range(4):
        cx=-2.25+i*1.5; b.lathe([(.60,0),(.66,0),(.64,.06),(.64,.30),(.67,.34),(.62,.34),(.60,.30)],48,(cx,0,1.681),mat=l,closed=True); b.cyl(.13,.18,(cx,0,1.70),mat=d,seg=32,b=.02)
        for q in range(7): M=TR(cx,0,1.80)@RO('z',q*360/7)@TR(.355,0,0)@RO('x',24); b.box((.46,.20,.012),(0,0,0),.003,d,xf=M)
        for r in np.linspace(.16,.6,7): b.lathe([(r-.003,0),(r+.003,0),(r+.003,.005),(r-.003,.005)],40,(cx,0,1.995),mat=d,closed=True)
        for q in range(6): b.box((1.26,.006,.006),(0,0,0),.001,d,xf=TR(cx,0,2.004)@RO('z',q*30))
    b.bx(2.941,3.25,-.5,.5,.75,1.5,.006,l); b.box((.006,.10,.03),(3.253,.35,1.1),.002,d)
    return p.done('DC_DryCooler')
CL=cooler()
for i in range(8): ob(f'DC_DryCooler_{i:02d}',CL,DCr,(-39.5+(i%4)*7.4,(-11.2 if i<4 else 3.2),8.121),0)
p=P();b=p.mb;j=p('M_Alu_Jacket');z=p('M_Galvanised')
for y,hh in((-5.,8.62),(-3.8,8.62)):
    b.sweep([(-43,y,hh),(-13,y,hh)],.13,28,j)
    for x in range(-42,-12,3): b.box((.10,.5,.06),(x,y,hh-.16),.004,z); b.box((.10,.10,.3105),(x,y,8.275),.004,z); b.lathe([(.128,0),(.135,.002),(.135,.03),(.128,.032)],28,(x+1.5,y,hh),'x',z,closed=True)
for i in range(8):
    x=-39.5+(i%4)*7.4+3.12;s=1 if i<4 else -1; y0=-11.2 if i<4 else 3.2
    for dy,yh in((-.2*s,-5. if i<4 else -3.8),(.2*s,-3.8 if i<4 else -5.)):
        # straight risers; the pass over the near header is lifted clear
        far=(i<4)==(yh==-3.8); zt=9.05 if far else 8.62; xo=x+(.07 if far else -.05)
        pts=[(xo,y0+s*.505-.0*dy,9.05),(xo,yh,9.05),(xo,yh,8.70)]; b.sweep(fillet(pts,.12,6),.04,18,j)
b.bx(-43.5,-12.5,-7.55,-6.75,8.42,8.45,.003,z); [b.box((.05,.8,.30),(x,-7.15,8.27),.003,z) for x in range(-43,-12,2)]
put('DC_Roof_Piping',p,DCr)
p=P();b=p.mb;s=p('M_Paint_LightGrey')
def heb(b,s,x,y,z0,z1,rz): X=TR(x,y,0)@RO('z',rz); [b.bx(-.12,.12,q-.008,q+.008,z0+.02,z1,.002,s,xf=X) for q in(-.112,.112)]; b.bx(-.005,.005,-.104,.104,z0+.02,z1,.001,s,xf=X); b.bx(-.17,.17,-.17,.17,z0,z0+.02,.002,s,xf=X)
for i in range(6): heb(b,s,-44.40,-15.4+i*4.6,RF+.001,7.38,90); heb(b,s,-11.58,-15.4+i*4.6 if i not in(3,4,5) else 9.3,FL+.001,7.38,90) if i<4 else None
put('DC_SteelColumns',p,DCi)
# --- interior: raised floor
p=P();b=p.mb;t=p('M_FloorTile');z=p('M_Steel_Zinc');pf=p('M_Perforated_Light')
hx0,hx1,hy0,hy1=-44.6,-20.17,-17.55,9.55; nx,ny=40,45; dx,dy=(hx1-hx0)/nx,(hy1-hy0)/ny; pods=[-44.6+1.25+2.1+i*5.9 for i in range(4)]
for i in range(nx):
    for k in range(ny):
        x,y=hx0+(i+.5)*dx,hy0+(k+.5)*dy; cold=any(abs(x-c)<.75 for c in pods) and (-16.6<y<-6.2 or -3.6<y<6.8)
        b.box((dx-.003,dy-.003,.035),(x,y,RF-.0175),.0025,t,uvr=True)
        if cold: [b.box((dx-.14,.012,.0012),(x,y+q*.036,RF+.0002),.0004,p('M_Interior_Dark')) for q in range(-6,7)]
put('DC_RaisedFloor_Tiles',p,DCi)
p=P();b=p.mb;z=p('M_Steel_Zinc')
for i in range(nx+1):
    for k in range(ny+1):
        if k<8 or i in(0,nx) or k==ny or (i+k)%2==0: x=min(max(hx0+i*dx,hx0+.05),hx1-.05);y=min(max(hy0+k*dy,hy0+.05),hy1-.05); b.cyl(.012,.56,(x,y,FL),mat=z,seg=8,b=.001); b.box((.09,.09,.006),(x,y,FL+.003),.001,z); b.box((.09,.09,.008),(x,y,RF-.040),.001,z)
put('DC_RaisedFloor_Pedestals',p,DCi)
RK=m.rack(); EQ=[m.rack_equipment(i) for i in range(3)]; RC=coll('DC_Racks',DCi); cnt=0
YS=[-16.6+.4+i*.8 for i in range(13)]+[-3.6+.4+i*.8 for i in range(13)]
for pi,cx in enumerate(pods):
    for sd,rz in((-1,90),(1,-90)):
        for y in YS: group(f'DC_Rack_{cnt:03d}',{**RK,'Equipment':EQ[rnd.randrange(3)]},RC,(cx+sd*1.5,y,RF),rz); cnt+=1
# containment + trays (one module per block, linked)
def containment():
    p=P();b=p.mb;f=p('M_Alu_Anodised');pc=p('M_Polycarbonate');gl=p('M_Glass_Clear');st=p('M_Steel_Satin');ln=p('M_Lamp_Lens');L=10.4;h=2.1012
    for sx in(-1,1): b.bx(sx*.93-.03,sx*.93+.03,-L/2,L/2,h,h+.10,.004,f)
    nb=8
    for i in range(nb+1): y=-L/2+.03+(L-.06)*i/nb; b.box((1.798,.06,.06),(0,y,h+.066),.004,f)
    for i in range(nb): y=-L/2+.03+(L-.06)*(i+.5)/nb; b.box((1.79,(L-.06)/nb-.064,.008),(0,y,h+.07),.001,pc)
    for i in range(0,nb,2): y=-L/2+.03+(L-.06)*(i+1)/nb; b.box((1.2,.05,.03),(0,y,h+.02),.004,p('M_Paint_LightGrey')); b.box((1.16,.036,.006),(0,y,h+.004),.001,ln)
    for sy in(-1,1):
        y=sy*(L/2-.03)
        for sx in(-1,1):
            xa,xb=(.004,.835) if sx>0 else (-.835,-.004); yy=y-sy*.05*(sx>0)
            for a,c in((xa,xa+.05),(xb-.05,xb)): b.bx(a,c,yy-.018,yy+.018,.012,h-.06,.003,f)
            for a,c in((.012,.09),(h-.11,h-.06)): b.bx(xa+.05,xb-.05,yy-.018,yy+.018,a,c,.003,f)
            b.bx(xa+.045,xb-.045,yy-.004,yy+.004,.085,h-.105,.001,gl); hx=(xa+.025 if sx>0 else xb-.025); b.cyl(.010,.5,(hx,yy+sy*.045,.85),mat=st,seg=16); [b.cyl(.006,.03,(hx,yy+sy*.017,q),'y' if sy>0 else '-y',.001,10,st) for q in(.9,1.3)]
            b.bx(sx*.850-.010,sx*.850+.010,y-.028,y+.028,.0,h-.001,.003,f)
        b.box((1.72,.12,.055),(0,y-sy*.025,h-.028),.004,f)
    return p.done('DC_AisleContainment')
CT=containment(); k=0
for cx in pods:
    for yc in(-11.4,1.6): ob(f'DC_AisleContainment_{k:02d}',CT,DCi,(cx,yc,RF)); k+=1
def tray(L,posts,w=.40):
    p=P();b=p.mb;z=p('M_Galvanised');ca=p('M_CableA');cb=p('M_CableB'); 
    for sx in(-1,1): b.box((.012,L,.08),(sx*w/2,0,.04),.002,z)
    for i in range(int(L/.3)): b.box((w-.014,.025,.012),(0,-L/2+.15+i*.3,.012),.002,z)
    rg=np.random.default_rng(1); ys=np.linspace(-L/2+.02,L/2-.02,int(L/.6))
    for i in range(11):
        x=-w/2+.045+i*(w-.09)/10; r=.013 if i%3 else .016; b.sweep(np.c_[x+rg.normal(0,.0016,len(ys)),ys,np.full(len(ys),.0185+r)],r,8,ca if i<6 else cb)
    for y in posts:
        for sx in(-1,1): b.box((.035,.035,.42),(sx*(w/2+.024),y,-.17),.003,z); b.box((.07,.09,.006),(sx*(w/2+.024),y,-.377),.001,z)
        b.box((w+.12,.035,.03),(0,y,-.016),.003,z)
    return p.done('DC_CableTray_%d'%round(L*10))
TY=tray(24.,[-11.3,-8.9,-6.5,-4.1,-1.7+0,3.9-1,5.3,7.7,10.1,11.3]) ; k=0
for cx in pods:
    for sx in(-1,1): ob(f'DC_CableTray_Row_{k:02d}',TY,DCi,(cx+sx*1.305,-4.9,RF+2.1+.3815)); k+=1
ob('DC_CableTray_Cross',tray(24.,[],.5),DCi,(-31.75,-4.9+.0,RF+2.1+.38+.0845),90)
def crah():
    p=P();b=p.mb;l=p('M_Paint_LightGrey');d=p('M_Paint_Graphite');st=p('M_Steel_Satin'); b.bx(-1.2,1.2,-.45,.45,.08,2.1,.008,l); b.bx(-1.17,1.17,-.42,.42,0,.081,.004,d)
    for i in range(3):
        x=-.8+i*.8; b.box((.785,.02,1.94),(x,-.461,1.11),.005,l); [b.box((.62,.010,.020),(x,-.4745,1.30+j*.045),.003,d) for j in range(14)]; b.box((.012,.018,.14),(x+.34,-.479,1.0),.004,st)
    b.box((.22,.008,.14),(-.8,-.475,1.05),.003,p('M_Screen_Off')); return p.done('DC_CRAH')
CR=crah()
for i in range(8): ob(f'DC_CRAH_{i:02d}',CR,DCi,(-42.6+i*2.85,9.05,RF))
def lv():
    p=P();b=p.mb;l=p('M_Paint_LightGrey');d=p('M_Plastic_Dark');st=p('M_Steel_Satin'); b.bx(-.4,.4,-.3,.3,.1,2.1,.006,l);b.bx(-.39,.39,-.28,.28,0,.101,.003,d);b.box((.785,.02,1.97),(0,-.311,1.10),.005,l);b.box((.035,.008,.16),(.34,-.324,1.1),.003,d);b.box((.014,.016,.10),(.34,-.331,1.11),.004,st);b.box((.30,.006,.18),(-.05,-.3235,1.62),.004,d);b.box((.26,.004,.14),(-.05,-.3275,1.62),.001,p('M_Screen_Off'));b.box((.14,.003,.05),(-.05,-.3225,1.85),.0008,st)
    for i in range(8): b.box((.5,.007,.012),(0,-.3235,.30+i*.028),.002,d)
    return p.done('EL_Cabinet')
EL=lv()
for i in range(9): ob(f'DC_ElecCabinet_{i:02d}',EL,DCi,(-11.75,-.6+i*.802,FL),-90)
for i in range(8): ob(f'DC_ElecCabinet_{i+9:02d}',EL,DCi,(-15.4,-.2+i*.802,FL),90)

# =============================================================== PIPEWORK HELPERS
J='M_Alu_Jacket'
class Pipes:
    def __init__(s): s.p=P();s.b=s.p.mb
    def run(s,pts,r,R=None,bands=True,mat=J,seg=28):
        s.b.sweep(fillet(pts,R or r*2.2,8) if len(pts)>2 else pts,r,seg,s.p(mat))
        if bands:
            q=np.asarray(pts,float)
            for a,c in zip(q,q[1:]):
                L=np.linalg.norm(c-a);u=(c-a)/L; ax=int(abs(u).argmax()); an=('x','y','z')[ax] if u[ax]>0 else '-'+'xyz'[ax]
                for t in np.arange(r*3+.12,L-r*3-.12,1.1): s.b.lathe([(r-.002,0),(r+.004,.001),(r+.004,.021),(r-.002,.022)],seg,a+u*t,an,s.p('M_Steel_Zinc'),closed=True)
    def fl(s,at,ax,r): s.b.flange(r*.82,at,ax,.026,s.p('M_Steel_Satin'),s.p('M_Steel_Zinc'),8,ro=r*1.52)
    def collar(s,at,ax,r): s.b.lathe([(r-.004,0),(r*1.32,0),(r*1.32,.012),(r+.02,.03),(r-.004,.03)],36,at,ax,s.p('M_Steel_Satin'),closed=True)
    def saddle(s,at,ax,r): s.b.lathe([(r-.003,0),(r*1.18,0),(r*1.10,.03),(r-.003,.045)],32,at,ax,s.p('M_Steel_Zinc'),closed=True)
    def valve(s,x,y,z,r):
        """wafer butterfly valve on vertical pipe, gear box + handwheel toward -x"""
        b=s.b;d=s.p('M_Paint_DeepBlue'); 
        for zz,a in((z-.045,'-z'),(z+.045,'z')): s.fl((x,y,zz),a,r)
        b.cyl(r*1.38,.088,(x,y,z-.044),mat=d,b=.006); b.cyl(.028,r*1.38+.10,(x,y,z),'-x',.003,20,d); xx=x-r*1.38-.14; b.box((.10,.11,.12),(xx,y,z),.012,d); b.cyl(.012,.10,(xx-.045,y,z),'-x',.002,12,s.p('M_Steel_Satin'))
        b.sweep([(xx-.13,y+.105*math.cos(t),z+.105*math.sin(t)) for t in np.linspace(0,2*math.pi-.001,33)],.009,10,s.p('M_Plastic_Dark'),caps=True); [b.box((.010,.205,.014),(0,0,0),.003,s.p('M_Plastic_Dark'),xf=TR(xx-.13,y,z)@RO('x',q)) for q in(0,60,120)]
    def pump(s,x,y,z,r,d=1):
        """in-line pump, vertical pipe axis, motor horizontal along x*d"""
        b=s.b;bl=s.p('M_Paint_BlueGrey');zc=s.p('M_Steel_Zinc');a='x' if d>0 else '-x'
        for zz,q in((z-.30,'-z'),(z+.30,'z')): s.fl((x,y,zz),q,r)
        b.lathe([(0,0),(r*1.45,0),(r*1.45,.03),(r*.95,.05),(r*.95,.13),(r*1.5,.22),(r*1.5,.38),(r*.95,.47),(r*.95,.55),(r*1.45,.57),(r*1.45,.60),(0,.60)],40,(x,y,z-.30),mat=bl)
        b.cyl(.17,.06,(x+d*r*1.45,y,z),a,.005,36,bl); b.cyl(.09,.12,(x+d*(r*1.45+.06),y,z),a,.004,28,bl); b.cyl(.165,.03,(x+d*(r*1.45+.18),y,z),a,.004,36,bl); m0=x+d*(r*1.45+.21); b.cyl(.135,.40,(m0,y,z),a,.006,36,bl); b.cyl(.15,.09,(m0+d*.40,y,z),a,.02,36,bl)
        for k in range(22):
            t=k*2*math.pi/22; 
            if abs(math.sin(t)-1)>.12: b.box((.36,.006,.026),(0,0,0),.001,bl,xf=TR(m0+d*.20,y+.146*math.cos(t),z+.146*math.sin(t))@RO('x',math.degrees(t)-90))
        b.box((.14,.12,.07),(m0+d*.2,y,z+.168),.008,bl)
    def done(s,n,c): return put(n,s.p,c)
def frame(p,x,y0,y1,z,base):
    b=p.mb;g=p('M_Paint_Skid')
    for y in(y0,y1): b.box((.10,.10,z-base-.012),(x,y,(z+base+.012)/2),.004,g); b.box((.22,.22,.014),(x,y,base+.007),.002,g); [b.hexb(.011,.013,(x+a*.08,y+c*.08,base+.014),mat=p('M_Steel_Zinc')) for a in(-1,1) for c in(-1,1)]
    b.box((.10,abs(y1-y0)+.10,.12),(x,(y0+y1)/2,z+.06),.004,g)

# =============================================================== 02 HEAT RECOVERY PLANT
HX0,HX1,HY0,HY1,HH=-5.,9.,-18.,-1.,8.
def plantwall(name,w,ops,c,loc,rz,h=HH,clad='M_Paint_CladDark',ends=(0,0),pl=.55,corner=True):
    """ops: (x0,x1,z0,z1,type) type W=opal strip, D door, R roller door, V louvre"""
    d={}; p=P();b=p.mb;a=p(clad);tr=p('M_Paint_Graphite'); O=[o[:4] for o in ops]; m.cladding(b,w,h-.12,[(o[0]-.04,o[1]+.04,o[2]-.04,o[3]+.04) for o in O],a,TR(0,.04,.12),z0=pl-.11)
    for x0,x1,z0,z1 in O:
        z0b=max(z0,.12); 
        for q0,q1 in((x0-.05,x0),(x1,x1+.05)): b.bx(q0,q1,-.012,.10,max(z0b,pl+.02) if z0<.2 else z0-.05,z1+.05,.003,tr)
        b.bx(x0,x1,-.012,.10,z1,z1+.05,.003,tr); z0>.2 and b.bx(x0,x1,-.025,.10,z0-.05,z0,.003,tr)
    xs=[0]+[v for o in sorted(O) if o[2]<.2 for v in(o[0]-.05,o[1]+.05)]+[w]
    for q0,q1 in zip(xs[::2],xs[1::2]): b.bx(q0,q1,-.010,.036,pl-.002,pl+.012,.002,tr)
    d['Cladding']=p.done(name+'_Cladding')
    p=P();b=p.mb; b.wall(w-ends[0]-ends[1],h-.12,.12,[(o[0]-ends[0],o[1]-ends[0],o[2]-.12 if o[2]>.2 else -1,o[3]-.12) for o in O],p('M_Paint_LightGrey'),xf=TR(ends[0],.045,.12)); d['Structure']=p.done(name+'_Structure')
    p=P();b=p.mb
    for q0,q1 in zip(xs[::2],xs[1::2]): b.bx(q0+(0 if q0>0 else 0),q1,-.06,.040,.10,pl,.006,p('M_Concrete_Precast'),uvr=True)
    d['Plinth']=p.done(name+'_Plinth')
    for i,(x0,x1,z0,z1,t) in enumerate(ops):
        if t=='W':
            p=P();b=p.mb;f=p('M_Paint_Graphite');pc=p('M_Polycarb_Opal'); n=max(1,round((x1-x0)/1.0)); g=.003
            b.bx(x0+g,x1-g,.02,.12,z0+g,z0+.05,.003,f);b.bx(x0+g,x1-g,.02,.12,z1-.05,z1-g,.003,f)
            for k in range(n+1): xx=x0+g+.025+(x1-x0-2*g-.05)*k/n; b.bx(xx-.025,xx+.025,.02,.12,z0+.05,z1-.05,.003,f)
            for k in range(n): xa=x0+g+.05+(x1-x0-2*g-.05)*k/n;xb=x0+g+(x1-x0-2*g-.05)*(k+1)/n; b.bx(xa-.004,xb+.004,.05,.09,z0+.046,z1-.046,.001,pc); [b.bx(xa+(xb-xa)*q/4-.002,xa+(xb-xa)*q/4+.002,.048,.0505,z0+.05,z1-.05,.0005,f) for q in(1,2,3)]
            d[f'OpalStrip_{i}']=p.done(f'{name}_OpalStrip_{i}')
        if t=='D': d[f'Door_{i}']=(DR,(x0,.0,FL),0)
        if t=='V': d[f'Louvre_{i}']=(m.louvre(x1-x0,z1-z0),(x0,.02,z0),0)
        if t=='R':
            p=P();b=p.mb;l=p('M_Paint_LightGrey');f=p('M_Paint_Graphite'); g=.004; b.bx(x0+g,x0+.09,.03,.13,FL,z1-g,.004,f);b.bx(x1-.09,x1-g,.03,.13,FL,z1-g,.004,f);b.bx(x0+.09,x1-.09,.03,.13,z1-.10,z1-g,.004,f); N=7; hh=(z1-.105-FL-.01)/N
            for k in range(N): b.bx(x0+.092,x1-.092,.06,.10,FL+.01+k*hh+.003,FL+.01+(k+1)*hh-.003,.006,l); [b.bx(x0+.14,x1-.14,.0585,.062,FL+.01+(k+q)*hh-.004,FL+.01+(k+q)*hh+.004,.001,f) for q in(.33,.66)]
            d[f'SectionalDoor_{i}']=p.done(f'{name}_SectionalDoor_{i}')
    return group(name,d,c,loc,rz)
plantwall('HR_Wall_Front',14,[(1.0,13.0,5.3,7.3,'W'),(1.2,4.8,0,4.0,'R'),(11.2,12.25,0,FL+2.2,'D')],HRf,(HX0,HY0,0),0,ends=(.17,.17))
plantwall('HR_Wall_Left',17-.09,[(1.0,15.9,5.3,7.3,'W'),(4.,7.,1.2,3.,'V')],HRs,(HX0,HY1-.045,0),-90,ends=(0,0)); plantwall('HR_Wall_Right',17-.09,[(1.0,15.9,5.3,7.3,'W'),(9.,12.,1.2,3.,'V')],HRs,(HX1,HY0+.045,0),90)
plantwall('HR_Wall_Back',14,[(4.6,13.,5.6,7.3,'W'),(9.3,10.35,0,FL+2.2,'D')][:1],HRs,(HX1,HY1,0),180,ends=(.17,.17))
p=P();b=p.mb;g=p('M_Paint_Graphite')
for x,y,c in((HX0,HY1,1),(HX1,HY1,1)): sx=1 if x>0 else -1; b.box((.10,.006,HH-.6),(x-sx*.047,y+.001,HH/2+.27),.001,g); b.box((.006,.093,HH-.6),(x+sx*.001,y-.0495,HH/2+.27),.001,g)
put('HR_CornerFlashings',p,HRs)
p=P();p.mb.bx(HX0+.17,HX1-.17,HY0+.17,HY1-.17,.1201,FL,.003,p('M_Epoxy_Floor'));put('HR_FloorSlab',p,HRs)
p=P();b=p.mb;g=p('M_Paint_Graphite');b.bx(HX0+.17,HX1-.17,HY0+.17,HY1-.17,7.45,7.65,.01,p('M_RoofMembrane'))
for y,s in((HY0,1),(HY1,-1)): b.box((14.16,.30,.05),(2,y+s*.07,HH+.026),.008,g)
for x,s in((HX0,1),(HX1,-1)): b.box((.30,17-.446,.05),(x+s*.07,(HY0+HY1)/2,HH+.026),.008,g)
z=p('M_Galvanised');l=p('M_Paint_LightGrey')
for x,y in((-2.2,-14),(-2.2,-8),(5.8,-14)): b.bx(x-.8,x+.8,y-.8,y+.8,7.65,7.85,.006,g); b.bx(x-.7,x+.7,y-.7,y+.7,7.85,8.55,.01,l); [b.box((1.2,.012,.04),(x,y-.707,8.+i*.075),.003,g) for i in range(6)]; b.cyl(.45,.10,(x,y,8.549),mat=z,seg=40); b.lathe([(0,0),(.55,0),(.55,.03),(.2,.16),(0,.17)],40,(x,y,8.648),mat=z)
b.bx(3.,7.6,-8.6,-6.2,7.65,7.80,.006,g)
for i in range(4): b.bx(3.08+i*1.13,4.13+i*1.13,-8.5,-6.3,7.80,7.86,.004,p('M_Polycarb_Opal'))
put('HR_Roof',p,HRr)
p=P();[p.mb.prism([(a*.7,c*.7) for a,c in I],14-.36,(HX0+.18,y,7.095),'x',p('M_Paint_LightGrey'),xf=None) if False else (p.mb.bx(HX0+.18,HX1-.18,y-.10,y+.10,7.10,7.12,.002,p('M_Paint_LightGrey')),p.mb.bx(HX0+.18,HX1-.18,y-.006,y+.006,7.12,7.42,.001,p('M_Paint_LightGrey')),p.mb.bx(HX0+.18,HX1-.18,y-.10,y+.10,7.42,7.449,.002,p('M_Paint_LightGrey'))) for y in(-15.6,-12.7,-9.5,-6.4,-3.4)]; put('HR_RoofBeams',p,HRr)
p=P();b=p.mb;s=p('M_Paint_LightGrey')
for y in(-15.6,-12.7,-9.5,-6.4,-3.4): heb(b,s,8.70,y,FL+.001,7.099,90); heb(b,s,-4.70,y,FL+.001,7.099,90) if y>-11.5 else None
put('HR_SteelColumns',p,HRs)
# annex + flue
plantwall('HR_Annex_Front',4-.02,[],HRs,(HX1-.0,-.95,0),90,h=4.6,clad='M_Paint_CladMid') if False else None
AXX=(5.,9.); AY=(-.93,4.)
plantwall('HR_Annex_Right',4.93-.09,[(1.3,3.3,1.3,3.1,'V')],HRs,(9.,-.93,0),90,h=4.6,clad='M_Paint_CladMid'); plantwall('HR_Annex_Back',4.,[(1.3,2.35,0,FL+2.2,'D')],HRs,(9.,4.,0),180,h=4.6,clad='M_Paint_CladMid',ends=(.17,.17)); plantwall('HR_Annex_Left',4.93-.09,[],HRs,(5.,3.955-.045,0),-90,h=4.6,clad='M_Paint_CladMid')
p=P();b=p.mb;g=p('M_Paint_Graphite');b.bx(5.17,8.83,-.94,3.83,.1201,FL,.002,p('M_Epoxy_Floor'));b.bx(5.17,8.83,-.94,3.83,4.3,4.45,.01,p('M_RoofMembrane'));b.box((4.16,.30,.05),(7,3.93,4.626),.008,g);[b.box((.30,4.70,.05),(7+s*1.93,1.425,4.626),.008,g) for s in(-1,1)]
b.lathe([(0,0),(.78,0),(.78,.05),(.62,.08),(.62,.55),(0,.55)],48,(7,1.5,4.449),mat=p('M_Steel_Zinc')); s=p('M_Paint_CladMid')
b.lathe([(0,0),(.46,0),(.46,15.4),(.40,15.4),(.40,15.0),(0,15.0)],64,(7,1.5,4.99),mat=s)
for q in np.arange(1.5,15.3,2.3): b.lathe([(.458,0),(.50,0),(.50,.05),(.458,.05)],64,(7,1.5,4.99+q),mat=s,closed=True); [b.hexb(.012,.014,(7+.501*math.cos(a),1.5+.501*math.sin(a),4.99+q+.025),'x' if abs(math.cos(a))>.5 and math.cos(a)>0 else ('-x' if math.cos(a)<-.5 else ('y' if math.sin(a)>0 else '-y')),p('M_Steel_Zinc')) for a in(0,math.pi/2,math.pi,3*math.pi/2)]
put('HR_Annex_Roof_and_Flue',p,HRs)
# thermal store
TC=(0.,7.2);TRd=3.95;TH=17.
p=P();b=p.mb;b.cyl(TRd+.45,.35,(*TC,.10),mat=p('M_Concrete_Precast'),b=.03,seg=96);b.lathe([(0,0),(TRd,0),(TRd,TH),(TRd-.05,TH+.05),(.5,TH+.75),(.5,TH+.95),(0,TH+.95)],128,(*TC,.449),mat=p('M_Paint_CladDark'))
g=p('M_Paint_Graphite')
for q in(2.8,5.6,8.4,11.2,14.0): b.lathe([(TRd-.004,0),(TRd+.05,0),(TRd+.05,.10),(TRd-.004,.10)],128,(*TC,.45+q),mat=g,closed=True)
b.lathe([(TRd-.004,0),(TRd+.16,0),(TRd+.16,.08),(TRd-.004,.08)],128,(*TC,.45+TH-.09),mat=g,closed=True); put('HR_ThermalStore_Vessel',p,HRt)
p=P();b=p.mb;l=p('M_Alu_Anodised');d=p('M_Paint_CladMid'); NF=132
for i in range(NF):
    a=i*2*math.pi/NF; dg=math.degrees(a)
    if abs((dg-150+180)%360-180)<7: continue
    top=TH-1.0-2.6*(.5+.5*math.sin(3*a+.6)); bot=1.0+2.2*(.5+.5*math.sin(2*a+2.)); M=TR(*TC,.45)@RO('z',dg); b.box((.14,.055,top-bot),(TRd+.12,0,(top+bot)/2),.004,l if i%3 else d,xf=M)
    for q in(2.8,5.6,8.4,11.2,14.0):
        pass
put('HR_ThermalStore_Fins',p,HRt)
p=P();b=p.mb;z=p('M_Galvanised');M=TR(*TC,.45)@RO('z',150)                                       # caged ladder
for s in(-1,1): b.box((.05,.02,TH+1.0),(TRd+.28,s*.23,(TH+1.0)/2+.3),.003,z,xf=M)
for k in range(int((TH+.8)/.3)): b.cyl(.012,.44,(TRd+.28,-.22,.45+k*.3),'y',.001,10,z,xf=M)
for k in range(17): b.sweep([(TRd+.30+.62*math.sin(t),-.38*math.cos(t),2.4+k*.9) for t in np.linspace(.12,math.pi-.12,15)],.012,6,z,xf=M)
for t in np.linspace(.45,math.pi-.45,5): b.box((.02,.02,14.45),(TRd+.30+.605*math.sin(t),-.365*math.cos(t),9.6),.002,z,xf=M)
for q in(1.5,4.5,7.5,10.5,13.5,16.3): [b.box((.29,.03,.03),(TRd+.13,s*.23,q),.002,z,xf=M) for s in(-1,1)]
for k in range(28):
    a=2*math.pi*k/28; b.cyl(.02,1.08,(TC[0]+(TRd+.10)*math.cos(a),TC[1]+(TRd+.10)*math.sin(a),.45+TH-.012),mat=z,seg=10,b=.002)
for q in(.55,1.07): 
    a=np.linspace(0,2*math.pi,97)[:-1]; b.lathe([(TRd+.082,0),(TRd+.118,0),(TRd+.118,.036),(TRd+.082,.036)],128,(*TC,.45+TH-.03+q),mat=z,closed=True)
put('HR_ThermalStore_Access',p,HRt)
# equipment
HPm=m.heatpump();PHm=m.phe(); EX=(.3,3.1,5.9); HPY=-14.2; PHY=-6.4; Hz=3.6
for i,x in enumerate(EX): group(f'HR_HeatPump_{i+1:02d}',HPm,HRe,(x,HPY,FL),0); group(f'HR_PlateHX_{i+1:02d}',PHm,HRe,(x,PHY,FL),0)
for i in range(7): ob(f'HR_ElecCabinet_{i:02d}',EL,HRe,(-4.5,-17.1+i*.802,FL),90)
yS1,yS2,yC1,yC2,yD1,yD2=-10.7,-10.15,-9.6,-9.05,-8.3,-7.75; RH=.15; r=.095
q=Pipes(); 
def header(q,pts,blind): q.run(pts,RH,.32); a=np.array(pts[0],float);d=unit(np.array(pts[0],float)-np.array(pts[1],float)); ax='x' if d[0]>.5 else('-x' if d[0]<-.5 else('y' if d[1]>0 else '-y')); q.fl(tuple(a-d*.0),ax,RH); q.fl(tuple(a+d*.03),ax,RH)
def drop(x,y): return (x,y,FL-.45)
S=Pipes(); header(S,[(7.,yS1,Hz),(-4.,yS1,Hz),drop(-4.,yS1)],0); header(S,[(7.,yS2,Hz),(-2.6,yS2,Hz),drop(-2.6,yS2)],0)
for i,x in enumerate(EX):
    for (nx,nz),yh in zip(m.HP_NOZ[:2],(yS1,yS2)): y0=HPY+m.HP_Y+.0015; S.fl((x+nx,y0,nz+FL),'y',.10); S.run([(x+nx,y0+.024,nz+FL),(x+nx,yh,nz+FL),(x+nx,yh,Hz-RH*.7)],r,.17); S.saddle((x+nx,yh,Hz-RH-.015),'-z',r); S.valve(x+nx,yh,2.2,.10)
for x,y,d in((-4.,yS1,1),(-2.6,yS2,1)): S.pump(x,y,1.25,RH,d) ; S.valve(x,y,2.35,RH); S.collar((x,y,FL),'z',RH)
S.done('HR_Pipes_SourceLoop',HRp)
S=Pipes(); header(S,[(7.,yC1,Hz),(-2.9,yC1,Hz),(-2.9,TC[1]-2.4,Hz)],0); header(S,[(7.,yC2,Hz),(-1.9,yC2,Hz),(-1.9,TC[1]-3.2,Hz)],0)
for i,x in enumerate(EX):
    for (nx,nz),yh in zip(m.HP_NOZ[2:],(yC1,yC2)): y0=HPY+m.HP_Y+.0015; S.fl((x+nx,y0,nz+FL),'y',.10); S.run([(x+nx,y0+.024,nz+FL),(x+nx,yh,nz+FL),(x+nx,yh,Hz-RH*.7)],r,.17); S.saddle((x+nx,yh,Hz-RH-.015),'-z',r); S.valve(x+nx,yh,2.2,.10)
    for (nx,nz),yh in zip(m.PHE_PORT[:2],(yC1,yC2)): y0=PHY+m.PHE_Y-.0015; S.b.flange(m.PHE_R,(x+nx,y0,nz+FL),'-y',.026,S.p('M_Steel_Satin'),S.p('M_Steel_Zinc'),8,ro=.125); S.run([(x+nx,y0-.024,nz+FL),(x+nx,yh,nz+FL),(x+nx,yh,Hz-RH*.7)],r,.17); S.saddle((x+nx,yh,Hz-RH-.015),'-z',r)
for x in(-2.9,-1.9): S.collar((x,HY1-.17,Hz),'-y',RH); S.collar((x,HY1+.045,Hz),'y',RH)
for x in(-2.9,-1.9): S.collar((x,TC[1]-math.sqrt(TRd**2-x*x)-.10,Hz),'-y',RH*1.4)
S.done('HR_Pipes_CondenserLoop',HRp)
S=Pipes(); header(S,[(-.4,yD1,Hz),(7.1,yD1,Hz),drop(7.1,yD1)],0); header(S,[(-.4,yD2,Hz),(8.2,yD2,Hz),drop(8.2,yD2)],0)
for i,x in enumerate(EX):
    for (nx,nz),yh in zip(m.PHE_PORT[2:],(yD1,yD2)): y0=PHY+m.PHE_Y-.0015; S.b.flange(m.PHE_R,(x+nx,y0,nz+FL),'-y',.026,S.p('M_Steel_Satin'),S.p('M_Steel_Zinc'),8,ro=.125); S.run([(x+nx,y0-.024,nz+FL),(x+nx,yh,nz+FL),(x+nx,yh,Hz-RH*.7)],r,.17); S.saddle((x+nx,yh,Hz-RH-.015),'-z',r); S.valve(x+nx,yh,2.45,.10)
S.pump(7.1,yD1,1.25,RH,-1) ; S.pump(8.2,yD2,1.25,RH,-1); 
for x,y in((7.1,yD1),(8.2,yD2)): S.valve(x,y,2.35,RH); S.collar((x,y,FL),'z',RH)
S.done('HR_Pipes_DistrictLoop',HRp)
p=P(); [frame(p,x,-11.15,-7.25,Hz-RH-.122,FL) for x in(-1.35,1.7,4.5)]; b=p.mb;g=p('M_Paint_Skid')
for y,bz in((-4.2,FL),(1.2,TOP)):
    for x in(-3.4,-1.4): b.box((.10,.10,Hz-RH-.122-bz-.014),(x,y,(Hz-RH-.122+bz+.014)/2),.004,g); b.box((.22,.22,.014),(x,y,bz+.007),.002,g)
    b.box((2.1,.10,.12),(-2.4,y,Hz-RH-.062),.004,g)
put('HR_PipeSupports',p,HRp)
p=P();b=p.mb;z=p('M_Galvanised');ca=p('M_CableB')                                                     # wall cable tray above cabinets
for s in(-1,1): b.box((.012,5.7,.08),(-4.45+s*.2,-14.75,2.9),.002,z)
for i in range(19): b.box((.386,.025,.012),(-4.45,-17.45+i*.3,2.872),.002,z)
for i in range(7):                                                                   # one feeder per cabinet, out through side-wall sleeves
    yc=-17.1+i*.802+.2; xx=-4.33-.035*i; yw=-17.38+.07*i if i else -17.38; b.sweep(fillet([(xx,yc,2.24),(xx,yc,2.893),(xx,yw,2.893),(-4.86,yw,2.893)] if yc-yw>.2 else [(xx,yc,2.24),(xx,yc,2.893),(-4.86,yc,2.893)],.06,5),.014,10,ca)
b.box((.02,.62,.10),(-4.826,-17.15,2.893),.003,z)
for y in np.arange(-17,-11.9,.98): b.box((.62,.05,.05),(-4.518,y,2.835),.003,z)
for i in range(7): b.box((.05,.05,.56),(-4.62,-17.1+i*.802,2.53),.003,z)
put('HR_CableTray',p,HRe)
# --- DC technical room: chilled loop -> plate HX -> source loop
DX=(-17.0,-15.0,-13.0); DPY=-5.2; yK2,yK1,yW2,yW1=-6.55,-7.1,-7.85,-8.4; Zt=3.45
for i,x in enumerate(DX): group(f'DC_PlateHX_{i+1:02d}',PHm,DCi,(x,DPY,FL),0)
S=Pipes(); header(S,[(-12.4,yW2,Zt),(-17.9,yW2,Zt),drop(-17.9,yW2)],0); header(S,[(-12.4,yW1,Zt),(-19.2,yW1,Zt),drop(-19.2,yW1)],0)
for x in DX:
    for (nx,nz),yh in zip(m.PHE_PORT[:2],(yW1,yW2)): y0=DPY+m.PHE_Y-.0015; S.b.flange(m.PHE_R,(x+nx,y0,nz+FL),'-y',.026,S.p('M_Steel_Satin'),S.p('M_Steel_Zinc'),8,ro=.125); S.run([(x+nx,y0-.024,nz+FL),(x+nx,yh,nz+FL),(x+nx,yh,Zt-RH*.7)],r,.17); S.saddle((x+nx,yh,Zt-RH-.015),'-z',r); S.valve(x+nx,yh,2.35,.10)
for x,y in((-17.9,yW2),(-19.2,yW1)): S.pump(x,y,1.25,RH,-1 if x>-18 else 1) if False else S.valve(x,y,1.4,RH); S.collar((x,y,FL),'z',RH)
S.done('DC_Pipes_SourceLoop',DCi)
S=Pipes(); yk1,yk2=8.72,9.27; header(S,[(-12.4,yK1,Zt),(-19.4,yK1,Zt),(-19.4,yk1,Zt),(-44.2,yk1,Zt)],0); header(S,[(-12.4,yK2,Zt),(-18.8,yK2,Zt),(-18.8,yk2,Zt),(-44.2,yk2,Zt)],0)
for y in(yk1,yk2): S.fl((-44.2,y,Zt),'-x',RH)
for x in DX:
    for (nx,nz),yh in zip(m.PHE_PORT[2:],(yK1,yK2)): y0=DPY+m.PHE_Y-.0015; S.b.flange(m.PHE_R,(x+nx,y0,nz+FL),'-y',.026,S.p('M_Steel_Satin'),S.p('M_Steel_Zinc'),8,ro=.125); S.run([(x+nx,y0-.024,nz+FL),(x+nx,yh,nz+FL),(x+nx,yh,Zt-RH*.7)],r,.17); S.saddle((x+nx,yh,Zt-RH-.015),'-z',r); S.valve(x+nx,yh,2.35,.10)
for i in range(8):
    x=-42.6+i*2.85
    for d,y in((.3,yk1),(-.3,yk2)): S.run([(x+d,y,Zt-RH*.7),(x+d,y,RF+2.098)],.06,bands=False,seg=20); S.collar((x+d,y,RF+2.1),'z',.06); S.saddle((x+d,y,Zt-RH-.01),'-z',.06)
S.done('DC_Pipes_ChilledLoop',DCi)
p=P(); [frame(p,x,-8.75,-6.2,Zt-RH-.122,FL) for x in(-18.35,-16.,-14.)]; g=p('M_Paint_Skid')
for y in(-2.,2.5,7.): p.mb.box((.10,.10,Zt-RH-.122-FL),(-18.35,y,(Zt-RH-.122+FL)/2),.004,g); p.mb.box((1.45,.10,.12),(-19.1,y,Zt-RH-.062),.004,g)
for i in range(9): x=-42.6+(i-.5)*2.85+.05; p.mb.box((.08,1.20,.10),(x,8.99,Zt-RH-.052),.004,g); p.mb.box((.08,.05,.5),(x,9.57,Zt-.2),.004,g); 
put('DC_PipeSupports',p,DCi)

# =============================================================== 03 DISTRICT NETWORK
N=C['03_DistrictNetwork']; Zp=-1.95;Ro=.45;Rs=.255; yR,yF=-29.2,-30.6
def main(name,pts):
    p=P();b=p.mb;c=p('M_PE_Casing'); P_=[np.array(q,float) for q in pts]; b.sweep(fillet(pts,.95,14),Ro,64,c)
    for a,q in zip(P_,P_[1:]):                                                                          # shrink joints every 12 m on straight runs
        L=np.linalg.norm(q-a);u=(q-a)/L; ax=int(abs(u).argmax())
        if ax==2: continue
        an='xyz'[ax] if u[ax]>0 else '-'+'xyz'[ax]
        for t in np.arange(4.2,L-2.,9.): b.lathe([(Ro-.004,0),(Ro+.012,.012),(Ro+.022,.05),(Ro+.022,.65),(Ro+.012,.688),(Ro-.004,.70)],64,a+u*t,an,c,closed=True)
    return put(name,p,N)
def cone(p,x,y,z): p.mb.lathe([(0,0),(Ro,0),(Ro,.10),(RH+.03,.34),(RH+.03,.42),(0,.42)],48,(x,y,z),mat=p('M_PE_Casing'))
zt_=FL-.45-.40
def leg(x,y): return [(x,y,zt_),(x,y,Zp)]
main('NET_Source_Outer',[*leg(-19.2,yW1),(-19.2,yF,Zp),(-2.6,yF,Zp),(-2.6,yS2,Zp),(-2.6,yS2,zt_)]); main('NET_Source_Inner',[*leg(-17.9,yW2),(-17.9,yR,Zp),(-4.,yR,Zp),(-4.,yS1,Zp),(-4.,yS1,zt_)])
XE=45.5; main('NET_District_Front',[*leg(7.1,yD1),(7.1,yF,Zp),(XE,yF,Zp)]); main('NET_District_Rear',[*leg(8.2,yD2),(8.2,yR,Zp),(XE,yR,Zp)])
p=P(); [cone(p,x,y,zt_-.001) for x,y in((-19.2,yW1),(-17.9,yW2),(-4.,yS1),(-2.6,yS2),(7.1,yD1),(8.2,yD2))]; put('NET_TransitionCones',p,N)
PC=m.pipe_cut(Ro,Rs)
for nm,y in(('Front',yF),('Rear',yR)):
    group('NET_CutEnd_'+nm,PC,N,(47.92,y,Zp)); p=P();p.mb.lathe([(Ro-.004,0),(Ro+.012,.012),(Ro+.024,.05),(Ro+.024,.75),(Ro+.012,.788),(Ro-.004,.80)],64,(XE-.4,y,Zp),'x',p('M_PE_Casing'),closed=True); put('NET_EndJoint_'+nm,p,N)
rb=.24
BR=[(18.6,-6.5),(39.6,-6.5),(27.6,17.5),(33.2,17.5)]
for i,(x,ye) in enumerate(BR):
    p=P();b=p.mb;c=p('M_PE_Casing'); xr=x+.9
    b.sweep(fillet([(xr,yR+Ro*.6,Zp),(xr,ye,Zp),(xr,ye,-.16)],.6,10),rb,40,c)
    b.sweep(fillet([(x,yF,Zp+Ro*.6),(x,yF,-1.0),(x,ye,-1.0),(x,ye,-.16)],.45,10),rb,40,c)
    b.lathe([(rb-.003,0),(rb+.10,0),(rb+.03,.10),(rb+.03,.34),(rb-.003,.36)],40,(xr,yR+Ro-.05,Zp),'y',c,closed=True); b.lathe([(rb-.003,0),(rb+.10,0),(rb+.03,.09),(rb+.03,.20),(rb-.003,.21)],40,(x,yF,Zp+Ro-.05),'z',c,closed=True)
    for xx,L in((xr,yR),(x,yF)): b.lathe([(Ro-.004,0),(Ro+.012,.012),(Ro+.022,.05),(Ro+.022,1.15),(Ro+.012,1.188),(Ro-.004,1.2)],64,(xx-.6,L,Zp),'x',c,closed=True)
    for xx,zz in((xr,Zp),(x,-1.)): b.lathe([(rb-.003,0),(rb+.09,0),(rb+.09,.03),(rb+.03,.07),(rb-.003,.07)],40,(xx,NY+.0,zz),'-y',p('M_Rubber'),closed=True)
    put(f'NET_Branch_{i+1:02d}',p,N)
p=P()
for x in(-19.2,-17.9,-4.,-2.6,7.1,8.2): p.mb.lathe([(Ro-.004,0),(Ro+.12,0),(Ro+.12,.03),(Ro+.04,.08),(Ro-.004,.08)],64,(x,NY,Zp),'-y',p('M_Rubber'),closed=True)
put('NET_WallCollars',p,N)

# =============================================================== 04 RESIDENTIAL
HM=m.house()
for i,(x,y,r,alt) in enumerate([(22.5,21.5,0,0),(38.5,21.5,0,1),(40.5,-.5,-90,0),(19.5,-.5,90,1)]):
    g=group(f'RES_Building_{i+1:02d}',HM,C['04_Residential'],(x,y,TOP),r)
    if alt:
        for o in g.children:
            for s in o.material_slots:
                if s.material and s.material.name=='M_Brick_WarmRed': s.link='OBJECT'; s.material=bpy.data.materials['M_Brick_Umber']

# =============================================================== 06 OVERLAY
OV=C['06_Overlay']
def chev(name,mat,s=1.): p=P();p.mb.prism([(-.55*s,-.42*s),(-.05*s,-.42*s),(.45*s,0),(-.05*s,.42*s),(-.55*s,.42*s),(-.10*s,0)],.07,(0,0,0),'z',p(mat)); return p.done(name)
CW,CC=chev('OV_Chevron_Warm','M_Overlay_Warm'),chev('OV_Chevron_Cool','M_Overlay_Cool'); k=0
def flow(pts,z,mesh,step=1.9):
    global k
    P_=np.array(pts,float); L=np.r_[0,np.cumsum(np.linalg.norm(P_[1:]-P_[:-1],axis=1))]
    for a,b_,l in zip(P_,P_[1:],L[1:]-L[:-1]):
        n=max(1,int(l/step)); u=(b_-a)/l
        for i in range(n): c=a+u*l*(i+.5)/n; ob(f'OV_Flow_{k:03d}',mesh,OV,(c[0],c[1],z),math.degrees(math.atan2(u[1],u[0]))); k+=1
zc=Zp+Ro+.035; zg=TOP+.03
flow([(-18.4,yF),(-3.6,yF)],zc,CW);flow([(-5.,yR),(-17.,yR)],zc,CC);flow([(8.2,yF),(44.6,yF)],zc,CW);flow([(44.6,yR),(9.3,yR)],zc,CC)
for x,ye in BR:
    e2=-8.6 if ye<0 else 14.5; flow([(x,-20.4),(x,e2)],zg,CW); flow([(x+.9,e2),(x+.9,-20.4)],zg,CC)
    flow([(x,-26.6),(x,-21.4)],.03,CW); flow([(x+.9,-21.4),(x+.9,-26.6)],.03,CC)

# =============================================================== 07 STUDIO / 08 CAMERAS / STATES
ST=C['07_Studio']
def sweepfloor(z,s,y1,h,name,scol):
    p=P(); r=h*.45; pr=[(-s,0),(y1-r,0)]+[(y1-r+r*math.sin(t),r-r*math.cos(t)) for t in np.linspace(.1,math.pi/2,14)]+[(y1,h)]; pr2=pr+[(y1+.5,h),(y1+.5,-.5),(-s,-.5)]
    V=[(x,y,zz+z) for x in(-s,s) for y,zz in pr2]; n=len(pr2); Q=[[i,(i+1)%n,(i+1)%n+n,i+n] for i in range(n)]; V=np.array(V,float); nn=[]
    for i in range(n): d=np.array(pr2[(i+1)%n])-np.array(pr2[i]); nn.append(unit(np.array([0,-d[1],d[0]])))
    nn=np.array(nn); NQ=np.empty((n,4,3)); np0=len(pr)
    for i in range(n):
        a=nn[i-1] if 0<i<np0-1 else nn[i]; c=nn[i+1] if i+1<np0-1 else nn[i]; na,nb_=unit(nn[i]+a),unit(nn[i]+c); NQ[i]=[na,nb_,nb_,na]
    tr=np.array(tessellate_polygon([[Vector((y,zz,0)) for y,zz in pr2]])); T=np.vstack([tr,tr+n]); TN=np.zeros((len(T),3,3));TN[:len(tr),:,0]=-1;TN[len(tr):,:,0]=1
    p.mb.add(V,np.array(Q),NQ,V[np.array(Q)][:,:,:2],T,TN,V[T][:,:,1:],p('M_Studio_Backdrop')); return ob(name,p.done(name),scol)
sweepfloor(-4.56,420,330,170,'ST_Backdrop',ST)
def sun(name,e_,rot,c,ang=.035,col_=(1,.955,.89)): l=bpy.data.lights.new(name,'SUN'); l.energy=e_;l.angle=ang;l.color=col_; return ob(name,l,c,(0,0,60),rot=[math.radians(a) for a in rot])
sun('ST_Key_Sun',3.9,(44,0,-38),ST)
def area(name,loc,tgt,e_,sx,sy,c,col_=(1,1,1)):
    l=bpy.data.lights.new(name,'AREA'); l.shape='RECTANGLE';l.size=sx;l.size_y=sy;l.energy=e_;l.color=col_; o=ob(name,l,c,loc); o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); o.visible_camera=False; return o
area('ST_Fill_Right',(95,-70,50),(5,0,0),26000,50,40,ST,(.90,.95,1)); area('ST_Rim_Back',(-20,110,75),(0,0,4),30000,90,25,ST)
area('DC_AisleFill',(-28,-4,7.6),(-28,-4,0),420,20,22,DCi,(.96,.98,1)); area('HR_HallFill',(2,-9.5,7.0),(2,-9.5,0),260,10,13,HRe,(1,.98,.95))
def cam(name,loc,tgt,lens,c=C['08_Cameras'],ortho=None,dof=None):
    d=bpy.data.cameras.new(name); d.lens=lens; d.clip_end=1500;d.clip_start=.05
    if ortho: d.type='ORTHO';d.ortho_scale=ortho
    o=ob(name,d,c,loc); o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    if dof: d.dof.use_dof=True; d.dof.focus_distance=(Vector(dof)-Vector(loc)).length; d.dof.aperture_fstop=7.1
    return o
H0=(20,-128,76); T0=(.5,-3.9,.6)
cam('CAM_01_Open_Hero34',H0,T0,47); cam('CAM_02_Closed_Hero34',(-62,-112,58),(-1,-2,1.5),48); cam('CAM_03_Flow_Overlay34',H0,T0,47)
cam('CAM_04_Open_TopOrtho',(0,0,140),(0,0.001,0),50,ortho=106); cam('CAM_05_Closed_FrontOrtho',(0,-150,13.45),(0,0,13.45),50,ortho=106); cam('CAM_06_Open_FrontSectionOrtho',(1.,-150,11.45),(1,0,11.45),50,ortho=64)
cam('CAM_07_ServerHall',(pods[1]+.38,-16.25,RF+1.62),(pods[1]-.12,-6,RF+1.16),21); cam('CAM_08_PlantInterior',(-1.2,-24.5,6.6),(2.9,-11.4,1.2),32)
cam('CAM_09_PipeCutEnds',(52.6,-34.4,.1),(46.7,-29.9,-1.75),46); cam('CAM_10_Courtyard',(30.9,-12.6,1.75),(29.2,8,4.6),20)
cam('CAM_15_SideOrtho',(150,0,13.95),(0,0,13.95),50,ortho=74)
for n_,e_ in(('CAM_07_ServerHall',1.0),('CAM_08_PlantInterior',.45),('CAM_10_Courtyard',1.15),('CAM_09_PipeCutEnds',.35)): bpy.data.objects[n_]['render_exposure']=e_
sc.camera=bpy.data.objects['CAM_01_Open_Hero34']
vl=sc.view_layers[0]; vl.name='Open Cutaway'; v2=sc.view_layers.new('Closed District'); v3=sc.view_layers.new('Heat Flow Overlay')
def lc(v,n):
    def f(l):
        if l.name==n: return l
        for x in l.children:
            r_=f(x)
            if r_: return r_
    return f(v.layer_collection)
for n in('DC_FrontFacade_Removable','DC_Roof_Removable','HR_FrontFacade_Removable','HR_Roof_Removable','G_Terrain_Section_Removable'):
    for v in(vl,v3): lc(v,n).exclude=True
for v in(vl,v2): lc(v,'06_Overlay').exclude=True
lc(v2,'03_DistrictNetwork').exclude=True

# =============================================================== MODULE STUDIO SCENE (linked data)
s2=bpy.data.scenes.new('Module_Studio'); s2.world=W; s2.unit_settings.system='METRIC'
def c2(n,par=None): c=bpy.data.collections.new(n); (par or s2.collection).children.link(c); return c
MC={k_:c2(k_) for k_ in('MS_A01_ServerRack','MS_A02_HeatPump','MS_A03_PlateHX','MS_A04_PipeKit','MS_Studio','MS_Cameras')}
rk2=dict(RK); fd=rk2['FrontDoor']; rk2['FrontDoor']=(fd[0],fd[1],-118)
group('MS_Rack_Closed',{**RK,'Equipment':EQ[1]},MC['MS_A01_ServerRack'],(-6.3,0,0)); group('MS_Rack_Open',{**rk2,'Equipment':EQ[2]},MC['MS_A01_ServerRack'],(-4.75,0,0)); group('MS_Rack_Rear',{**RK,'Equipment':EQ[0]},MC['MS_A01_ServerRack'],(-3.3,0,0),180)
group('MS_HeatPump',HPm,MC['MS_A02_HeatPump'],(.6,.3,0),90); group('MS_PlateHX',PHm,MC['MS_A03_PlateHX'],(5.2,-.3,0),0)
for i in(0,1): group(f'MS_Pipe_{i}',PC,MC['MS_A04_PipeKit'],(9.6,-.4+i*1.15,Ro+.06),0)
p=P(); [p.mb.box((.14,2.3,.06),(x,.175,.03),.005,p('M_Timber')) for x in(7.5,8.7)]; ob('MS_PipeBearers',p.done('MS_PipeBearers'),MC['MS_A04_PipeKit'])
sweepfloor(0,60,14,16,'MS_Backdrop',MC['MS_Studio']); sun('MS_Key_Sun',2.2,(48,0,-36),MC['MS_Studio'],.09)
area('MS_Softbox_L',(-7,-8,6),(0,0,1),700,5,3,MC['MS_Studio']); area('MS_Softbox_R',(12,-7,5),(5,0,1),520,3,4,MC['MS_Studio'],(.93,.97,1)); cM=MC['MS_Cameras']
cam('CAM_11_Rack_Macro',(-3.95,-3.15,1.62),(-4.82,0,1.18),50,cM); cam('CAM_12_HeatPump',(-5.0+.4,-4.6,2.7),(.55,.2,1.0),44,cM) ; cam('CAM_13_PlateHX_Macro',(3.05,-2.55,1.75),(5.2,.12,1.0),46,cM); cam('CAM_14_ModuleLineup',(1.9,-19.5,3.6),(1.9,0,1.15),34,cM); cam('CAM_16_HeatPump_Compressor',(2.9,-2.6,2.75),(.65,.2,1.55),50,cM)
for o in MC['MS_Cameras'].objects: o['render_exposure']=-.35
s2.camera=bpy.data.objects['CAM_14_ModuleLineup']
for s in(sc,s2):
    s.render.engine='CYCLES'; s.cycles.samples=128; s.cycles.use_adaptive_sampling=True; s.cycles.adaptive_threshold=.02; s.cycles.use_denoising=True; s.cycles.max_bounces=8; s.cycles.transparent_max_bounces=24; s.cycles.sample_clamp_indirect=6; s.cycles.blur_glossy=.5
    s.render.resolution_x=1920; s.render.resolution_y=1200; s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Medium High Contrast'; s.view_settings.exposure=.28
bpy.data.orphans_purge(do_recursive=True)
bpy.ops.file.pack_all(); bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=OUT,compress=True)
print('OBJECTS',len(bpy.data.objects),'MESHES',len(bpy.data.meshes),'RACKS',cnt,'MB',os.path.getsize(OUT)/1e6)
