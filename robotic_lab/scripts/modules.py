"""RCT-05 original modules. Every module: metres, front = -Y, pivot at floor level; returns {part: mesh}"""
from shapes import *
W_,H_,T_=1.2,2.8,.10
ST,WH,AN,TE,RB,GA='M_Steel_Satin','M_White_Powder','M_Anthracite','M_Teal','M_Rubber','M_Gasket'

# ------------------------------------------------ A01 wall bay
def _trim(p):
    s=p(ST)
    for x in(-1,1): slab(p,min(x*.5995,x*.584),max(x*.5995,x*.584),-.052,.052,.0,2.76,.001,.0015,s,n=2,K=1)
    slab(p,-.5995,.5995,-.050,.050,2.7603,2.80,.001,.003,p(WH),n=2)
def _skirt(p):
    for y0,y1 in((-.047,-.0405),(.0405,.047)): slab(p,-.5832,.5832,y0,y1,.002,.098,.002,.002,p(ST),n=2)
    for x in(-.42,0,.42):
        screw(p,(x,-.047,.05),'-y',.004); screw(p,(x,.047,.05),'y',.004)
def _panel(p,z0,z1,x0=-.5825,x1=.5825): slab(p,x0,x1,-.040,.040,z0,z1,.003,.0025,p(WH),n=2)
def wall_glazed():
    a,b=.500,2.440; p=P(); _trim(p); _skirt(p); _panel(p,.0,a-.0015); _panel(p,b+.0015,2.7588)
    window(p,(-.5825,.5825,a,b),.003,(-.548,.548,a+.035,b-.035),.030,-.046,.046,.0025,p(ST))
    window(p,(-.5475,.5475,a+.0355,b-.0355),.0295,(-.540,.540,a+.043,b-.043),.024,-.011,.011,.002,p(GA))
    g=P(); pane(g,-.5395,.5395,a+.0435,b-.0435,0,.010,.0235); return {'Panels':p.done('A01_WallBay_Glazed'),'Glass':g.done('A01_WallBay_Glass')}
def wall_solid():
    p=P(); _trim(p); _skirt(p); _panel(p,.0,.4985); _panel(p,.5015,2.4385); _panel(p,2.4415,2.7588); return {'Panels':p.done('A01_WallBay_Solid')}
def wall_door():
    p=P(); _trim(p); s=p(ST); zt=2.24; _panel(p,zt+.0415,2.7588)
    # steel jamb, leaf with vision panel, seals, pull, hinges, kick plate
    pts=[(-.5825,.0),(-.530,.0),(-.530,zt-.012),(.530,zt-.012),(.530,.0),(.5825,.0),(.5825,zt+.040),(-.5825,zt+.040)]; pslab(p,pts,.001,-.050,.050,.002,s,n=2)
    i=(.14,.34,1.22,1.98); window(p,(-.5265,.5265,.008,zt-.0155),.002,i,.030,-.030,.022,.0025,p(WH),n=5); window(p,(i[0]+.0003,i[1]-.0003,i[2]+.0003,i[3]-.0003),.0297,(i[0]+.012,i[1]-.012,i[2]+.012,i[3]-.012),.020,-.033,.025,.002,s)
    window(p,(-.5295,.5295,.004,zt-.0125),.003,(-.500,.500,.03,zt-.04),.003,.0225,.030,.002,p(GA),n=2)
    pull(p,.455,.86,1.42,-.030,.022,.034,ST); slab(p,-.500,.500,-.0318,-.0298,.03,.26,.004,.0008,s,K=1)
    for z in(.32,1.12,1.92):
        p.mb.cyl(.0085,.12,(-.5285,-.0575,z-.06),b=.0015,seg=24,mat=s); slab(p,-.5235,-.470,-.0345,-.0298,z-.045,z+.045,.004,.001,s,n=3,K=1); slab(p,-.576,-.5335,-.0545,-.0498,z-.045,z+.045,.004,.001,s,n=3,K=1)
        for dz in(-.028,.028): screw(p,(-.487,-.0345,z+dz),'-y',.0035); screw(p,(-.561,-.0545,z+dz),'-y',.0035)
    g=P(); pane(g,i[0]+.0122,i[1]-.0122,i[2]+.0122,i[3]-.0122,-.004,.010,.0198); return {'Panels':p.done('A01_WallBay_Door'),'Glass':g.done('A01_WallBay_DoorGlass')}
