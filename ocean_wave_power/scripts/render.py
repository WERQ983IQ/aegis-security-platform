"""python render.py file.blend outdir width samples CAM ...   (scene, view layer, exposure and aspect come from camera properties)"""
import bpy,sys,time,os
f,out,W,spp=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); bpy.ops.wm.open_mainfile(filepath=f); base=None
for cam in sys.argv[5:]:
    c=next(o for o in bpy.data.objects if o.type=='CAMERA' and o.name.startswith('CAM_'+cam)); fn=os.path.join(out,c.name[4:]+'.png')
    if os.path.exists(fn): continue      # resumable
    s=bpy.data.scenes[c['scene']]; s.camera=c; vl=s.view_layers[c['layer']]
    for v in s.view_layers: v.use=v==vl
    vl.material_override=bpy.data.materials['M_Inspect_Wire'] if c['wire'] else None
    s.render.resolution_x=W; s.render.resolution_y=int(W*c['aspect'])//2*2; s.render.resolution_percentage=100; s.cycles.samples=spp; s.view_settings.exposure=c['render_exposure']; s.render.filepath=fn; t=time.time()
    bpy.ops.render.render(write_still=True,layer=vl.name,scene=s.name); vl.material_override=None; print('DONE',c.name,round(time.time()-t),flush=True)
