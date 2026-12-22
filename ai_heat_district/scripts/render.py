"""python render.py file.blend outdir W samples cam:layer[:scene] ..."""
import bpy,sys,time,os
f,out,W,spp=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); bpy.ops.wm.open_mainfile(filepath=f)
for a in sys.argv[5:]:
    cam,lay=a.split(':')
    if os.path.exists(os.path.join(out,cam.replace('CAM_','')+'.png')): continue      # resumable
    s=bpy.data.scenes['Module_Studio' if lay=='M' else 'AI_Heat_District']
    s.camera=bpy.data.objects[cam]; layer=s.view_layers[0].name if lay=='M' else {'O':'Open Cutaway','C':'Closed District','F':'Heat Flow Overlay'}[lay]
    for v in s.view_layers: v.use=v.name==layer
    o=s.camera.data.type=='ORTHO'; asp=(.70 if 'Top' in cam else (.34 if '05' in cam else (.5 if '06' in cam else .5))) if o else .625
    s.render.resolution_x=W; s.render.resolution_y=int(W*asp)//2*2; s.render.resolution_percentage=100; s.cycles.samples=spp; s.view_settings.exposure=s.camera.get('render_exposure',.28); s.render.filepath=os.path.join(out,cam.replace('CAM_','')+'.png'); t=time.time()
    bpy.ops.render.render(write_still=True,layer=layer,scene=s.name); print('DONE',cam,round(time.time()-t),flush=True)
