"""scenes, lights, cameras (executed inside build.py)"""
def sweepfloor(z,s,y1,h,name,scol):
    p=P(); r=h*.45; pr=[(-s,0),(y1-r,0)]+[(y1-r+r*math.sin(t),r-r*math.cos(t)) for t in np.linspace(.1,math.pi/2,14)]+[(y1,h)]; pr2=pr+[(y1+.5,h),(y1+.5,-.5),(-s,-.5)]
    V=[(x,y,zz+z) for x in(-s,s) for y,zz in pr2]; n=len(pr2); Q=[[i,(i+1)%n,(i+1)%n+n,i+n] for i in range(n)]; V=np.array(V,float); nn=[]
    for i in range(n): d=np.array(pr2[(i+1)%n])-np.array(pr2[i]); nn.append(unit(np.array([0,-d[1],d[0]])))
    nn=np.array(nn); NQ=np.empty((n,4,3)); np0=len(pr)
    for i in range(n):
        a=nn[i-1] if 0<i<np0-1 else nn[i]; c=nn[i+1] if i+1<np0-1 else nn[i]; na,nb_=unit(nn[i]+a),unit(nn[i]+c); NQ[i]=[na,nb_,nb_,na]
    tr=np.array(tessellate_polygon([[Vector((y,zz,0)) for y,zz in pr2]])); T=np.vstack([tr,tr+n]); TN=np.zeros((len(T),3,3));TN[:len(tr),:,0]=-1;TN[len(tr):,:,0]=1
    Q=np.array(Q); cu=np.r_[0,np.cumsum([np.linalg.norm(np.array(pr2[(i+1)%n])-np.array(pr2[i])) for i in range(n)])]; UQ=np.stack([V[Q][:,:,0],np.stack([cu[:-1],cu[1:],cu[1:],cu[:-1]],1)],-1); p.mb.add(V,Q,NQ,UQ,T,TN,V[T][:,:,1:],p('M_Studio_Backdrop')); o_=ob(name,p.done(name),scol); o_.color=(0,0,0,1); return o_
def light(name,kind,e_,c,loc=(0,0,30),rot=None,tgt=None,size=None,col_=(1,1,1),ang=.035):
    l=bpy.data.lights.new(name,kind); l.energy=e_; l.color=col_
    if kind=='SUN': l.angle=ang
    else: l.shape='RECTANGLE'; l.size,l.size_y=size
    o=ob(name,l,c,loc); o.rotation_euler=[math.radians(a) for a in rot] if rot else (Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); o.visible_camera=False; o.visible_glossy=kind!='SUN' or True; return o
def cam(name,loc,tgt,lens,c,scene,layer,exp=.2,asp=.625,ortho=None,dof=None,fs=8,ov=0):
    d=bpy.data.cameras.new(name); d.lens=lens; d.clip_end=6000; d.clip_start=.03
    if ortho: d.type='ORTHO'; d.ortho_scale=ortho
    o=ob(name,d,c,loc); o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    if dof: d.dof.use_dof=True; d.dof.focus_distance=(Vector(dof)-Vector(loc)).length; d.dof.aperture_fstop=fs
    o['scene']=scene; o['layer']=layer; o['render_exposure']=exp; o['aspect']=asp; o['wire']=ov; return o
def lc(v,n):
    def f(l):
        if l.name==n: return l
        for x in l.children:
            r_=f(x)
            if r_: return r_
    return f(v.layer_collection)
def scene(name,world,links,layers):
    """links: shared collections; layers: {layer: excluded collections}"""
    s=bpy.data.scenes.new(name) if name!=sc.name else sc; s.world=world; s.unit_settings.system='METRIC'
    for c in links:
        if c.name not in s.collection.children: s.collection.children.link(c)
    s.view_layers[0].name=list(layers)[0]
    for l in list(layers)[1:]: s.view_layers.new(l)
    for l,ex_ in layers.items():
        for n_ in ex_: lc(s.view_layers[l],n_).exclude=True
    return s
