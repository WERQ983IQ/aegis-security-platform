"""A01-A08 module meshes. Units: metres. Front faces -Y, origin at floor centre unless noted."""
import numpy as np, math
from lib import *

class P:
    """multi-material mesh builder: p('M_x') -> material index"""
    def __init__(s): s.mb=MB(); s.m=[]
    def __call__(s,n):
        if n not in s.m: s.m.append(n)
        return s.m.index(n)
    def done(s,name): return s.mb.mesh(name,s.m)

# ------------------------------------------------------------------ A01
RW,RD,RH=.8,1.2,2.1
def rack():
    out={}
    p=P();b=p.mb; g=p('M_Paint_Graphite'); z=p('M_Steel_Zinc'); d=p('M_Plastic_Dark')
    for sx in(-1,1):
        for y in(-.555,.555): b.box((.05,.06,1.98),(sx*.37,y,1.055),.004,g)       # corner posts
        b.box((.018,1.04,1.94),(sx*.389,0,1.055),.003,g)                           # side panel
        b.box((.004,.92,.012),(sx*.3995,0,1.055),.001,d)                           # panel split line
        for zz in(.56,1.55): b.lathe([(0,0),(.013,0),(.013,.003),(.008,.003),(.007,.0015),(0,.0015)],16,(sx*.398,-.46,zz),'x' if sx>0 else '-x',z)
        for y in(-.44,.44):                                                         # 19" rails with square holes
            b.wall(.04,1.9,.002,[(.013,.023,.02+k*.0635+.0,.03+k*.0635) for k in range(29)],z,xf=TR(sx*.262-.02,y,.1))
            b.box((.003,.05,1.9),(sx*.243,y+(.026 if y<0 else -.026),1.05),.0008,z)
        for zz in(.12,1.0,1.98): b.box((.10,.03,.03),(sx*.30,-.41,zz),.002,g); b.box((.10,.03,.03),(sx*.30,.41,zz),.002,g)
    b.bx(-.4,.4,-.585,.585,2.045,2.1,.005,g)                                         # roof
    for x in(-.22,.22): b.box((.24,.12,.004),(x,.36,2.102),.0015,d); b.box((.22,.10,.012),(x,.36,2.104),.002,p('M_Rubber'))
    b.box((.5,.34,.006),(0,-.2,2.102),.002,z)
    b.bx(-.4,.4,-.585,.585,.03,.1,.005,g); 
    for sx in(-1,1):
        for y in(-.5,.5): b.cyl(.022,.03,(sx*.34,y,0),mat=z,seg=16); 
    b.box((.62,.004,.05),(0,-.587,.065),.001,d)
    out['Cabinet']=p.done('A01_Rack_Cabinet')
    # perforated front door (hinged at left, closed)
    def door(w,x0,hinge,front=True):
        p=P();b=p.mb;g=p('M_Paint_Graphite');z=p('M_Steel_Satin');pf=p('M_Perforated_Graphite');d=p('M_Plastic_Dark'); h=1.94
        t=.028; r=.035
        b.bx(0,r,-t,0,0,h,.003,g);b.bx(w-r,w,-t,0,0,h,.003,g);b.bx(r,w-r,-t,0,0,r,.003,g);b.bx(r,w-r,-t,0,h-r,h,.003,g)
        for k in((1,2) if front else (1,)): b.bx(r,w-r,-t*.55,-.001,h*k/(3 if front else 2)-.012,h*k/(3 if front else 2)+.012,.002,g)
        b.bx(r-.004,w-r+.004,-t+.004,-t+.0055,r-.004,h-r+.004,.0003,pf)
        hx=w-r/2 if hinge<0 else r/2
        b.box((.026,.012,.20),(hx,-t-.004,h*.5),.004,d); b.box((.014,.014,.13),(hx,-t-.014,h*.5+.012),.005,z); b.cyl(.0065,.004,(hx,-t-.010,h*.5-.08),'-y',.0008,16,z)
        xh=0 if hinge<0 else w
        for zz in(.16,h/2,h-.16): b.cyl(.007,.07,(xh+(.0075 if hinge<0 else -.0075),-t-.004,zz-.035),mat=z,seg=16,b=.001)
        return p
    out['FrontDoor']=(door(.784,0,-1).done('A01_Rack_FrontDoor'),(-.392,-.587,.1),0)
    out['RearDoorL']=(door(.390,0,-1,False).done('A01_Rack_RearDoorL'),(.392,.587,.1),180)
    out['RearDoorR']=(door(.390,0,1,False).done('A01_Rack_RearDoorR'),(-.0,.587,.1),180)
    return out
