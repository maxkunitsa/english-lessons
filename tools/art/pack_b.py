from lib import *
from props import starm
import time
D={}; _M={}; VT=os.environ.get('VT','Khronos PBR Neutral'); EXP=float(os.environ.get('EXP','-.1'))
def S(az=0,el=12,name=None,lens=85,k=1):
    def d(f): D[name or f.__name__]=(f,az,el,lens,k); return f
    return d
def M(col,rough=.75,**k):
    q=(col,rough,tuple(sorted(k.items())))
    if q not in _M:
        k.setdefault('sheen',.35); k.setdefault('bump',.18); _M[q]=mat('m',col,rough,**k)
    return _M[q]
def G(col,**k): return M(col,.22,coat=.6,bump=0,sheen=0,**k)      # glossy
def Me(col='#c9ced8',r=.28): return M(col,r,metal=.75,bump=0,sheen=0)
W='#f4f0ea'; DK='#4a4550'; GR='#a9a6ac'
def F(objs,paint,L=.035,n=30000,vox=.03,sm=4,rad=.005,warp=None,comb=(0,-.15,-.45),seed=1,lighten=1.12,nz=1):
    "fuse any objects to one felted mesh"
    if not isinstance(objs,(list,tuple)): objs=[objs]
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); V=[];P=[];b=0
    for o in objs:
        e=o.evaluated_get(dg); me=e.to_mesh(); mw=o.matrix_world.copy()
        V+=[tuple(mw@v.co) for v in me.vertices]; P+=[tuple(b+i for i in f.vertices) for f in me.polygons]; b=len(V); e.to_mesh_clear()
    for o in objs: bpy.data.objects.remove(o)
    me=bpy.data.meshes.new('f'); me.from_pydata(V,[],P); me.update(); o=link(bpy.data.objects.new('f',me))
    if vox:
        m=o.modifiers.new('r','REMESH'); m.mode='VOXEL'; m.voxel_size=vox
        if sm: m=o.modifiers.new('s','SMOOTH'); m.factor=.5; m.iterations=sm
        dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data=me
    if warp: warp(me)
    me.update()
    for f in me.polygons: f.use_smooth=bool(vox)
    ca=me.color_attributes.new('Col','FLOAT_COLOR','POINT'); fn=paint if callable(paint) else (lambda p,c=paint if isinstance(paint,tuple) else lin(paint):c)
    for i,v in enumerate(me.vertices):
        c=fn(v.co); k=1+.10*nz*noise.noise(v.co*5); ca.data[i].color=(c[0]*k,c[1]*k,c[2]*k,1)
    me.color_attributes.active_color=ca
    me.materials.clear(); me.materials.append(mat('felt',attr=True,rough=.95,sheen=.35,sss=.05))
    if L: felt(o,L,n,rad,seed,comb=comb,lighten=lighten)
    return o
def mesh(V,Fc,m=None,smooth=True,name='x'):
    import bmesh
    me=bpy.data.meshes.new(name); me.from_pydata(V,[],Fc); bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
    for f in me.polygons: f.use_smooth=smooth and len(f.vertices)==4
    if m: me.materials.append(m)
    return link(bpy.data.objects.new(name,me))
def lathe(prof,m=None,loc=(0,0,0),rot=(0,0,0),sx=1,sy=1,n=0,seg=72,rip=None,smooth=True,a0=0,a1=360):
    if n: prof=[(p.x,p.y) for p in bez([(r,z,0) for r,z in prof],n)]
    V=[];Fc=[];k=len(prof); full=(a1-a0)>=360; ns=seg if full else seg+1
    for i,(r,z) in enumerate(prof):
        for j in range(ns):
            a=R(a0)+(R(a1-a0))*j/seg; q=max(r,.0005)*(rip(i/(k-1),a) if rip else 1); V.append((q*math.cos(a)*sx,q*math.sin(a)*sy,z))
    for i in range(k-1):
        for j in range(seg if full else seg): j2=(j+1)%ns; Fc.append((i*ns+j,i*ns+j2,(i+1)*ns+j2,(i+1)*ns+j))
    if full: Fc.append(tuple(range(ns))[::-1]); Fc.append(tuple((k-1)*ns+j for j in range(ns)))
    else: Fc.append(tuple(i*ns for i in range(k))); Fc.append(tuple(i*ns+ns-1 for i in range(k))[::-1])
    o=mesh(V,Fc,m,smooth); o.location=loc; o.rotation_euler=[R(a) for a in rot]; return o
def prism(pts,d,m=None,loc=(0,0,0),rot=(0,0,0),bevel=0):
    n=len(pts); V=[(x,-d/2,z) for x,z in pts]+[(x,d/2,z) for x,z in pts]
    o=mesh(V,[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],m,False); o.location=loc; o.rotation_euler=[R(a) for a in rot]
    if bevel: b=o.modifiers.new('b','BEVEL'); b.width=bevel; b.segments=3; b.limit_method='ANGLE'
    return o
def flat(pts,z0,z1,m=None,bevel=0):   # outline in xy, extruded in z
    o=prism(pts,z1-z0,m,(0,0,(z0+z1)/2),(-90,0,0),bevel); 
    # xz->xy : rotate so local z -> world y
    return o
def mir(h): return [(-x,z) for x,z in h[::-1] if abs(x)>1e-6]+list(h)
def curve2(pts,n=80):
    P=[(x,z,0) for x,z in pts]; k=len(P); Q=[]
    for i in range(n):
        t=i/n*k; j=int(t); t-=j; a,b,c,d=[Vector(P[(j+q)%k]) for q in(-1,0,1,2)]; v=.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3); Q.append((v.x,v.y))
    return Q
def puff(pts,d,paint,w=.3,mn=.25,loc=(0,0,0),rot=(0,0,0),L=.035,n=30000,vox=.03,sm=4,**k):
    "stuffed flat shape"
    A=np.array(pts); B=np.roll(A,-1,0)
    def warp(me):
        c=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',c); c=c.reshape(-1,3); p=c[:,[0,2]]
        ba=B-A; l=(ba**2).sum(1)+1e-9; pa=p[:,None]-A[None]; t=np.clip((pa*ba[None]).sum(2)/l,0,1); q=np.sqrt(((pa-t[:,:,None]*ba[None])**2).sum(2)).min(1)
        f=mn+(1-mn)*np.sqrt(np.clip(1-(1-np.clip(q/w,0,1))**2,0,1)); c[:,1]*=f
        Mx=np.array(Matrix.Translation(loc)@Euler([R(a) for a in rot]).to_matrix().to_4x4()); c=(np.c_[c,np.ones(len(c))]@Mx.T)[:,:3]
        me.vertices.foreach_set('co',c.astype(np.float32).ravel())
    return F(prism(pts,d),paint,L=L,n=n,vox=vox,sm=sm,warp=warp,**k)
def ring(c,r,t,m,ax='z',sy=1,n=16):
    P=[]
    for k in range(n):
        a=2*math.pi*k/n; u,v=r*math.cos(a),r*math.sin(a)*sy; P.append((c[0]+u,c[1]+v,c[2]) if ax=='z' else (c[0]+u,c[1],c[2]+v) if ax=='y' else (c[0],c[1]+u,c[2]+v))
    return tube(P,t,m,cyclic=True)
def line(a,b,r,m,**k): return tube([a,[(a[i]+b[i])/2 for i in range(3)],b],r,m,**k)
def FB(loc,size,col,L=.022,n=14000,bevel=.04,rot=(0,0,0),rad=.0045): return F(box(loc,size,rot,bevel=bevel),col,L=L,n=n,vox=None,rad=rad)
def leaf(loc,l,w,col,rot): 
    P=[]
    for i in range(9): t=i/8; P.append((l*t,w*math.sin(math.pi*t**.8)))
    P+=[(x,-z) for x,z in P[1:-1][::-1]]; o=prism(P,.05,loc=loc,rot=rot,bevel=.015); return F(o,col,L=.02,n=3000,vox=.02,sm=2)
def face(y,z,s=1,dx=.3,r=.11,mode='open',iris='#5a2f18',mr=.02,ch='#ff8a6a',mw=.16,mz=-.24,cy=.06):
    for q in(-1,1):
        eye((q*dx*s,y,z),r*s,iris,mode); ell((q*(dx+.2)*s,y+cy,z-.17*s),(.12*s,.04*s,.08*s),m=mat('ch',ch,1,alpha=.55))
    tube([(-mw*s,y-.02,z+mz*s),(0,y-.05,z+(mz-.09)*s),(mw*s,y-.02,z+mz*s)],mr*s,mat('mo','#6a2a20',.6))
# ---------------- school
@S(36,22)
def book_w():
    b=[(0,0,1.2)]; t=.66
    F([box((0,-t/2,1.2),(1.9,.09,2.5),bevel=.03),box((0,t/2,1.2),(1.9,.09,2.5),bevel=.03),cone((-.93,0,1.2),.375,.375,2.5,m=None)],W,L=.025,n=45000,vox=.025,sm=2)
    pg=M('#d9d4cb',.9); 
    for i in range(9): box((-.02,-.264+i*.066,1.2),(1.82,.05,2.36),m=M('#77747c',.9) if i%2 else M('#fffaf0',.9),bevel=.005)
    for z in(.35,2.05): box((-.05,-.385,z),(1.55,.02,.05),m=M(GR),bevel=.008)
    starm((-.05,-.41,1.2),.42,M('#8f8c94'),depth=.08)
    tube([(.55,-.02,.1),(.58,-.05,-.15),(.52,-.1,-.42)],.05,M('#77747c'))
@S(0,8)
def pen_w():
    root=bpy.data.objects.new('r',None); link(root)
    body=[(.0,1.5),(.13,1.5),(.17,1.42),(.18,.2)]; 
    A=[F(lathe([(0,-1.05),(.13,-1.05),(.19,-.7),(.21,.25),(.21,.3),(0,.3)]),W,L=.018,n=16000,vox=.02,sm=2),
       F(lathe([(0,.36),(.27,.36),(.27,1.45),(.2,1.62),(0,1.66)]),W,L=.018,n=18000,vox=.02,sm=2)]
    m=Me('#b9bec9'); d=Me('#7e838f')
    A+=[lathe([(0,.27),(.285,.27),(.285,.42),(0,.42)],d),lathe([(0,-1.12),(.15,-1.12),(.15,-1.0),(0,-1.0)],d),ell((0,0,1.67),(.1,.1,.08),m=d)]
    A+=[tube([(0,-.2,1.5),(0,-.36,1.44),(0,-.36,1.1),(0,-.32,.72)],.05,m),ell((0,-.33,.7),(.08,.07,.1),m=m)]
    nib=[(-.11,-1.08),(-.15,-1.3),(0,-1.78),(.15,-1.3),(.11,-1.08)]; A+=[prism(nib,.09,m,bevel=.02),line((0,-.05,-1.32),(0,-.05,-1.74),.009,M('#2a2430')),ell((0,-.05,-1.3),.03,m=M('#2a2430'))]
    for o in A:
        if not o.parent: o.parent=root
    root.scale=(1.35,)*3; root.rotation_euler=(0,R(42),0); bpy.context.view_layer.update()
    T=root.matrix_world@Vector((0,0,-1.78)); tube([T+Vector(p) for p in[(0,0,-.03),(.3,0,-.16),(.6,0,.02),(.85,0,-.18),(1.15,0,.0),(1.4,0,-.18),(1.75,0,-.05)]],.045,M('#3a3550'))
