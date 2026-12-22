"""scenes, lights, cameras (executed inside build.py)"""
def backdrop(z,s,y0,y1,h,name,c,rz=0):
    p=P(); r=h*.5; pr=[(y0,z-.3),(y1+.4,z-.3),(y1+.4,z+h)]+[(y1,z+h)]+[(y1-r+r*math.cos(t),z+r-r*math.sin(t)) for t in np.linspace(0,math.pi/2,17)]+[(y0,z)]
    loft(p,[np.array([(x,a,b) for a,b in pr]) for x in(-s,s)],p('M_Studio_Backdrop'),deg=20); o=ob(name,p.done(name),c,rz=rz); o.color=(0,0,0,1); return o
def light(name,e,c,loc,tgt,size,col_=(1,1,1),gl=False):
    l=bpy.data.lights.new(name,'AREA'); l.energy=e; l.color=col_; l.shape='RECTANGLE'; l.size,l.size_y=size; o=ob(name,l,c,loc); o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); o.visible_camera=False; o.visible_glossy=gl; return o
def cam(name,loc,tgt,lens,c,scene,layer,exp=0.,asp=.5625,ortho=None,dof=None,fs=8,ov=0):
    d=bpy.data.cameras.new(name); d.lens=lens; d.clip_end=300; d.clip_start=.02
    if ortho: d.type='ORTHO'; d.ortho_scale=ortho
    o=ob(name,d,c,loc); o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    if dof: d.dof.use_dof=True; d.dof.focus_distance=(Vector(dof)-Vector(loc)).dot((Vector(tgt)-Vector(loc)).normalized()); d.dof.aperture_fstop=fs
    o['scene']=scene; o['layer']=layer; o['render_exposure']=exp; o['aspect']=asp; o['wire']=ov; return o
def lc(v,n):
    def f(l):
        if l.name==n: return l
        for x in l.children:
            r_=f(x)
            if r_: return r_
    return f(v.layer_collection)
def scene(name,links,layers,cm):
    s=bpy.data.scenes.new(name) if name!=sc.name else sc; s.world=W; s.unit_settings.system='METRIC'
    for c in links:
        if c.name not in s.collection.children: s.collection.children.link(c)
    s.view_layers[0].name=list(layers)[0]
    for l in list(layers)[1:]: s.view_layers.new(l)
    for l,ex_ in layers.items():
        for n_ in ex_: lc(s.view_layers[l],n_).exclude=True
    s.camera=bpy.data.objects[cm]; s.render.engine='CYCLES'; cy=s.cycles; cy.samples=128; cy.use_adaptive_sampling=True; cy.adaptive_threshold=.02; cy.use_denoising=True; cy.max_bounces=10; cy.diffuse_bounces=4; cy.glossy_bounces=6; cy.transparent_max_bounces=32; cy.sample_clamp_indirect=5; cy.blur_glossy=.4
    s.render.resolution_x=2560; s.render.resolution_y=1440; s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Medium High Contrast'; s.view_settings.exposure=s.camera['render_exposure']; return s