def corner():
    p=P(); X=RO('x',90); slab(p,-.0495,.0495,0,2.7588,-.0495,.0495,.018,.002,p(WH),xf=X); slab(p,-.0495,.0495,2.7603,2.80,-.0495,.0495,.018,.003,p(WH),xf=X); return p.done('A01_CornerPost')
def partition(w=1.2,h=2.60):
    """frameless-look interior glazing: floor and head channel, one post, pane, clamp dots"""
    p=P(); s=p(ST)
    slab(p,-w/2+.0005,w/2-.0005,-.024,.024,0,.060,.002,.002,s,n=2); slab(p,-w/2+.0005,w/2-.0005,-.024,.024,h-.050,h,.002,.002,s,n=2)
    slab(p,w/2-.0185,w/2-.0005,-.024,.024,.0603,h-.0503,.002,.002,s,n=2); slab(p,-w/2+.0005,-w/2+.0185,-.024,.024,.0603,h-.0503,.002,.002,s,n=2)
    window(p,(-w/2+.0188,w/2-.0188,.0603,h-.0503),.002,(-w/2+.0265,w/2-.0265,.068,h-.058),.002,-.009,.009,.0015,p(GA),n=2,K=1)
    g=P(); pane(g,-w/2+.0268,w/2-.0268,.0683,h-.0583,0,.010,.002); return {'Frame':p.done('A01_Partition_Frame'),'Glass':g.done('A01_Partition_Glass')}