@S(0,8)
def pencil_w():
    root=bpy.data.objects.new('r',None); link(root); 
    hx=lathe([(0,-1.0),(.27,-1.0),(.27,1.15),(0,1.15)],seg=6,smooth=False); hx.rotation_euler=(0,0,R(0))
    A=[F(hx,W,L=.012,n=16000,vox=None)]
    A[0].rotation_euler=(0,0,R(20))
    wd=lathe([(0,-1.0),(.272,-1.0),(.09,-1.5),(0,-1.5)][::-1],M('#ecc28a'),seg=36); A.append(wd)
    A.append(lathe([(0,-1.69),(.02,-1.68),(.092,-1.495),(0,-1.49)],M('#2b2733',.4)))
    g=Me('#a5aab5'); A.append(lathe([(0,1.14),(.285,1.14),(.285,1.42),(0,1.42)],g)); 
    for z in(1.2,1.28,1.36): A.append(ring((0,0,z),.285,.018,g))
    A.append(F(lathe([(0,1.42),(.26,1.42),(.26,1.7),(.18,1.8),(0,1.82)]),'#ff9fb0',L=.015,n=8000,vox=.02,sm=2))
    # painted ridges
    for k in range(6): a=R(20+60*k); A.append(line((.262*math.cos(a),.262*math.sin(a),-.98),(.262*math.cos(a),.262*math.sin(a),1.13),.012,M('#c9c5c6')))
    for o in A:
        if not o.parent: o.parent=root
    root.scale=(1.3,)*3; root.rotation_euler=(0,R(-40),0)
def rbox(loc,size,r=.2): # soft rounded box (for remesh)
    return box(loc,size,bevel=r)
@S(18,12)
def bag_w():
    for s in(-1,1): tube([(s*.45,.45,2.2),(s*1.0,.62,1.9),(s*1.12,.6,1.0),(s*.8,.45,.25)],.12,M('#b9b5b8'))
    F([rbox((0,0,1.1),(1.9,.95,2.1),.4),ell((0,0,1.75),(.95,.5,.7))],W,n=50000,sm=8)
    F([rbox((0,-.52,.72),(1.4,.45,.95),.2)],W,n=22000,sm=5)
    F([rbox((s*1.0,0,.6),(.4,.6,.8),.18) for s in(-1,1)],'#dcd8d6',n=12000,sm=4)
    g=M('#7d7a84'); tube([(-.62,-.76,.98),(0,-.80,1.0),(.62,-.76,.98)],.03,g); ell((.4,-.84,.92),(.05,.04,.11),m=Me())
    tube([(-.86,-.36,1.2),(-.8,-.46,1.75),(-.45,-.44,2.2),(0,-.40,2.33),(.45,-.44,2.2),(.8,-.46,1.75),(.86,-.36,1.2)],.03,g); ell((.86,-.42,1.12),(.05,.04,.11),m=Me())
    tube([(-.24,.05,2.38),(-.22,.05,2.68),(.22,.05,2.68),(.24,.05,2.38)],.07,g)
    starm((0,-.60,1.62),.24,g,depth=.07)
def win(x,y,z,w,h,ax='y',fr='#fffaf0',gl='#6fc4ee'):
    sz=lambda a,b,c:(a,b,c) if ax=='y' else (b,a,c); f=M(fr)
    box((x,y,z),sz(w+.12,.08,h+.12),m=f,bevel=.02); dx,dy=(0,-.03) if ax=='y' else (-.03 if ax=='-x' else .03,0)
    box((x+dx,y+dy,z),sz(w,.06,h),m=G(gl),bevel=.01); dx*=2;dy*=2
    box((x+dx,y+dy,z),sz(.04,.05,h),m=f,bevel=.01); box((x+dx,y+dy,z),sz(w,.05,.04),m=f,bevel=.01)
def gable(x,y,z,w,d,h,col,over=.18,th=.12,n=20000):  # ridge along x
    a=math.atan2(h,d/2); l=math.hypot(h,d/2)+over; O=[]
    for s in(-1,1): O.append(box((x,y+s*(l/2*math.cos(a)),z+h-l/2*math.sin(a)+th*.4),(w+2*over,l,th),(math.degrees(-s*a),0,0),bevel=.04))
    return F(O,col,L=.035,n=n,vox=None)
def tri(x,y,z,w,h,d,col,n=8000): return F(prism([(-w/2,0),(w/2,0),(0,h)],d,loc=(x,y,z)),col,L=.02,n=n,vox=None)
@S(16,14)
def school():
    wl='#ffd98a'; rf='#d9483c'
    FB((0,.1,.75),(3.4,1.1,1.5),wl,n=26000); gable(0,.1,1.5,3.4,1.1,.55,rf,n=26000)
    FB((0,-.05,1.15),(1.05,1.3,2.3),'#ffe9b8',n=20000)
    # tower roof
    F(cone((0,-.05,2.72),1.0,.05,.95,(0,0,45),seg=4,smooth=False),rf,L=.035,n=14000,vox=None)
    box((0,-.05,2.29),(1.25,1.45,.12),m=M('#fffaf0'),bevel=.03)
    cone((0,-.71,1.85),.34,.34,.08,(90,0,0),m=M('#8a5a3a'),bevel=.02); cone((0,-.75,1.85),.28,.28,.06,(90,0,0),m=M('#ffffff'),bevel=.01)
    k=M('#2a2430'); line((0,-.80,1.85),(0,-.80,2.05),.022,k); line((0,-.80,1.85),(.13,-.80,1.79),.022,k)
    for q in range(4): a=q*math.pi/2; ell((.22*math.cos(a),-.785,1.85+.22*math.sin(a)),.022,m=k,seg=8)
    # double door + steps
    box((0,-.72,.55),(.72,.08,1.0),m=M('#fffaf0'),bevel=.02)
    for s in(-1,1): box((s*.16,-.76,.53),(.29,.08,.9),m=M('#3f7fc4'),bevel=.02); ell((s*.05,-.82,.52),.035,m=M('#ffd35c'))
    box((0,-.95,.05),(1.1,.5,.12),m=M('#b9b3b8'),bevel=.02); box((0,-1.1,-.0),(1.35,.6,.08),m=M('#a29ca3'),bevel=.02)
    for x in(-1.35,-.88,.88,1.35): win(x,-.46,.95,.3,.5)
    for x in(-1.35,-.88,.88,1.35): win(x,-.46,.3,.3,.3)
    tube([(0,-.05,3.1),(0,-.05,3.5),(0,-.05,3.95)],.03,Me()); ell((0,-.05,3.97),.06,m=M('#ffd35c'))
    V=[];Fc=[]
    for i in range(13):
        for j in range(2): V.append((.03+i*.065,-.05+.07*math.sin(i*.8),3.45+j*.45))
    for i in range(12): Fc.append((2*i,2*i+2,2*i+3,2*i+1))
    o=mesh(V,Fc,M('#2f9ad8')); s=o.modifiers.new('s','SOLIDIFY'); s.thickness=.04
    for s in(-1,1): ell((s*1.55,-.62,.12),(.26,.2,.2),m=M('#58a84e',bump=.6))
@S(10,14)
def paper():
    A=2.0;B=2.7
    for i,(r,x,c) in enumerate([(11,.22,'#cfd8ea'),(4,.08,'#e6e9f2')]): box((x,.16-.06*i,B/2-.05),(A,.03,B),(0,r,0),m=M(c,.9),bevel=.01)
    f=.62; r=-4
    pts=[(-A/2,-B/2),(A/2,-B/2),(A/2,B/2-f),(A/2-f,B/2),(-A/2,B/2)]; root=link(bpy.data.objects.new('r',None)); root.location=(0,-.04,B/2); root.rotation_euler=(0,R(r),0)
    o=prism(pts,.035,M('#fffdf6',.9)); o.parent=root
    c=prism([(A/2-f,B/2),(A/2,B/2-f),(A/2-f*.95,B/2-f*.95)],.05,M('#a9c0e6',.9),loc=(0,-.05,0)); c.parent=root; c.rotation_euler=(R(3),0,0)
    for k in range(6): line((-.75,-.03,.62-k*.34),(.75 if k<5 else .2,-.03,.62-k*.34),.02,M('#8fb4e8')).parent=root
@S(0,6)
def scissors():
    st=Me('#d5dae4',.22)
    for s in(-1,1):
        root=link(bpy.data.objects.new('r',None)); root.rotation_euler=(0,R(s*20),0); root.location=(0,s*.05,0)
        b=prism([(-.17*s,-.35),(.15*s,-.3),(.17*s,.4),(.0*s+.1*s,1.35),(-.05*s,1.95),(-.15*s,1.6),(-.17*s,.3)],.08,st,bevel=.025); b.parent=root
        h=F([tube([(0,0,-.25),(-.08*s,0,-.6),(-.12*s,0,-.8)],.13),ring((-.22*s,0,-1.22),.40,.13,None,'y',1.2)],'#ff5a4a',L=.02,n=16000,vox=.025,sm=2); h.parent=root
    cone((0,-.13,0),.12,.12,.08,(90,0,0),m=M('#ffd35c'),bevel=.02)
@S(0,20)
def ruler():
    root=link(bpy.data.objects.new('r',None)); root.rotation_euler=(R(-15),R(-28),0)
    o=F(box((0,0,0),(3.9,.12,.85),bevel=.04),'#ffc928',L=.015,n=26000,vox=None); o.parent=root; k=M('#3a2a30')
    for i in range(25):
        x=-1.8+i*.15; h=.42 if i%4==0 else .3 if i%2==0 else .2; b=box((x,-.075,.40-h/2),(.035 if i%4 else .05,.03,h),m=k,bevel=.004); b.parent=root
    ell((1.68,-.065,-.2),(.09,.02,.09),m=M('#8a5a20')).parent=root
# ---------------- nature
def canopy(L,r,c0,c1,seed=0,n=40000,fur=.07):
    rnd=random.Random(seed); L=Vector(L); P=[(L,(r*.8,)*3,(0,0,0))]
    for i in range(12):
        a=rnd.uniform(0,6.28); z=rnd.uniform(-.35,.6); q=.62*r*math.sqrt(1-z*z*.8); s=rnd.uniform(.42,.52)*r; P.append((L+Vector((math.cos(a)*q,math.sin(a)*q,z*r)),(s,)*3,(0,0,0)))
    a,b=lin(c0),lin(c1); return blob(P,lambda p:mix(a,b,.5+.6*(p.z-L.z)/r+.3*noise.noise(p*2)),voxel=r*.045,smooth=3,fur=fur,count=n,furr=.007)
@S(0,8)
def tree():
    F([tube([(0,0,-.1),(-.04,0,.6),(.02,0,1.6)],.24,taper=[1.35,.9,.8]),tube([(0,0,.9),(.35,-.05,1.3),(.6,-.05,1.7)],.12),tube([(0,0,.8),(-.35,-.05,1.2),(-.6,-.05,1.6)],.11)]+[tube([(0,0,.1),(s*.3,-.1,0),(s*.5,-.15,-.08)],.12,taper=[1,.8,.4]) for s in(-1,1)],'#8a5230',L=.03,n=14000)
    canopy((0,0,2.25),1.05,'#2f8a3a','#9ddb4a',2,n=60000)
def pine(x,y,z,h,r,c='#2f8f5a',n=9000):
    cone((x,y,z+.1*h),.07*h,.06*h,.25*h,m=M('#7a4a2c')); a=lin(c); b=mix(a,lin('#b8ec8a'),.45)
    return F([lathe([(0,0),(r*(1-.27*i),0),(.02,h*.5)],loc=(x,y,z+h*(.18+.2*i)),seg=24) for i in range(3)],lambda p:mix(a,b,(p.z-z)/h),L=.05,n=n,vox=h*.03,sm=2,rad=.006)