LG={k:sub('07_'+k,'07_Lighting') for k in('Diorama','OpenSea','Equipment','Modules','Inspection')}; CG={k:sub('08_'+k,'08_Cameras') for k in LG}
# sky for the open-sea scenes (procedural)
sky=bpy.data.worlds.new('Open_Sea_Sky'); sky.use_nodes=True; nt=sky.node_tree; t=nt.nodes.new('ShaderNodeTexSky'); t.sky_type='NISHITA'; t.sun_elevation=math.radians(27); t.sun_rotation=math.radians(118); t.sun_disc=False; t.air_density=1.15; t.dust_density=.5; t.ozone_density=1.4; bg=nt.nodes['Background']; bg.inputs[1].default_value=.16
tc=nt.nodes.new('ShaderNodeTexCoord'); mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1.,1.,3.6); no=nt.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=2.3; no.inputs['Detail'].default_value=9; no.inputs['Roughness'].default_value=.56; no.inputs['Distortion'].default_value=.25
mr=nt.nodes.new('ShaderNodeMapRange'); mr.interpolation_type='SMOOTHSTEP'; mr.inputs[1].default_value=.45; mr.inputs[2].default_value=.66; mr.inputs[4].default_value=.62; mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.inputs[7].default_value=(4.6,4.7,4.9,1)
nt.links.new(tc.outputs['Generated'],mp.inputs[0]); nt.links.new(mp.outputs[0],no.inputs['Vector']); nt.links.new(no.outputs[0],mr.inputs[0]); nt.links.new(mr.outputs[0],mx.inputs[0]); nt.links.new(t.outputs[0],mx.inputs[6]); nt.links.new(mx.outputs[2],bg.inputs[0])
OFF=lambda k:['07_'+x for x in LG if x!=k]+['08_'+x for x in CG if x!=k]
scene('Integrated_Cutaway',W,[],{'Cutaway':OFF('Diorama')+['01_Hull_Sector_Removable','02_Housing_Cover_Removable','06_Water_OpenSea','06_Water_Underwater_View'],'Assembled':OFF('Diorama')+['06_Water']})
s_h=scene('Hero_Surface',sky,[C['01_Buoy'],C['02_PowerModule'],ws,wc,LG['OpenSea'],CG['OpenSea']],{'Open Sea':['06_Water_Underwater_View'],'Underwater':['06_Water_OpenSea']})
s_e=scene('Equipment_Section',W,[C['01_Buoy'],C['02_PowerModule'],LG['Equipment'],CG['Equipment']],{'Section':['01_Hull_Sector_Removable','02_Housing_Cover_Removable'],'Closed':[]})
def inst(name,c,col,loc,rz=0): o=ob(name,None,col,loc,rz); o.instance_type='COLLECTION'; o.instance_collection=c; o.empty_display_size=.3; return o
dv=bpy.data.collections.new('OWP01_Device'); [dv.children.link(c) for c in(C['01_Buoy'],C['02_PowerModule'])]
AR=bpy.data.collections.new('Array_Instances'); 
for i,(x,y) in enumerate(((52,26),(-46,40),(8,72),(88,86),(-30,112),(60,140))): inst(f'ARRAY_Device_{i+2}',dv,AR,(x,y,float(eta(np.array(x*1.),np.array(y*1.)))*1.15),i*47)
s_a=scene('Illustrative_Array',sky,[C['01_Buoy'],C['02_PowerModule'],ws,AR,LG['OpenSea'],CG['OpenSea']],{'Array':[]})
# diorama
c=LG['Diorama']; sweepfloor(-29.86,320,150,190,'STUDIO_Backdrop_Diorama',c).rotation_euler.z=math.radians(53); light('KEY_Diorama','SUN',3.4,c,rot=(46,0,28),col_=(1,.965,.91),ang=.05); light('FILL_Diorama','AREA',26000,c,(-60,-55,30),tgt=(0,0,-12),size=(40,40),col_=(.90,.95,1)); light('RIM_Diorama','AREA',30000,c,(35,70,40),tgt=(0,0,-8),size=(60,30)); light('CUT_Fill','AREA',1100,c,(15,-11,3),tgt=(0,0,-2),size=(8,8))
light('BED_Fill','AREA',2600,c,(22,-26,-8),tgt=(3,-3,-25),size=(14,14)); c=CG['Diorama']; S_='Integrated_Cutaway'
cam('CAM_05_Integrated_Cutaway',(80,-60,17),(.2,-.9,-15.7),50,c,S_,'Cutaway',.25,.8); cam('CAM_02_Front_Ortho',(0,-200,-10.72),(0,0,-10.72),50,c,S_,'Assembled',.25,.87,ortho=44); cam('CAM_03_Side_Ortho',(200,0,-10.72),(0,0,-10.72),50,c,S_,'Assembled',.25,.87,ortho=44); cam('CAM_04_Top_Ortho',(0,0,90),(0,.001,0),50,c,S_,'Assembled',.1,1.,ortho=43)
cam('CAM_10_Electrical_Module',(11.9,-13.6,-22.7),(6.9,-11.5,-24.5),44,c,S_,'Assembled',.1,dof=(7.6,-11.9,-24.3),fs=11); cam('CAM_11_Foundation',(6.4,-6.6,-22.0),(.1,0,-24.0),38,c,S_,'Assembled',.1); cam('CAM_12_Seabed_Relief',(-7.6,-15.8,-23.75),(-11.6,-12.6,-24.9),32,c,S_,'Assembled',.1,dof=(-10.6,-13.3,-24.9),fs=8)
cam('CAM_17_Section_Edge',(16.5,-28.,-23.0),(10.6,-19.6,-26.0),40,c,S_,'Assembled',.1)
# open sea
c=LG['OpenSea']; light('SUN_OpenSea','SUN',3.1,c,rot=(61,0,38),col_=(1,.90,.78),ang=.012); c=CG['OpenSea']
cam('CAM_01_Hero_Surface',(15.8,-19.5,4.4),(-.6,0,1.05),44,c,'Hero_Surface','Open Sea',.0); cam('CAM_07_Underwater_Hull',(8.4,-10.9,-9.2),(-.2,.2,-4.5),24,c,'Hero_Surface','Underwater',.9); cam('CAM_15_Array',(36,-50,19),(15,30,-1.),27,c,'Illustrative_Array','Array',.0)
# equipment studio
c=LG['Equipment']; sweepfloor(-14.,80,30,40,'STUDIO_Backdrop_Equipment',c); light('KEY_Equipment','SUN',2.6,c,rot=(48,0,20),col_=(1,.97,.93),ang=.08); light('SOFT_Front','AREA',2300,c,(12,-13,3),tgt=(0,0,-2),size=(7,9)); light('SOFT_Side','AREA',1500,c,(-13,-9,4),tgt=(0,0,-1),size=(6,9),col_=(.92,.96,1)); light('SOFT_Low','AREA',900,c,(9,-12,-9),tgt=(0,0,-5),size=(7,5)); c=CG['Equipment']; S_='Equipment_Section'
cam('CAM_06_Equipment_Section',(13.2,-15.0,3.4),(.1,-.1,-2.35),40,c,S_,'Section',-.15,1.2); cam('CAM_08_Deck_Hatch_Macro',(2.75,-1.95,2.95),(1.62,-1.72,1.62),24,c,S_,'Closed',-.2); cam('CAM_09_Interface_Flange_Macro',(3.3,-3.9,-5.3),(.35,-.35,-5.35),50,c,S_,'Section',.0); cam('CAM_18_Generator_Macro',(3.3,-3.9,2.35),(0,-.05,1.15),38,c,S_,'Section',-.05); cam('CAM_14_Wireframe',(13.2,-15.0,3.4),(.1,-.1,-2.35),40,c,S_,'Section',-.1,1.2,ov=1); cam('CAM_19_Hull_Side_Macro',(-3.4,-8.2,2.2),(-1.7,-3.9,.55),42,c,S_,'Closed',-.2)
# asset board: linked modules
MI=bpy.data.collections.new('Module_Instances'); Fz=0.
inst('BOARD_A01_FloatingHull',C['01_Buoy'],MI,(-10.2,0,4.60),0); inst('BOARD_A02_PowerModule_Open',PF,MI,(-1.6,1.2,7.99),0)
inst('BOARD_A03_Foundation',C['03_SeabedFoundation'],MI,(4.4,0,-ZS+.60),0); r=group('BOARD_A04_SubseaModule',SX,MI,(10.6,-.3,.012),24)
o=ob('BOARD_A05_SlateRock',RK[0],MI,(14.6,.4,.30),20); o2=ob('BOARD_A05_SlateRock_Small',RK[2],MI,(16.2,-.9,.22),70)
c=LG['Modules']; sweepfloor(0,90,16,30,'STUDIO_Backdrop_Modules',c); light('KEY_Modules','SUN',2.3,c,rot=(47,0,-32),ang=.09); light('SOFT_L','AREA',4200,c,(-16,-19,14),tgt=(0,0,3),size=(12,8)); light('SOFT_R','AREA',3000,c,(22,-15,10),tgt=(5,0,2),size=(8,9),col_=(.93,.97,1))
cam('CAM_13_Asset_Board',(1.6,-46,8.5),(1.6,0,4.75),46,CG['Modules'],'Modules','Asset Board',-.35,.5)
s_m=scene('Modules',W,[MI,LG['Modules'],CG['Modules']],{'Asset Board':[]})
# detail kit
KT=bpy.data.collections.new('Detail_Kit'); ob('KIT_AccessHatch',HATCH,KT,(-1.75,.25,.021),-90); o=ob('KIT_HandrailSegment',RAIL,KT,(-.55,3.44+.75,-m.DZ(3.44)+.002),-90); 
ob('KIT_NavigationLight',NAV,KT,(1.92,.55,.005)); ob('KIT_LiftingEye',EYE,KT,(-.55,-.45,.004),-25); o=ob('KIT_InspectionCover',COVER,KT,(.62,.25,.030)); o.rotation_euler=(0,-math.pi/2,math.pi/2)
o=ob('KIT_CableConnector',CONN,KT,(0.05,-.72,.104),200); o=ob('KIT_BendSleeve',SLEEVE,KT,(1.55,-.55,.099),160)
c=LG['Inspection']; sweepfloor(0,14,5,7,'STUDIO_Backdrop_Inspection',c); light('KEY_Inspection','SUN',2.2,c,rot=(46,0,-34),ang=.09); light('KIT_Soft_L','AREA',150,c,(-3.4,-3.2,3),tgt=(0,0,.2),size=(2.4,1.6)); light('KIT_Soft_R','AREA',110,c,(3.8,-2.8,2.4),tgt=(.4,0,.3),size=(1.4,2),col_=(.93,.97,1))
cam('CAM_16_Detail_Kit',(.02,-5.6,2.85),(-.06,.22,.42),38,CG['Inspection'],'Inspection_Studio','Detail Kit',-.3,.56); s_i=scene('Inspection_Studio',W,[KT,LG['Inspection'],CG['Inspection']],{'Detail Kit':[]})
for s,cn in((sc,'CAM_05_Integrated_Cutaway'),(s_h,'CAM_01_Hero_Surface'),(s_a,'CAM_15_Array'),(s_e,'CAM_06_Equipment_Section'),(s_m,'CAM_13_Asset_Board'),(s_i,'CAM_16_Detail_Kit')):
    s.camera=bpy.data.objects[cn]; s.render.engine='CYCLES'; cy=s.cycles; cy.samples=128; cy.use_adaptive_sampling=True; cy.adaptive_threshold=.02; cy.use_denoising=True; cy.max_bounces=8; cy.transparent_max_bounces=24; cy.sample_clamp_indirect=6; cy.blur_glossy=.5; cy.volume_bounces=0
    s.render.resolution_x=1920; s.render.resolution_y=int(1920*s.camera['aspect']); s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Medium High Contrast'; s.view_settings.exposure=s.camera['render_exposure']