# ------------------------------------------------ A02 closed showcase
def showcase():
    W,D=1.05,.475; p=P(); w=p(WH); s=p(ST); a=p(AN); za,zb=.840,1.750   # chamber floor / ceiling
    X=RO('z',90)     # side panels are built in local xz, thickness y -> world x
    for sx in(-1,1):
        M=TR(sx*(W-.0225),0,0)@RO('z',90 if sx>0 else -90); window(p,(-D,D,.100,1.930),.004,(-.360,.360,za+.055,zb-.055),.055,-.0225,.0225,.004,w,xf=M)
        window(p,(-.3595,.3595,za+.0555,zb-.0555),.0545,(-.333,.333,za+.082,zb-.082),.030,-.0265,.0265,.003,s,xf=M); window(p,(-.3326,.3326,za+.0824,zb-.0824),.0296,(-.324,.324,za+.091,zb-.091),.022,-.012,.012,.002,p(GA),xf=M)
    # top cap: one folded cover with rounded shoulders
    R=.085; t=.045; pslab(p,[(-W,1.9335),(-W+t,1.9335),(-W+t,2.075),(W-t,2.075),(W-t,1.9335),(W,1.9335),(W,2.120),(-W,2.120)],[.001,.001,.040,.040,.001,.001,R,R],-D,D,.006,w,n=10)
    x0,x1=-W+t+.0015,W-t-.0015
    slab(p,x0,x1,D-.034,D-.004,.1015,2.0735,.003,.003,w,n=2)                                              # rear
    for z in(.42,.92,1.42): p.mb.box((1.7,.0012,.004),(0,D-.0042,z),.0003,a)                                                  # rear panel joints
    for x in(-.92,0,.92):
        for z in(.18,.70,1.20,1.90): screw(p,(x,D-.004,z),'y',.005)
    slab(p,x0,x1,-D+.026,D-.036,.1015,.800,.003,.002,a,n=2)                                               # base carcass
    slab(p,x0,x1,-D+.0015,D-.036,.8015,za,.002,.003,s,n=2)                                                # chamber floor / deck
    slab(p,x0,x1,-D+.050,D-.036,zb+.0,zb+.028,.002,.002,s,n=2); slab(p,x0,x1,-D+.026,D-.036,zb+.0285,2.0735,.003,.002,a,n=2)
    slab(p,x0+.001,x1-.001,D-.0365,D-.0345,za+.0005,zb-.0005,.002,.0006,s,n=2,K=1)                          # satin liner
    window(p,(-.90,.90,-.26,.26),.02,(-.885,.885,-.245,.245),.012,-.0,.010,.002,w,xf=TR(0,.01,zb-.0103)@RO('x',90)); slab(p,-.8845,.8845,.002,.0095,-.2445,.2445,.0115,.001,p('M_Opal_Soft'),xf=TR(0,.01,zb-.0103)@RO('x',90),K=1)
    # base doors + fascia
    xs=[x0,-.335,.335,x1]
    for i in range(3):
        a0=xs[i]+(.0 if i==0 else .0015); b0=xs[i+1]-(.0 if i==2 else .0015); slab(p,a0,b0,-D+.002,-D+.0245,.1015,.7985,.006,.003,w)
        px=(b0-.045) if i<1 else (a0+.045 if i==2 else 0)
        if i!=1: slab(p,px-.009,px+.009,-D+.0008,-D+.004,.52,.70,.009,.0012,a,n=6,K=2)
    window(p,(x0,x1,1.792,2.0735),[.006,.006,.038,.038],(-.864,.864,1.8775,1.9975),.004,-D+.002,-D+.0245,.003,w,n=8); perf(p,-.8640+.0006,1.8781,120,8,.01439,.0040,-D+.0050,-D+.0066,s)
    window(p,(-.8636,.8636,1.8779,1.9971),.0036,(-.860,.860,1.8815,1.9935),.001,-D+.0067,-D+.0200,.001,a,n=8)
    slab(p,x0,x1,-D+.0005,-D+.0245,1.7715,1.7895,.002,.002,p(TE),n=2)
    # glazed front door frame, gasket; narrow dark panel offset to the right
    xg=.735; f=(x0,xg,za+.0015,1.7700); window(p,f,.010,(x0+.052,xg-.052,za+.055,1.7175),.050,-D-.004,-D+.030,.004,s,n=7)
    i=(x0+.0525,xg-.0525,za+.0555,1.717); window(p,i,.0495,(i[0]+.010,i[1]-.010,i[2]+.010,i[3]-.010),.040,-D+.003,-D+.024,.002,p(GA),n=7)
    slab(p,xg+.003,x1,-D+.002,D*-1+.050,za+.0015,1.7700,.010,.003,p('M_Glass_Black'),n=6); slab(p,xg+.003,xg+.012,-D+.0505,-D+.40,za+.0005,zb-.0005,.002,.001,s,n=2,K=1); p.mb.cyl(.006,.0015,((xg+x1)/2,-D+.0025,1.62),'-y',.0004,28,p('M_Teal_Glow'))
    for x in(x0+.20,xg-.20):                                                                                # hinge blocks
        slab(p,x-.030,x+.030,-D-.024,-D-.0038,1.728,1.778,.006,.0025,s); p.mb.cyl(.007,.074,(x-.037,-D-.014,1.7835),'x',.001,24,s)
        for dx in(-.017,.017): screw(p,(x+dx,-D-.024,1.750),'-y',.0042)
    hx=(x0+xg)/2; slab(p,hx-.17,hx+.17,-D-.040,-D-.029,za+.018,za+.034,.0075,.004,s)                    # handle rail
    for dx in(-.13,.13): p.mb.cyl(.0055,.0265,(hx+dx,-D-.0035,za+.026),'-y',.0005,20,s)
    for x in(-.93,.93):
        for y in(-.38,.38): foot(p,x,y,.1015,.030)
    slab(p,-.90,.90,-.36,.36,.045,.100,.01,.002,a,n=3)
    g=P(); pane(g,i[0]+.0103,i[1]-.0103,i[2]+.0103,i[3]-.0103,-D+.0135,.010,.0395)
    for sx in(-1,1): pane(g,-.3237,.3237,za+.0913,zb-.0913,0,.010,.0217,xf=TR(sx*(W-.0225),0,0)@RO('z',90))
    return {'Body':p.done('A02_Showcase_Body'),'Glass':g.done('A02_Showcase_Glass')}