@S(20,40)
def river():
    cx=lambda y:.62*math.sin(y*1.75+.3); w=lambda y:.52-.07*y
    ys=[-1.7+i*3.4/40 for i in range(41)]; X=1.9
    box((0,0,-.22),(3.8,3.4,.30),m=M('#a8713f',bump=.6),bevel=.06)
    box((0,0,-.02),(3.76,3.42,.16),m=G('#1f8fe8',emit=.15),bevel=.03)
    g0,g1=lin('#4aa83a'),lin('#a8dc50')
    for s in(-1,1):
        P=[(cx(y)+s*w(y),y) for y in ys]+[(s*X,1.7),(s*X,-1.7)]
        if s<0: P=P[::-1]
        F(flat(P,-.1,.26),lambda p:mix(lin('#e8c67a'),mix(g0,g1,.5+.8*noise.noise(p*2)),sstep(.03,.09,abs(p.x-cx(p.y))-w(p.y)) if p.z>.1 else (0 if abs(p.x-cx(p.y))-w(p.y)<.05 else 1)),L=.055,n=34000,vox=.035,sm=3,rad=.006,comb=(0,-.05,.2))
    wv=M('#d8f2ff')
    for i,y in enumerate([-1.45,-.95,-.45,.1,.65,1.2]):
        x=cx(y); q=.13; tube([(x-q*1.4,y,.08),(x-q*.6,y+.05,.08),(x+q*.2,y-.02,.08),(x+q*1.1,y+.05,.08)],.022,wv)
    pine(-1.35,.95,.2,1.0,.36); pine(-1.5,-.1,.2,.8,.3); pine(1.45,1.1,.2,.95,.34); pine(1.35,-.6,.2,.75,.28)
    for (x,y,r) in [(.25,-1.25,.13),(-.62,-.62,.1)]: ell((cx(y)+(-1 if x<0 else 1)*w(y),y,.22),(r*1.3,r,r),m=M('#a9a6b4'))
@S(0,10)
def mountain():
    def pk(x,y,h,r,sd):
        rp=lambda t,a:1+.10*math.sin(a*5+sd)*(1-t)+.07*math.sin(a*9+sd*2)*(1-t*.5)
        return lathe([(0,0),(r,0),(r*.60,h*.42),(r*.30,h*.74),(r*.06,h*.98),(0,h)],loc=(x,y,0),rip=rp,seg=60)
    rk0,rk1=lin('#5a5f94'),lin('#8f95c8'); sn=lin('#ffffff'); gr=lin('#58a84e')
    def paint(p):
        c=mix(rk0,rk1,.5+.9*noise.noise(p*2.2)); a=math.atan2(p.y,p.x-(.0 if p.x<1 else 1.25)); lim=(1.72 if p.x<.95 else 1.18)+.17*math.sin(p.x*13+p.y*5)
        c=mix(c,sn,sstep(lim-.03,lim+.03,p.z)); return mix(gr,c,sstep(.15,.3,p.z+.08*math.sin(p.x*7)))
    F([pk(-.15,0,2.75,1.5,1),pk(1.2,.1,1.75,1.0,2),pk(-1.3,.2,1.2,.8,3)],paint,L=.03,n=60000,vox=.035,sm=2,lighten=1.2)
@S(0,20)
def forest():
    F(lathe([(0,-.25),(1.9,-.2),(2.1,0),(1.9,.12),(0,.15)],sy=.62),'#6bb648',L=.06,n=30000,vox=.05,sm=3,comb=(0,-.05,.2))
    for i,(x,y,h,r) in enumerate([(-1.5,.55,1.9,.55),(-.55,.8,2.3,.6),(.5,.8,2.2,.6),(1.45,.55,1.9,.55),(-1.0,-.05,1.6,.5),(1.05,-.05,1.55,.5),(-.35,-.65,1.15,.4)]): pine(x,y,.05,h,r,['#1f7a4a','#2f8f5a','#3a9a4a'][i%3],n=9000)
    for (x,y,z,r,c0,c1,s) in [(.05,.25,1.0,.5,'#3f9a3a','#a8dc50',1),(-1.65,-.35,.7,.38,'#4aa83a','#b8e45a',4),(.62,-.6,.75,.38,'#4aa83a','#b8e45a',2),(1.72,-.25,.62,.33,'#3f9a3a','#a8dc50',3)]:
        cone((x,y,z*.4),.10,.08,z*.95,m=M('#8a5230')); canopy((x,y,z),r,c0,c1,s,n=9000,fur=.05)
@S(0,5)
def sun():
    for k in range(12):
        a=k*math.pi/6; r=1.25; l=.62 if k%2==0 else .42; F(cone((1.2*math.sin(a)*1.0*(1+l/2.6),.05,1.2*math.cos(a)*(1+l/2.6)),.24,.04,l+.15,(0,math.degrees(a),0),seg=20),'#ff9a1f',L=.03,n=2600,vox=.025,sm=2)
    F(ell((0,0,0),(1,.75,1)),lambda p:mix(lin('#ffb91f'),lin('#ffdf3f'),.5+p.z*.5),L=.05,n=45000,vox=.03,lighten=1.25)
    face(-.73,.1,1.15,ch='#ff7a4a')
@S(0,5)
def moon():
    P=[]; n=40
    for i in range(n+1): a=R(52+256*i/n); P.append((1.25*math.cos(a),1.25*math.sin(a)))
    e0=P[-1]; e1=P[0]; c=(.62,0); r=math.hypot(e1[0]-c[0],e1[1]-c[1]); t=math.atan2(e1[1]-c[1],e1[0]-c[0])
    for i in range(1,n): a=-t+ -(2*math.pi-2*t)*i/n; P.append((c[0]+r*math.cos(a),c[1]+r*math.sin(a)))
    puff(P,.75,lambda p:mix(lin('#f5dc8a'),lin('#fff6cf'),.5+p.z*.4),w=.36,mn=.12,L=.035,n=48000,rot=(0,-14,0),lighten=1.2)
    k=mat('dk','#4a3560',.5); x,y=-.70,-.41
    tube([(x-.24,y+.0,.28),(x-.08,y-.05,.17),(x+.12,y-.02,.24)],.028,k)
    for q in(0,1,2): xx=x-.2+q*.13; line((xx,y-.03,.23-.03*(q!=0)),(xx-.05+.02*q,y-.05,.12-.02*(q>0)),.014,k)
    tube([(x+.0,y-.02,-.27),(x+.15,y-.03,-.36),(x+.3,y+.05,-.28)],.026,k); ell((x-.12,y+.02,-.1),(.13,.04,.09),m=mat('ch','#ff9f9f',1,alpha=.6))
def star5(R1,q=.5,n=5,ph=90): return [((R1 if i%2==0 else R1*q)*math.cos(R(ph+i*180/n)),(R1 if i%2==0 else R1*q)*math.sin(R(ph+i*180/n))) for i in range(2*n)]
@S(0,5)
def star_s():
    puff(star5(1.35),.95,lambda p:mix(lin('#ffc21f'),lin('#ffe45a'),.5+p.z*.4),w=.6,mn=.18,L=.035,n=50000,vox=.03,sm=6,lighten=1.25)
    w=M('#ffe9a0',.5,emit=.35)
    for (x,z,s) in [(1.25,1.05,.26),(-1.3,.95,.18),(1.2,-1.0,.16)]: prism(star5(s,.25,4),.05,w,loc=(x,-.1,z),bevel=.01)
@S(0,8)
def flower_w():
    F([tube([(0,.1,2.0),(.05,.1,1.0),(0,.1,0)],.075),],'#5fc04a',L=.025,n=7000,vox=.025)
    leaf((.03,.05,.45),.95,.24,'#5fc04a',(0,-35,0)); leaf((.03,.05,.7),.95,.24,'#6fd05a',(0,-145,0))
    for k in range(8):
        a=k*45+10; r=.62; F(ell((r*math.cos(R(a)),-.02*(k%2),2.25+r*math.sin(R(a))),(.46,.13,.27),(0,-a,0)),W,L=.03,n=6500,vox=.03,sm=2,lighten=1.1)
    F(ell((0,-.1,2.25),(.33,.2,.33)),'#ffd21f',L=.03,n=9000,vox=.025,lighten=1.2)
def cld(c0,c1,z=0,n=60000):
    P=[(( 0,0,.55),(.75,.5,.72)),((-.65,0,.35),(.58,.45,.52)),((.68,0,.38),(.6,.45,.56)),((-1.15,0,.12),(.4,.36,.36)),((1.2,0,.14),(.42,.36,.38)),((0,-.05,.05),(1.2,.45,.33)),((.25,-.2,.35),(.5,.4,.45)),((-.35,-.2,.3),(.45,.4,.42))]
    a,b=lin(c0),lin(c1); return blob([((l[0],l[1],l[2]+z),s,(0,0,0)) for l,s in P],lambda p:mix(a,b,(p.z-z+.3)/1.2),voxel=.035,smooth=4,fur=.06,count=n)
@S(0,5)
def cloud_s(): cld('#d5e4fa','#ffffff')
def drop(x,y,z,s,m):
    return lathe([(0,-.5*s),(.2*s,-.44*s),(.33*s,-.2*s),(.27*s,.08*s),(.1*s,.4*s),(0,.62*s)],m,loc=(x,y,z),n=24,seg=32)
@S(0,5)
def rain():
    cld('#5f6880','#a3adc2',1.0,50000); m=G('#1f8ff0',emit=.2)
    for i,(x,z) in enumerate([(-.95,.25),(-.32,.38),(.32,.22),(.95,.36),(-.65,-.45),(0,-.38),(.65,-.5)]): drop(x,-.05,z,.52,m)
# ---------------- food
def apl(col,dark):
    a,b=lin(col),lin(dark)
    F(lathe([(0,-.74),(.3,-.86),(.62,-.76),(.93,-.25),(1.02,.2),(.86,.64),(.5,.84),(.2,.72),(0,.48)],n=44,rip=lambda t,q:1+.035*math.cos(q*5)*(1-t)),lambda p:mix(b,a,.45+.5*p.z+.3*noise.noise(p*2)),L=.03,n=50000,vox=.03,sm=2,lighten=1.15)
    F(tube([(0,0,.45),(.02,0,.85),(.14,0,1.2)],.055,taper=[.8,.9,1.3]),'#7a4a24',L=.015,n=3000,vox=.02,sm=1); leaf((.05,-.02,.88),.85,.22,'#4fb03a',(20,-22,0))
@S(0,14)
def apple_w(): apl('#fbf8f4','#e8e2dc')
@S(0,14)
def apple(): apl('#f0291f','#b8121a')
def loafpts(s=1): return [(x*s,z*s) for x,z in curve2([(-.62,-.6),(0,-.62),(.62,-.6),(.66,-.1),(.86,.25),(.7,.62),(0,.78),(-.7,.62),(-.86,.25),(-.66,-.1)],60)]
@S(38,20)
def bread():
    cr=lin('#c9782c'); cr2=lin('#e8a04a'); cm=lin('#ffeec8'); P=loafpts(); 
    A=np.array(loafpts(.90)); 
    def ins(x,z):
        c=False; j=len(A)-1
        for i in range(len(A)):
            if (A[i][1]>z)!=(A[j][1]>z) and x<(A[j][0]-A[i][0])*(z-A[i][1])/(A[j][1]-A[i][1])+A[i][0]: c=not c
            j=i
        return c
    F(prism(P,2.0,loc=(0,.7,.62)),lambda p:cm if p.y<-.27 and ins(p.x,p.z-.62) else mix(cr,cr2,.5+noise.noise(p*3)+ (.3 if p.z>1.2 else 0)),L=.025,n=50000,vox=.028,sm=2)
    # slice leaning in front
    o=F(prism(P,.24,loc=(0,0,0)),lambda p:cm if abs(p.y)>.08 and ins(p.x,p.z) else cr,L=.02,n=24000,vox=.024,sm=1); o.location=(.05,-.98,.56); o.rotation_euler=(R(-24),0,0)
def glass(col='#cfeaff',a=.28): return mat('gl',col,.05,coat=1,alpha=a)
def tumbler(x,y,r,h,liq,lvl,m):
    lathe([(0,.06),(r*.80,.06),(r*(.80+.16*lvl),h*lvl),(0,h*lvl)],m,loc=(x,y,0)); g=glass('#e4f3ff',.13 if m.name.startswith('m') else .28)
    lathe([(0,0),(r*.86,0),(r*1.04,h),(r*.99,h),(r*.82,.05),(0,.05)],g,loc=(x,y,0)); ring((x,y,h),r*1.02,.022,mat('rm','#eaf7ff',.05,coat=1,alpha=.8)); ring((x,y,.03),r*.86,.03,mat('rm','#bfe0f5',.05,coat=1,alpha=.8))
