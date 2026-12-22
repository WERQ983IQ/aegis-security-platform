import bpy, numpy as np, os
def img(tex,f,cs):
    i=bpy.data.images.get(f) or bpy.data.images.load(os.path.join(tex,f)); i.colorspace_settings.name=cs
    if not i.packed_file: i.pack()
    return i
def make(tex):
    def base(name):
        m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; return m,nt,nt.nodes['Principled BSDF']
    def tx(nt,f,cs,size,uv):
        t=nt.nodes.new('ShaderNodeTexImage'); t.image=img(tex,f,cs); nt.links.new(uv,t.inputs[0]); return t
    def uvm(nt,size):
        u=nt.nodes.new('ShaderNodeUVMap'); u.uv_map='UVMap'; mp=nt.nodes.new('ShaderNodeMapping'); s=size if isinstance(size,tuple) else (size,size)
        mp.inputs['Scale'].default_value=(1/s[0],1/s[1],1); nt.links.new(u.outputs[0],mp.inputs[0]); return mp.outputs[0]
    def var(nt,col,amt):
        """per-object tone variation"""
        oi=nt.nodes.new('ShaderNodeObjectInfo'); mr=nt.nodes.new('ShaderNodeMapRange'); mr.inputs[3].default_value=1-amt; mr.inputs[4].default_value=1+amt
        nt.links.new(oi.outputs['Random'],mr.inputs[0]); h=nt.nodes.new('ShaderNodeHueSaturation'); nt.links.new(mr.outputs[0],h.inputs['Value']); nt.links.new(col,h.inputs['Color']); return h.outputs[0]
    def pbr(name,t,size,tint=None,nrm=1.,vary=0,metal=0,sat=1.):
        m,nt,b=base(name); uv=uvm(nt,size); c=tx(nt,t+'_color.jpg','sRGB',size,uv).outputs[0]
        if tint or sat!=1:
            h=nt.nodes.new('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value=sat; nt.links.new(c,h.inputs['Color']); c=h.outputs[0]
        if tint:
            mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1; nt.links.new(c,mx.inputs[6]); mx.inputs[7].default_value=(*tint,1); c=mx.outputs[2]
        if vary: c=var(nt,c,vary)
        nt.links.new(c,b.inputs['Base Color']); r=tx(nt,t+'_rough.jpg','Non-Color',size,uv); nt.links.new(r.outputs[0],b.inputs['Roughness'])
        n=nt.nodes.new('ShaderNodeNormalMap'); n.inputs[0].default_value=nrm; nt.links.new(tx(nt,t+'_normal.jpg','Non-Color',size,uv).outputs[0],n.inputs[1]); nt.links.new(n.outputs[0],b.inputs['Normal']); b.inputs['Metallic'].default_value=metal
        return m
    def coat(name,c,rough,metal=0,nrm=.35,cc=0,size=1.,amp=None):
        """painted / bare metal with own micro-surface maps; rough = target mean"""
        m,nt,b=base(name); uv=uvm(nt,size); b.inputs['Base Color'].default_value=(*c,1); b.inputs['Metallic'].default_value=metal
        r=tx(nt,'coat_rough.jpg','Non-Color',size,uv); a=nt.nodes.new('ShaderNodeMath'); a.operation='MULTIPLY_ADD'; k=amp if amp is not None else (.6 if metal else .35); a.inputs[1].default_value=k; a.inputs[2].default_value=rough-.5*k; a.use_clamp=True; nt.links.new(r.outputs[0],a.inputs[0]); nt.links.new(a.outputs[0],b.inputs['Roughness'])
        n=nt.nodes.new('ShaderNodeNormalMap'); n.inputs[0].default_value=nrm; nt.links.new(tx(nt,'coat_normal.jpg','Non-Color',size,uv).outputs[0],n.inputs[1]); nt.links.new(n.outputs[0],b.inputs['Normal']); b.inputs['Coat Weight'].default_value=cc; b.inputs['Coat Roughness'].default_value=.25
        return m
    def flat(name,c,rough,metal=0,em=0,emc=None,ior=None):
        m,nt,b=base(name); b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
        if em: b.inputs['Emission Color'].default_value=(*(emc or c),1); b.inputs['Emission Strength'].default_value=em
        return m
    def glass(name,tint,rough=0.,op=0.,oc=(.8,.8,.8)):
        """architectural glazing: fresnel reflection + tinted transmission, no caustic noise"""
        m,nt,b=base(name); nt.nodes.remove(b); out=nt.nodes['Material Output']
        t=nt.nodes.new('ShaderNodeBsdfTransparent'); t.inputs[0].default_value=(*tint,1); g=nt.nodes.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value=rough
        f=nt.nodes.new('ShaderNodeFresnel'); ge=nt.nodes.new('ShaderNodeNewGeometry'); io=nt.nodes.new('ShaderNodeMapRange'); io.inputs[3].default_value=1.5; io.inputs[4].default_value=1/1.5; nt.links.new(ge.outputs['Backfacing'],io.inputs[0]); nt.links.new(io.outputs[0],f.inputs[0]); mx=nt.nodes.new('ShaderNodeMixShader'); src=t.outputs[0]
        if op:
            d=nt.nodes.new('ShaderNodeBsdfTranslucent'); d.inputs[0].default_value=(*oc,1); df=nt.nodes.new('ShaderNodeBsdfDiffuse'); df.inputs[0].default_value=(*oc,1); q=nt.nodes.new('ShaderNodeMixShader'); nt.links.new(d.outputs[0],q.inputs[1]); nt.links.new(df.outputs[0],q.inputs[2])
            q2=nt.nodes.new('ShaderNodeMixShader'); q2.inputs[0].default_value=op; nt.links.new(src,q2.inputs[1]); nt.links.new(q.outputs[0],q2.inputs[2]); src=q2.outputs[0]
        nt.links.new(f.outputs[0],mx.inputs[0]); nt.links.new(src,mx.inputs[1]); nt.links.new(g.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],out.inputs[0]); return m
    pbr('M_Brick_WarmRed','brick',1.5,nrm=.9,sat=.88); pbr('M_Brick_Umber','brick',1.5,tint=(.80,.80,.84),nrm=.9,sat=.55)
    pbr('M_Concrete_Precast','concrete',3.,tint=(1.0,.99,.97),nrm=.5,vary=.05); pbr('M_Concrete_Plinth','concrete',3.,tint=(.62,.62,.62),nrm=.6)
    pbr('M_Render_Cream','plaster',1.5,nrm=.5); pbr('M_Asphalt','asphalt',2.,tint=(1.15,1.15,1.15),nrm=.7); pbr('M_Subbase','subbase',1.5,nrm=1.); pbr('M_Earth','earth',3.,nrm=1.,tint=(1.25,1.2,1.15))
    pbr('M_Sand','sand',1.5,nrm=1.,tint=(.94,.95,.90),sat=.72); pbr('M_Turf','turf',3.,nrm=1.,tint=(1.5,1.45,1.35)); pbr('M_Paving','paving',1.8,nrm=.8); pbr('M_PUR_Foam','foam',.25,nrm=.7); pbr('M_Galvanised','galv',1.,nrm=.3,metal=1.)
    pbr('M_RoofMembrane','membrane',4.,nrm=.5); pbr('M_Epoxy_Floor','epoxy',4.,nrm=.3); pbr('M_Bark','bark',1.,nrm=.8)
    coat('M_Paint_Graphite',(.028,.030,.033),.42,nrm=.3); coat('M_Paint_BlueGrey',(.085,.130,.165),.38,cc=.15); coat('M_Paint_DeepBlue',(.018,.050,.125),.33,cc=.3)
    coat('M_Paint_LightGrey',(.50,.51,.51),.42); coat('M_Paint_CladDark',(.050,.056,.060),.46,nrm=.25); coat('M_Paint_CladMid',(.17,.18,.185),.45,nrm=.25); coat('M_Paint_Skid',(.055,.062,.068),.5)
    coat('M_Steel_Satin',(.56,.57,.58),.30,1.,.25); coat('M_Steel_Plate',(.62,.63,.64),.24,1.,.12); coat('M_Steel_Zinc',(.50,.51,.52),.40,1.,.2); coat('M_Alu_Jacket',(.60,.61,.62),.34,1.,.5); coat('M_Steel_Carbon',(.20,.195,.19),.42,1.,.8,amp=1.); coat('M_Alu_Anodised',(.42,.425,.43),.36,1.,.15)
    coat('M_PE_Casing',(.016,.016,.017),.40,0,.5); coat('M_Rubber',(.018,.018,.018),.72); coat('M_Plastic_Dark',(.045,.047,.05),.5); coat('M_Plastic_Light',(.55,.55,.53),.5); coat('M_FloorTile',(.40,.41,.42),.42,0,.2); coat('M_InteriorWhite',(.56,.56,.55),.8)
    coat('M_Plinth_Dark',(.020,.021,.023),.38,0,.2); coat('M_RoadPaint',(.62,.62,.60),.75,0,1.); coat('M_Curtain',(.62,.60,.55),.95); coat('M_CableA',(.03,.045,.075),.5); coat('M_CableB',(.035,.035,.036),.5); coat('M_Timber',(.27,.165,.09),.6,0,1.); coat('M_Copper',(.70,.36,.22),.34,1.)
    glass('M_Glass_Window',(.80,.86,.85)); glass('M_Glass_Clear',(.93,.955,.95)); glass('M_Polycarbonate',(.92,.95,.95),.12,.10); glass('M_Polycarb_Opal',(.80,.86,.86),.25,.62,(.80,.84,.84))
    flat('M_LED_Green',(.05,.5,.18),.4,em=2.5,emc=(.10,.9,.35)); flat('M_LED_Amber',(.6,.3,.03),.4,em=2.2,emc=(1,.45,.08)); flat('M_Screen_Off',(.012,.014,.017),.12); flat('M_Lamp_Lens',(.85,.85,.82),.5,em=5.,emc=(1,.93,.82)); flat('M_Interior_Dark',(.02,.02,.021),.7)
    flat('M_Overlay_Warm',(.80,.12,.02),.45,em=.45,emc=(1,.16,.03)); flat('M_Overlay_Cool',(.02,.16,.62),.45,em=.40,emc=(.03,.24,1)); flat('M_Studio_Backdrop',(.62,.625,.63),.75)
    # perforated sheet: alpha-masked powder-coated steel
    for nm,c in(('M_Perforated_Graphite',(.030,.032,.035)),('M_Perforated_Light',(.42,.43,.44))):
        m,nt,b=base(nm); uv=uvm(nt,(.072,.062354)); t=tx(nt,'perforation_mask.png','Non-Color',1,uv); b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=.42; nt.links.new(t.outputs[0],b.inputs['Alpha'])
    # two-sided foliage with per-object hue variation
    for nm,c in(('M_Leaf_A',(.085,.135,.030)),('M_Leaf_B',(.12,.15,.035)),('M_Leaf_Hedge',(.050,.092,.028)),('M_GrassBlade',(.115,.165,.042))):
        m,nt,b=base(nm); rgb=nt.nodes.new('ShaderNodeRGB'); rgb.outputs[0].default_value=(*c,1); v=var(nt,rgb.outputs[0],.03 if 'Grass' in nm else .20); b.inputs['Roughness'].default_value=.55; nt.links.new(v,b.inputs['Base Color'])
        tr=nt.nodes.new('ShaderNodeBsdfTranslucent'); h=nt.nodes.new('ShaderNodeHueSaturation'); h.inputs['Value'].default_value=1.5; h.inputs['Hue'].default_value=.485; nt.links.new(v,h.inputs['Color']); nt.links.new(h.outputs[0],tr.inputs[0])
        mx=nt.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value=.35; o=nt.nodes['Material Output']; nt.links.new(b.outputs[0],mx.inputs[1]); nt.links.new(tr.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],o.inputs[0])
def world(tex):
    w=bpy.data.worlds.new('Studio_HDRI'); w.use_nodes=True; a=np.load(f'{tex}/studio.npy')[::2,::2][::-1]; H,W=a.shape[:2]
    p=f'{tex}/studio_neutral.hdr'; i=bpy.data.images.new('studio_neutral',W,H,float_buffer=True); px=np.ones((H,W,4),'f4'); px[...,:3]=a; i.pixels.foreach_set(px.ravel()); i.filepath_raw=p; i.file_format='HDR'; i.save(); bpy.data.images.remove(i)
    i=bpy.data.images.load(p); i.pack(); nt=w.node_tree; e=nt.nodes.new('ShaderNodeTexEnvironment'); e.image=i; tc=nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc.outputs['Generated'],e.inputs[0]); nt.links.new(e.outputs[0],nt.nodes['Background'].inputs[0]); nt.nodes['Background'].inputs[1].default_value=.62; return w
