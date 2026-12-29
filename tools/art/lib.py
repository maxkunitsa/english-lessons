import bpy, math, random, sys, os
from mathutils import Vector, Matrix, Euler, noise
R=math.radians
def lin(h):
    h=h.lstrip('#'); c=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    return tuple((x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in c)
def mix(a,b,t): 
    t=max(0,min(1,t)); return tuple(a[i]*(1-t)+b[i]*t for i in range(3))
def sstep(a,b,x):
    t=max(0,min(1,(x-a)/(b-a))); return t*t*(3-2*t)
def reset(w=700,h=700,spp=48,transparent=True):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.device='CPU'; s.cycles.samples=spp
    s.cycles.use_denoising=True; s.cycles.use_adaptive_sampling=True; s.cycles.adaptive_threshold=.03
    s.cycles.max_bounces=5; s.cycles.caustics_reflective=False; s.cycles.caustics_refractive=False
    s.render.resolution_x=w; s.render.resolution_y=h; s.render.film_transparent=transparent
    s.view_settings.view_transform='AgX'
    try: s.view_settings.look='AgX - Medium High Contrast'
    except Exception as e: print(e)
    s.render.image_settings.file_format='PNG'; s.render.image_settings.color_mode='RGBA' if transparent else 'RGB'
    s.world=bpy.data.worlds.new('w'); s.world.use_nodes=True
    return s
def world(col,strength=1):
    b=bpy.context.scene.world.node_tree.nodes.get('Background') or bpy.context.scene.world.node_tree.nodes.new('ShaderNodeBackground')
    b.inputs[0].default_value=(*lin(col),1); b.inputs[1].default_value=strength
def mat(name,col=None,rough=.8,sss=0,emit=0,metal=0,sheen=0,bump=0,bscale=30,attr=False,coat=0,alpha=1,emitcol=None):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; p=nt.nodes['Principled BSDF']
    if attr:
        a=nt.nodes.new('ShaderNodeVertexColor'); a.layer_name='Col'; nt.links.new(a.outputs[0],p.inputs['Base Color'])
    else: p.inputs['Base Color'].default_value=(*lin(col),1)
    p.inputs['Roughness'].default_value=rough; p.inputs['Metallic'].default_value=metal
    if sss: p.inputs['Subsurface Weight'].default_value=sss; p.inputs['Subsurface Radius'].default_value=(.2,.1,.08)
    if sheen: p.inputs['Sheen Weight'].default_value=sheen
    if coat: p.inputs['Coat Weight'].default_value=coat; p.inputs['Coat Roughness'].default_value=.05
    if emit: p.inputs['Emission Color'].default_value=(*lin(emitcol or col),1); p.inputs['Emission Strength'].default_value=emit
    if alpha<1: p.inputs['Alpha'].default_value=alpha
    if bump:
        n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=bscale; n.inputs['Detail'].default_value=6
        b=nt.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value=bump; b.inputs['Distance'].default_value=.03
        nt.links.new(n.outputs[0],b.inputs['Height']); nt.links.new(b.outputs[0],p.inputs['Normal'])
    return m
def link(o): bpy.context.scene.collection.objects.link(o); return o
_sph=None
def ell(loc,scale,rot=(0,0,0),m=None,seg=32,name='e',parent=None):
    import bmesh
    me=bpy.data.meshes.new(name); bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=seg,v_segments=max(8,seg//2),radius=1); bm.to_mesh(me); bm.free()
    for f in me.polygons: f.use_smooth=True
    o=link(bpy.data.objects.new(name,me)); o.location=loc; o.scale=scale if hasattr(scale,'__len__') else (scale,)*3; o.rotation_euler=[R(a) for a in rot]
    if m: me.materials.append(m)
    if parent: o.parent=parent
    return o
def cone(loc,r1,r2,h,rot=(0,0,0),m=None,seg=32,bevel=0,parent=None,name='c',smooth=True):
    import bmesh
    me=bpy.data.meshes.new(name); bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=seg,radius1=r1,radius2=r2,depth=h); bm.to_mesh(me); bm.free()
    for f in me.polygons: f.use_smooth=smooth and len(f.vertices)==4
    o=link(bpy.data.objects.new(name,me)); o.location=loc; o.rotation_euler=[R(a) for a in rot]
    if m: me.materials.append(m)
    if bevel:
        b=o.modifiers.new('b','BEVEL'); b.width=bevel; b.segments=3
    if parent: o.parent=parent
    return o
def box(loc,size,rot=(0,0,0),m=None,bevel=.02,parent=None,name='b'):
    import bmesh
    me=bpy.data.meshes.new(name); bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); bm.to_mesh(me); bm.free()
    me.transform(Matrix.Diagonal((*size,1))); o=link(bpy.data.objects.new(name,me)); o.location=loc; o.rotation_euler=[R(a) for a in rot]
    if m: me.materials.append(m)
    if bevel: b=o.modifiers.new('b','BEVEL'); b.width=bevel; b.segments=3
    if parent: o.parent=parent
    return o
