"""blend_audit - technical inspection of a saved .blend (own script; NOT the marketplace 'Inspector Deep')
python audit.py file.blend report.json"""
import bpy,sys,json,os,re,numpy as np,itertools
from mathutils.bvhtree import BVHTree
from collections import defaultdict
bpy.ops.wm.open_mainfile(filepath=sys.argv[1]); E=[];Wn=[];I=[]; st={}
OPEN=('VEG_',)                      # single-sided foliage: open by design
tri_u=0; mt={}; comp={}
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components as cc
def isl(me,V):
    ed=np.empty(len(me.edges)*2,int);me.edges.foreach_get('vertices',ed);ed=ed.reshape(-1,2);n=len(V)
    k,l=cc(coo_matrix((np.ones(len(ed)),(ed[:,0],ed[:,1])),shape=(n,n)),False); lo=np.full((k,3),1e9);hi=np.full((k,3),-1e9)
    np.minimum.at(lo,l,V);np.maximum.at(hi,l,V); return l,lo,hi
for me in bpy.data.meshes:
    n=len(me.vertices);V=np.empty(n*3);me.vertices.foreach_get('co',V);V=V.reshape(-1,3); L=len(me.loops);lv=np.empty(L,int);me.loops.foreach_get('vertex_index',lv);le=np.empty(L,int);me.loops.foreach_get('edge_index',le)
    F=len(me.polygons);ar=np.empty(F);me.polygons.foreach_get('area',ar);lt=np.empty(F,int);me.polygons.foreach_get('loop_total',lt);ls=np.empty(F,int);me.polygons.foreach_get('loop_start',ls);mi=np.empty(F,int);me.polygons.foreach_get('material_index',mi)
    mt[me.name]=int((lt-2).sum()); opn=any(o in me.name for o in OPEN)
    c=np.bincount(le,minlength=len(me.edges))
    if (c==0).any() or len(np.unique(lv))<n: E.append(f'{me.name}: loose geometry')
    if (c>2).any(): E.append(f'{me.name}: {(c>2).sum()} edges with >2 faces')
    if (c==1).any() and not opn: E.append(f'{me.name}: {(c==1).sum()} open boundary edges')
    if (ar<1e-10).any(): Wn.append(f'{me.name}: {(ar<1e-10).sum()} zero-area faces')
    if (lt>4).any(): I.append(f'{me.name}: {(lt>4).sum()} n-gons')
    # winding consistency: each 2-face edge must be traversed in opposite directions
    nx=np.arange(L)+1; nx[ls+lt-1]=ls; d=np.where(lv<lv[nx],1,-1); s=np.bincount(le,weights=d,minlength=len(me.edges)); bad=((c==2)&(s!=0)).sum()
    if bad and not opn: E.append(f'{me.name}: {bad} edges with inconsistent winding')
    if not me.uv_layers: E.append(f'{me.name}: no UV')
    else:
        u=np.empty(L*2);me.uv_layers[0].data.foreach_get('uv',u);u=u.reshape(-1,2)
        if not np.isfinite(u).all(): E.append(f'{me.name}: invalid UV')
        d=(u[nx]-u); eu=np.hypot(d[:,0],d[:,1]); el=np.linalg.norm(V[lv[nx]]-V[lv],axis=1); big=el>.05; r=eu[big]/el[big]
        if len(r): st.setdefault('uv_scale_p5_p95',{})[me.name]=[round(float(x),2) for x in np.percentile(r,(5,95))]
    if len(me.materials)==0 or mi.max()>=len(me.materials) or any(m is None for m in me.materials): E.append(f'{me.name}: material slot problem')
    un=set(range(len(me.materials)))-set(np.unique(mi)); 
    if un: Wn.append(f'{me.name}: unused slots {sorted(un)}')
    # outward orientation: signed volume per island
    if not opn:
        l,lo,hi=isl(me,V); k=len(lo); vol=np.zeros(k)
        me.calc_loop_triangles(); T=np.empty(len(me.loop_triangles)*3,int); me.loop_triangles.foreach_get('vertices',T);T=T.reshape(-1,3); P=V[T]; cen=(lo+hi)/2; P=P-cen[l[T[:,0]]][:,None]; np.add.at(vol,l[T[:,0]],np.einsum('ij,ij->i',P[:,0],np.cross(P[:,1],P[:,2])))
        if (vol<-1e-12).any(): E.append(f'{me.name}: {(vol<-1e-12).sum()} inverted shells')
        comp[me.name]=(lo,hi)