# ------------------------------------------------ A03 static robot sculpture (one bent pose, blunt closed cap)
def robot():
    p=P(); p.mb.xf=np.diag([1.1,1.1,1.1,1.]); w=p('M_White_Gloss'); s=p(ST); a=p(AN); L=p.mb.lathe
    L([(0,0),(.150,0),(.154,.004),(.154,.012),(.150,.016),(0,.016)],72,mat=s)
    for k in range(8): q=math.radians(22.5+45*k); screw(p,(.138*math.cos(q),.138*math.sin(q),.016),'z',.0055)
    def arc(r,z0,z1,b,K=5): return [(0,z0)]+[(r-b*(1-math.sin(t)),z0+b*(1-math.cos(t))) for t in np.linspace(0,math.pi/2,K)]+[(r-b*(1-math.sin(t)),z1-b*(1-math.cos(t))) for t in np.linspace(math.pi/2,0,K)]+[(0,z1)]
    L([(0,.0155),(.122,.0155),(.123,.022),(.119,.032),(.110,.050),(.1035,.075),(.101,.105),(.101,.140),(.0995,.1445),(.096,.146),(0,.146)],72,mat=w)
    L([(0,.1455),(.094,.1455),(.094,.1545),(0,.1545)],72,mat=a)
    L([(0,.154),(.099,.154),(.1015,.1565),(.1015,.180),(.0985,.197),(.090,.210),(.074,.217),(0,.217)],72,mat=w)
    S=np.array([.015,.325]);E=np.array([.135,.655]);Wc=np.array([-.255,.585])
    # shoulder casting (centre plane), upper arm (offset plate), forearm housing (centre plane)
    pslab(p,capsule((0,.215),.083,S,.080),0,-.058,.072,.026,w,K=6,flat=.012,grooves=((.045,.0022,.0025),))
    def joint(c,y0,y1,r,mw=w):
        """dark sealing ring between links + covers"""
        L([(0,0),(r*.86,0),(r*.86,y1-y0),(0,y1-y0)],64,(c[0],y0,c[1]),'y',a)
    y1=-.0605; y0=-.158; joint(S,y1-.003,-.055,.078); joint(E,y1-.003,-.055,.070)
    pslab(p,capsule(S,.081,E,.071),0,y0,y1,.030,w,K=6,flat=.010,grooves=((y1-.030,.0022,.0025),))
    def cover(c,y,r,sg,ring=True):
        ax='y' if sg>0 else '-y'; L([(0,-.004),(r,-.004),(r,.0035),(r-.004,.0065),(r*.55,.0085),(0,.0090)],64,(c[0],y,c[1]),ax,w); L([(r+.0004,-.004),(r+.0048,-.004),(r+.0048,.0018),(r+.0004,.0018)],64,(c[0],y,c[1]),ax,a if not ring else p(TE),closed=True)
        for k in range(4): q=math.radians(45+90*k); screw(p,(c[0]+r*.80*math.cos(q),y+sg*.0070,c[1]+r*.80*math.sin(q)),ax,.0034)
    cover(S,y0,.044,-1); cover(E,y0,.036,-1,False); cover(S,.072,.046,1,False)
    # recessed-looking service lid on the arm: raised pad with shadow gap
    u=unit(E-S); n_=np.array([-u[1],u[0]]); c=(S+E)/2; q=lambda t,v:tuple(c+u*t+n_*v); pslab(p,[q(-.060,.024),q(-.060,-.024),q(.060,-.022),q(.060,.022)],.010,y0-.0034,y0+.004,.0020,w,K=3); pslab(p,[q(-.0625,.0265),q(-.0625,-.0265),q(.0625,-.0245),q(.0625,.0245)],.0125,y0-.0006,y0+.004,.0004,a,K=1)
    for t in(-.050,.050): screw(p,(q(t,0)[0],y0-.0034,q(t,0)[1]),'-y',.0030)
    d=unit(Wc-E); F=E+d*.060; pslab(p,capsule(E,.074,F,.066),0,-.058,.064,.026,w,K=6,flat=.010,grooves=((.040,.0022,.0025),)); cover(E,.064,.040,1,False)
    M=np.eye(4); M[:3,2]=(d[0],0,d[1]); M[:3,1]=(0,1,0); M[:3,0]=np.cross(M[:3,1],M[:3,2]); M[:3,3]=(E[0],.003,E[1])   # z' along forearm
    def sec(z,hx,hy,r): l=rpoly(rect(-hx,hx,-hy,hy),r,0,8); return np.c_[l[:,0],l[:,1],np.full(len(l),z)]
    Lf=np.linalg.norm(Wc-E); z0=.062; R=[]
    for t in np.linspace(0,1,15): k=t*t*(3-2*t); hx=.0560*(1-k)+.0465*k; R.append(sec(.085+t*(Lf-.105-.085),hx,.0520*(1-k)+.0465*k,.026*(1-k)+.04645*k))
    ln=R[-1][0,2]; R=[sec(z0,.050,.046,.022),sec(.0838,.050,.046,.022)]+[sec(.0842+.004*(1-math.cos(t)),.0560-.004*(1-math.sin(t)),.052-.004*(1-math.sin(t)),.026-.004*(1-math.sin(t))) for t in(0,.6,1.1)]+[r for r in R if r[0,2]>.0885]+[sec(ln+.003*math.sin(t),.0465-.003*(1-math.cos(t)),.0465-.003*(1-math.cos(t)),.04645-.003*(1-math.cos(t))) for t in(.6,1.1,math.pi/2)]
    # neck section stays dark: a gasket collar between housing and forearm shell
    loft(p,R,[a]*2+[w]*(len(R)-3),xf=M,cap=a)
    L([(0,ln+.0025),(.0415,ln+.0025),(.0415,ln+.0085),(0,ln+.0085)],56,mat=a,xf=M)
    L([(0,ln+.008),(.0445,ln+.008),(.0465,ln+.010),(.0465,ln+.030),(.0445,ln+.045),(.040,ln+.055),(0,ln+.055)],56,mat=w,xf=M); L([(.0460,ln+.0165),(.0470,ln+.0165),(.0470,ln+.0195),(.0460,ln+.0195)],56,mat=p(TE),closed=True,xf=M)
    # wrist: transverse hub, then short barrel with a closed blunt round cap
    pslab(p,capsule(Wc,.0480,Wc-d*.030,.0450),0,-.042,.048,.014,w,K=5,flat=.008,grooves=((.030,.0018,.002),)); cover(Wc,-.042,.030,-1,False); cover(Wc,.048,.030,1,False)
    k=unit(np.array([-.22,-1.])); B=np.eye(4); B[:3,2]=(k[0],0,k[1]);B[:3,1]=(0,1,0);B[:3,0]=np.cross(B[:3,1],B[:3,2]);B[:3,3]=(Wc[0],.003,Wc[1])
    L([(0,.030),(.0375,.030),(.0375,.052),(0,.052)],56,mat=a,xf=B); L([(0,.0515),(.0385,.0515),(.0405,.0535),(.0405,.086),(.0385,.090),(0,.090)],56,mat=w,xf=B); L([(0,.0898),(.0345,.0898),(.0345,.0935),(0,.0935)],56,mat=a,xf=B)
    L([(0,.0932),(.0365,.0932),(.0375,.0945),(.0375,.1010),(.0355,.1080),(.0300,.1140),(.0210,.1180),(.010,.1198),(0,.1200)],56,mat=s,xf=B)
    return {'Body':p.done('A03_StaticRobot')}