def tube(pts,r,m=None,taper=None,parent=None,name='t',cyclic=False,res=4):
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=res; cu.use_fill_caps=True
    s=cu.splines.new('BEZIER'); s.bezier_points.add(len(pts)-1); s.use_cyclic_u=cyclic
    for i,p in enumerate(pts):
        b=s.bezier_points[i]; b.co=p; b.handle_left_type=b.handle_right_type='AUTO'; b.radius=1 if taper is None else taper[i]
    s.resolution_u=14
    o=link(bpy.data.objects.new(name,cu))
    if m: cu.materials.append(m)
    if parent: o.parent=parent
    return o
def bez(pts,n):
    "catmull-rom sampling"
    P=[Vector(p) for p in pts]; P=[2*P[0]-P[1]]+P+[2*P[-1]-P[-2]]; out=[]
    k=len(P)-3
    for i in range(n):
        t=i/(n-1)*k; j=min(int(t),k-1); t-=j; a,b,c,d=P[j:j+4]
        out.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3))
    return out
def blob(parts,paint,voxel=.03,smooth=8,fur=.05,count=26000,name='body',seed=1,furr=.0045,child=0,parent=None,clear=(),blush=()):
    """parts: list of (loc,scale,rot) ellipsoids or ('path',pts,r0,r1). Fuse to a single felt body painted by paint(p)."""
    obs=[]
    for p in parts:
        if p[0]=='path':
            _,pts,r0,r1=p; S=bez(pts,28)
            for i,q in enumerate(S): 
                t=i/27; r=(r0*(1-t)+r1*t) if not callable(r0) else r0(t); obs.append(ell(q,r,seg=16))
        else: obs.append(ell(*p,seg=32))
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs: o.select_set(True)
    bpy.context.view_layer.objects.active=obs[0]
    bpy.ops.object.transform_apply(location=True,rotation=True,scale=True); bpy.ops.object.join()
    o=bpy.context.object; o.name=name
    m=o.modifiers.new('r','REMESH'); m.mode='VOXEL'; m.voxel_size=voxel
    m=o.modifiers.new('s','SMOOTH'); m.factor=.5; m.iterations=smooth
    dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data=me
    for f in me.polygons: f.use_smooth=True
    ca=me.color_attributes.new('Col','FLOAT_COLOR','POINT')
    for i,v in enumerate(me.vertices):
        c=paint(v.co)
        for (bp,br,bc) in blush: c=mix(c,lin(bc),.5*sstep(br,br*.35,(v.co-bp).length))
        n=1+.10*noise.noise(v.co*5); ca.data[i].color=(c[0]*n,c[1]*n,c[2]*n,1)
    me.color_attributes.active_color=ca
    try: me.color_attributes.render_color_index=0
    except: pass
    me.materials.clear(); me.materials.append(mat('felt',attr=True,rough=.95,sheen=.35,sss=.08))
    if fur: felt(o,fur,count,furr,seed,clear=clear)
    if parent: o.parent=parent
    return o
import numpy as np
def felt(o,L,count,rad,seed=1,comb=(0,-.15,-.55),lighten=1.12,clear=()):
    me=o.data; rs=np.random.RandomState(seed); me.calc_loop_triangles(); nt=len(me.loop_triangles); nv=len(me.vertices)
    tri=np.empty(nt*3,np.int32); me.loop_triangles.foreach_get('vertices',tri); tri=tri.reshape(-1,3)
    ar=np.empty(nt,np.float32); me.loop_triangles.foreach_get('area',ar)
    co=np.empty(nv*3,np.float32); me.vertices.foreach_get('co',co); co=co.reshape(-1,3)
    no=np.empty(nv*3,np.float32); me.vertices.foreach_get('normal',no); no=no.reshape(-1,3)
    cl=np.empty(nv*4,np.float32); me.color_attributes['Col'].data.foreach_get('color',cl); cl=cl.reshape(-1,4)
    t=tri[rs.choice(nt,count,p=ar/ar.sum())]; u=rs.rand(count,2); f=u.sum(1)>1; u[f]=1-u[f]; w=np.c_[1-u.sum(1),u][:,:,None]
    P=(co[t]*w).sum(1); N=(no[t]*w).sum(1); N/=np.linalg.norm(N,axis=1)[:,None]; C=(cl[t]*w).sum(1)
    C[:,:3]*=lighten*(1+rs.randn(count,1)*.09)
    G=np.array(comb)+rs.randn(count,3)*.38; G-=N*(G*N).sum(1)[:,None]; l=L*(.45+.75*rs.rand(count,1))
    keep=np.ones(count,bool)
    for q,r in clear:
        d=np.linalg.norm(P-np.array(q,np.float32),axis=1); keep&=d>r; l*=np.clip((d-r)/.13,.3,1)[:,None]
    P,N,G,C,l=P[keep],N[keep],G[keep],C[keep],l[keep]; count=int(keep.sum())
    pts=np.stack([P-N*.004,P+N*l*.45+G*l*.12,P+N*l*.72+G*l*.45,P+N*l*.85+G*l*.95],1).astype(np.float32)
    hc=bpy.data.hair_curves.new('felt'); hc.add_curves([4]*count); hc.points.foreach_set('position',pts.ravel())
    r=hc.attributes.get('radius') or hc.attributes.new('radius','FLOAT','POINT'); r.data.foreach_set('value',np.tile(np.array([1,.9,.65,.2],np.float32)*rad*.5,count))
    c=hc.attributes.new('Col','FLOAT_COLOR','CURVE'); c.data.foreach_set('color',C.astype(np.float32).ravel())
    m=bpy.data.materials.new('fib'); m.use_nodes=True; p=m.node_tree.nodes['Principled BSDF']; at=m.node_tree.nodes.new('ShaderNodeAttribute'); at.attribute_name='Col'
    m.node_tree.links.new(at.outputs['Color'],p.inputs['Base Color']); p.inputs['Roughness'].default_value=.9; p.inputs['Sheen Weight'].default_value=.25
    hc.materials.append(m); h=link(bpy.data.objects.new('felt',hc)); h.parent=o; return h