@S(0,12)
def milk():
    mk=M('#ffffff',.3,bump=0,coat=.5,sss=.1)
    lathe([(0,0),(.56,.0),(.62,.08),(.62,1.45),(.52,1.75),(.28,2.1),(.26,2.3),(0,2.3)],mk,loc=(-.55,.2,0))
    g=glass('#bfe2ff',.30); g=glass('#e4f3ff',.13); lathe([(0,-.03),(.60,-.03),(.67,.07),(.67,1.47),(.56,1.79),(.32,2.14),(.31,2.6),(0,2.6)],g,loc=(-.55,.2,0))
    F(lathe([(0,2.52),(.37,2.52),(.38,2.78),(.33,2.84),(0,2.85)],loc=(-.55,.2,0)),'#2f7fe0',L=.02,n=8000,vox=.025,sm=1)
    F(lathe([(.6,.55),(.685,.55),(.685,1.2),(.6,1.2)],loc=(-.55,.2,0)),'#3f9af0',L=.012,n=12000,vox=None)
    o=lathe([(0,-.5*.5),(.2*.5,-.44*.5),(.33*.5,-.2*.5),(.27*.5,.08*.5),(.1*.5,.4*.5),(0,.62*.5)],M('#ffffff'),n=24,seg=32,sy=.25); o.location=(-.55,-.5,.84)
    tumbler(.65,-.25,.48,1.25,0,.84,mk)
@S(0,14)
def water():
    m=mat('wa','#2fa4f5',.05,coat=1,alpha=.72,emit=.12); tumbler(-.25,.1,.85,2.1,0,.78,m)
    lathe([(0,0),(.80,0),(.80,.02),(0,.02)],mat('ws','#a8e0ff',.05,coat=1,alpha=.8),loc=(-.25,.1,2.1*.78+.01))
    for (x,z,r) in [(-.6,.5,.07),(-.35,.95,.09),(.05,.6,.06),(.15,1.2,.08),(-.65,1.3,.05)]: ell((x,-.68,z),(r,r*.4,r),m=mat('bu','#e8f8ff',.1,coat=1,alpha=.75))
    drop(.95,-.5,.62,1.15,G('#1f8ff0',emit=.15)); ell((.83,-.85,.55),(.05,.02,.13),(0,15,0),m=M('#ffffff',emit=.8))
@S(24,22)
def cheese():
    P=[(-1.35,-.55),(1.35,-1.0),(1.35,.95)]
    o=flat(P,0,1.15); H=[((-.5,-.85,.55),.24),((.25,-.93,.85),.2),((.75,-1.0,.40),.27),((.0,-.85,.2),.14),((1.35,-.1,.65),.3),((1.35,.55,.35),.2),((.5,-.05,1.18),.28),((1.0,.45,1.18),.2),((-.35,-.25,1.18),.17),((-.95,-.68,.85),.13)]
    bpy.context.view_layer.update()
    cs=[ell(l,s) for l,s in H]
    for c in cs: b=o.modifiers.new('b','BOOLEAN'); b.object=c; b.operation='DIFFERENCE'; b.solver='EXACT'
    def paint(p):
        for l,s in H:
            if (p-Vector(l)).length<s*1.03: return lin('#e08a12')
        return lin('#ffc91f') if not(p.z<.05) else lin('#f0a81f')
    dg=bpy.context.evaluated_depsgraph_get(); bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); q=link(bpy.data.objects.new('c',me)); q.matrix_world=o.matrix_world.copy()
    for c in cs+[o]: bpy.data.objects.remove(c)
    F(q,paint,L=.018,n=45000,vox=.028,sm=2)
@S(0,6)
def banana():
    P=[(-1.35,0,.85),(-1.15,0,.2),(-.55,0,-.42),(.3,0,-.55),(1.05,0,-.15),(1.42,0,.5)]
    y0,y1=lin('#ffc81a'),lin('#ffe23f'); br=lin('#5a3a1c'); gn=lin('#b8c43a')
    prof=lambda t:.10+.33*math.sin(math.pi*min(1,max(0,.06+.9*t)))**.55 if .07<t<.95 else .105
    def paint(p):
        t=p.x; a=mix(y0,y1,.5+.9*noise.noise(p*1.5)); e=min((p-Vector(P[0])).length,9); f=(p-Vector(P[-1])).length
        a=mix(gn,a,sstep(.25,.65,e)); a=mix(br,a,sstep(.12,.2,e)); a=mix(br,a,sstep(.10,.17,f)); return a
    blob([('path',P,prof,0),('path',[(-1.35,0,.85),(-1.38,0,1.0),(-1.36,0,1.12)],.11,.13)],paint,voxel=.026,smooth=4,fur=.025,count=45000)
@S(0,20)
def cake():
    lathe([(0,-.08),(1.15,-.08),(1.6,.02),(1.62,.07),(1.1,.02),(0,.02)],G('#8fd0f0'))
    F(lathe([(0,0),(1.2,0),(1.22,.5),(0,.5)]),'#c9803c',L=.02,n=16000,vox=.035,sm=1); F(lathe([(0,.46),(1.25,.46),(1.25,.62),(0,.62)]),'#fff6e6',L=.02,n=8000,vox=.03,sm=1); F(lathe([(0,.6),(1.2,.6),(1.2,1.1),(0,1.1)]),'#c9803c',L=.02,n=16000,vox=.035,sm=1)
    D_=[ell((1.2*math.cos(a),1.2*math.sin(a),.98-l/2),(.15,.13,.16+l/2)) for a,l in [(k*2*math.pi/18,[.12,.34,.2,.42,.15,.3][k%6]) for k in range(18)]]
    F([lathe([(0,.95),(1.24,.95),(1.28,1.05),(1.2,1.18),(0,1.2)])]+D_,'#ff86b4',L=.025,n=36000,vox=.03,sm=3,lighten=1.15)
    for k in range(8): a=k*math.pi/4+.2; F([ell((.92*math.cos(a),.92*math.sin(a),1.27),(.18,.18,.11)),ell((.92*math.cos(a),.92*math.sin(a),1.38),(.1,.1,.1))],'#fffaf0',L=.015,n=2200,vox=.02)
    F([ell((0,0,1.3),(.3,.3,.12))],'#fffaf0',L=.02,n=3000); ell((0,-.02,1.6),.27,m=G('#e0142a')); tube([(0,0,1.82),(.05,0,2.1),(.22,0,2.32)],.025,M('#5a8a2c')); ell((-.09,-.25,1.7),(.05,.02,.06),m=M('#ffffff',emit=1))
@S(0,10)
def egg():
    c=G('#2f8fd8'); lathe([(0,0),(.55,0),(.55,.08),(.2,.2),(.16,.5),(.35,.7),(.66,.95),(.72,1.35),(.64,1.35),(.55,1.0),(0,.9)],c,seg=64)
    for k in range(9): a=R(200+k*20); ell((.70*math.cos(a),.70*math.sin(a),1.13),(.07,.07,.07),m=M('#fff6d8'))
    F(lathe([(0,.72),(.35,.8),(.66,1.2),(.68,1.6),(.5,2.15),(.25,2.42),(0,2.48)],n=36),lambda p:mix(lin('#f3c795'),lin('#ffe6c6'),(p.z-1)/1.4),L=.015,n=30000,vox=.028,sm=2)
@S(0,24)
def soup():
    lathe([(0,0),(.6,0),(.62,.1),(1.1,.4),(1.4,.95),(1.46,1.08),(1.36,1.08),(1.3,.95),(1.0,.45),(0,.3)],G('#3f8fd8'),seg=80); ring((0,0,1.08),1.41,.05,G('#ffffff'),n=24)
    lathe([(0,.8),(1.27,.8),(1.29,.92),(0,.93)],G('#ff7a1f'))
    rnd=random.Random(5)
    for (x,y,c) in [(-.6,-.35,'#ffb52e'),(-.15,-.65,'#6cc23a'),(-.75,.2,'#6cc23a'),(-.2,.15,'#ffb52e'),(.25,-.35,'#6cc23a'),(-.35,.6,'#ffb52e'),(.35,.45,'#6cc23a')]:
        if c=='#ffb52e': cone((x,y,.95),.17,.17,.07,(8,5,0),m=M(c),bevel=.02)
        else: ell((x,y,.95),(.085,.085,.07),m=M(c))
    s=Me('#dfe4ee',.2); tube([(.5,-.05,.98),(1.0,-.1,1.5),(1.7,-.2,2.2)],.06,s,taper=[1,.9,1.5]); ell((.38,-.05,.93),(.26,.19,.08),(0,-25,0),m=s)
    st=mat('st','#c3d3ec',1,emit=.12,alpha=.95)
    for x,h in((-.75,.0),(-.15,.25),(.45,.05)): tube([(x,.1,1.35+h*.3),(x+.16,.1,1.65+h*.5),(x-.12,.1,1.95+h),(x+.08,.1,2.35+h)],.06,st,taper=[.4,1.2,1,.3])
@S(0,8)
def ice_cream():
    F(lathe([(0,-1.75),(.06,-1.75),(.64,.0),(.66,.08),(0,.1)]),'#e09a48',L=.012,n=22000,vox=.03,sm=1); m=M('#a8621f')
    for s in(-1,1):
        for k in range(9):
            P=[]
            for i in range(13):
                t=i/12; a=R(180+k*40)+s*t*2.6; z=-t*1.6; r=.655*(1+z/1.80)+.008; P.append((r*math.cos(a),r*math.sin(a),z+.02))
            if k*40<=360: tube(P,.014,m)
    dr=[ell((.62*math.cos(k*.785),.62*math.sin(k*.785),.1-.08*(k%2)),(.2,.18,.18)) for k in range(8)]
    F([ell((0,0,.45),(.76,.72,.66))]+dr,'#ff8fb8',L=.03,n=30000,sm=3); F([ell((0,0,1.28),(.6,.58,.56))]+[ell((.46*math.cos(k*.9),.46*math.sin(k*.9),1.0),(.17,.16,.14)) for k in range(7)],'#fff0c8',L=.03,n=24000,sm=3)
    rnd=random.Random(3)
    for i in range(16):
        a=rnd.uniform(3.3,6.1); e=rnd.uniform(.2,1.2); d=Vector((math.cos(a)*math.cos(e),math.sin(a)*math.cos(e),math.sin(e))); p=Vector((0,0,1.28))+Vector((d.x*.61,d.y*.59,d.z*.57)); ell(p,(.075,.028,.028),(0,rnd.uniform(0,180),0),m=M(['#ff4f6a','#2f9af0','#5cc23a','#ff9a1f'][i%4]),seg=10)
# ---------------- activities
@S(-20,20)
def piano_s():
    c='#5a3a86'; FB((0,.3,1.2),(2.7,.7,2.0),c,n=26000); FB((0,.3,2.24),(2.9,.85,.14),'#7a55b0',n=8000); FB((0,-.35,.86),(2.7,.95,.2),c,n=8000); FB((0,.1,.12),(2.7,.9,.22),'#7a55b0',n=6000)
    for s in(-1,1): FB((s*1.27,-.35,1.05),(.18,.95,.36),'#7a55b0',n=4000); cone((s*1.2,-.68,.42),.09,.12,.8,m=M('#7a55b0'))
    for k in range(8): box((-1.02+k*.2914,-.42,1.02),(.275,.72,.12),m=G('#fffdf5'),bevel=.02)
    for k in(0,1,3,4,5): box((-.875+k*.2914,-.25,1.12),(.15,.42,.12),m=G('#17131f'),bevel=.02)
    F([lathe([(0,-.05),(.25,-.05),(.25,.0),(0,.0)])],c,L=.01,n=100,vox=None).location=(0,.4,1)
    box((0,-.10,1.72),(.95,.05,.6),(-8,0,0),m=M('#fff6e0'),bevel=.02); starm((0,-.18,1.72),.2,M('#ffc93f'),depth=.06)