# ------------------------------------------------ A04 service cabinet (and its low bench version A10)
def cabinet(w=.60,h=2.10,d=.52,split=.36,name='A04_ServiceCabinet',top=.040):
    p=P(); W=w/2; D=d/2; wh=p(WH); s=p(ST); a=p(AN); z0=.115; t=.020
    window(p,(-W,W,z0,h),[.004,.004,top,top],(-W+t,W-t,z0+t,h-t),[.003,.003,top-t+.001,top-t+.001],-D,D,.003,wh,n=7)            # one-piece hood
    slab(p,-W+t+.0004,W-t-.0004,D-.022,D-.002,z0+t+.0004,h-t-.0004,[.0028,.0028,top-t+.0006,top-t+.0006],.002,wh,n=7); slab(p,-W+t+.0008,W-t-.0008,-D+.0235,D-.0225,z0+t+.0008,h-t-.0008,[.003,.003,top-t,top-t],.002,a,n=7)
    x0,x1=-W+t+.0025,W-t-.0025; xm=x0+(x1-x0)*split if split else None; zt=h-t-.0025; zb=z0+t+.0025; rr=top-t-.001
    for a0,b0,rad in(((x0,xm-.0015,[.003,.003,.003,rr]),(xm+.0015,x1,[.003,.003,rr,.003])) if split else ((x0,x1,[.003,.003,rr,rr]),)): slab(p,a0,b0,-D+.001,-D+.0232,zb,zt,rad,.0025,wh,n=7)
    zc=1.12 if h>1.5 else h*.62; hl=.30 if h>1.5 else .11
    for x in((xm-.030,xm+.032) if split else (x1-.05,)): slab(p,x-.008,x+.008,-D-.0016,-D+.003,zc-hl/2-(.15 if h>1.5 else 0),zc+hl/2+(.15 if h>1.5 else 0),.008,.0012,a,n=6,K=2)
    p.mb.cyl(.0045,.0012,(x1-.045,-D+.0014,zt-.045),'-y',.0003,24,p('M_Teal_Glow'))
    slab(p,-W+.018,W-.018,-D+.030,D-.010,.028,z0-.0004,.003,.002,s,n=2)
    for x in(-W+.06,W-.06):
        for y in(-D+.075,D-.06): foot(p,x,y,.029,.020)
    for z in(.35,1.1,1.85) if h>1.5 else(.3,h-.2):
        for x in(-W+.045,W-.045): screw(p,(x,D-.002,z),'y',.004)
    return {'Body':p.done(name)}
