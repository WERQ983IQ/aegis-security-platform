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
    glass('M_Lens_Clear',(.95,.965,.96))
    # ---- node helpers for zone-dependent weathering (object space: z measured from the module origin)
    class NT:
        def __init__(s,nt): s.nt=nt
        def n(s,t,**k):
            x=s.nt.nodes.new(t)
            for a,v in k.items(): setattr(x,a,v)
            return x
        def l(s,a,b): s.nt.links.new(a,b)
        def math(s,op,a,b=0.,c=None,clamp=False):
            x=s.n('ShaderNodeMath',operation=op,use_clamp=clamp)
            for i,v in enumerate((a,b,c)):
                if v is None: continue
                if isinstance(v,(int,float)): x.inputs[i].default_value=v
                else: s.l(v,x.inputs[i])
            return x.outputs[0]
        def ramp(s,v,a,b,o0=0.,o1=1.):
            x=s.n('ShaderNodeMapRange',interpolation_type='SMOOTHSTEP'); s.l(v,x.inputs[0])
            for i,q in zip((1,2,3,4),(a,b,o0,o1)): x.inputs[i].default_value=q
            return x.outputs[0]
        def mix(s,f,a,b,mode='MIX'):
            x=s.n('ShaderNodeMix',data_type='RGBA',blend_type=mode)
            for i,v in zip((0,6,7),(f,a,b)):
                if isinstance(v,(int,float)): x.inputs[i].default_value=v
                elif isinstance(v,tuple): x.inputs[i].default_value=(*v,1)
                else: s.l(v,x.inputs[i])
            return x.outputs[2]
        def lerp(s,f,a,b): return s.math('ADD',s.math('MULTIPLY',a,s.math('SUBTRACT',1.,f)),s.math('MULTIPLY',b,f))
        def objz(s): t=s.n('ShaderNodeTexCoord'); q=s.n('ShaderNodeSeparateXYZ'); s.l(t.outputs['Object'],q.inputs[0]); return q.outputs[2]
        def sep(s,c): q=s.n('ShaderNodeSeparateColor'); s.l(c,q.inputs[0]); return q.outputs
    def growth(m,z0,z1,amt,lo=.44,hi=.80):
        """marine deposits: factor amt at z<=z0 falling to 0 at z1, broken up by an own mask"""
        nt=m.node_tree; k=NT(nt); b=nt.nodes['Principled BSDF']; uv=uvm(nt,1.5); uv2=uvm(nt,2.3); g=tx(nt,'growth_color.jpg','sRGB',1,uv).outputs[0]; gr=tx(nt,'growth_rough.jpg','Non-Color',1,uv).outputs[0]
        mk=k.ramp(tx(nt,'growth_mask.jpg','Non-Color',1,uv2).outputs[0],lo,hi); f=k.math('MULTIPLY',mk,k.ramp(k.objz(),z0,z1,amt,0.))
        bc=b.inputs['Base Color']; src=bc.links[0].from_socket if bc.links else tuple(bc.default_value)[:3]; k.l(k.mix(f,src,g),bc)
        r=b.inputs['Roughness']; rs=r.links[0].from_socket if r.links else r.default_value; k.l(k.lerp(f,rs,gr),r)
        mt_=b.inputs['Metallic']; v=mt_.default_value
        if v>0: k.l(k.math('MULTIPLY',v,k.math('SUBTRACT',1.,f)),mt_)
        return m
    def hull(name,c,rough,grime=1.):
        """gelcoat over laminate: fine laminate print-through, run-off streaks, sparse chips, waterline film"""
        m,nt,b=base(name); k=NT(nt); uv=uvm(nt,4.); u3=uvm(nt,3.); col=k.mix(1.,tx(nt,'gelcoat_color.jpg','sRGB',1,uv).outputs[0],tuple(x/.79 for x in c),'MULTIPLY')
        w=k.sep(tx(nt,'wear_masks.jpg','Non-Color',1,u3).outputs[0]); z=k.objz()
        col=k.mix(k.math('MULTIPLY',k.ramp(w[0],.34,.95),.24*grime),col,(.20,.185,.155)); col=k.mix(k.math('MULTIPLY',k.ramp(w[2],.45,.85),.10*grime),col,(.16,.15,.13))
        band=k.math('MULTIPLY',k.ramp(z,-.55,-.05),k.ramp(z,.06,.34,1.,0.)); mk=k.ramp(tx(nt,'growth_mask.jpg','Non-Color',1,uvm(nt,1.7)).outputs[0],.40,.80); film=k.math('MULTIPLY',band,k.math('MULTIPLY',mk,.42*grime)); col=k.mix(film,col,(.085,.085,.045))
        sub=k.math('MULTIPLY',k.ramp(z,-.3,.0,1.,0.),k.math('MULTIPLY',mk,.20*grime)); col=k.mix(sub,col,(.10,.105,.06))
        chip=k.math('MULTIPLY',k.ramp(w[1],.4,.6),.55); col=k.mix(chip,col,(.30,.30,.29)); k.l(col,b.inputs['Base Color'])
        r=tx(nt,'gelcoat_rough.jpg','Non-Color',1,uv).outputs[0]; rr=k.math('ADD',r,rough-.36); rr=k.math('ADD',rr,k.math('MULTIPLY',k.math('ADD',film,k.math('ADD',sub,chip)),.45),clamp=True); k.l(rr,b.inputs['Roughness'])
        n=nt.nodes.new('ShaderNodeNormalMap'); n.inputs[0].default_value=.30; k.l(tx(nt,'gelcoat_normal.jpg','Non-Color',1,uv).outputs[0],n.inputs[1]); k.l(n.outputs[0],b.inputs['Normal']); b.inputs['Coat Weight'].default_value=.25; b.inputs['Coat Roughness'].default_value=.18; return m
    hull('M_Hull_LightGrey',(.56,.575,.58),.34); hull('M_Hull_DeepBlue',(.020,.052,.115),.32,.8); hull('M_Hull_Orange',(.62,.150,.022),.36,.6)
    pbr('M_Deck_AntiSlip','antislip',.8,nrm=.9); coat('M_GRP_Skin',(.40,.43,.40),.42,nrm=.5); coat('M_Foam_Core',(.60,.53,.36),.85,nrm=1.); coat('M_Hull_Interior',(.47,.485,.485),.55,nrm=.4)
    coat('M_Paint_White',(.60,.61,.61),.38,cc=.1); coat('M_Paint_Slate',(.105,.135,.155),.40,cc=.15); coat('M_Paint_Graphite',(.030,.033,.036),.45,nrm=.3); coat('M_Paint_Blue',(.022,.060,.130),.36,cc=.2); coat('M_Paint_Orange',(.60,.135,.018),.40,cc=.15)
    coat('M_Steel_Satin',(.56,.57,.58),.30,1.,.25); coat('M_Steel_Polished',(.62,.63,.64),.17,1.,.10,amp=.3); coat('M_Steel_Zinc',(.50,.51,.52),.40,1.,.2); coat('M_Steel_Stainless',(.58,.575,.565),.27,1.,.2); coat('M_Galvanised',(.47,.49,.50),.47,.92,.5,amp=.45)
    coat('M_Rubber',(.018,.018,.018),.72); coat('M_PE_Jacket',(.020,.020,.021),.46,0,.5); coat('M_Plastic_Dark',(.045,.047,.05),.5); coat('M_Copper',(.70,.36,.22),.34,1.); coat('M_XLPE',(.62,.60,.54),.5); coat('M_Anode_Zinc',(.40,.41,.42),.62,1.,1.,amp=.5)
    flat('M_Lamp_Amber',(.62,.27,.03),.18,em=.6,emc=(1,.42,.06)); flat('M_Screen_Off',(.012,.014,.017),.12); flat('M_LED_Green',(.05,.5,.18),.4,em=2.,emc=(.10,.9,.35)); flat('M_Studio_Backdrop',(.62,.625,.63),.75); coat('M_Plinth_Dark',(.020,.021,.023),.38,0,.2)
    # submerged steel / concrete with deposits near the lowest surfaces
    growth(pbr('M_Concrete_Submerged','concrete',3.,tint=(.80,.82,.80),nrm=.8),.0,.75,.72,.40,.86); growth(coat('M_Sub_Slate',(.090,.120,.140),.45),.35,1.9,.60); growth(coat('M_Sub_Yellow',(.60,.36,.035),.45),.2,1.8,.38); growth(coat('M_Sub_Galv',(.40,.42,.43),.50,.85,.6,amp=.4),.1,1.7,.42); growth(coat('M_Sub_Blue',(.030,.085,.135),.42),.05,.9,.55); growth(coat('M_Sub_Yellow_Low',(.60,.36,.035),.45),.02,.75,.42); growth(coat('M_Sub_Rail',(.40,.41,.41),.42,1.,.3),.05,.8,.5)
    growth(coat('M_Sub_Float',(.58,.34,.05),.50),-99,-98,.5)
    pbr('M_Sand','sand',2.,nrm=1.); pbr('M_Slate','slate',2.,nrm=1.,vary=.12); pbr('M_Strata','strata',(10.,4.5),nrm=1.); pbr('M_Gravel','slate',.5,nrm=.6,tint=(1.9,1.75,1.55),sat=.8)
    m=bpy.data.materials['M_Sand']; k=NT(m.node_tree); b=m.node_tree.nodes['Principled BSDF']; tc=k.n('ShaderNodeTexCoord'); ns=k.n('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value=.33; ns.inputs['Detail'].default_value=6; k.l(tc.outputs['Object'],ns.inputs['Vector']); src=b.inputs['Base Color'].links[0].from_socket; k.l(k.mix(k.ramp(ns.outputs[0],.32,.70),src,k.mix(1.,src,(.72,.70,.66),'MULTIPLY')),b.inputs['Base Color'])
    m=bpy.data.materials['M_Slate']; k=NT(m.node_tree); b=m.node_tree.nodes['Principled BSDF']; ge=k.n('ShaderNodeNewGeometry'); q=k.n('ShaderNodeSeparateXYZ'); k.l(ge.outputs['Normal'],q.inputs[0])
    f=k.math('MULTIPLY',k.ramp(q.outputs[2],.35,.9),k.ramp(tx(m.node_tree,'growth_mask.jpg','Non-Color',1,uvm(m.node_tree,1.3)).outputs[0],.36,.66)); src=b.inputs['Base Color'].links[0].from_socket; k.l(k.mix(k.math('MULTIPLY',f,.36),src,(.115,.112,.055)),b.inputs['Base Color'])
    for nm,c in(('M_Algae_Olive',(.105,.110,.028)),('M_Algae_Brown',(.120,.082,.030))):
        m,nt,b=base(nm); rgb=nt.nodes.new('ShaderNodeRGB'); rgb.outputs[0].default_value=(*c,1); v=var(nt,rgb.outputs[0],.2); b.inputs['Roughness'].default_value=.42; nt.links.new(v,b.inputs['Base Color']); tr=nt.nodes.new('ShaderNodeBsdfTranslucent'); h=nt.nodes.new('ShaderNodeHueSaturation'); h.inputs['Value'].default_value=1.6; nt.links.new(v,h.inputs['Color']); nt.links.new(h.outputs[0],tr.inputs[0])
        mx=nt.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value=.4; nt.links.new(b.outputs[0],mx.inputs[1]); nt.links.new(tr.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],nt.nodes['Material Output'].inputs[0])
    # sea water: fresnel interface + homogeneous absorption with in-scatter approximated as emission (noise-free)
    for nm,sig,inf in(('M_Water_Sea',(.95,.46,.42),(.006,.036,.046)),('M_Water_Diorama',(.100,.028,.0185),(.022,.190,.255)),('M_Water_Clear',(.17,.055,.040),(.012,.125,.170))):
        m,nt,b=base(nm); nt.nodes.remove(b); k=NT(nt); out=nt.nodes['Material Output']; ge=k.n('ShaderNodeNewGeometry'); q=k.n('ShaderNodeSeparateXYZ'); k.l(ge.outputs['True Normal'],q.inputs[0]); up=k.ramp(k.math('ABSOLUTE',q.outputs[2]),.7,.95)
        n=k.n('ShaderNodeNormalMap'); k.l(tx(nt,'ripple_normal.jpg','Non-Color',1,uvm(nt,12.)).outputs[0],n.inputs[1]); k.l(k.math('MULTIPLY',up,.75 if 'Sea' in nm else .5),n.inputs[0])
        fr=k.n('ShaderNodeFresnel'); io=k.n('ShaderNodeMapRange'); io.inputs[3].default_value=1.33; io.inputs[4].default_value=1/1.33; k.l(ge.outputs['Backfacing'],io.inputs[0]); k.l(io.outputs[0],fr.inputs[0]); n1=n; n2=k.n('ShaderNodeNormalMap'); u2=uvm(nt,43.); u2.node.inputs['Rotation'].default_value[2]=.6; k.l(tx(nt,'ripple_normal.jpg','Non-Color',1,u2).outputs[0],n2.inputs[1]); k.l(k.math('MULTIPLY',up,.55 if 'Diorama' not in nm else .15),n2.inputs[0]); va_=k.n('ShaderNodeVectorMath',operation='ADD'); k.l(n1.outputs[0],va_.inputs[0]); k.l(n2.outputs[0],va_.inputs[1]); n=k.n('ShaderNodeVectorMath',operation='NORMALIZE'); k.l(va_.outputs[0],n.inputs[0]); k.l(n.outputs[0],fr.inputs[1])
        t=k.n('ShaderNodeBsdfTransparent'); g=k.n('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value=.045; k.l(n.outputs[0],g.inputs['Normal']); mx=k.n('ShaderNodeMixShader'); k.l(fr.outputs[0],mx.inputs[0]); k.l(t.outputs[0],mx.inputs[1]); k.l(g.outputs[0],mx.inputs[2]); srf=mx.outputs[0]
        if 'Sea' in nm:
            at=k.n('ShaderNodeAttribute',attribute_name='foam'); d=k.n('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value=(.72,.76,.77,1); br=k.ramp(tx(nt,'growth_mask.jpg','Non-Color',1,uvm(nt,2.1)).outputs[0],.52,.66); fm=k.math('MULTIPLY',at.outputs['Fac'],br); m2=k.n('ShaderNodeMixShader'); k.l(fm,m2.inputs[0]); k.l(srf,m2.inputs[1]); k.l(d.outputs[0],m2.inputs[2]); srf=m2.outputs[0]
        k.l(srf,out.inputs[0]); s=max(sig); va=k.n('ShaderNodeVolumeAbsorption'); va.inputs[0].default_value=(*[1-x/s for x in sig],1); va.inputs[1].default_value=s; em=k.n('ShaderNodeEmission'); e=[a*b_ for a,b_ in zip(sig,inf)]; me_=max(e); em.inputs[0].default_value=(*[x/me_ for x in e],1); em.inputs[1].default_value=me_; ad=k.n('ShaderNodeAddShader'); k.l(va.outputs[0],ad.inputs[0]); k.l(em.outputs[0],ad.inputs[1]); k.l(ad.outputs[0],out.inputs[1])
    # inspection wireframe
    m,nt,b=base('M_Inspect_Wire'); k=NT(nt); wf=k.n('ShaderNodeWireframe',use_pixel_size=True); wf.inputs[0].default_value=.75; oi=k.n('ShaderNodeObjectInfo'); oc=k.sep(oi.outputs['Color']); k.l(k.mix(k.math('MULTIPLY',wf.outputs[0],oc[0]),(.55,.56,.57),(.015,.03,.06)),b.inputs['Base Color']); b.inputs['Roughness'].default_value=.7; m.use_fake_user=True
def world(tex):
    w=bpy.data.worlds.new('Studio_HDRI'); w.use_nodes=True; a=np.load(f'{tex}/studio.npy')[::2,::2][::-1]; H,W=a.shape[:2]
    p=f'{tex}/studio_neutral.hdr'; i=bpy.data.images.new('studio_neutral',W,H,float_buffer=True); px=np.ones((H,W,4),'f4'); px[...,:3]=a; i.pixels.foreach_set(px.ravel()); i.filepath_raw=p; i.file_format='HDR'; i.save(); bpy.data.images.remove(i)
    i=bpy.data.images.load(p); i.pack(); nt=w.node_tree; e=nt.nodes.new('ShaderNodeTexEnvironment'); e.image=i; tc=nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc.outputs['Generated'],e.inputs[0]); nt.links.new(e.outputs[0],nt.nodes['Background'].inputs[0]); nt.nodes['Background'].inputs[1].default_value=.62; return w