from functools import lru_cache
@lru_cache(None)
def WM(o): b=o.matrix_basis.copy(); return (WM(o.parent)@o.matrix_parent_inverse@b) if o.parent else b      # valid even for excluded layers
seen=defaultdict(list); tot=0; vt=0
for o in bpy.data.objects:
    if re.search(r'\.\d{3}$',o.name): Wn.append(f'object name suffix {o.name}')
    if min(o.scale)<=0: E.append(f'{o.name}: negative/zero scale')
    if o.type=='MESH': 
        tot+=mt[o.data.name]; seen[(o.data.name,tuple(np.round(np.array(WM(o)).ravel(),4)),o.users_scene[0].name if o.users_scene else '')].append(o.name)
        if o.modifiers: I.append(f'{o.name}: modifiers')
        if not o.users_collection: E.append(f'{o.name}: orphan object')
for k,v in seen.items():
    if len(v)>1 and any(sum(n in vl.objects for n in v)>1 for s_ in bpy.data.scenes for vl in s_.view_layers): E.append(f'coincident duplicates {v}')
for i in bpy.data.images:
    if i.source=='FILE' and not i.packed_file: E.append(f'{i.name}: not packed')
    if i.size[0]==0: E.append(f'{i.name}: missing')
for l in bpy.data.libraries: E.append(f'external library {l.filepath}')
for m in bpy.data.materials:
    if m.users==0: Wn.append(f'unused material {m.name}')
    for n in (m.node_tree.nodes if m.node_tree else []):
        if n.type=='TEX_IMAGE' and n.image is None: E.append(f'{m.name}: empty image node')
        if n.type=='TEX_IMAGE' and n.image and ('normal' in n.image.name or 'rough' in n.image.name or 'mask' in n.image.name) and n.image.colorspace_settings.name!='Non-Color': E.append(f'{m.name}: {n.image.name} colour space')
for sc in bpy.data.scenes:
    if not sc.camera: E.append(f'{sc.name}: no camera')
# ---- assembly checks on main scene (world space)
sc=bpy.data.scenes['Integrated_Cutaway']; obs=[o for o in sc.objects if o.type=='MESH' and not any(k in o.name for k in('VEG_','WATER_','Backdrop'))]
def W(o): n=len(o.data.vertices);v=np.empty(n*3);o.data.vertices.foreach_get('co',v);M=np.array(WM(o));return v.reshape(-1,3)@M[:3,:3].T+M[:3,3]
# floating components: union of island boxes grown by 3 mm must connect to the ground
A=[];Bx=[];own=[]
from itertools import product
for o in obs:
    if o.data.name not in comp: continue
    lo,hi=comp[o.data.name]; M=np.array(WM(o)); C=np.stack([np.where(np.array(s),hi,lo) for s in product((0,1),repeat=3)],1)@M[:3,:3].T+M[:3,3]; A.append(C.min(1)-.003);Bx.append(C.max(1)+.003); own+= [o.name]*len(lo)
A=np.vstack(A);Bx=np.vstack(Bx); own=np.array(own); N=len(A); R=[];Cc=[]
order=np.argsort(A[:,0]); As,Bs=A[order],Bx[order]
end=np.searchsorted(As[:,0],Bs[:,0],'right')
for i in range(N):
    if end[i]<=i+1: continue
    j=np.arange(i+1,end[i]) if end[i]-i<3000 else i+1+np.flatnonzero((As[i+1:end[i],1]<=Bs[i,1])&(Bs[i+1:end[i],1]>=As[i,1]))
    j=j[(As[j,1]<=Bs[i,1])&(Bs[j,1]>=As[i,1])&(As[j,2]<=Bs[i,2])&(Bs[j,2]>=As[i,2])]; R.append(np.full(len(j),i));Cc.append(j)