def worktop(w,d=.62):
    p=P(); slab(p,-w/2,w/2,-d/2,d/2-.018,.8402,.872,.003,.005,p(ST),n=2); slab(p,-w/2,w/2,d/2-.0176,d/2,.8402,.990,.003,.004,p(ST),n=2); return {'Top':p.done('A10_BenchTop')}

# ------------------------------------------------ A05 sealed desktop shell
def desktop():
    p=P(); w=p(WH); a=p(AN); X=RO('z',90)      # profile in local xz with local x = depth (front at -x), thickness = width
    pr=[(-.250,.022),(.235,.022),(.235,.330),(-.030,.330),(-.205,.150),(-.250,.135)]; rd=[.018,.022,.030,.040,.020,.014]
    pslab(p,pr,rd,-.255,.255,.004,w,xf=X,n=6); core=[(-.235,.030),(.225,.030),(.225,.320),(-.034,.320),(-.200,.148),(-.235,.128)]
    for s in(-1,1):
        y0,y1=sorted((s*.2545,s*.2585)); pslab(p,core,[.014,.02,.026,.034,.016,.01],y0,y1,.0005,a,xf=X,K=1)
        y0,y1=sorted((s*.2583,s*.300)); q=[(-.258,.020),(.243,.020),(.243,.338),(-.028,.338),(-.208,.156),(-.258,.140)]; pslab(p,q,[.020,.024,.034,.044,.022,.016],y0,y1,.007,w,xf=X,n=6,K=4)
        pslab(p,rect(.02,.17,.10,.24),.018,*sorted((s*.2995,s*.3016)),.0012,w,xf=X,K=2)
        for x,z in((.035,.115),(.155,.225)): screw(p,(-s*0+ (s*.3016)*-1,x,z),'-x' if s>0 else 'x',.0032)
    # sloping dark glass face
    u=unit(np.array([.175,.180])); ang=math.degrees(math.atan2(u[1],u[0])); M=TR(0,-.205,.150)@RO('x',ang-90)@TR(0,0,0)
    slab(p,-.225,.225,-.0022,.004,.040,.222,.012,.0014,p('M_Glass_Black'),xf=M,n=6,K=2); slab(p,-.225,-.085,-.0016,.004,.0245,.0295,.0024,.0008,p(TE),xf=M,n=3,K=1)
    for x in(-.24,.24):
        for y in(-.19,.19): p.mb.lathe([(0,0),(.016,0),(.018,.003),(.018,.016),(.015,.0235),(0,.0235)],28,(x,y,0),mat=p(RB))
    return {'Body':p.done('A05_DesktopShell')}