@S(24,38)
def pool():
    X,Y=1.9,1.25
    for (l,s) in [((0,-Y-.2,0),(2*X+.8,.4,.5)),((0,Y+.2,0),(2*X+.8,.4,.5)),((-X-.2,0,0),(.4,2*Y,.5)),((X+.2,0,0),(.4,2*Y,.5))]: FB(l,s,'#ffe2b0',n=12000,bevel=.05)
    nt=box((0,0,.02),(2*X,2*Y,.2),m=G('#25b4f2',emit=.25),bevel=0); 
    wv=M('#c8f2ff'); rnd=random.Random(2)
    for i in range(13): x=rnd.uniform(-1.65,1.45); y=[-.95,-.35,.35,.95][i%4]+rnd.uniform(-.12,.12); tube([(x-.16,y,.125),(x-.05,y+.05,.125),(x+.06,y-.02,.125),(x+.17,y+.04,.125)],.018,wv)
    for y in(-.42,.42):
        for i in range(19): ell((-X+.1+i*.206,y,.15),(.10,.085,.085),m=M('#ff3b3b' if i%2 else '#ffffff'),seg=14)
    s=Me('#e8edf5',.15)
    for y in(-.28,.28): tube([(X-.18,y-.0,-.05),(X-.18,y,.5),(X-.05,y,.95),(X+.2,y,.95),(X+.3,y,.6),(X+.3,y,.2)],.05,s)
    for z in(.2,.45): line((X-.18,-.28,z),(X-.18,.28,z),.045,s)
    a=ring((-1.15,-.85,.2),.27,.11,M('#ff8a1f'))
@S(0,6)
def music():
    c='#8a4fe0'
    F([ell((-.95,0,-.85),(.42,.24,.31),(0,-22,0)),ell((.35,0,-.6),(.42,.24,.31),(0,-22,0)),box((-.62,0,.15),(.14,.16,2.0)),box((.68,0,.4),(.14,.16,2.0)),prism([(-.69,.85),(.75,1.1),(.75,1.5),(-.69,1.25)],.18)],c,L=.03,n=36000,vox=.028,sm=2)
    F([ell((1.55,-.2,-1.0),(.36,.22,.27),(0,-22,0)),box((1.84,-.2,-.1),(.12,.15,1.75)),tube([(1.84,-.2,.72),(2.02,-.2,.35),(2.3,-.2,.1),(2.28,-.2,-.3)],.10,taper=[1.2,1.2,1,.3])],'#ff5a9a',L=.03,n=18000,vox=.026,sm=2)
@S(0,5)
def love():
    P=[]
    for i in range(90): t=2*math.pi*i/90; P.append((1.35*math.sin(t)**3,(13*math.cos(t)-5*math.cos(2*t)-2*math.cos(3*t)-math.cos(4*t))/11.8))
    puff(P,1.3,lambda p:mix(lin('#d8101f'),lin('#ff3040'),.5+p.z*.5),w=.8,mn=.12,L=.045,n=60000,vox=.032,sm=5)
@S(0,8)
def ball_w():
    a,b=lin(W),lin('#b3b0b4'); q=Euler((R(35),R(25),0)).to_matrix().inverted()
    def paint(p):
        v=q@p; k=(math.atan2(v.y,v.x)/(2*math.pi)*6+.3)%6; t=abs((k%2)-1); c=b if k%2<1 else a; return lin('#8b8890') if abs(v.z)>1.15 else c
    F(ell((0,0,0),1.22,seg=64),paint,L=.03,n=60000,vox=.028,sm=1)
@S(14,8)
def bike():
    t=M('#2a2733'); s=Me('#d5dae4'); fr='#f0392f'; r=.78; A=(-1.2,0,r); B=(1.25,0,r)
    for c in(A,B):
        ring(c,r,.10,t,'y',n=24); ring(c,r-.11,.03,s,'y',n=24)
        for k in range(10): a=k*math.pi/5; line(c,(c[0]+(r-.1)*math.cos(a),0,c[2]+(r-.1)*math.sin(a)),.012,s)
        cone(c,.09,.09,.24,(90,0,0),m=s)
    BB=(-.15,0,.68); ST=(-.5,0,1.72); HD=(.82,0,1.80); HB=(.88,0,1.58)
    F([line(BB,ST,.085,None),line(ST,HD,.085,None),line(BB,HB,.095,None),line(A,BB,.065,None),line(A,(-.44,0,1.5),.06,None),line((.80,0,1.92),(.93,0,1.4),.10,None),line((.93,0,1.4),B,.07,None)],fr,L=.012,n=22000,vox=.026,sm=1)
    line(ST,(-.58,0,1.98),.05,s); F([ell((-.66,0,2.06),(.34,.2,.09)),ell((-.42,0,2.05),(.25,.09,.07))],'#5a3a2a',L=.015,n=6000,vox=.025)
    line((.80,0,1.9),(.74,0,2.2),.045,s); tube([(.55,-.5,2.28),(.72,-.35,2.3),(.76,0,2.22),(.72,.35,2.3),(.55,.5,2.28)],.045,s)
    for q in(-1,1): line((.58,q*.48,2.28),(.36,q*.62,2.24),.075,M('#ffc93f'))
    cone((-.15,-.1,.68),.22,.22,.05,(90,0,0),m=Me('#ffc93f')); line((-.15,-.15,.68),(.08,-.17,.36),.04,s); box((.1,-.3,.34),(.28,.2,.07),m=t); line((-.15,.12,.68),(-.38,.15,1.0),.04,s); box((-.38,.28,1.02),(.28,.2,.07),m=t)
@S(0,6)
def guitar():
    root=link(bpy.data.objects.new('r',None)); root.rotation_euler=(0,R(28),0)
    P=curve2(mir([(0,-1.62),(.55,-1.55),(.92,-1.1),(.9,-.6),(.60,-.2),(.60,.05),(.72,.35),(.6,.72),(.28,.86),(0,.84)]),90)
    A=[F(prism(P,.42,loc=(0,.02,0),bevel=.04),'#a8541f',L=.015,n=20000,vox=.03,sm=1)]
    c=np.array(P); A.append(F(prism([(x*.93,(z+.38)*.93-.38) for x,z in P],.08,loc=(0,-.21,0)),'#ffa733',L=.012,n=26000,vox=.026,sm=1))
    dk=M('#4a2814'); A+=[cone((0,-.27,.12),.30,.30,.03,(90,0,0),m=M('#ffe2a0')),cone((0,-.285,.12),.24,.24,.03,(90,0,0),m=M('#2a140c'))]
    A+=[box((0,-.24,1.45),(.27,.16,1.75),m=dk,bevel=.03),F(prism([(-.17,2.28),(.17,2.28),(.26,2.95),(-.26,2.95)],.16,loc=(0,-.2,0),bevel=.03),'#a8541f',L=.01,n=4000,vox=None),box((0,-.29,-.85),(.62,.12,.14),m=dk,bevel=.03)]
    s=Me('#f5f0e0',.2)
    for k in range(4): x=-.09+k*.06; A.append(line((x*1.5,-.37,-.85),(x,-.335,2.35),.011,s))
    for k in range(6): A.append(box((0,-.325,.75+k*.26),(.27,.02,.025),m=s,bevel=0))
    for q in(-1,1):
        for z in(2.42,2.62,2.82): A.append(ell((q*.33,-.2,z),(.09,.06,.06),m=M('#fff0d0')))
    for o in A: o.parent=root
@S(0,22)
def drum():
    F(lathe([(0,0),(1.2,0),(1.2,1.3),(0,1.3)]),'#e8322f',L=.025,n=36000,vox=.035,sm=1); g=M('#ffc42e',.4)
    for z in(.06,1.28): lathe([(1.16,z-.11),(1.29,z-.11),(1.29,z+.11),(1.16,z+.11)],g)
    F(lathe([(0,1.28),(1.17,1.28),(1.15,1.36),(0,1.38)]),'#fff8ea',L=.012,n=12000,vox=.03,sm=1)
    n=16; P=[]
    for k in range(n): a=2*math.pi*k/n; P.append((1.25*math.cos(a),1.25*math.sin(a),1.18 if k%2 else .16))
    for k in range(n): line(P[k],P[(k+1)%n],.032,M('#fff3d0'))
    w=M('#d8954a')
    for a,b in [((-1.25,-.55,2.35),(.1,-.15,1.52)),((1.3,-.5,2.35),(.42,.1,1.52))]: line(a,b,.065,w); ell(b,.14,m=M('#fff0d0'))
# ---------------- home
@S(24,14)
def house():
    FB((0,0,.8),(2.2,1.7,1.6),'#ffe9c0',n=36000)
    # gable facing front
    F(prism([(-1.1,0),(1.1,0),(0,1.15)],1.7,loc=(0,0,1.58)),'#ffe9c0',L=.02,n=16000,vox=None)
    a=math.atan2(1.15,1.1); l=math.hypot(1.15,1.1)+.35
    F([box((s*(l/2*math.cos(a)-.0),0,2.82-l/2*math.sin(a)),(l,2.15,.16),(0,s*math.degrees(a),0),bevel=.05) for s in(-1,1)],'#e8432f',L=.04,n=32000,vox=None)
    FB((.62,.35,2.75),(.34,.34,.9),'#b8604a',n=4000); box((.62,.35,3.2),(.44,.44,.1),m=M('#fff3e0'),bevel=.02)
    box((0,-.88,.55),(.66,.08,1.12),m=M('#fffaf0'),bevel=.03); FB((0,-.92,.53),(.52,.08,1.02),'#2f8fd0',n=4000,bevel=.02,L=.015); ell((.17,-.99,.52),.05,m=M('#ffd35c'))
    for x in(-.72,.72): win(x,-.87,.95,.38,.42)
    win(0,-.87,2.02,.36,.36); win(1.12,0,.95,.5,.5,'x')
    box((0,-1.1,.02),(.9,.45,.1),m=M('#c9b8a8'),bevel=.03)
    for x in(-.85,.85): ell((x,-1.0,.14),(.32,.2,.22),m=M('#58b84e',bump=.7))
    for x in(-1.0,-.75,.75,1.0): ell((x,-1.17,.26),.06,m=M('#ff6fa0'))
@S(14,8)
def door_w():
    g=M('#8f8c94'); 
    F([box((s*.86,0,1.45),(.22,.36,2.95),bevel=.04) for s in(-1,1)]+[box((0,0,2.98),(2.1,.42,.24),bevel=.04)],'#a5a2a8',L=.015,n=16000,vox=None)
    box((0,.05,1.45),(1.5,.1,2.85),m=M('#55525c')); FB((0,-.04,1.45),(1.46,.14,2.78),W,n=36000,bevel=.03)
    for x in(-.33,.33):
        for z,h in((2.1,1.0),(.75,.95)):
            box((x,-.115,z),(.50,.03,h),m=M('#b5b2b6'),bevel=.012); FB((x,-.135,z),(.40,.04,h-.12),W,n=6000,bevel=.02,L=.015)
    ell((.60,-.22,1.36),(.10,.10,.10),m=Me('#6f6c78')); cone((.60,-.13,1.36),.12,.12,.05,(90,0,0),m=Me('#8f8c98'))
    ell((.60,-.13,1.1),(.03,.02,.045),m=M('#2a2430')); FB((0,-.25,-.06),(2.3,.8,.14),'#a5a2a8',n=5000)