LS=sub('06_Studio_Common','06_Lights');BK=sub('06_Studio_Backdrop','06_Lights');LK=sub('06_Studio_Cutaway','06_Lights');LB=sub('06_Studio_Board','06_Lights'); K1=sub('07_Cameras_Hero','07_Cameras');K2=sub('07_Cameras_Cutaway','07_Cameras');K3=sub('07_Cameras_Board','07_Cameras')
backdrop(-.1512,140,-70,34,60,'STUDIO_Backdrop',BK,rz=37); light('KEY_Studio',3000,LS,(-9,-11,10),(0,0,1),(4,4),(1,.98,.95)); light('FILL_Studio',500,LS,(12,-7,6),(0,0,1),(6,5),(.94,.97,1))
light('TOP_Cutaway',900,LK,(-1.5,1.,7.),(0,0,0),(3.4,2.4),(1,.99,.97),True)
H='HERO_ALL'; Q='CUTAWAY_DISPLAY'
cam('CAM_01_Hero',(8.9,-11.8,2.05),(.08,-.1,1.30),50,K1,H,'Closed',.45); cam('CAM_02_Side_Ortho',(30,0,1.35),(0,0,1.35),50,K1,H,'Ortho',.45,ortho=7.2); cam('CAM_03_Front_Ortho',(0,-30,1.35),(0,0,1.35),50,K1,H,'Ortho',.45,ortho=8.9)
cam('CAM_05_Through_Glass',(.60,-3.50,1.58),(.60,0,1.36),26,K1,H,'Closed',-.1); cam('CAM_06_Reverse_Corner',(-3.28,.12,1.66),(.60,-.95,1.10),23,K1,H,'Closed',-.2)
cam('CAM_07_Showcase',(1.55,-2.36,1.62),(.02,-.55,1.14),25,K1,H,'Closed',-.2,.75); cam('CAM_08_Robot',(-.62,-1.62,1.42),(-.01,-.33,1.21),42,K1,H,'Closed',-.25,.75)
cam('CAM_09_Steel_Glass_Macro',(-.62,-1.30,1.02),(-.845,-.80,.885),55,K1,H,'Closed',-.2,.6667,dof=(-.86,-.84,.88),fs=11); cam('CAM_10_Furniture_Feet_Macro',(1.35,-2.33,.62),(2.36,-1.62,.33),30,K1,H,'Closed',-.15,.6667,dof=(2.13,-1.92,.1),fs=9)
cam('CAM_11_Blank_Display_Macro',(1.02,-1.95,1.46),(1.72,-.86,1.05),42,K1,H,'Closed',-.2,.6667,dof=(1.76,-.86,1.15),fs=9); cam('CAM_15_Bench_Macro',(-2.05,-1.95,1.38),(-3.12,-.85,.92),35,K1,H,'Closed',-.2,.6667)
cam('CAM_04_Cutaway_Room',(9.9,-12.1,7.4),(.12,-.42,.50),50,K2,Q,'Cutaway',.25); cam('CAM_13_Top_Ortho',(0,0,30),(0,.0001,0),50,K2,Q,'Cutaway',-.1,.75,ortho=8.6); cam('CAM_14_Wireframe',(9.9,-12.1,7.4),(.12,-.42,.50),50,K2,Q,'Cutaway',-.1,ov=1)
RM=['00_Ceiling_Removable','01_Wall_Front_Removable','01_Wall_Right_Removable','02_Glass_Front_Removable','02_Glass_Right_Removable','06_Ceiling_Luminaires_Removable']
# asset board: the same meshes in one row
AB=bpy.data.collections.new('Asset_Board_Instances'); KIT=[('A01_WallBay_Glazed',BG),('A01_WallBay_Solid',BS),('A01_WallBay_Door',BD),('A01_Partition',PT),('A02_ClosedShowcase',SHOW),('A03_StaticRobot',ROB),('A04_ServiceCabinet',CAB),('A05_DesktopShell',DESK),('A06_DisplayStand',DISP),('A07_Trolley',TROL),('A08_LuminousPanel',LAMP),('A09_TransportBox',BOX),('A10_LowCabinet',LOW)]; KD=dict(KIT)
for n,x,y,r in(('A01_WallBay_Glazed',-4.35,.35,-18),('A08_LuminousPanel',-3.30,.05,0),('A02_ClosedShowcase',-1.75,.2,-14),('A03_StaticRobot',-.10,-.45,-10),('A04_ServiceCabinet',.72,.25,-18),('A06_DisplayStand',1.62,-.15,-18),('A07_Trolley',2.72,-.05,-24),('A05_DesktopShell',3.85,-.05,-28),('A09_TransportBox',4.55,-.35,-22)):
    o=place('BOARD_'+n,KD[n],AB,(x,y,0),r)
    if n[:3]=='A08': o.rotation_euler=(math.radians(-90),math.radians(90),math.radians(-16)); o.location=(x,y,.5942)
backdrop(0,40,-40,7,12,'STUDIO_Backdrop_Board',LB); light('KEY_Board',950,LB,(-7,-9,7),(0,0,.8),(6,4)); light('FILL_Board',380,LB,(9,-8,5),(0,0,.8),(4,5),(.94,.97,1)); light('RIM_Board',260,LB,(0,5.4,5),(0,0,.8),(10,1.6))
cam('CAM_12_Asset_Board',(.1,-17.5,3.0),(.1,0,1.20),60,K3,'ASSET_BOARD','Asset Board',.35,.40)
scene(H,[],{'Closed':['06_Studio_Cutaway','06_Studio_Board','07_Cameras_Cutaway','07_Cameras_Board'],'Ortho':['06_Studio_Cutaway','06_Studio_Backdrop','06_Studio_Board','07_Cameras_Cutaway','07_Cameras_Board']},'CAM_01_Hero')
scene(Q,list(C.values()),{'Cutaway':RM+['06_Studio_Board','07_Cameras_Hero','07_Cameras_Board']},'CAM_04_Cutaway_Room'); scene('ASSET_BOARD',[AB,LB,K3],{'Asset Board':[]},'CAM_12_Asset_Board')