R=np.concatenate(R);Cc=np.concatenate(Cc); k,l=cc(coo_matrix((np.ones(len(R),'i1'),(R,Cc)),shape=(N,N)),False); main=np.bincount(l).argmax(); fl=own[order][l!=main]
fc=defaultdict(int)
for f in fl: fc[re.sub(r'_\d+(?=_|$)','_#',f)]+=1
for f,c in fc.items(): Wn.append(f'possibly floating parts: {f} x{c}')
# unintended collisions between object families (BVH, triangle-exact)
def fam(rx): return [o for o in obs if re.match(rx,o.name)]
CK=[('BUOY_Hull_Shell','PCM_|BUOY_Boarding'),('BUOY_Hull_Flanges','PCM_(Main|Housing$|Gen)|BUOY_Boarding|BUOY_Handrail|BUOY_Access|BUOY_Lift'),('BUOY_Handrail','BUOY_Boarding|BUOY_Access|BUOY_Lift|BUOY_Vent|BUOY_Handrail'),('BUOY_Vent','BUOY_Access|BUOY_Lift|PCM_|BUOY_Board'),('BUOY_Hull_Frames','PCM_'),
('PCM_Generator','PCM_(Elec|Coup|Guide|Carr|Decks|Inspect)'),('PCM_ElectricalCabinet|PCM_Cabinet','PCM_(Decks|Gen|Coup|Shaft|Inspect|TurretLid|Housing)'),('PCM_Carriage','PCM_(Decks|Housing|Coup|Tension)'),('PCM_GuideFrame','PCM_(Housing|Coup|Tension|Shaft)'),('PCM_CouplingHousing|PCM_Coupling','PCM_(Housing|Tension)'),('PCM_MainRod','PCM_(Decks|Shaft|Guide|Tendon)'),('PCM_TensionCylinder','PCM_(MainRod|Tendon)'),('PCM_InspectionCover','PCM_(Lid|Cab)'),
('ELE_Umbilical','PCM_|FND_|ELE_Link|ELE_Export|ELE_Module'),('ELE_LinkCable','FND_|ELE_Module|ELE_Umb|ELE_Cable'),('ELE_ExportCable','ELE_Module|FND_'),('ELE_CableFloat','ELE_CableFloat|PCM_|ELE_Link'),('ELE_CableProtection','ELE_Link|ELE_Module|FND_'),('ELE_.*(Connector|BendSleeve)','ELE_Module_Prot|ELE_Module_Skid|FND_|PCM_MainRod'),
('SEA_SlateRock','ELE_|FND_'),('SEA_Gravel','ELE_Mod|FND_'),('ELE_Module','FND_'),('FND_SteelFrame','FND_Lift')]
bv={}
def B(o):
    if o.name not in bv: v=W(o); o.data.calc_loop_triangles(); t=np.empty(len(o.data.loop_triangles)*3,int);o.data.loop_triangles.foreach_get('vertices',t); bv[o.name]=(BVHTree.FromPolygons(v.tolist(),t.reshape(-1,3).tolist()),v.min(0),v.max(0))
    return bv[o.name]
bb={o.name:(lambda c:(c.min(0),c.max(0)))(np.array([list(WM(o)@__import__('mathutils').Vector(c)) for c in o.bound_box])) for o in obs}
col=defaultdict(int); ex={}
for a,b in CK:
    for o in fam(a):
        for q in fam(b):
            if o==q or (o.parent and o.parent==q.parent): continue
            if (bb[o.name][0]>bb[q.name][1]).any() or (bb[o.name][1]<bb[q.name][0]).any(): continue
            h=B(o)[0].overlap(B(q)[0])
            if h: key=tuple(sorted(re.sub(r'_\d+(?=_|$)','_#',x.name) for x in(o,q))); col[key]=max(col[key],len(h)); v=W(o); o.data.calc_loop_triangles(); ex[key]=[round(float(x),2) for x in v[list(o.data.loop_triangles[h[0][0]].vertices)].mean(0)]
SEAT={('BUOY_BoardingLadder','BUOY_Hull_Shell'):'ladder feet and stand-offs bedded into the laminate'}
for k,c in col.items(): (I if k in SEAT else Wn).append(f'intersection {k[0]} x {k[1]}: {c} tri pairs near {ex[k]} {SEAT.get(k,"")}')
uv=st.pop('uv_scale_p5_p95',{}); out=[k for k,(a,b) in uv.items() if (a<.6 or b>1.6) and 'VEG' not in k]
if out: I.append(f'UV density outside 0.6-1.6x metric: {[(k,uv[k]) for k in out]}')
st.update(file=os.path.basename(sys.argv[1]),size_mb=round(os.path.getsize(sys.argv[1])/1e6,1),blender=bpy.app.version_string,objects=len(bpy.data.objects),mesh_objects=sum(o.type=='MESH' for o in bpy.data.objects),unique_meshes=len(bpy.data.meshes),materials=len(bpy.data.materials),images=len(bpy.data.images),packed=sum(bool(i.packed_file) for i in bpy.data.images),tris_unique=sum(mt.values()),tris_instanced=tot,cameras=sum(o.type=='CAMERA' for o in bpy.data.objects),view_layers=[v.name for v in sc.view_layers],errors=E,warnings=Wn,info=I)
json.dump(st,open(sys.argv[2],'w'),indent=1,ensure_ascii=False); print(json.dumps(st,indent=1,ensure_ascii=False)[:9000])