@S(0,6)
def window():
    box((0,.12,1.5),(2.3,.06,2.6),m=mat('sky','#58b8f5',.6,emit=.55))
    for (x,z,s) in [(-.42,2.0,.3),(-.15,2.1,.34),(.12,2.0,.28),(.5,1.05,.2),(.7,1.1,.24)]: ell((x,.08,z),(s,.03,s*.65),m=mat('c','#ffffff',1,emit=.5))
    ell((.72,.08,2.4),(.24,.03,.24),m=mat('su','#ffd21f',1,emit=.9))
    F([box((s*1.2,0,1.5),(.2,.3,2.9),bevel=.04) for s in(-1,1)]+[box((0,0,z),(2.6,.3,.2),bevel=.04) for z in(.12,2.88)]+[box((0,0,1.5),(.11,.2,2.7),bevel=.02),box((0,0,1.5),(2.3,.2,.11),bevel=.02)],'#fff6e6',L=.012,n=20000,vox=None)
    FB((0,-.2,-.02),(3.0,.6,.16),'#c9803c',n=9000)
    line((-1.75,-.35,3.08),(1.75,-.35,3.08),.06,M('#c9803c')); [ell((s*1.8,-.35,3.08),.12,m=M('#ffc93f')) for s in(-1,1)]
    for s in(-1,1):
        V=[];Fc=[];nx,nz=50,36
        for j in range(nz+1):
            t=j/nz; w=1.0-.42*math.exp(-((t-.6)/.2)**2)
            for i in range(nx+1): u=i/nx; V.append((s*(1.62-(1.02*u)*w),-.32+.07*math.sin(u*28),3.06-2.72*t))
        for j in range(nz):
            for i in range(nx): a=j*(nx+1)+i; Fc.append((a,a+1,a+nx+2,a+nx+1))
        o=mesh(V,Fc,M('#ff6f91',.9,sheen=.8)); q=o.modifiers.new('s','SOLIDIFY'); q.thickness=.03
        line((s*1.66,-.40,1.42),(s*.98,-.42,1.42),.06,M('#ffc93f'))
    # valance none; flower pot on the sill
    cone((0,-.28,.22),.15,.2,.3,m=M('#e8743a')); 
    for (x,z,c) in [(-.15,.58,'#ffcf2e'),(.02,.7,'#ff4f5a'),(.18,.57,'#ffcf2e')]: line((0,-.28,.3),(x,-.3,z),.02,M('#4fa03a')); ell((x,-.32,z),(.1,.06,.1),m=M(c))
def room(fl,wl,wl2,h=2.3,w=3.0,d=2.4):
    y=1.2-d/2; FB((0,y,-.08),(w,d,.16),fl,n=18000); FB((0,1.26,h/2-.08),(w,.14,h+.16),wl,n=24000); FB((-w/2-.06,y+.03,h/2-.08),(.14,d+.2,h+.16),wl2,n=20000)
@S(30,24)
def kitchen():
    room('#f0c890','#bfe8d8','#a5d8c8',d=1.75); 
    # counter
    FB((-1.02,.82,.5),(.9,.7,1.0),'#fff3dc',n=8000); FB((-1.02,.8,1.03),(.95,.76,.09),'#c98048',n=4000); 
    for z in(.72,.3): box((-1.02,.45,z),(.7,.05,.34 if z<.5 else .28),m=M('#ffd98a'),bevel=.02); ell((-1.02,.41,z),(.09,.04,.03),m=Me())
    # stove
    FB((.05,.76,.5),(1.15,.82,1.0),'#f04a3a',n=14000); box((.05,.76,1.03),(1.17,.84,.07),m=M('#2f2b36'),bevel=.02)
    box((.05,.33,.42),(.82,.05,.52),m=M('#fffaf0'),bevel=.03); box((.05,.30,.42),(.64,.05,.34),m=mat('ov','#ff9a2e',.3,emit=.8,coat=1),bevel=.03); line((-.3,.26,.74),(.4,.26,.74),.03,Me())
    for k in range(4): cone((-.36+k*.27,.33,.88),.06,.06,.08,(90,0,0),m=M('#fffaf0'))
    # pan and pot
    cone((-.2,.55,1.13),.27,.33,.12,m=M('#3a3646',.4)); cone((-.2,.55,1.185),.28,.28,.03,m=M('#55505f')); ell((-.2,.53,1.2),(.2,.18,.03),m=M('#ffffff')); ell((-.18,.5,1.23),(.09,.09,.05),m=M('#ffb81f')); line((-.05,.3,1.16),(.2,-.12,1.22),.045,M('#c98048'))
    cone((.36,.9,1.25),.25,.25,.36,m=G('#2f8fd8')); cone((.36,.9,1.45),.27,.2,.06,m=G('#2f8fd8')); ell((.36,.9,1.52),.05,m=M('#ffc93f'))
    # cupboards + hood
    for x in(-1.05,1.05): 
        FB((x,.98,1.92),(.78,.4,.68),'#fff3dc',n=6000)
        for s in(-1,1): box((x+s*.18,.77,1.92),(.33,.04,.58),m=M('#ffd98a'),bevel=.02); ell((x+s*.05,.73,1.8),.03,m=Me())
    F(lathe([(0,0),(.5,0),(.5,.08),(.18,.4),(.18,.75),(0,.75)],loc=(.05,.95,1.75),seg=4,rot=(0,0,45),smooth=False),'#9aa5b8',L=.01,n=4000,vox=None)
    # fridge
    FB((1.12,.78,.72),(.68,.7,1.44),'#eaf2fa',n=8000); box((1.12,.41,.98),(.64,.03,.02),m=M('#8a94a5')); 
    for z in(1.2,.7): line((.88,.38,z-.1),(.88,.38,z+.12),.03,Me())
def bedp(c1='#4f8fe0',c2='#ffffff',wd='#b8743a',n=1.0):
    "bed along y, head at +y; width 1.5, length 2.3"
    FB((0,1.15,.68),(1.62,.14,1.35),wd,n=int(9000*n)); FB((0,-1.15,.42),(1.62,.14,.8),wd,n=int(7000*n)); box((0,0,.32),(1.5,2.2,.2),m=M(wd))
    F(rbox((0,0,.55),(1.46,2.18,.34),.12),'#fffaf2',L=.02,n=int(10000*n),vox=.04,sm=2)
    F(rbox((0,.76,.84),(1.05,.52,.28),.13),'#fffdf8',L=.025,n=int(9000*n),vox=.03,sm=6)
    F([rbox((0,-.38,.66),(1.62,1.5,.30),.13),box((-.78,-.38,.48),(.09,1.46,.5),bevel=.03),box((.78,-.38,.48),(.09,1.46,.5),bevel=.03)],c1,L=.035,n=int(26000*n),vox=.035,sm=3)
    F(rbox((0,.34,.80),(1.6,.3,.12),.05),'#ffe9a8',L=.02,n=int(6000*n),vox=.03,sm=2)
@S(30,26)
def bedroom():
    room('#e0a868','#c9b8f0','#b5a2e4'); 
    before=set(bpy.data.objects); bedp(n=.6)
    r=link(bpy.data.objects.new('r',None))
    for o in set(bpy.data.objects)-before-{r}:
        if not o.parent: o.parent=r
    r.scale=(.86,)*3; r.location=(-.55,.12,0)
    for i,(x,y,c) in enumerate([(-.5,-.85,'#ffd84f'),(-.9,-.5,'#ffd84f'),(-.2,-.4,'#ffd84f'),(-.6,-.1,'#ffd84f')]): o=starm((x,y*.86+.0,.72),.12,M(c),depth=.05); o.rotation_euler=(R(-90),0,0)
    FB((.72,.86,.32),(.58,.5,.64),'#b8743a',n=5000); box((.72,.59,.38),(.44,.04,.24),m=M('#e0a868'),bevel=.02); ell((.72,.55,.38),.035,m=M('#ffd35c'))
    cone((.72,.86,.68),.14,.11,.06,m=M('#ffd35c')); line((.72,.86,.7),(.72,.86,1.0),.035,M('#ffd35c')); lathe([(0,.0),(.29,0),(.17,.36),(0,.36)],mat('sh','#ffd37a',.8,emit=1.6,emitcol='#ffb84a'),loc=(.72,.86,.95)); light('POINT',(.72,.5,1.0),14,'#ffc070',.15)
    F(lathe([(0,0),(.52,0),(.52,.05),(0,.06)],loc=(.92,-.45,.01),sy=1.15),lambda p:lin('#ff6f91') if .3<math.hypot(p.x-.92,(p.y+.45)/1.15)<.42 else lin('#fff0e0'),L=.05,n=12000,vox=.025,sm=1,comb=(0,0,.2))
    win(.45,1.12,1.68,.75,.72,gl='#24356f'); prism(curve2([(-.02,.13),(-.13,.0),(-.02,-.13),(.10,-.09),(.0,0),(.10,.09)],30),.03,mat('mn','#ffe98a',1,emit=1),loc=(.63,1.02,1.86)); 
    prism(star5(.05),.02,mat('ms','#ffffff',1,emit=1.5),loc=(.24,1.03,1.88))
@S(28,24)
def bathroom():
    room('#8fc8e8','#d8f2fa','#c0e6f5',d=2.0)
    g=M('#9fd6ec')
    for z in(.5,1.0,1.5,2.0): line((-1.5,1.12,z),(1.5,1.12,z),.012,g); line((-1.49,-.8,z),(-1.49,1.1,z),.012,g)
    for k in range(6): line((-1.0+k*.5,1.12,0),(-1.0+k*.5,1.12,2.2),.012,g); 
    for k in range(4): line((-1.49,-.65+k*.5,0),(-1.49,-.65+k*.5,2.2),.012,g)
    # tub (superellipse lathe)
    L_=(-.25,.35,0)
    F(lathe([(0,.18),(.62,.2),(.82,.45),(.92,.95),(1.0,1.02),(.98,1.08),(.86,1.06),(.78,.9),(0,.85)],loc=L_,sx=1.12,sy=.66),'#ffffff',L=.012,n=22000,vox=.03,sm=2)
    for x in(-.75,.75):
        for y in(-.3,.3): ell((L_[0]+x*.9,L_[1]+y,.12),(.11,.11,.14),m=M('#ffc93f',.3,metal=.6))
    rnd=random.Random(3); P=[]
    for i in range(26): a=rnd.uniform(0,6.28); q=rnd.uniform(.1,.80)**.6; r=rnd.uniform(.12,.22); P.append(((L_[0]+q*math.cos(a)*.86,L_[1]+q*math.sin(a)*.47,1.05+rnd.uniform(0,.16)),(r,)*3,(0,0,0)))
    blob(P,lambda p:lin('#f4fbff'),voxel=.025,smooth=2,fur=.02,count=14000)
    for (x,y,z,r) in [(-.9,-.1,1.55,.1),(-.6,.1,1.8,.07),(.35,-.1,1.6,.08)]: ell((x,y,z),r,m=mat('bb','#aee4ff',.05,coat=1,alpha=.5))
    # duck
    y0=-.05; ell((.05,y0,1.33),(.2,.15,.14),m=M('#ffd21f')); ell((-.06,y0-.03,1.5),.12,m=M('#ffd21f')); ell((-.17,y0-.07,1.48),(.07,.05,.03),m=M('#ff8a1f')); ell((-.09,y0-.135,1.53),.022,m=M('#1a1220'))
    # tap
    s=Me('#d8dde8',.15); tube([(.78,.98,.9),(.78,.95,1.5),(.68,.85,1.66),(.52,.65,1.62),(.5,.6,1.45)],.065,s); 
    for q,c in((-.18,'#f0392f'),(.18,'#2f7fe0')): cone((.78+q,.92,1.3),.08,.08,.1,(90,0,0),m=M(c)); line((.78,.95,1.3),(.78+q,.95,1.3),.03,s)
    F(rbox((.6,-.48,.03),(1.1,.45,.07),.03),'#ff8fb0',L=.05,n=9000,vox=.03,sm=1,comb=(0,0,.2))
    line((1.0,1.0,1.75),(1.45,1.0,1.75),.025,s); FB((1.22,.98,1.45),(.36,.07,.66),'#ffb13f',n=4000)