def rack_equipment(seed):
    p=P();b=p.mb;rng=np.random.default_rng(seed); g=p('M_Plastic_Dark');z=p('M_Steel_Zinc');pg=p('M_Paint_CladDark');lg=p('M_LED_Green');la=p('M_LED_Amber');sc=p('M_Interior_Dark');pf=p('M_Perforated_Graphite');cb=p('M_CableA');st=p('M_Steel_Satin')
    U=.04445; z0=.118; u=0; F=-.452
    while u<41:
        k=rng.choice(['s1','s2','d2','sw','bl'],p=[.40,.2,.2,.08,.12]); n=2 if k in('s2','d2') else 1
        if u+n>41: k,n='bl',1
        h=n*U-.0012; a=z0+u*U; c=a+h/2
        if k!='bl':
            b.bx(-.218,.218,F+.012,F+(.42 if k=='sw' else .78),a,a+h,.0015,z)            # chassis
            for sx in(-1,1):
                b.box((.050,.0115,h),(sx*.237,F+.0055,c),.0015,pg); b.box((.008,.022,min(h*.7,.05)),(sx*.231,F-.012,c),.003,st)
            b.box((.44,.012,h),(0,F+.006,c),.0015,pg)
            # rear: psu + ports
            yb=F+(.42 if k=='sw' else .78)
            for x in(-.15,-.06): b.box((.07,.006,h*.8),(x,yb+.003,c),.001,g); b.box((.045,.004,h*.5),(x-.005,yb+.007,c),.001,sc)
            for x in np.arange(.02,.20,.03): b.box((.016,.004,.012),(x,yb+.002,c),.0006,sc)
        else: b.box((.482,.004,h),(0,F+.004,c),.0012,pg)
        f=F-.0005
        if k=='s1':
            for i in range(8): b.box((.044,.006,h*.62),(-.19+i*.048,f-.002,c-.003),.0012,g); b.box((.030,.003,.004),(-.19+i*.048,f-.0055,c-.012),.0008,st)
            for j in range(7): b.box((.03,.003,.0022),(.197,f-.001,a+.009+j*.0045),.0005,sc)
            b.box((.003,.002,.003),(.186,f-.0008,a+h-.006),.0004,lg)
        elif k=='s2':
            for i in range(4):
                for j in range(3): b.box((.098,.006,h*.29),(-.152+i*.1015,f-.002,a+h*(.18+.32*j)),.0012,g); b.box((.022,.003,h*.2),(-.112+i*.1015,f-.0055,a+h*(.18+.32*j)),.0008,st); b.box((.0025,.002,.0025),(-.192+i*.1015,f-.0055,a+h*(.18+.32*j)),.0004,lg if rng.random()>.12 else la)
        elif k=='d2':
            b.bx(-.2,.2,f-.0015,f-.0005,a+.008,a+h-.008,.0002,pf); b.box((.40,.0008,h-.016),(0,f-.0002,c),.0002,sc)
            for x in(-.203,.203): b.box((.006,.006,h-.008),(x,f-.002,c),.001,g)
            for zz in(a+.005,a+h-.005): b.box((.40,.006,.006),(0,f-.002,zz),.001,g)
            b.box((.004,.002,.004),(.208,f-.003,a+h-.012),.0005,lg)
        elif k=='sw':
            for i in range(24):
                for j in range(2):
                    x=-.196+i*.0148+(i//6)*.004; b.box((.0115,.002,.0105),(x,f-.0006,a+.012+j*.0165),.0004,sc)
                    if j and i%3==0: b.box((.0025,.002,.0015),(x,f-.0008,a+.0375),.0003,lg)
            for i in range(0,24,2):       # short tidy patch cords to side manager
                x=-.196+i*.0148+(i//6)*.004; zz=a+.012; b.sweep(fillet([(x,f+.001,zz),(x,f-.022,zz),(.226,f-.022-.0012*i/2,zz-.001*i/2)],.008,4),.0022,8,cb)
        u+=n
    for sx in(-1,1): b.box((.045,.06,1.86),(sx*.323,.50,1.05),.004,pg)                      # vertical rear PDUs
    for sx in(-1,1):
        for k in range(20): b.box((.024,.003,.020),(sx*.323,.5315,.2+k*.088),.001,sc)
    return p.done(f'A01_Rack_Equipment_{"ABC"[seed%3]}')

# ------------------------------------------------------------------ A02
HP_NOZ=[(-.66,.82),(-.24,.82),(.24,.82),(.66,.82)]; HP_Y=2.86; HP_R=.085
def heatpump():
    out={}
    p=P();b=p.mb;s=p('M_Paint_Skid');rb=p('M_Rubber');z=p('M_Steel_Zinc')
    I=[(-.055,0),(.055,0),(.055,.012),(.005,.018),(.005,.182),(.055,.188),(.055,.2),(-.055,.2),(-.055,.188),(-.005,.182),(-.005,.018),(-.055,.012)]
    for x in(-.8,.8): b.prism([(a,c) for a,c in I],5.3,(x,2.65,.05),'-y',s)
    for y in(-2.55,-1.5,-.5,.5,1.5,2.55): b.prism(I,1.584,(-.792,y,.0502),'x',s,xf=TR(0,0,0)) if False else b.box((1.588,.09,.15),(0,y,.15),.004,s)
    for x in(-.8,.8):
        for y in(-2.5,-1.25,0,1.25,2.5): b.cyl(.075,.02,(x,y,0),mat=z,b=.002); b.cyl(.065,.03,(x,y,.02),mat=rb,b=.004); b.hexb(.014,.016,(x+.032,y,.068),mat=z)
    for sx in(-1,1):                                                               # lifting lugs
        for y in(-2.3,2.3): b.tube(.055,.028,.018,(sx*.858 if sx>0 else sx*.876,y,.17),'x',seg=24,mat=s)
    for x in(-.86,.86):                                                             # compressor frame
        for y in(-.95,1.0): b.box((.09,.09,1.2),(x*.98,y,.85),.004,s); b.box((.15,.15,.012),(x*.98,y,.256),.002,s)
        b.box((.08,2.05,.08),(x*.98,.025,1.49),.004,s)
    for y in(-.95,-.1,1.0): b.box((1.60,.10,.09),(0,y,1.49),.004,s)
    out['Skid']=p.done('A02_HeatPump_Skid')
    # vessels
    p=P();b=p.mb;j=p('M_Paint_BlueGrey');st=p('M_Steel_Satin');z=p('M_Steel_Zinc');sk=p('M_Paint_Skid');blk=p('M_Rubber')
    for x,nm in((-.45,'E'),(.45,'C')):
        b.cyl(.36,3.75,(x,-1.6,.82),'y',.01,64,j)
        for y in(-1.3,-.25,.8,1.85): b.lathe([(.359,0),(.366,.001),(.366,.029),(.359,.03)],64,(x,y,.82),'y',z,closed=True); b.box((.035,.06,.03),(x,y+.015,.82+.372),.003,z)
        for y in(-1.66,2.15):                                                       # tube sheets
            b.cyl(.425,.05,(x,y,.82),'y',.004,64,sk)
        b.cyl(.40,.05,(x,2.20,.82),'y',.004,64,j); b.lathe([(0,0),(.385,0),(.385,.20),(.37,.23),(.33,.255),(.25,.27),(0,.27)],64,(x,2.25,.82),'y',j)
        b.lathe([(0,0),(.385,0),(.385,.05),(.36,.10),(.29,.15),(.18,.18),(0,.19)],64,(x,-1.66,.82),'-y',j)
        for k in range(20):
            a=(k+.5)*2*math.pi/20; b.hexb(.012,.016,(x+.402*math.cos(a),2.15,.82+.402*math.sin(a)),'-y',z) ; b.hexb(.012,.016,(x+.405*math.cos(a),-1.66,.82+.405*math.sin(a)),'-y',z)
        for y in(-1.25,1.75):                                                       # saddles
            n=16; arc=[(.372*math.sin(t),-.372*math.cos(t)) for t in np.linspace(math.radians(62),math.radians(-62),n)]
            b.prism([(-.33,-.57),(.33,-.57)]+arc,.10,(x,y-.05,.82),'y',sk,xf=TR(x,0,.82)@np.diag([-1,1,1,1.])@TR(-x,0,-.82)) if False else b.prism([(-.33,.57),(.33,.57)]+[(a,-c) for a,c in arc],.10,(x,y-.05,.82),'y',sk)
        for nx in(-.21,.21):                                                        # water nozzles
            b.nozzle(HP_R,HP_Y-2.512,(x+nx,2.51,.82),'y',st); 
        b.cyl(.012,.10,(x+.12,-1.0,1.165),'z',.001,12,st); b.cyl(.035,.03,(x+.12,-1.0,1.25),'z',.003,20,blk)
    for x,zc in HP_NOZ: b.flange(HP_R,(x,HP_Y-.03,zc),'y',.03,st,z,8,bore=HP_R*.85,hole=blk)
    out['Vessels']=p.done('A02_HeatPump_Vessels')
    # compressor, separator, refrigerant piping
    p=P();b=p.mb;j=p('M_Paint_BlueGrey');st=p('M_Steel_Satin');z=p('M_Steel_Zinc');sk=p('M_Paint_Skid');cu=p('M_Alu_Jacket');blk=p('M_Rubber');dk=p('M_Plastic_Dark')
    C=1.93
    b.lathe([(0,0),(.20,0),(.215,.015),(.215,.10),(.30,.14),(.30,.72),(.345,.74),(.345,.80),(.30,.82),(.30,1.30),(.345,1.32),(.345,1.38),(.29,1.40),(.29,1.86),(.27,1.90),(.18,1.93),(0,1.93)],64,(0,-.95,C),'y',j)
    for y in(-.19,.39):
        for k in range(16): a=(k+.5)*2*math.pi/16; b.hexb(.011,.015,(.322*math.cos(a),-.95+(.74 if y<0 else 1.32),C+.322*math.sin(a)),'-y',z); b.hexb(.011,.015,(.322*math.cos(a),-.95+(.80 if y<0 else 1.38),C+.322*math.sin(a)),'y',z)
    for k in range(24):                                                             # motor cooling ribs
        a=math.radians(20+k*6.0+ (0 if k<12 else 74)); M=TR(0,.12,C)@RO('y',math.degrees(a)); b.box((.030,.40,.007),(.306,0,0),.002,j,xf=M)
    for y in(-.42,.72): b.box((.42,.09,.12),(0,y,1.60),.006,j); b.box((.52,.12,.02),(0,y,1.545),.003,sk); [b.hexb(.012,.016,(sx*.235,y,1.555),mat=z) for sx in(-1,1)]
    b.box((.26,.34,.13),(0,.68,C+.33),.012,dk); b.cyl(.02,.05,(.10,.86,C+.33),'y',.003,16,blk);
    # separator
    for a in(90,210,330): b.box((.03,.03,.95),(.17*math.cos(math.radians(a)),-1.42+.17*math.sin(math.radians(a)),.70),.003,sk)
    b.box((.62,.44,.02),(0,-1.42,.235),.003,sk)
    b.lathe([(0,0),(.10,.01),(.17,.05),(.20,.11),(.20,.93),(.17,.99),(.10,1.03),(0,1.04)],48,(0,-1.42,1.12),'z',j)
    b.lathe([(.199,0),(.206,.002),(.206,.028),(.199,.03)],48,(0,-1.42,1.6),'z',z,closed=True)
    def ins(path,r,R): b.sweep(fillet(path,R,8),r,28,cu)
    ins([(-.45,1.42,1.17),(-.45,1.42,C),(0,1.42,C),(0,.985,C)] if False else [(-.45,1.42,1.17),(-.45,1.42,C),(-.0,1.42,C),(0,.98,C)],.075,.16)
    b.flange(.085,(0,1.01,C),'-y',.03,st,z,8); b.flange(.085,(-.45,1.42,1.175),'z',.03,st,z,8)
    ins([(0,-.62,C+.29),(0,-.62,2.45),(0,-1.42,2.45),(0,-1.42,2.15)],.05,.12); b.flange(.055,(0,-.62,C+.29),'z',.022,st,z,6); b.flange(.055,(0,-1.42,2.155),'z',.022,st,z,6)
    ins([(.19,-1.42,1.95),(.50,-1.42,1.95),(.50,-1.42,1.16)],.05,.12); b.flange(.055,(.185,-1.42,1.95),'x',.022,st,z,6); b.flange(.055,(.50,-1.42,1.172),'z',.022,st,z,6)
    b.sweep(fillet([(.45,1.2,.47),(.45,1.2,.33),(-.45,1.2,.33),(-.45,1.2,.47)],.06,8),.028,20,st)     # liquid line
    b.cyl(.045,.12,(-.06,1.2,.33),'x',.004,24,j); b.cyl(.02,.08,(0,1.2,.36),'z',.003,16,dk)
    # gauges
    for x,y in((-.45,-.7),(.45,-.7)): b.cyl(.01,.16,(x,y,1.16),'z',.001,12,st); b.cyl(.05,.028,(x,y-.014,1.36),'y',.004,32,st); b.cyl(.043,.002,(x,y-.0145,1.36),'-y',.0004,32,p('M_Plastic_Light')); b.box((.003,.0015,.034),(x,y-.017,1.368),.0003,blk,xf=TR(x,0,1.36)@RO('y',35)@TR(-x,0,-1.36))
    out['Compressor']=p.done('A02_HeatPump_Compressor')
    # electrical enclosure
    p=P();b=p.mb;l=p('M_Paint_LightGrey');z=p('M_Steel_Zinc');dk=p('M_Plastic_Dark');rb=p('M_Rubber');sc=p('M_Screen_Off');st=p('M_Steel_Satin')
    b.bx(-.82,.82,-2.52,-2.12,.35,2.05,.008,l); b.bx(-.80,.80,-2.50,-2.14,.25,.352,.004,dk)
    for x0 in(-.81,.005):
        b.bx(x0,x0+.805,-2.545,-2.522,.37,2.03,.005,l); hx=x0+.76 if x0<0 else x0+.045
        b.box((.04,.006,.17),(hx,-2.548,1.2),.003,dk); b.box((.016,.018,.12),(hx,-2.556,1.21),.005,st)
        for zz in(.55,1.2,1.85): b.cyl(.009,.08,((x0-.002 if x0<0 else x0+.807),-2.552,zz),mat=z,seg=16,b=.001)
        for k in range(9): b.box((.34,.008,.010),(x0+.40,-2.549,.50+k*.022),.002,dk)
    b.box((.24,.010,.16),(-.42,-2.549,1.62),.004,dk); b.box((.21,.004,.13),(-.42,-2.555,1.62),.001,sc)
    b.box((.16,.003,.07),(.42,-2.5475,1.66),.0008,st); [b.cyl(.003,.0015,(.42+sx*.07,-2.549,1.66+sz*.026),'-y',.0004,10,z) for sx in(-1,1) for sz in(-1,1)]
    for x in(-.60,-.52): b.cyl(.013,.012,(x,-2.545,1.42),'-y',.003,20,dk)
    for i in range(4):                                                              # motor feeders: glands -> tray -> terminal box
        x=.24+i*.045; zc=2.20+.0; b.cyl(.020,.03,(x,-2.32,2.049),'z',.003,16,dk); b.sweep(fillet([(x,-2.32,2.075),(x,-2.32,2.262),(x,.60+i*.05,2.262),(.128,.60+i*.05,2.262)],.035,5),.011,12,rb)
    for sx in(.205,.415): b.bx(sx-.002,sx+.002,-2.15,.45,2.235,2.285,.0008,z)
    for k in range(9): b.bx(.207,.413,-2.05+k*.29,-2.03+k*.29,2.238,2.246,.001,z)
    for y in(-.95,-.1): b.box((.03,.03,.70),(.435,y,1.888),.002,z); b.box((.262,.03,.012),(.318,y,2.230),.002,z)
    out['Enclosure']=p.done('A02_HeatPump_Enclosure')
    return out

# ------------------------------------------------------------------ A03
PHE_PORT=[(-.2,.38),(-.2,1.68),(.2,.38),(.2,1.68)]; PHE_Y=-.17; PHE_R=.075
def phe():
    out={}
    p=P();b=p.mb;bl=p('M_Paint_DeepBlue');z=p('M_Steel_Zinc');st=p('M_Steel_Satin');sk=p('M_Paint_Skid')
    b.bx(-.37,.37,0,.05,.10,1.98,.005,bl); b.bx(-.37,.37,.80,.85,.16,1.90,.005,bl)
    for sx in(-1,1):
        b.box((.07,.16,.10),(sx*.31,.025,.05),.004,sk); b.box((.12,.22,.014),(sx*.31,.025,.007),.002,sk); b.hexb(.012,.014,(sx*.345,.105,.014),mat=z); b.hexb(.012,.014,(sx*.345,-.055,.014),mat=z)
    b.bx(-.035,.035,.05,1.40,1.905,1.98,.004,st); b.bx(-.022,.022,.05,1.40,.105,.145,.003,st)          # carrying / guide bars
    b.box((.12,.09,1.96),(0,1.445,.99),.004,bl); b.box((.32,.2,.016),(0,1.445,.008),.002,sk); [b.hexb(.012,.014,(sx*.12,1.445,.016),mat=z) for sx in(-1,1)]
    for zz in(1.942,.125): b.hexb(.014,.018,(0,1.49,zz),'y',z)
    b.box((.05,.05,.05),(0,.825,1.885),.004,z)                                                            # roller block
    # lifting eyes
    for sx in(-1,1): b.tube(.035,.018,.014,(sx*.26-.007,.025,2.005),'x',seg=24,mat=z)
    b.box((.17,.003,.10),(0,-.0015,1.02),.0008,st); [b.cyl(.003,.0015,(sx*.075,-.003,1.02+sz*.04),'-y',.0004,10,z) for sx in(-1,1) for sz in(-1,1)]
    for x,zz in PHE_PORT:
        b.nozzle(PHE_R,.168,(x,0,zz),'-y',st); b.flange(PHE_R,(x,PHE_Y+.028,zz),'-y',.028,st,z,8,ro=.125,bore=PHE_R*.85,hole=p('M_Rubber')); b.lathe([(PHE_R-.002,0),(PHE_R+.028,0),(PHE_R+.028,.006),(PHE_R-.002,.012)],40,(x,0,zz),'-y',st,closed=True)
    out['Frame']=p.done('A03_PHE_Frame')
    p=P();b=p.mb;z=p('M_Steel_Zinc');
    zs=[.26,.52,.80,1.08,1.36,1.62,1.80]
    for sx in(-1,1):
        for zz in zs:
            b.cyl(.013,1.10,(sx*.335,-.075,zz),'y',.002,20,z)
            prof=[]                                                                                         # threaded projecting end
            n=34
            for k in range(n): prof+=[(.0130,k*.005),(.0146,k*.005+.0025)]
            b.lathe([(0,0)]+[(r,h+.0004) for r,h in prof]+[(0,n*.005+.001)],20,(sx*.335,.875,zz),'y',z)
            for y,ax in((0,'-y'),(.85,'y')): b.hexb(.026,.028,(sx*.335,y,zz),ax,z)
    out['TieBolts']=p.done('A03_PHE_TieBolts')
    # plate pack: interlocking corrugated edges give the characteristic side pattern
    p=P();b=p.mb;st=p('M_Steel_Plate');gk=p('M_Rubber'); n=94;pitch=.75/n; h0,h1=.17,1.885; m=72
    zz=np.linspace(h0,h1,m+1); w=.283; t=.0030
    for i in range(n):
        y0=.05+pitch*(i+.5); ph=0 if i%2 else math.pi; wv=.0021*np.sin(np.linspace(0,2*math.pi*18,m+1)+ph)
        V=np.array([(sx*w,y0+dy+wv[k],zz[k]) for dy in(-t/2,t/2) for sx in(-1,1) for k in range(m+1)]); k=np.arange(m);M=m+1
        id_=lambda d,s,k:(d*2+s)*M+k
        Q=[];N=[]
        for d,ny in((0,-1),(1,1)): Q.append(np.stack([id_(d,0,k),id_(d,1,k),id_(d,1,k+1),id_(d,0,k+1)],1));N.append(np.tile((0,ny,0),(m,1)))
        for s_,nx in((0,-1),(1,1)): Q.append(np.stack([id_(0,s_,k),id_(1,s_,k),id_(1,s_,k+1),id_(0,s_,k+1)],1));N.append(np.tile((nx,0,0),(m,1)))
        for kk,nz in((0,-1),(m,1)): Q.append(np.array([[id_(0,0,kk),id_(0,1,kk),id_(1,1,kk),id_(1,0,kk)]]));N.append(np.array([(0,0,nz)]))
        Q=np.concatenate(Q);N=np.repeat(np.concatenate(N).astype(float)[:,None],4,1); b.add(V,Q,N,b.buv(V[Q],N),mat=st)
        if i<n-1: b.bx(-.272,.272,y0+t/2+.0002,y0+pitch-t/2-.0002,h0+.012,h1-.012,.0003,gk)
    out['PlatePack']=p.done('A03_PHE_PlatePack')
    return out

# ------------------------------------------------------------------ A04  (axis +X, cut face at x=0, runs to -X)
def pipe_cut(ro,rs,L=2.4,step=(.0,.28,.62)):
    """stepped factory-style cut end: steel longest, then foam, then casing"""
    a={}
    c,f,s=-step[2],-step[1],-step[0]
    p=P();p.mb.tube(ro,ro-.014*ro/.45*1.3,L-step[2],(-L,0,0),'x',.003,96,p('M_PE_Casing')); a['Casing']=p.done('A04_Pipe_Casing')
    p=P();ri=ro-.014*ro/.45*1.3; p.mb.tube(ri-.0006,rs+.0006,L-step[1],(-L,0,0),'x',.004,96,p('M_PUR_Foam')); a['Insulation']=p.done('A04_Pipe_Insulation')
    p=P();b=p.mb;st=p('M_Steel_Carbon'); w=.012; b.lathe([(rs-w,0),(rs,0),(rs,L-.010),(rs-.008,L),(rs-w,L)],96,(-L,0,0),'x',p('M_Steel_Carbon'),closed=True); a['ServicePipe']=p.done('A04_Pipe_Service')
    return a

# ------------------------------------------------------------------ windows / doors / louvres
def window(w,h,kind):
    """origin: lower-left of opening, exterior plane y=0; frame recessed"""
    p=P();b=p.mb;f=p('M_Paint_Graphite');gl=p('M_Glass_Window');rb=p('M_Rubber');al=p('M_Alu_Anodised'); y0,y1=.11,.185; g=.004
    def fr(x0,x1,z0,z1,t,ya,yb):
        b.bx(x0,x0+t,ya,yb,z0,z1,.004,f);b.bx(x1-t,x1,ya,yb,z0,z1,.004,f);b.bx(x0+t,x1-t,ya,yb,z0,z0+t,.004,f);b.bx(x0+t,x1-t,ya,yb,z1-t,z1,.004,f)
    fr(g,w-g,g,h-g,.045,y0,y1); mx=w*.62
    b.bx(mx-.022,mx+.022,y0,y1,.05,h-.05,.004,f)
    for x0,x1 in((.052,mx-.025),(mx+.025,w-.052)):
        fr(x0,x1,.052,h-.052,.040,y0+.012,y1+.008); b.bx(x0+.036,x1-.036,y0+.034,y0+.058,.088,h-.088,.001,gl)
        for a,c in((x0+.0405,x0+.046),(x1-.046,x1-.0405)): b.bx(a,c,y0+.026,y0+.0335,.093,h-.093,.001,rb)
    b.box((.018,.03,.10),(mx+.045,y1+.02,h*.48),.004,al)
    if kind!='D':
        b.prism([(-.045,-.028),(-.045,.0),(.118,.026),(.118,-.004),(-.035,-.030)],w-.006,(.003,0,0),'x',al,xf=np.array([[1,0,0,0],[0,1,0,0],[0,0,1,.0],[0,0,0,1.]])) if False else b.bx(.003,w-.003,-.045,.112,-.004,.0035,.0015,al)
        b.bx(.003,w-.003,-.045,-.041,-.034,-.002,.0012,al)
    if kind in('A','D'):                                                                # curtains, solid thin folded sheets
        cu=p('M_Curtain')
        for x0,x1 in((.03,w*.24),(w*.80,w-.03)):
            n=max(10,int((x1-x0)/.012)); xs=np.linspace(x0,x1,n); ys=.30+.022*np.sin(np.linspace(0,(x1-x0)/.075*2*math.pi,n)); b.prism(list(zip(xs,ys))+list(zip(xs[::-1],ys[::-1]+.004)),h-.06,(0,0,.02),'z',cu)
        b.cyl(.012,w-.02,(.01,.30,h-.03),'x',.002,12,al)
    if kind=='B': b.bx(.04,w-.04,.225,.228,h*.45,h-.03,.0005,p('M_Curtain')); b.bx(.04,w-.04,.219,.233,h*.45-.02,h*.45,.003,al); b.cyl(.025,w-.08,(.04,.226,h-.03),'x',.002,16,p('M_Curtain'))
    return p.done(f'WIN_{int(w*100)}x{int(h*100)}_{kind}')
def pdoor(w=1.05,h=2.2,col='M_Paint_Graphite',glazed=False):
    p=P();b=p.mb;f=p(col);z=p('M_Steel_Satin');rb=p('M_Rubber'); g=.004
    b.bx(g,.06,.03,.13,0,h-g,.004,f);b.bx(w-.06,w-g,.03,.13,0,h-g,.004,f);b.bx(.06,w-.06,.03,.13,h-.06,h-g,.004,f); b.bx(.004,w-.004,.0,.14,-.015,.012,.003,p('M_Alu_Anodised'))
    if glazed:
        t=.085; b.bx(.064,.064+t,.05,.10,.018,h-.064,.004,f);b.bx(w-.064-t,w-.064,.05,.10,.018,h-.064,.004,f);b.bx(.064+t,w-.064-t,.05,.10,.018,.20,.004,f);b.bx(.064+t,w-.064-t,.05,.10,h-.15,h-.064,.004,f)
        b.bx(.145,w-.145,.062,.086,.195,h-.145,.001,p('M_Glass_Window')); b.cyl(.014,.9,(w-.11,-.005,.65),mat=z,seg=20); [b.cyl(.008,.056,(w-.11,-.005,q),'y',.001,12,z) for q in(.75,1.45)]
    else:
        b.bx(.064,w-.064,.05,.095,.018,h-.064,.004,f); b.box((.045,.008,.18),(w-.12,.047,1.05),.003,z); b.cyl(.010,.05,(w-.12,.045,1.08),'-y',.002,16,z); b.cyl(.010,.12,(w-.115,-.002,1.08),'-x',.003,16,z); b.cyl(.012,.006,(w-.12,.044,1.0),'-y',.001,16,rb)
        b.bx(.09,w-.09,.044,.050,.03,.24,.001,z)
    for q in(.25,h/2,h-.3): b.cyl(.009,.11,(.062,.036,q),mat=z,seg=14,b=.001)
    return p.done(f'DOOR_{int(w*100)}x{int(h*100)}{"_Glazed" if glazed else ""}')
def louvre(w,h,col='M_Paint_Graphite'):
    p=P();b=p.mb;f=p(col);d=p('M_Interior_Dark'); g=.004;t=.06
    b.bx(g,t,-.02,.15,g,h-g,.004,f);b.bx(w-t,w-g,-.02,.15,g,h-g,.004,f);b.bx(t,w-t,-.02,.15,g,t,.004,f);b.bx(t,w-t,-.02,.15,h-t,h-g,.004,f)
    m=max(1,round(w/1.1))
    for i in range(1,m): x=t+(w-2*t)*i/m; b.bx(x-.02,x+.02,-.014,.12,t,h-t,.003,f)
    n=int((h-2*t)/.075); 
    for i in range(m):
        x0=t+(w-2*t)*i/m+(.02 if i else 0);x1=t+(w-2*t)*(i+1)/m-(.02 if i<m-1 else 0)
        for k in range(n):
            zc=t+(h-2*t)*(k+.5)/n; b.box((x1-x0-.001,.115,.0045),((x0+x1)/2,.055,zc),.001,f,xf=TR(0,.055,zc)@RO('x',40)@TR(0,-.055,-zc))
    b.bx(t,w-t,.135,.145,t,h-t,.001,d)
    return p.done(f'LOUVRE_{int(w*100)}x{int(h*100)}')

# ------------------------------------------------------------------ A07
def house():
    L,D,H=15.,11.,15.; F=3.; P0=.45; Z=P0+H; T=.38; o={}
    ops={'S':[], 'N':[], 'E':[], 'W':[]}; wins=[]; BAL=(1,3)
    wn=(1.7,1.55);dn=(1.95,2.25)
    for s in range(5):
        z=P0+s*F
        for k in range(5):
            cx=1.5+3*k
            if k in BAL: ops['S'].append((cx-dn[0]/2,cx+dn[0]/2,z+.12,z+.12+dn[1]));wins.append(('S',cx-dn[0]/2,z+.12,'D'))
            else: ops['S'].append((cx-wn[0]/2,cx+wn[0]/2,z+.82,z+.82+wn[1]));wins.append(('S',cx-wn[0]/2,z+.82,None))
            if k==2 and s==0: ops['N'].append((cx-.85,cx+.85,z-.30,z+2.10)); continue
            ops['N'].append((cx-wn[0]/2,cx+wn[0]/2,z+.82,z+.82+wn[1]));wins.append(('N',cx-wn[0]/2,z+.82,None))
        for sd in 'EW':
            for cx in(1.75,(D-2*T)/2,D-2*T-1.75): ops[sd].append((cx-wn[0]/2,cx+wn[0]/2,z+.82,z+.82+wn[1]));wins.append((sd,cx-wn[0]/2,z+.82,None))
    XF={'S':TR(-L/2,-D/2,0),'N':TR(L/2,D/2,0)@RO('z',180),'E':TR(L/2,-D/2+T,0)@RO('z',90),'W':TR(-L/2,D/2-T,0)@RO('z',-90)}
    WL={'S':L,'N':L,'E':D-2*T,'W':D-2*T}; HT=Z+.62
    for sd in 'SNEW':
        p=P();b=p.mb;br=p('M_Brick_WarmRed');cr=p('M_Render_Cream');w=WL[sd]
        ex=[3,6,9,12] if sd=='S' else ([6,9] if sd=='N' else [])
        fn=(lambda x,z:cr if any(3*k<x<3*k+3 for k in BAL) and z<Z else br) if sd=='S' else ((lambda x,z:cr if 6<x<9 and z<Z else br) if sd=='N' else (lambda x,z:br))
        b.wall(w,HT,T,ops[sd],fn,xf=XF[sd],extra=ex,off={'S':(0,0),'N':(.0,0),'E':(.13,0),'W':(.13,0)}[sd])
        for x in ex: b.box((.012,.008,Z-.02),(x,-.003,Z/2+.01),.001,p('M_Alu_Anodised'),xf=XF[sd])
        for oo in ops[sd]:                                                               # precast lintels on brick bays
            if fn((oo[0]+oo[1])/2,1)==br: b.bx(oo[0]-.12,oo[1]+.12,-.012,.02,oo[3]+.001,oo[3]+.151,.003,p('M_Concrete_Precast'),xf=XF[sd])
        o['Wall_'+sd]=p.done('A07_House_Wall_'+sd)
    p=P();b=p.mb;c=p('M_Concrete_Plinth'); b.bx(-L/2-.03,L/2+.03,-D/2-.03,-D/2+.02,-.1,.15,.004,c); b.bx(-L/2-.03,-.87,D/2-.02,D/2+.03,-.1,.15,.004,c);b.bx(.87,L/2+.03,D/2-.02,D/2+.03,-.1,.15,.004,c)
    for sx in(-1,1): b.box((.05,D-.04,.25),(sx*(L/2+.005),0,.025),.004,c)
    b.bx(-1.3,1.3,D/2+.03,D/2+1.7,-.05,.13,.008,p('M_Concrete_Precast')); o['Plinth']=p.done('A07_House_Plinth')
    p=P();b=p.mb;w=p('M_InteriorWhite');t=p('M_Timber')
    for s in range(6): z=P0+s*F-.02; b.bx(-L/2+T+.002,L/2-T-.002,-D/2+T+.002,D/2-T-.002,z-.26,z,.002,w); (s<5) and b.bx(-L/2+T+.01,L/2-T-.01,-D/2+T+.01,D/2-T-.01,z+.0005,z+.014,.001,t)
    for s in range(5):
        z=P0+s*F-.005; b.bx(-L/2+T+.02,L/2-T-.02,-.08,.08,z,z+2.70,.002,w)
        for k in(-4.5,-1.5,1.5,4.5): b.bx(k-.06,k+.06,-D/2+T+.45,-.085,z,z+2.70,.002,w); b.bx(k-.06,k+.06,.085,D/2-T-.45,z,z+2.70,.002,w)
    o['Interior']=p.done('A07_House_Interior')
    p=P();b=p.mb;c=p('M_Concrete_Precast');st=p('M_Paint_Graphite');gl=p('M_Glass_Clear');sa=p('M_Steel_Satin'); 
    for k in BAL:
        cx=-L/2+1.5+3*k
        for s in range(1,5):
            z=P0+s*F+.02; y0,y1=-D/2-1.55,-D/2-.004; x0,x1=cx-1.35,cx+1.35
            b.bx(x0,x1,y0,y1,z-.18,z,.010,c); b.bx(x0+.05,x1-.05,y0+.05,y1-.03,z+.0002,z+.022,.002,p('M_Timber')) 
            pts=[(x0+.04,y1-.05),(x0+.04,y0+.04),(cx,y0+.04),(x1-.04,y0+.04),(x1-.04,y1-.05)]
            for x,y in pts: b.box((.035,.035,1.06),(x,y,z+.53),.003,st)
            for (xa,ya),(xb,yb) in zip(pts,pts[1:]):
                if xa==xb: b.box((.012,abs(yb-ya)-.07,.86),(xa,(ya+yb)/2,z+.55),.001,gl); b.box((.045,abs(yb-ya)+.045,.03),(xa,(ya+yb)/2,z+1.075),.004,st)
                else: b.box((abs(xb-xa)-.07,.012,.86),((xa+xb)/2,ya,z+.55),.001,gl); b.box((abs(xb-xa)-(.044 if True else 0),.045,.03),((xa+xb)/2+(.0115 if xa<cx else -.0115),ya,z+1.075),.004,st)
                for q in(.2,.9):
                    for f in(.0,1.): 
                        X,Y=(xa+(xb-xa)*f,ya+(yb-ya)*f); dx,dy=np.sign(xb-xa)*(1-2*f)*.028,np.sign(yb-ya)*(1-2*f)*.028; b.box((.035,.035,.045),(X+dx,Y+dy,z+q),.004,sa)
    o['Balconies']=p.done('A07_House_Balconies')
    p=P();b=p.mb;al=p('M_Paint_Graphite');me=p('M_RoofMembrane');z=p('M_Galvanised');lg=p('M_Paint_LightGrey')
    b.bx(-L/2+T+.002,L/2-T-.002,-D/2+T+.002,D/2-T-.002,Z+.0,Z+.22,.01,me)
    q=.05
    for sy in(-1,1): b.box((L+2*q,T+2*q,.05),(0,sy*(D/2-T/2),HT+.026),.008,al)
    for sx in(-1,1): b.box((T+2*q,D-2*T-2*q-.004,.05),(sx*(L/2-T/2),0,HT+.026),.008,al)
    zr=Z+.22; b.bx(-1.6,1.4,.6,3.4,zr,zr+1.9,.01,lg); b.bx(-1.7,1.5,.5,3.5,zr+1.9,zr+1.97,.01,al)                                  # stair head / lift overrun
    for i in range(12): b.box((2.2,.012,.03),(-.1,.592,zr+.5+i*.07),.003,al)
    for x,y in((-5.,2.2),(4.8,2.6)):
        b.bx(x-.7,x+.7,y-.5,y+.5,zr,zr+.12,.006,me); b.bx(x-.6,x+.6,y-.4,y+.4,zr+.12,zr+.85,.01,z); 
        for i in range(7): b.box((1.0,.02,.03),(x,y-.405,zr+.25+i*.075),.003,al)
        b.cyl(.2,.3,(x+.2,y,zr+.849),mat=z,seg=32); b.cyl(.3,.05,(x+.2,y,zr+1.149),mat=z,seg=32)
    for x in(-6.2,-3.2,2.6,6.3): b.cyl(.06,.45,(x,-3.9,zr),mat=al,seg=24); b.cyl(.10,.04,(x,-3.9,zr+.449),mat=al,seg=24); b.cyl(.13,.03,(x,-3.9,zr-.001),mat=me,seg=24)
    # PV rows, unbranded
    pv=p('M_Screen_Off');af=p('M_Alu_Anodised')
    for r in range(2):
        for i in range(9):
            x=-5.4+i*1.12+(0 if i<5 else .6); y=-2.6+r*1.75; M=TR(x,y,zr+.36)@RO('x',14); b.box((1.06,1.55,.035),(0,0,0),.003,af,xf=M); b.box((1.02,1.51,.004),(0,0,.0185),.001,pv,xf=M)
            for q2 in(-.35,.35): b.box((.04,.04,.18),(x+q2,y-.62,zr+.09),.002,z); b.box((.04,.04,.48),(x+q2,y+.62,zr+.24),.002,z)
    o['Roof']=p.done('A07_House_Roof')
    p=P();b=p.mb;st=p('M_Paint_Graphite');gl=p('M_Glass_Clear');y=D/2                                                     # entrance canopy
    b.bx(-1.5,1.5,y+.004,y+1.6,2.72,2.86,.008,st); b.bx(-1.42,1.42,y+.08,y+1.52,2.712,2.721,.002,p('M_Timber')); 
    for x in(-.8,.8): b.cyl(.05,.012,(x,y+.8,2.7),mat=p('M_Lamp_Lens'),seg=24,b=.002)
    for x in(-1.42,1.42): b.box((.07,.07,2.6),(x,y+1.5,1.42),.004,st); b.box((.14,.14,.012),(x,y+1.5,.136),.002,st)
    b.box((.32,.05,.62),(1.15,y+.028,1.5),.004,st); [b.box((.27,.004,.13),(1.15,y+.054,1.29+i*.145),.002,p('M_Alu_Anodised')) for i in range(4)]
    for x in(-L/2+.12,L/2-.12): b.cyl(.045,Z-.1,(x,y+.06,.20),mat=st,seg=20); [b.lathe([(.044,0),(.052,0),(.052,.03),(.044,.03)],20,(x,y+.06,q),mat=st,closed=True) for q in(1.,4.,7.,10.,13.)]; b.box((.16,.14,.18),(x,y+.07,Z+.12),.008,st)
    o['Entrance']=p.done('A07_House_Entrance')
    W={}
    for k in 'ABC': W[k]=window(*wn,k)
    W['D']=window(*dn,'D'); dr=pdoor(.85-.001,2.40,glazed=True); rng=np.random.default_rng(5); parts={}
    for i,(sd,x,z,k) in enumerate(wins):
        k=k or rng.choice(list('ABC'),p=[.5,.22,.28]); M=XF[sd]@TR(x,0,z); parts[f'Win_{sd}{i:02d}']=(W[k],tuple(M[:3,3]),{'S':0,'N':180,'E':90,'W':-90}[sd])
    for i,x in enumerate((6.65,7.5)): M=XF['N']@TR(x,0,.152); parts[f'Door_{i}']=(dr,tuple(M[:3,3]),180)
    o.update(parts); return o

# ------------------------------------------------------------------ cladding sheet with openings
def cladding(b,w,h,ops,mat,xf,t=.0012,pitch=.20,dep=.035,z0=0.):
    """solid thin trapezoidal sheet; split into strips around openings"""
    prof=[(0,0),(.08,0),(.105,1),(.175,1)]
    xs=sorted({0,w,*[c for o in ops for c in o[:2]]})
    for a,c in zip(xs,xs[1:]):
        if c-a<.01: continue
        cuts=sorted([(o[2],o[3]) for o in ops if o[0]<(a+c)/2<o[1]]); z=z0; seg=[]
        for q0,q1 in cuts:
            if q0-z>.01: seg.append((z,q0))
            z=max(z,q1)
        if h-z>.01: seg.append((z,h))
        X=[a];
        for k in range(int(a/pitch)-1,int(c/pitch)+2):
            for u,_ in prof:
                x=k*pitch+u
                if a+.002<x<c-.002: X.append(x)
        X.append(c)
        def y(x):
            u=x%pitch
            return 0 if u<=.08 else ((u-.08)/.025*dep if u<.105 else (dep if u<=.175 else (pitch-u)/.025*dep))
        pts=[(x,-y(x)) for x in X]
        for q0,q1 in seg: b.prism(pts+[(x,yy+t) for x,yy in pts[::-1]],q1-q0,(0,0,q0),'z',mat,xf=xf)

# ------------------------------------------------------------------ vegetation / street
def tree(seed,H=8.5,leaf='M_Leaf_A',n=25000):
    rng=np.random.default_rng(seed); p=P();b=p.mb;bk=p('M_Bark'); tips=[]
    def grow(q,d,L,r,dep):
        n_=5 if dep<2 else 3; pts=[q]; 
        for i in range(n_): d=unit(d+rng.normal(0,.045+.07*dep,3)+np.array([0,0,.10 if dep else .02])); pts.append(pts[-1]+d*L/n_)
        r1=r*.62 if dep<4 else r*.4; rr=np.linspace(r,r1,n_+1)
        if dep==0: rr[0]*=1.35
        b.sweep(pts,rr,[14,9,7,5,4][min(dep,4)],bk)
        if dep>=3: tips.extend([(x,L) for x in pts[1:]])
        if dep==4 or L<.25: return
        k=[7,5,4,3][dep]
        for i in range(k):
            f=(.42+.58*(i+.6)/k) if dep==0 else (.3+.7*(i+1)/k); j=min(int(f*n_),n_-1); s=pts[j]+(pts[j+1]-pts[j])*(f*n_-j) if f<1 else pts[-1]
            az=i*2.4+rng.uniform(-.5,.5); a=np.cross(d,[.3,.5,.81]);a=unit(a);c=np.cross(d,a); sp=[.95,.85,.8,.8][dep]*rng.uniform(.8,1.2)*(1.15-.5*f if dep==0 else 1)
            grow(s,unit(d*math.cos(sp)+(a*math.cos(az)+c*math.sin(az))*math.sin(sp)),L*[.62,.60,.62,.62][dep]*rng.uniform(.8,1.15)*(1.2-.45*f if dep==0 else 1),rr[j]*(.52 if dep==0 else .58),dep+1)
    grow(np.array([0,0,-.05]),np.array([0,0,1.]),H*.62,H*.0145,0)
    wood=p.done(f'VEG_Tree{seed}_Wood')
    T=np.array([t[0] for t in tips]); c=T[rng.integers(len(T),size=n)]+rng.normal(0,.20,(n,3)); return {'Wood':wood,'Leaves':leaves(c,rng,.130,leaf,f'VEG_Tree{seed}_Leaves')}
def leaves(c,rng,s,mat,name,up=.6):
    n=len(c); d=unit(rng.normal(0,1,(n,3))+[0,0,-.25]); nn=unit(rng.normal(0,1,(n,3))+[0,0,up*1.6]); w=unit(np.cross(d,nn)); nn=np.cross(w,d); L=s*rng.uniform(.7,1.3,n)[:,None]; W=L*.30
    V=np.stack([c,c+d*L*.25+w*W*.85+nn*L*.06,c+d*L*.62+w*W*.8+nn*L*.07,c+d*L-nn*L*.10,c+d*L*.62-w*W*.8+nn*L*.07,c+d*L*.25-w*W*.85+nn*L*.06],1).reshape(-1,3); i=np.arange(n)*6
    F=np.concatenate([np.stack([i+a,i+b_,i+e_],1) for a,b_,e_ in((0,1,5),(1,2,4),(1,4,5),(2,3,4))]); N=np.repeat(np.tile(nn,(4,1))[:,None],3,1); U=np.tile(np.array([[0,0],[.5,1],[1,0]])*s,(len(F),1,1)).astype(float)
    p=P(); p.mb.add(V,T=F,TN=N,TU=U,mat=p(mat)); return p.done(name)
def grass(seed,size=2.,n=5200):
    rng=np.random.default_rng(seed); c=np.c_[rng.uniform(.015,size-.015,(n,2)),np.zeros(n)]; a=rng.uniform(0,2*math.pi,n); d=np.c_[np.cos(a),np.sin(a),np.zeros(n)]; w=np.c_[-d[:,1],d[:,0],np.zeros(n)]
    h=rng.uniform(.035,.075,n)[:,None]; ln=rng.uniform(.1,.5,n)[:,None]*h; z=np.array([0,0,1.]); W=.0045
    V=np.stack([c-w*W,c+w*W,c+w*W*.8+d*ln*.35+z*h*.6,c-w*W*.8+d*ln*.35+z*h*.6,c+d*ln+z*h],1).reshape(-1,3); V[:,:2]=V[:,:2].clip(0,size); i=np.arange(n)*5; N=unit(-d*.5+z*1.)
    Q=np.stack([i,i+1,i+2,i+3],1);T=np.stack([i+3,i+2,i+4],1); p=P(); p.mb.add(V,Q,np.repeat(N[:,None],4,1),np.tile(np.array([[0,0],[.009,0],[.009,.04],[0,.04]]),(n,1,1)),T,np.repeat(N[:,None],3,1),np.tile(np.array([[0,.04],[.009,.04],[.0045,.07]]),(n,1,1)),p('M_GrassBlade')); return p.done(f'VEG_Grass_{seed}')
def hedge(seed,L=2.,W=.7,H=.95):
    rng=np.random.default_rng(seed); n=5200; u=rng.uniform(-1,1,(n,3)); f=rng.integers(0,5,n); s=np.array([L/2-.04,W/2-.06,H/2-.04])
    for ax in range(3): u[(f==ax)|((f==3)&(ax==2))|((f==4)&(ax==1)),ax]=np.sign(u[(f==ax)|((f==3)&(ax==2))|((f==4)&(ax==1)),ax])*rng.uniform(.86,1.03)
    c=u*s+[0,0,H/2]; c+=rng.normal(0,.018,(n,3)); c[:,2]=c[:,2].clip(.05,None); p=P(); p.mb.box((L-.18,W-.2,H-.12),(0,0,H/2-.05),.05,p('M_Bark')); return {'Core':p.done(f'VEG_Hedge{seed}_Core'),'Leaves':leaves(c,rng,.055,'M_Leaf_Hedge',f'VEG_Hedge{seed}_Leaves')}
def lamp():
    p=P();b=p.mb;s=p('M_Paint_Graphite'); b.cyl(.11,.02,(0,0,0),mat=s); b.lathe([(0,0),(.065,0),(.065,.9),(.045,.95),(.040,4.6),(0,4.6)],24,(0,0,.019),mat=s); b.box((.05,.75,.05),(0,-.33,4.6),.008,s); b.box((.20,.48,.06),(0,-.72,4.60),.012,s); b.box((.15,.38,.008),(0,-.72,4.568),.002,p('M_Lamp_Lens')); b.box((.08,.006,.35),(0,-.066,.5),.002,p('M_Alu_Anodised'))
    [b.hexb(.010,.012,(.085*math.cos(a),.085*math.sin(a),.02),mat=p('M_Steel_Zinc')) for a in(.78,2.36,3.93,5.5)]; return p.done('ST_LampPost')
def bench():
    p=P();b=p.mb;s=p('M_Paint_Graphite');t=p('M_Timber')
    for x in(-.75,.75): b.box((.05,.46,.05),(x,0,.415),.004,s); b.box((.05,.05,.39),(x,-.18,.195),.004,s);b.box((.05,.05,.80),(x,.21,.40),.004,s); b.box((.10,.10,.01),(x,-.18,.005),.002,s);b.box((.10,.10,.01),(x,.21,.005),.002,s)
    for i in range(5): b.box((1.9,.075,.035),(0,-.19+i*.088,.4575),.006,t)
    for i in range(3): b.box((1.9,.03,.075),(0,.17,.58+i*.095),.006,t)
    return p.done('ST_Bench')
def bikerack():
    p=P();b=p.mb;s=p('M_Galvanised')
    for i in range(5): b.sweep(fillet([(i*.75,-.35,0),(i*.75,-.35,.8),(i*.75,.35,.8),(i*.75,.35,0)],.15,8),.024,16,s); [b.cyl(.06,.008,(i*.75,y,0),mat=s,seg=20,b=.001) for y in(-.35,.35)]
    return p.done('ST_BikeStands')