# ------------------------------------------------ A06 blank display stand
def display():
    p=P(); w=p(WH); s=p(ST); a=p(AN); slab(p,-.25,.25,.0045,.018,-.19,.19,.045,.004,s,xf=RO('x',90),n=10)
    slab(p,-.24,.24,0,.0050,-.18,.18,.040,.001,p(RB),xf=RO('x',90),n=10,K=1)
    slab(p,.075*-1,.075,.0178,.030,-.15,-.02,.012,.003,s,xf=RO('x',90))
    slab(p,-.045,.045,.060,.110,.0295,1.115,.004,.012,w,K=5);
    T=TR(0,.045,1.16)@RO('x',-18)                              # tilt head
    p.mb.cyl(.030,.150,(-.075,.085,1.100),'x',.004,40,a); slab(p,-.060,.060,.012,.030,-.09,.09,.010,.003,a,xf=T); p.mb.box((.09,.05,.05),(0,.036,-.052),.006,a,T)
    slab(p,-.300,.300,-.020,.0125,-.195,.195,.022,.007,w,xf=T,n=8,K=4); slab(p,-.284,.284,-.0216,-.012,-.179,.179,.010,.0012,p('M_Glass_Black'),xf=T,n=6,K=2)
    for x in(-.045,.045):
        for z in(-.075,.075): screw(p,(x,.030,z),'y',.0042,xf=T)
    for x in(-.058,.058):
        for y in(.037,.133): screw(p,(x,y,.030),'z',.0045)
    return {'Body':p.done('A06_DisplayStand')}