def flw(x,y,z,s,c,cen='#ffd21f'):
    line((x,y,z),(x,y,z+s*1.5),.03,M('#3f9a3a')); 
    for k in range(6): a=k*1.047; ell((x+.24*s*math.cos(a),y,z+s*1.5+.24*s*math.sin(a)),(.17*s,.08*s,.17*s),m=M(c),seg=14)
    ell((x,y-.06*s,z+1.5*s),(.15*s,.09*s,.15*s),m=M(cen),seg=14)
@S(22,30)
def garden():
    F(box((0,0,-.12),(3.4,2.6,.26),bevel=.08),'#66b83f',L=.07,n=30000,vox=None,comb=(0,-.05,.25),rad=.006)
    w=M('#ffffff')
    for i in range(10): x=-1.6+i*.355; prism([(-.11,0),(.11,0),(.11,.85),(0,1.05),(-.11,.85)],.08,w,loc=(x,1.12,0),bevel=.015)
    for z in(.3,.7): box((0,1.18,z),(3.35,.05,.09),m=w)
    for i in range(6): y=.9-i*.36; prism([(-.11,0),(.11,0),(.11,.85),(0,1.05),(-.11,.85)],.08,w,loc=(-1.62,y,0),rot=(0,0,90),bevel=.015)
    for z in(.3,.7): box((-1.67,.0,z),(.05,2.0,.09),m=w)
    # carrot bed
    F(rbox((.35,-.62,.05),(2.2,.95,.24),.1),'#7a4a2a',L=.03,n=12000,vox=.03,sm=2)
    for i in range(4):
        x=-.45+i*.54; y=-.66+.1*(i%2); lathe([(0,-.1),(.10,-.05),(.17,.28),(.1,.36),(0,.37)],M('#ff7a14'),loc=(x,y,.1)); 
        for k in range(5): a=(k-2)*.38; tube([(x,y,.42),(x+.14*math.sin(a),y,.62),(x+.34*math.sin(a),y+(k%2)*.06,.8-.06*abs(k-2))],.045,M('#4fc03a'),taper=[.5,1.2,.6])
    for i,(x,y,c) in enumerate([(-1.05,.55,'#ff4f7a'),(-.55,.7,'#ffb81f'),(-.05,.55,'#a55fe8'),(.45,.72,'#ff4f7a'),(.95,.55,'#ffb81f'),(1.4,.7,'#a55fe8'),(-1.15,-.1,'#ffb81f'),(-1.2,-.75,'#ff4f7a')]): flw(x,y,0,.52,c,'#fff3b0' if c=='#ffb81f' else '#ffd21f')
@S(-32,20)
def stairs():
    n=5; 
    for i in range(n):
        FB((0,i*.42,(i+1)*.19),(1.9,.44,(i+1)*.38),'#d8924a',n=7000,bevel=.02,L=.012)
        box((0,i*.42-.02,(i+1)*.38+.02),(1.1,.46,.05),m=M('#e8322f')); box((0,i*.42-.24,(i+.5)*.38+.02),(1.1,.05,.40),m=M('#e8322f'))
    for i in range(n): line((.86,i*.42,(i+1)*.38),(.86,i*.42,(i+1)*.38+.85),.045,M('#fffaf0'))
    line((.86,-.1,1.17),(.86,4*.42+.1,5*.38+.93),.07,M('#a8602c')); ell((.86,-.12,1.18),.13,m=M('#ffc93f'))
    
@S(0,8)
def lamp():
    F(lathe([(0,0),(.55,0),(.55,.1),(.2,.2),(.14,.32),(.34,.62),(.38,.85),(.25,1.12),(.09,1.3),(.08,1.6),(0,1.6)],n=40),'#2fa0b8',L=.02,n=16000,vox=.026,sm=2)
    o=F(lathe([(0,1.45),(1.02,1.45),(1.0,1.55),(.58,2.6),(0,2.62)]),'#ffe04a',L=.03,n=36000,vox=.03,sm=2,lighten=1.35)
    p=o.data.materials[0].node_tree.nodes['Principled BSDF']; p.inputs['Emission Color'].default_value=(*lin('#ffcc33'),1); p.inputs['Emission Strength'].default_value=.45
    q=o.children[0].data.materials[0].node_tree.nodes['Principled BSDF']; q.inputs['Emission Color'].default_value=(*lin('#ffc040'),1); q.inputs['Emission Strength'].default_value=.3
    ell((0,0,1.42),(.3,.3,.22),m=mat('bulb','#fff6d0',1,emit=5)); light('POINT',(0,-.3,1.15),25,'#ffd080',.2)
    line((.55,-.5,1.5),(.55,-.5,.95),.018,M('#ffffff')); ell((.55,-.5,.92),.065,m=M('#ffffff'))
@S(0,6)
def key():
    root=link(bpy.data.objects.new('r',None)); root.rotation_euler=(0,R(-45),0)
    c=lambda p:mix(lin('#e8940f'),lin('#ffcf2e'),.6+.5*noise.noise(p*2))
    o=F([ring((s*.36,0,1.25+dz),.38,.15,None,'y') for s,dz in((-1,0),(1,0),(0,.55))]+[tube([(0,0,1.1),(0,0,0),(0,0,-1.75)],.15),box((.35,0,-1.5),(.6,.2,.22),bevel=.04),box((.28,0,-1.05),(.45,.2,.22),bevel=.04),ring((0,0,.72),.16,.09,None)],c,L=.02,n=45000,vox=.028,sm=2,lighten=1.2); o.parent=root
# ---------------- places
CB='#d9a05c'
def boxparts():
    X,Y,H,t=1.35,1.0,1.55,.1
    bk=[FB((0,Y-t/2,H/2),(2*X,t,H),CB,n=16000,bevel=.03),FB((-X+t/2,0,H/2),(t,2*Y-.02,H),'#c98c48',n=12000,bevel=.03),FB((0,0,.06),(2*X-.1,2*Y-.1,.1),'#a8713a',n=9000,bevel=.02)]
    fr=[FB((0,-Y+t/2,H/2),(2*X,t,H),CB,n=22000,bevel=.03),FB((X-t/2,0,H/2),(t,2*Y-.02,H),'#c98c48',n=16000,bevel=.03)]
    fr+=[box((0,-Y-.012,H*.5),(.34,.03,H-.06),m=M('#f0cc8a'),bevel=.01),box((0,-Y+t/2,H+.005),(2*X,t*1.1,.035),m=M('#f5d49a'),bevel=.01),box((X-t/2,.05,H+.004),(t*1.1,2*Y-.11,.033),m=M('#f5d49a'),bevel=.01)]
    return bk,fr
@S(18,30,name='box')
def box_(): boxparts()
@S(18,30)
def box_front():
    bk,fr=boxparts()
    for o in bk:
        o.hide_render=True
        for c in o.children: c.hide_render=True
@S(20,16)
def table():
    FB((0,0,1.62),(3.2,1.7,.18),'#d8893c',n=36000,bevel=.06); 
    for x in(-1.35,1.35):
        for y in(-.62,.62): F(cone((x,y,.78),.11,.16,1.56),'#b8682a',L=.015,n=5000,vox=None)
    for y in(-.66,.66): box((0,y,1.46),(2.6,.08,.18),m=M('#b8682a'))
    for x in(-1.38,1.38): box((x,0,1.46),(.08,1.2,.18),m=M('#b8682a'))
@S(-40,24)
def bed():
    bedp('#3f86e8',wd='#c97a35',n=1.6)
@S(-28,14)
def chair():
    c='#e8a040'; d='#c97a28'
    FB((0,0,1.1),(1.3,1.25,.16),c,n=16000,bevel=.06); F(rbox((0,-.02,1.23),(1.16,1.1,.18),.08),'#f0483a',L=.03,n=16000,vox=.03,sm=3)
    for x in(-.55,.55):
        F(cone((x,-.5,.52),.075,.1,1.05),d,L=.012,n=3500,vox=None); F(line((x,.55,0),(x*1.0,.62,2.75),.095,None),d,L=.012,n=7000,vox=None); ell((x,.62,2.78),.13,m=M('#f0483a'))
    for z,h in((2.45,.3),(1.95,.2),(1.6,.16)): FB((0,.6,z),(1.05,.1,h),c,n=5000)
    line((-.55,-.5,.45),(.55,-.5,.45),.045,M(d)); 
    for x in(-.55,.55): line((x,-.5,.35),(x,.55,.35),.045,M(d))
# ---------------- clothes
fold=lambda n,a,ph=0:(lambda t,q:1+a*math.sin(q*n+ph))
@S(0,8)
def dress_w():
    F([lathe([(0,1.35),(.44,1.35),(.42,1.6),(.52,2.0),(.50,2.3),(.36,2.45),(0,2.42)],sy=.62)]+[ell((s*.55,0,2.28),(.27,.24,.24)) for s in(-1,1)],W,n=22000,vox=.028,sm=4)
    F(lathe([(0,0),(1.42,-.02),(1.45,.06),(1.05,.65),(.68,1.15),(.45,1.42),(0,1.45)],sy=.7,seg=140,rip=lambda t,q:1+.075*math.sin(q*13)*sstep(1,.25,t)),W,n=46000,vox=.03,sm=3)
    g=M('#85828a'); ring((0,0,1.42),.46,.07,g,sy=.66)
    for s in(-1,1): ell((s*.17,-.36,1.42),(.19,.07,.12),(0,s*18,0),m=g); line((0,-.36,1.4),(s*.16,-.44,1.02),.045,g)
    ell((0,-.38,1.42),.075,m=M('#6a6770')); P=[(.31*math.cos(R(180+k*30)),-.12-.18*math.sin(R(k*30)),2.44-.22*math.sin(R(k*30))) for k in range(7)]
    ell((0,.0,2.42),(.28,.2,.06),m=M('#5f5c66')); tube(P,.05,M('#c5c2c4'))
    tube([(1.44*math.cos(a),1.0*math.sin(a),.1) for a in [R(180+k*7.5) for k in range(25)]],.03,M('#c5c2c4'))
@S(0,24)
def shoes_w():
    for (x,y,r) in [(-.45,.62,62),(.35,-.62,54)]:
        rt=link(bpy.data.objects.new('r',None)); rt.location=(x,y,0); rt.rotation_euler=(0,0,R(r))
        A=[blob([((0,-.95,.30),(.46,.50,.26),(0,0,0)),((0,-.35,.36),(.41,.62,.32),(9,0,0)),((0,.5,.36),(.42,.62,.34),(0,0,0)),((0,.72,.55),(.38,.38,.28),(0,0,0)),((0,.95,.62),(.22,.14,.26),(0,0,0))],lambda p:lin(W),voxel=.028,smooth=4,fur=.025,count=30000)]
        A.append(F(flat(curve2([(0,-1.52),(.42,-1.3),(.53,-.85),(.44,0),(.50,.7),(.32,1.12),(-.32,1.12),(-.50,.7),(-.44,0),(-.53,-.85),(-.42,-1.3)],60),-.02,.2,bevel=.04),'#96939b',L=0,n=10,vox=None))
        A.append(ell((0,.46,.745),(.27,.40,.09),(4,0,0),m=M('#45414b'))); A.append(ring((0,.46,.755),.29,.06,M('#c4c1c4'),sy=1.38))
        k=M('#6a6770')
        for q in range(3): yy=-.62+q*.2; z=.665+q*.045; A.append(tube([(-.24,yy,z-.09),(0,yy-.03,z+.02),(.24,yy,z-.09)],.04,k))
        A+=[ell((q*.17,-.16,.80),(.16,.08,.05),(0,q*12,q*20),m=k) for q in(-1,1)]+[ell((0,-.17,.81),.06,m=k)]
        for s_ in(-1,1): A.append(tube([(s_*.43,-.25,.30),(s_*.455,.05,.42),(s_*.45,.45,.34)],.035,k))
        for o in A: o.parent=rt
