import bpy, numpy as np, os
def lin(h): return tuple(((c/12.92) if c<=.04045 else ((c+.055)/1.055)**2.4) for c in(int(h[i:i+2],16)/255 for i in(1,3,5)))
def make(tex):
    def img(f,cs):
        i=bpy.data.images.get(f) or bpy.data.images.load(os.path.join(tex,f)); i.colorspace_settings.name=cs
        if not i.packed_file: i.pack()
        return i
    def pbr(name,c,rough,metal=0,t='powder',size=.5,amp=.12,nrm=.3,colmap=False,coat=0,aniso=0,em=0,emc=None):
        m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; N=nt.nodes.new; L=nt.links.new
        b.inputs['Base Color'].default_value=(*c,1); b.inputs['Metallic'].default_value=metal; b.inputs['Roughness'].default_value=rough; b.inputs['Coat Weight'].default_value=coat; b.inputs['Coat Roughness'].default_value=.08
        if t:
            uv=N('ShaderNodeUVMap'); uv.uv_map='UVMap'; mp=N('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1/size,1/size,1); L(uv.outputs[0],mp.inputs[0])
            def tx(f,cs='Non-Color'): x=N('ShaderNodeTexImage'); x.image=img(f,cs); L(mp.outputs[0],x.inputs[0]); return x.outputs[0]
            a=N('ShaderNodeMath'); a.operation='MULTIPLY_ADD'; a.use_clamp=True; a.inputs[1].default_value=amp*2; a.inputs[2].default_value=rough-amp; L(tx(f'{t}_rough.jpg'),a.inputs[0]); L(a.outputs[0],b.inputs['Roughness'])
            n=N('ShaderNodeNormalMap'); n.inputs[0].default_value=nrm; L(tx(f'{t}_normal.jpg'),n.inputs[1]); L(n.outputs[0],b.inputs['Normal'])
            if colmap: x=N('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs[0].default_value=1; x.inputs[7].default_value=(*c,1); L(tx(f'{t}_color.jpg','sRGB'),x.inputs[6]); L(x.outputs[2],b.inputs['Base Color'])
        if aniso: b.inputs['Anisotropic'].default_value=aniso; tg=N('ShaderNodeTangent'); tg.direction_type='UV_MAP'; tg.uv_map='UVMap'; L(tg.outputs[0],b.inputs['Tangent'])
        if em: b.inputs['Emission Color'].default_value=(*(emc or c),1); b.inputs['Emission Strength'].default_value=em
        return m,nt,b
    WH,ST,AN,TE=map(lin,('#E9EDF0','#B7C3CD','#2D333B','#60B7BC'))
    pbr('M_White_Powder',WH,.37,amp=.06,nrm=.30); pbr('M_White_Gloss',WH,.27,amp=.05,nrm=.12,coat=.35); pbr('M_Steel_Satin',lin('#C3CAD0'),.27,1,'brushed',.5,.05,.16,True,aniso=.65); pbr('M_Steel_Polished',lin('#C6CFD6'),.16,1,'brushed',.25,.05,.1)
    pbr('M_Anthracite',AN,.42,amp=.06,nrm=.3); pbr('M_Teal',TE,.34,amp=.05,nrm=.2); pbr('M_Rubber',lin('#24282C'),.66,t='grain',size=.25,amp=.08,nrm=.5); pbr('M_Gasket',lin('#1D2125'),.60,t='grain',size=.25,amp=.06,nrm=.3)
    pbr('M_Polymer_White',lin('#E4E6E4'),.48,t='grain',size=.25,amp=.06,nrm=.35); pbr('M_Polymer_Grey',lin('#8C959C'),.50,t='grain',size=.25,amp=.06,nrm=.35)
    pbr('M_Floor_Epoxy',lin('#C2CAD1'),.19,t='epoxy',size=3.,amp=.07,nrm=.35,colmap=True); pbr('M_Glass_Black',(.006,.007,.009),.07,t=None); pbr('M_Teal_Glow',TE,.3,t=None,em=2.2); pbr('M_Studio_Backdrop',(.44,.49,.54),.5,t=None)
    # opal: seen as a clean luminous sheet, slightly brighter to the room than to the lens
    for n,cam_,room in(('M_Opal',9.,13.),('M_Opal_Soft',6.,8.)):
        m,nt,b=pbr(n,(.9,.9,.9),.35,t=None,em=1,emc=(1.,.985,.965)); lp=nt.nodes.new('ShaderNodeLightPath'); r=nt.nodes.new('ShaderNodeMapRange'); r.inputs[3].default_value=room; r.inputs[4].default_value=cam_; nt.links.new(lp.outputs['Is Camera Ray'],r.inputs[0]); nt.links.new(r.outputs[0],b.inputs['Emission Strength'])
    # glazing: fresnel reflection + neutral transmission, no caustic noise; roughness 0.04 as in the brief
    def glass(name,tint,rough):
        m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; nt.nodes.remove(nt.nodes['Principled BSDF']); N=nt.nodes.new; L=nt.links.new
        t=N('ShaderNodeBsdfTransparent'); t.inputs[0].default_value=(*tint,1); g=N('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value=rough; f=N('ShaderNodeFresnel'); ge=N('ShaderNodeNewGeometry'); io=N('ShaderNodeMapRange'); io.inputs[3].default_value=1.5; io.inputs[4].default_value=1/1.5
        L(ge.outputs['Backfacing'],io.inputs[0]); L(io.outputs[0],f.inputs[0]); x=N('ShaderNodeMixShader'); L(f.outputs[0],x.inputs[0]); L(t.outputs[0],x.inputs[1]); L(g.outputs[0],x.inputs[2]); L(x.outputs[0],nt.nodes['Material Output'].inputs[0])
    glass('M_Glass_Clear',(.972,.984,.980),.04); pbr('M_Glass_Edge',(.16,.34,.31),.18,t=None)
    m,nt,b=pbr('M_Inspect_Wire',(.6,.6,.6),.7,t=None); w=nt.nodes.new('ShaderNodeWireframe'); w.use_pixel_size=True; w.inputs[0].default_value=.7; x=nt.nodes.new('ShaderNodeMix'); x.data_type='RGBA'; x.inputs[6].default_value=(.60,.62,.64,1); x.inputs[7].default_value=(.015,.04,.07,1)
    oi=nt.nodes.new('ShaderNodeObjectInfo'); mu=nt.nodes.new('ShaderNodeMath'); mu.operation='MULTIPLY'; se=nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(oi.outputs['Color'],se.inputs[0]); nt.links.new(w.outputs[0],mu.inputs[0]); nt.links.new(se.outputs[0],mu.inputs[1]); nt.links.new(mu.outputs[0],x.inputs[0]); nt.links.new(x.outputs[2],b.inputs['Base Color']); m.use_fake_user=True
def world(tex):
    a=np.load(f'{tex}/dome.npy')[::-1]; H,W=a.shape[:2]; p=f'{tex}/studio_dome.hdr'; i=bpy.data.images.new('d',W,H,float_buffer=True); px=np.ones((H,W,4),'f4'); px[...,:3]=a; i.pixels.foreach_set(px.ravel()); i.filepath_raw=p; i.file_format='HDR'; i.save(); bpy.data.images.remove(i)
    w=bpy.data.worlds.new('Studio_Dome'); w.use_nodes=True; nt=w.node_tree; e=nt.nodes.new('ShaderNodeTexEnvironment'); e.image=bpy.data.images.load(p); e.image.pack(); nt.links.new(e.outputs[0],nt.nodes['Background'].inputs[0]); nt.nodes['Background'].inputs[1].default_value=.32; return w