# ------------------------------------------------ A07 trolley
def trolley():
    p=P(); s=p(ST); r=p(RB); X,Y=.43,.255; F=RO('x',90)
    def tray(z,lip=.026):
        O=lambda d:rpoly(rect(-X,X,-Y,Y),.030,d,7); at=lambda L,zz:np.c_[L,np.full(len(L),zz)]; b=.004
        R=[at(O(.03),z-lip)]+[at(O(b*(1-math.sin(t))),z-lip+b*(1-math.cos(t))) for t in(0,.8,math.pi/2)]+[at(O(.0015*(1-math.sin(t))),z+.0085-.0015*(1-math.cos(t))) for t in(math.pi/2,.8,0)]+[at(O(.0055),z+.0085),at(O(.0072),z+.0070),at(O(.0085),z+.0025),at(O(.0125),z),at(O(.05),z)]
        loft(p,R,s)
    tray(.300);tray(.800)
    for x in(-1,1):
        for y in(-1,1):
            cx,cy=x*(X-.034),y*(Y+.0125); p.mb.lathe([(0,.128),(.0125,.128),(.0125,.838),(.0105,.842),(0,.843)],32,(cx,cy,0),mat=s)
            # caster: stem, swivel plate, fork, wheel
            p.mb.lathe([(0,.112),(.026,.112),(.027,.114),(.027,.123),(.024,.1285),(0,.1285)],36,(cx,cy,0),mat=s); o=.018*x
            for q in(-1,1): pslab(p,[(cx+o-.012,.040),(cx+o+.012,.040),(cx+.022,.112),(cx-.022,.112)],[.011,.011,.002,.002],*sorted((cy+q*.0155,cy+q*.0185)),.0008,s,K=1)
            p.mb.box((.044,.037,.004),(cx,cy,.1105),.001,s); c=(cx+o,cy,.050)
            p.mb.lathe([(.034,-.0125),(.044,-.0125),(.0485,-.0095),(.050,-.004),(.050,.004),(.0485,.0095),(.044,.0125),(.034,.0125)],56,c,'y',r,closed=True); p.mb.lathe([(0,-.0112),(.010,-.0112),(.012,-.0085),(.028,-.0060),(.0305,-.0105),(.0341,-.0105),(.0341,.0105),(.0305,.0105),(.028,.0060),(.012,.0085),(.010,.0112),(0,.0112)],48,c,'y',p('M_Polymer_Grey'))
            p.mb.cyl(.0045,.042,(c[0],cy-.021,.050),'y',.0008,20,s)
    hx=X+.085; path=fillet([(X-.034,-(Y+.0125),.775),(hx,-(Y+.0125),.850),(hx,Y+.0125,.850),(X-.034,Y+.0125,.775)],.045,10); p.mb.sweep(path,.0095,24,s)
    return {'Body':p.done('A07_Trolley')}

# ------------------------------------------------ A08 ceiling light, blank tile, grid
def lamp():
    p=P(); X=RO('x',90); window(p,(-.594,.594,-.294,.294),.003,(-.562,.562,-.262,.262),.006,0,.016,.003,p(WH),xf=X,n=3); slab(p,-.5617,.5617,.0045,.012,-.2617,.2617,.0057,.001,p('M_Opal'),xf=X,n=3,K=1); slab(p,-.575,.575,.0163,.052,-.275,.275,.006,.003,p(WH),xf=X,n=3); return {'Body':p.done('A08_LuminousPanel')}
def tile():
    p=P(); slab(p,-.594,.594,0,.018,-.294,.294,.003,.002,p(WH),xf=RO('x',90),n=2); return {'Body':p.done('A08_CeilingTile')}

# ------------------------------------------------ A09 reusable box
def box():
    p=P(); m=p('M_Polymer_White'); h=.215
    def at(d,z,g=0): return (lambda L:np.c_[L,np.full(len(L),z)])(rpoly(rect(-.20,.20,-.15,.15),.026,d,7))
    tp=lambda z:.012*(1-z/h); b=.007
    R=[at(.055,0)]+[at(tp(0)+b*(1-math.sin(t)),b*(1-math.cos(t))) for t in(0,.5,1.,math.pi/2)]+[at(tp(z),z) for z in(.06,.12,.170)]+[at(tp(.1705)-.006,.1720),at(tp(.1705)-.007,.1735),at(tp(.183)-.007,.1830),at(tp(.183)-.006,.1845),at(tp(.185),.1855),at(tp(.209),.2090),at(.05,.2090)]; loft(p,R,m)
    loft(p,[at(.05,.2088),at(.006,.2088),at(.006,.2118),at(.05,.2118)],p(GA))
    b=.006; L=[at(.05,.2116),at(-.0060,.2116)]+[at(-.0075,.2130)]+[at(-.0075+b*(1-math.sin(t)),.236-b*(1-math.cos(t))) for t in(math.pi/2,1.,.5,0)]+[at(.016,.236),at(.0185,.2335),at(.05,.2335)]; loft(p,L,m)
    for s in(-1,1): slab(p,-.050,.050,*sorted((s*.1525,s*.1610)),.196,.231,.008,.0025,p('M_Polymer_Grey'),n=5); slab(p,-.055,.055,*sorted((s*.143,s*.1530)),.120,.158,.012,.003,m,n=6)
    return {'Body':p.done('A09_TransportBox')}