@S(0,18)
def hat_w():
    F(lathe([(0,.0),(1.5,-.12),(1.75,-.04),(1.72,.06),(1.45,.04),(.92,.14),(0,.2)],sy=.85,rip=lambda t,a:1+.0*a),W,n=36000,vox=.032,sm=3)
    F(lathe([(0,.1),(.92,.1),(.90,.6),(.78,1.05),(.45,1.28),(0,1.3)],n=30,sy=.88),W,n=30000,vox=.032,sm=3)
    F(lathe([(.8,.15),(.965,.15),(.955,.46),(.8,.46)],sy=.89),'#7d7a84',L=.015,n=12000,vox=None)
    g=M('#6a6770'); [ell((.62+s*.22,-.70+.05*s,.34),(.24,.08,.16),(0,s*20,15),m=g) for s in(-1,1)]; ell((.62,-.76,.32),.09,m=M('#8f8c94'))
@S(0,5)
def tshirt_w():
    P=mir([(0,.86),(.2,.90),(.36,1.08),(.72,1.0),(1.42,.42),(1.08,.02),(.74,.28),(.76,-1.12),(0,-1.15)])
    puff(P,.62,W,w=.35,mn=.3,n=60000)
    ell((0,.03,1.0),(.3,.14,.13),m=M('#5a5762')); tube([(-.36,-.05,1.09),(-.25,-.2,.93),(0,-.27,.84),(.25,-.2,.93),(.36,-.05,1.09)],.055,M('#c0bdc0')); 
    for s in(-1,1): tube([(s*1.38,-.16,.47),(s*1.24,-.24,.26),(s*1.08,-.16,.09)],.025,M('#b5b2b6')); tube([(s*.70,-.15,.92),(s*.74,-.26,.6),(s*.73,-.2,.3)],.016,M('#b5b2b6'))
    tube([(-.7,-.2,-.98),(0,-.32,-1.0),(.7,-.2,-.98)],.018,M('#b5b2b6'))
    
@S(0,5)
def coat_w():
    for s in(-1,1): blob([('path',[(s*.58,.02,.88),(s*.92,0,.35),(s*1.08,-.05,-.35)],.25,.215)],lambda p:lin(W),voxel=.03,smooth=4,fur=.035,count=14000); F(lathe([(0,-.12),(.25,-.12),(.25,.12),(0,.12)],loc=(s*1.09,-.06,-.42),rot=(0,-s*12,0)),'#a5a2a8',L=.02,n=4000,vox=.025,sm=1)
    P=mir([(0,1.08),(.34,1.1),(.66,.98),(.68,.2),(.74,-.4),(.98,-1.55),(0,-1.6)]); puff(P,.75,W,w=.4,mn=.35,n=50000)
    k=M('#5f5c66'); line((0,-.385,.45),(0,-.40,-1.5),.022,k)
    for z in(.32,-.1,-.52,-.94): 
        for x in(.17,): cone((x,-.41,z),.09,.09,.06,(90,0,0),m=M('#55525c'),bevel=.02)
    for s in(-1,1):
        F(prism([(s*.02,.42),(s*.1,1.12),(s*.40,1.18),(s*.56,.88),(s*.36,.66)][::s],.12,loc=(0,-.36,0),bevel=.04),'#a5a2a8',L=.025,n=8000,vox=.025,sm=2)
        FB((s*.46,-.36,-.62),(.38,.1,.16),'#a5a2a8',n=3000,bevel=.03,rot=(0,s*6,0))
    ell((0,-.1,1.12),(.3,.22,.1),m=M('#4a4650'))
def sockpts(): return curve2([(-.32,1.45),(.32,1.45),(.32,.6),(.33,.0),(.42,-.32),(.98,-.52),(1.12,-.82),(.9,-1.05),(.3,-1.06),(-.2,-1.0),(-.36,-.65),(-.33,0),(-.32,.7)],90)
@S(0,5)
def socks_w():
    a,b=lin(W),lin('#8f8c96')
    def paint(p,x0=0):
        z=p.z; x=p.x-x0
        if z>1.18: return lin('#b9b6ba')
        if .55<z<.72 or .85<z<1.02: return b
        if x>.72: return b
        if math.hypot(x+.33,z+.95)<.42: return b
        return a
    for x0,y,r in((-.75,.25,0),(.45,-.2,0)): puff(sockpts(),.62,lambda p,x0=x0:paint(p,x0),w=.28,mn=.2,loc=(x0,y,0),n=30000,vox=.026,sm=3)
@S(0,5)
def pants_w():
    P=mir([(0,1.35),(.66,1.35),(.78,.6),(.84,-1.5),(.2,-1.5),(.07,.25),(0,.32)]); puff(P,.68,W,w=.3,mn=.35,n=60000)
    F([box((0,0,1.33),(1.36,.46,.24),bevel=.08)],'#a5a2a8',L=.02,n=9000,vox=.025,sm=2); g=M('#8f8c94'); k=M('#5f5c66')
    tube([(0,-.34,1.2),(.02,-.36,.8),(-.02,-.3,.42)],.02,g); cone((0,-.27,1.33),.08,.08,.06,(90,0,0),m=k)
    for s in(-1,1): tube([(s*.36,-.3,1.18),(s*.44,-.36,.92),(s*.70,-.24,.82)],.024,g); FB((s*.52,-.0,-1.45),(.70,.66,.2),'#b9b6ba',n=4000,bevel=.08)
@S(0,12)
def skirt_w():
    F(lathe([(0,0),(1.5,-.02),(1.52,.08),(1.15,.75),(.75,1.4),(.58,1.62),(0,1.65)],sy=.7,seg=160,rip=lambda t,q:1+.085*math.sin(q*14)*sstep(1,.2,t)),W,n=60000,vox=.03,sm=2)
    F(lathe([(0,1.55),(.62,1.55),(.61,1.85),(0,1.86)],sy=.72),'#8f8c94',L=.02,n=10000,vox=.028,sm=1); ell((0,0,1.87),(.52,.36,.03),m=M('#4a4650')); cone((.0,-.45,1.7),.09,.09,.06,(90,0,0),m=M('#4a4650'))
    tube([(1.52*math.cos(a)*(1+.085*math.sin(a*14)),1.06*math.sin(a)*(1+.085*math.sin(a*14)),.17) for a in [R(180+k*3) for k in range(61)]],.035,M('#a5a2a8'))
@S(0,32)
def scarf_w():
    a,b=lin(W),lin('#8f8c96'); 
    F([ring((0,0,1.5),.78,.27,None,sy=.62),ring((0,.02,1.74),.68,.22,None,sy=.62)],a and (lambda p:b if int((math.atan2(p.y,p.x)+3.3)/.35)%4==0 else a),n=36000,vox=.03,sm=3)
    st=lambda p:b if (-.75<p.z<-.55 or -.35<p.z<-.15) else a
    for x0,x1,z1,y in((.28,.52,-.9,-.62),(-.12,-.38,-.55,-.5)):
        q=[(x0-.26,1.6),(x0+.26,1.6),(x1+.36,z1),(x1-.36,z1)]; F(prism(q,.2,loc=(0,y,0),bevel=.05),(lambda p,z1=z1:b if (z1+.2<p.z<z1+.4 or z1+.6<p.z<z1+.8) else a),n=18000,vox=.028,sm=3)
        for k in range(7): xx=x1-.31+k*.103; tube([(xx,y,z1+.04),(xx+.02,y-.02,z1-.18),(xx+.01*(k-3),y,z1-.42)],.038,M('#c9c6c8' if k%2 else '#e8e4e0'))
    F([ell((.12,-.60,1.42),(.34,.22,.30))],a,n=9000,vox=.028)
@S(0,14)
def boots_w():
    P=curve2([(-.40,1.6),(.40,1.6),(.38,.6),(.40,-.1),(.55,-.35),(1.05,-.5),(1.22,-.75),(1.18,-.98),(.4,-1.0),(-.38,-1.0),(-.44,-.6),(-.40,.2)],90)
    for x0,y in((-.85,.45),(.35,-.35)):
        m=mat('rub',W,.18,coat=.9)
        o=puff(P,.86,W,w=.40,mn=.12,loc=(x0,y,0),L=0,n=10,vox=.028,sm=4); o.data.materials.clear(); o.data.materials.append(m)
        s=F(flat(curve2([(-.42,-.28),(.3,-.33),(1.0,-.36),(1.26,0),(1.0,.36),(.3,.33),(-.42,.28),(-.52,0)],60),-1.12,-.92,bevel=.03),'#6a6770',L=0,n=10,vox=None); s.location=(x0,y,0)
        lathe([(0,1.2),(.42,1.2),(.485,1.24),(.485,1.68),(.40,1.70),(.38,1.6),(0,1.55)],mat('rb','#8f8c96',.25,coat=.8),loc=(x0,y,0),sy=1.0); cone((x0,y,1.66),.385,.385,.02,m=M('#35323c'))
        for z in(-.2,): tube([(x0-.42,y-.2,.0),(x0,y-.42,-.02),(x0+.40,y-.2,.02)],.035,mat('rb','#8f8c96',.25,coat=.8))
# ---------------- frame + light
def setup(az,el,lens,white,boost=1,res=1):
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); C=[]
    for o in bpy.context.scene.objects:
        if o.type in('MESH','CURVE'):
            e=o.evaluated_get(dg); me=e.to_mesh(); n=len(me.vertices); c=np.empty(n*3,np.float32); me.vertices.foreach_get('co',c); mw=np.array(o.matrix_world); C.append((np.c_[c.reshape(-1,3),np.ones(n)]@mw.T)[:,:3]); e.to_mesh_clear()
    C=np.concatenate(C); lo,hi=C.min(0),C.max(0); ctr=Vector(((lo+hi)/2).tolist()); k=float(np.linalg.norm(hi-lo))/3.6
    a,e=R(az),R(el); d=Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e))); dist=9*k; tgt=ctr.copy(); q=(-d).to_track_quat('-Z','Y'); X,Y=q@Vector((1,0,0)),q@Vector((0,1,0)); half=18/lens*.93
    for it in range(12):
        p=C-np.array(tgt+d*dist); z=-(p@np.array(d)); u=(p@np.array(X))/z; v=(p@np.array(Y))/z
        m=max(u.max()-u.min(),v.max()-v.min())/2; tgt+=X*float((u.max()+u.min())/2*dist)+Y*float((v.max()+v.min())/2*dist); dist*=m/half
    cam(tgt+d*dist,tgt,lens=lens)
    rz=Matrix.Rotation(a,3,'Z'); w=white
    if VT: vs=bpy.context.scene.view_settings; vs.look='None'; vs.view_transform=VT; vs.exposure=EXP-(.12 if w else 0)
    if w: world('#c4c8d4',.62)
    else: world('#9aa8d4',.6)
    for loc,en,col,sz in [((-3.5,-5,4.2),560,'#fff2e2' if w else '#ffe8c8',3),((4.5,-3,1.8),190,'#eef0ff' if w else '#c6d2ff',3),((2.5,4,3.6),420 if w else 520,'#fff0dc' if w else '#ffcf94',2),((-3.5,3.5,2.2),260,'#e2efff' if w else '#a8dcff',2)]:
        light('AREA',ctr+rz@(Vector(loc)*k),en*k*k*boost,col,sz*k,ctr)
if __name__=='__main__':
    px,spp,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]; names=sys.argv[4:]
    if names==['all']: names=list(D)
    for n in names:
        try:
            t=time.time(); random.seed(1); s=reset(px,px,spp); _M.clear(); f,az,el,lens,k=D[n]; f(); setup(az,el,lens,n.endswith('_w'),k); t1=time.time(); render(f'{out}/{n}.png'); print('OK',n,round(t1-t,1),round(time.time()-t1,1),flush=True)
        except Exception:
            import traceback; print('FAIL',n); traceback.print_exc()