def eye(loc,r,iris,mode='open',look=(0,0),m={},parent=None,tilt=0,flat=.55,lash=False,side=1,yaw=0,lidcol=None):
    g=bpy.data.objects.new('eye',None); link(g); g.location=loc; g.rotation_euler=(0,R(tilt),R(yaw))
    if parent: g.parent=parent
    dark=mat('dark','#1a1220',.25)
    if mode=='open':
        ell((0,0,0),(r,r*flat,r*1.12),m=mat('ew','#fff8ee',.12,coat=1),parent=g)
        ix,iz=look[0]*r,look[1]*r
        ell((ix,-r*flat*.34,iz),(r*.90,r*flat*.80,r*1.01),m=mat('ir',iris,.12,coat=1,emit=.12),parent=g)
        ell((ix,-r*flat*.50,iz+.03*r),(r*.68,r*flat*.68,r*.79),m=mat('pu','#120c18',.08,coat=1),parent=g)
        w=mat('hl','#ffffff',.3,emit=2.2)
        ell((ix-r*.26,-r*flat*1.09,iz+r*.34),(r*.24,r*.06,r*.27),m=w,parent=g); ell((ix+r*.24,-r*flat*1.08,iz-r*.28),(r*.12,r*.04,r*.13),m=w,parent=g)
        tube([(-r*.97,-r*.12,r*.40),(-r*.55,-r*flat*.72,r*1.0),(r*.55,-r*flat*.72,r*1.0),(r*.97,-r*.12,r*.40)],r*.06,dark,parent=g,taper=[.4,1,1,.5])
        if lash:
            for a in (0,1,2):
                x=side*r*(.72+.16*a); z=r*(.88-.24*a); tube([(x,-r*.3,z),(x+side*r*.18,-r*.42,z+r*.12),(x+side*r*.30,-r*.42,z+r*.26)],r*.05,dark,parent=g,taper=[1,.8,.2])
    else:
        s=1 if mode=='happy' else -1
        tube([(-r*.85,-r*.45,-s*r*.22),(-r*.4,-r*.62,s*r*.18),(r*.4,-r*.62,s*r*.18),(r*.85,-r*.45,-s*r*.22)],r*.11,dark,parent=g,taper=[.5,1,1,.5])
    return g
def light(kind,loc,energy,col,size=2,target=(0,0,1)):
    d=bpy.data.lights.new('l',kind); d.energy=energy; d.color=lin(col)
    if kind=='AREA': d.size=size
    elif kind!='SUN': d.shadow_soft_size=size
    o=link(bpy.data.objects.new('l',d)); o.location=loc
    o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
def cam(loc,target,lens=60,ortho=None,shift=(0,0),dof=None):
    c=bpy.data.cameras.new('c'); c.lens=lens; o=link(bpy.data.objects.new('c',c)); o.location=loc
    o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); bpy.context.scene.camera=o
    c.shift_x,c.shift_y=shift; c.clip_end=500
    if dof: c.dof.use_dof=True; c.dof.focus_distance=dof[0]; c.dof.aperture_fstop=dof[1]
    return o
def charlights(warm=1):
    world('#8fa3d8',.55)
    light('AREA',(-3.5,-5,5),520,'#ffe2b8',3); light('AREA',(4.5,-3,2.5),170,'#b9c8ff',3)
    light('AREA',(2.5,4,4.5),620*warm,'#ffc27a',2); light('AREA',(-3.5,3.5,3),330,'#9fd8ff',2)
def render(path,**k):
    bpy.context.scene.render.filepath=os.path.abspath(path); bpy.ops.render.render(write_still=True)
