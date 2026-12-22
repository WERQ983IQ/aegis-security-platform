"""python build.py <tex dir> <out.blend> [modules dir]"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,materials,modules as m
from shapes import *
TEX,OUT=sys.argv[1],sys.argv[2]; bpy.ops.wm.read_factory_settings(use_empty=True); materials.make(TEX); W=materials.world(TEX); sc=bpy.context.scene; sc.name='HERO_ALL'
C={n:coll(n) for n in('00_Stage','01_Wall_Modules','02_Glass','03_Closed_Exhibits','04_Static_Robot','05_Furniture','06_Lights','07_Cameras')}
def sub(n,p): return coll(n,C[p])
S0=sub('00_Podium','00_Stage');CE=sub('00_Ceiling_Removable','00_Stage'); FX=sub('01_Walls_Fixed','01_Wall_Modules');FR=sub('01_Wall_Front_Removable','01_Wall_Modules');RT=sub('01_Wall_Right_Removable','01_Wall_Modules')
GP=sub('02_Glass_Partition','02_Glass');GF=sub('02_Glass_Front_Removable','02_Glass');GR=sub('02_Glass_Right_Removable','02_Glass');GX=sub('02_Glass_Exhibits','02_Glass'); LP=sub('06_Ceiling_Luminaires_Removable','06_Lights')
def place(name,parts,c,loc,rz=0,gl=None):
    r=ob(name,None,c,loc,rz); r.empty_display_size=.25
    for k,me in parts.items(): ob(f'{name}_{k}',me,(gl or c) if 'Glass' in k else c,parent=r)
    return r
# ---------------------------------------------------------------- modules (one mesh set each, everything else is linked data)
BG,BS,BD,CP,PT=m.wall_glazed(),m.wall_solid(),m.wall_door(),m.corner(),m.partition(1.2,2.795)
SHOW,ROB,CAB,LOW,TOP=m.showcase(),m.robot(),m.cabinet(),m.cabinet(.60,.84,.56,None,'A10_LowCabinet',.012),m.worktop(3.0)
DESK,DISP,TROL,LAMP,TILE,BOX=m.desktop(),m.display(),m.trolley(),m.lamp(),m.tile(),m.box()
# ---------------------------------------------------------------- stage 8 x 6 m
p=P(); X=TR(0,0,-.1506)@RO('x',90)
slab(p,-3.94,3.94,0,.1095,-2.94,2.94,.02,.004,p('M_Anthracite'),xf=X); window(p,(-4,4,-3,3),.03,(-3.9855,3.9855,-2.9855,2.9855),.0155,.1100,.150,.0025,p('M_Steel_Satin'),xf=X); slab(p,-3.985,3.985,.1100,.1500,-2.985,2.985,.015,.0015,p('M_Floor_Epoxy'),xf=X,K=2); ob('STAGE_Podium',p.done('STAGE_Podium'),S0)
p=P(); s=p('M_White_Powder'); t=p('M_Steel_Satin'); Z=2.8008                     # ceiling frame and T-grid
window(p,(-3.72,3.72,-2.52,2.52),.02,(-3.6004,3.6004,-2.4004,2.4004),.002,0,.085,.004,s,xf=TR(0,0,Z)@RO('x',90))
for j in range(9):
    y=-2.4+.6*j; a,b=(0 if j==0 else -.012),(0 if j==8 else .012); p.mb.bx(-3.6,3.6,y+a,y+b,Z,Z+.0035,.0006,s)
    if 0<j<8: p.mb.bx(-3.6,3.6,y-.002,y+.002,Z+.0034,Z+.040,.0005,s)
    if j<8:
        for i in range(7):
            x=-3.6+1.2*i; a,b=(0 if i==0 else -.012),(0 if i==6 else .012); p.mb.bx(x+a,x+b,y+.0123,y+.5877,Z,Z+.0035,.0006,s)
            if 0<i<6: p.mb.bx(x-.002,x+.002,y+.0123,y+.5877,Z+.0034,Z+.036,.0005,s)
ob('STAGE_CeilingGrid',p.done('STAGE_CeilingGrid'),CE)
for i in range(6):
    for j in range(8):
        l=(-3.+1.2*i,-2.1+.6*j,Z+.0039)
        if j in(2,5): place(f'LUM_Panel_{i+1}{j+1}',LAMP,LP,l)
        else: place(f'STAGE_CeilingTile_{i+1}{j+1}',TILE,CE,l)
# ---------------------------------------------------------------- walls
for i in range(6):
    x=-3.+1.2*i; place(f'WALL_Back_{i+1}',BS,FX,(x,2.45,0),180); place(f'WALL_Front_{i+1}',BD if i==0 else BG,FR,(x,-2.45,0),0,GF)
for i in range(4):
    y=-1.8+1.2*i; place(f'WALL_Left_{i+1}',BD if i==3 else BS,FX,(-3.65,y,0),-90,GP); place(f'WALL_Right_{i+1}',BS if i==3 else BG,RT,(3.65,y,0),90,GR)
for n,x,y,c in(('BackLeft',-3.65,2.45,FX),('BackRight',3.65,2.45,FX),('FrontLeft',-3.65,-2.45,FX),('FrontRight',3.65,-2.45,FR)): ob(f'WALL_Corner_{n}',CP,c,(x,y,0))
for i in range(1,6): place(f'PARTITION_{i}',PT,FX,(-3.+1.2*i,1.05,0),0,GP)
# ---------------------------------------------------------------- exhibits and furniture
SX,SY=.10,-.35; place('EXHIBIT_Showcase',SHOW,C['03_Closed_Exhibits'],(SX,SY,0),0,GX); place('ROBOT_StaticSculpture',ROB,C['04_Static_Robot'],(SX-.045,SY+.03,.8405))
for i in range(8): place(f'EXHIBIT_ServiceCabinet_{i+1}',CAB,C['03_Closed_Exhibits'],(-1.225+.604*i,2.115,0))
F_=C['05_Furniture']; BX_=-3.262
for i in range(5): place(f'FURN_LowCabinet_{i+1}',LOW,F_,(BX_,-1.958+.604*i,0),90)
place('FURN_BenchTop',TOP,F_,(BX_-.012,-.75,0),90)
for i,(y,r) in enumerate(((-1.62,90),(-.62,90))): place(f'EXHIBIT_DesktopShell_{i+1}',DESK,C['03_Closed_Exhibits'],(BX_+.02,y,.8722),r)
place('FURN_Display_1',DISP,F_,(1.78,-.78,0),24); place('FURN_Display_2',DISP,F_,(-1.62,-.90,0),-24); place('FURN_Trolley',TROL,F_,(2.55,-1.62,0),14)
for i,(x,y,z,r) in enumerate(((3.28,.34,0,90),(3.28,.34,.2362,90),(3.27,-.16,0,84),(BX_+.03,.32,.8722,96))): place(f'FURN_TransportBox_{i+1}',BOX,F_,(x,y,z),r)
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'studio.py')).read())
bpy.data.orphans_purge(do_recursive=True); bpy.ops.file.pack_all(); bpy.context.preferences.filepaths.save_version=0; bpy.ops.wm.save_as_mainfile(filepath=OUT,compress=True)
print('OBJECTS',len(bpy.data.objects),'MESHES',len(bpy.data.meshes),'TRIS',sum(len(q.vertices)-2 for me in bpy.data.meshes for q in me.polygons),'MB',round(os.path.getsize(OUT)/1e6,1))
if len(sys.argv)>3:          # one scene per editable module, pivot at floor level
    keep=[]
    for n,parts in KIT:
        c=bpy.data.collections.new(n); r=ob(n,None,c); r.empty_display_size=.3
        for k,me in parts.items(): ob(f'{n}_{k}',me,c,parent=r)
        s_=bpy.data.scenes.new(n); s_.collection.children.link(c); s_.world=W; s_.unit_settings.system='METRIC'; s_.render.engine='CYCLES'; s_.cycles.use_denoising=True; s_.view_settings.view_transform='AgX'; s_.view_settings.look='AgX - Medium High Contrast'; s_.view_settings.exposure=.6; h=sum(max((v.co.z for v in me.vertices)) for me in list(parts.values())[:1])/2; d=max(1.2,h*2)*2.6
        q=cam('CAM_'+n,(d*.42,-d*.86,h+d*.22),(0,0,h),50,c,n,'ViewLayer'); s_.camera=q; keep.append(s_)
    if bpy.context.window: bpy.context.window.scene=keep[0]
    for s_ in list(bpy.data.scenes):
        if s_ not in keep: bpy.data.scenes.remove(s_)
    used={o for s_ in keep for o in s_.objects}
    for o in list(bpy.data.objects):
        if o not in used: bpy.data.objects.remove(o)
    for c in list(bpy.data.collections):
        if c.name not in KD: bpy.data.collections.remove(c)
    bpy.data.orphans_purge(do_recursive=True); bpy.ops.wm.save_as_mainfile(filepath=sys.argv[3],compress=True); print('MODULES',len(bpy.data.scenes),len(bpy.data.objects))
