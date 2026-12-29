from lib import *
def grass(o,L,count,cols,rad=.012,seed=2):
    felt(o,L,count,rad,seed,comb=(0,-.05,.25),lighten=1.0)
def terrain(f,x0,x1,y0,y1,n,paint,fur=.12,count=90000,rad=.016,name='ter'):
    nx=n; ny=int(n*(y1-y0)/(x1-x0)); V=[];F=[]
    for j in range(ny+1):
        for i in range(nx+1):
            x=x0+(x1-x0)*i/nx; y=y0+(y1-y0)*j/ny; V.append((x,y,f(x,y)))
    for j in range(ny):
        for i in range(nx): a=j*(nx+1)+i; F.append((a,a+1,a+nx+2,a+nx+1))
    me=bpy.data.meshes.new(name); me.from_pydata(V,[],F); me.update()
    for p in me.polygons: p.use_smooth=True
    ca=me.color_attributes.new('Col','FLOAT_COLOR','POINT')
    for i,v in enumerate(me.vertices):
        c=paint(v.co); k=1+.22*noise.noise(v.co*1.3)+.1*noise.noise(v.co*6); ca.data[i].color=(c[0]*k,c[1]*k,c[2]*k,1)
    o=link(bpy.data.objects.new(name,me)); me.materials.append(mat('g',attr=True,rough=1,sheen=.2))
    if fur: felt(o,fur,count,rad,3,comb=(.1,-.1,.35),lighten=1.1)
    return o
def sky(top,mid,bot,stars=0,strength=1,h0=.0,h1=.5):
    nt=bpy.context.scene.world.node_tree; nt.nodes.clear(); N=nt.nodes.new; L=nt.links.new
    tc=N('ShaderNodeTexCoord'); sp=N('ShaderNodeSeparateXYZ'); L(tc.outputs['Generated'],sp.inputs[0])
    mr=N('ShaderNodeMapRange'); mr.inputs[1].default_value=h0; mr.inputs[2].default_value=h1; L(sp.outputs[2],mr.inputs[0])
    cr=N('ShaderNodeValToRGB'); e=cr.color_ramp; e.elements[0].color=(*lin(bot),1); e.elements[1].color=(*lin(top),1); m=e.elements.new(.45); m.color=(*lin(mid),1); L(mr.outputs[0],cr.inputs[0])
    bg=N('ShaderNodeBackground'); bg.inputs[1].default_value=strength; L(cr.outputs[0],bg.inputs[0]); o=N('ShaderNodeOutputWorld'); L(bg.outputs[0],o.inputs[0])
def stars(n,y,x0,x1,z0,z1,seed=1):
    rnd=random.Random(seed); m=mat('st','#fff3cf',1,emit=6)
    for i in range(n): ell((rnd.uniform(x0,x1),y,rnd.uniform(z0,z1)),rnd.choice([.03,.04,.05,.08])*y/30,m=m,seg=8)
def moon(loc,r):
    ell(loc,r,m=mat('moon','#ffe9b8',1,emit=1.5,emitcol='#ffdf9c'),seg=64); 
    m=bpy.data.materials.new('halo'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); N=nt.nodes.new; L=nt.links.new
    tc=N('ShaderNodeTexCoord'); ln=N('ShaderNodeVectorMath'); ln.operation='LENGTH'; L(tc.outputs['Object'],ln.inputs[0])
    mr=N('ShaderNodeMapRange'); mr.inputs[1].default_value=.25; mr.inputs[2].default_value=1; mr.inputs[3].default_value=1; mr.inputs[4].default_value=0; L(ln.outputs['Value'],mr.inputs[0])
    pw=N('ShaderNodeMath'); pw.operation='POWER'; pw.inputs[1].default_value=2.6; L(mr.outputs[0],pw.inputs[0]); mu=N('ShaderNodeMath'); mu.operation='MULTIPLY'; mu.inputs[1].default_value=.55; L(pw.outputs[0],mu.inputs[0])
    em=N('ShaderNodeEmission'); em.inputs[0].default_value=(*lin('#ffd9a0'),1); L(mu.outputs[0],em.inputs[1]); ad=N('ShaderNodeAddShader'); L(N('ShaderNodeBsdfTransparent').outputs[0],ad.inputs[0]); L(em.outputs[0],ad.inputs[1]); L(ad.outputs[0],N('ShaderNodeOutputMaterial').inputs[0])
    me=bpy.data.meshes.new('d'); me.from_pydata([(-1,0,-1),(1,0,-1),(1,0,1),(-1,0,1)],[],[(0,1,2,3)]); o=link(bpy.data.objects.new('halo',me)); o.location=(loc[0],loc[1]+r+.5,loc[2]); o.scale=(r*3.8,)*3; me.materials.append(m)
def cloud(loc,s,col='#fff3ea',seed=0,emit=.15):
    rnd=random.Random(seed); m=mat('cl',col,1,sheen=.6,sss=.3,emit=emit,bump=.5,bscale=5)
    for i in range(9): k=i/8-.5; ell((loc[0]+k*3.4*s,loc[1]+rnd.uniform(-.3,.3)*s,loc[2]+rnd.uniform(0,.35)*s),(.75*s*(1-abs(k)*.9),.5*s,.55*s*(1.05-abs(k)*1.2)),m=m,seg=24)
def tree(loc,h,r,cols,seed=0,trunk='#6b4a3a',lanterns=0,fur=.16,count=60000,emit=14):
    rnd=random.Random(seed); L=Vector(loc); lean=rnd.uniform(-.25,.25)
    tm=mat('tr',trunk,.95,bump=1,bscale=14); top=L+Vector((lean,0,h))
    tube([L+Vector((0,0,-.3)),L+Vector((lean*.1-.1,0,h*.35)),L+Vector((lean*.8,0,h*.7)),top],r*.20,tm,taper=[1.6,1,.8,.6])
    for s in(-1,1): tube([L+Vector((lean*.5,0,h*.55)),L+Vector((s*r*.5,-.1,h*.78)),L+Vector((s*r*.8,-.1,h*.95))],r*.09,tm,taper=[1,.8,.5])
    parts=[]
    for i in range(12):
        a=rnd.uniform(0,6.28); q=rnd.uniform(.2,.85)*r; s=rnd.uniform(.42,.62)*r
        parts.append((top+Vector((math.cos(a)*q,math.sin(a)*q*.7,rnd.uniform(-.25,.75)*r)),(s,s,s*.85),(0,0,0)))
    c0,c1=lin(cols[0]),lin(cols[1])
    blob(parts,lambda p:mix(c0,c1,.5+.5*(p.z-top.z)/r+.5*noise.noise(p*1.4)),voxel=r*.05,smooth=3,fur=fur,count=count,furr=.012,name='leaf')
    for i in range(lanterns):
        a=(i+.5)/lanterns*2-1; x=a*r*1.02; z=top.z-.25*r-rnd.uniform(.1,.7); y=top.y-r*.75
        lantern((top.x+x,y,z),.17,rnd.choice(['#ffb347','#ffd36b','#ff8f6b']),rope=top.z-z,e=emit)
def lantern(loc,s,col,rope=0,e=14,light_=True):
    x,y,z=loc; ell(loc,(s,s,s*1.15),m=mat('lan',col,.6,emit=3.6,emitcol=col)); d=mat('lcap','#7a4a35',.7)
    cone((x,y,z+s*1.15),s*.5,s*.4,s*.25,m=d); cone((x,y,z-s*1.15),s*.4,s*.45,s*.2,m=d)
    for k in range(6): a=k*1.047; tube([(x+s*.35*math.cos(a),y+s*.35*math.sin(a),z+s*1.08),(x+s*1.02*math.cos(a),y+s*1.02*math.sin(a),z),(x+s*.35*math.cos(a),y+s*.35*math.sin(a),z-s*1.08)],s*.035,d)
    if rope: tube([(x,y,z+s*1.2),(x+.02,y,z+rope*.5),(x,y,z+rope)],.012,d)
    if light_: light('POINT',(x,y-s*1.8,z),e,'#ffb257',.25)
def mushroom(loc,s,col='#e8604f',glow=0,seed=0):
    x,y,z=loc; tube([(x,y,z-.1*s),(x+.05*s,y,z+.35*s),(x,y,z+.7*s)],.16*s,mat('ms','#ffeeda',.8,sss=.3,emit=glow*.3,emitcol='#ffd9a0'),taper=[1.2,.9,.8])
    ell((x,y,z+.7*s),(.52*s,.52*s,.36*s),(rnd_(seed),0,0),m=mat('mc',col,.55,coat=.3,emit=glow,emitcol=col)); rnd=random.Random(seed)
    for i in range(8): a=i*.8+rnd.random(); t=rnd.uniform(.25,.9); ell((x+.5*s*math.cos(a)*math.sin(t*1.5),y+.5*s*math.sin(a)*math.sin(t*1.5),z+.7*s+.345*s*math.cos(t*1.5)),(.07*s,.07*s,.04*s),m=mat('sp','#fff6e6',.8),seg=12)
    if glow: light('POINT',(x,y-.5*s,z+.4*s),8*s*s,'#ffb980',.2)
def rnd_(s): return (s*37%13)-6
def flower(loc,s,col,cen='#ffd35c'):
    x,y,z=loc; tube([(x,y,z-.1),(x+.03,y,z+s*.7),(x,y,z+s*1.3)],.025*s+.006,mat('stm','#3f8a55',.9)); m=mat('pet',col,.8,sheen=.5,sss=.2)
    for k in range(6): a=k*1.047; ell((x+.26*s*math.cos(a),y-.02,z+s*1.3+.26*s*math.sin(a)),(.19*s,.06*s,.15*s),(0,-math.degrees(a),0),m=m,seg=14)
    ell((x,y-.05*s,z+s*1.3),(.14*s,.08*s,.14*s),m=mat('cen',cen,.8),seg=14)
def scatter(f,n,xr,yr,seed,cols,s=(.16,.3),avoid=None):
    rnd=random.Random(seed)
    for i in range(n):
        x,y=rnd.uniform(*xr),rnd.uniform(*yr)
        if avoid and avoid(x,y): continue
        flower((x,y,f(x,y)),rnd.uniform(*s),rnd.choice(cols))
def curtain(x0,x1,y,z0,z1,col,folds=6,side=1,tie=.45):
    V=[];F=[];nx,nz=90,40
    for j in range(nz+1):
        t=j/nz; z=z1+(z0-z1)*t; w=1-.42*math.exp(-((t-.62)/.20)**2)*(1 if tie else 0)
        for i in range(nx+1):
            u=i/nx; x=x0+(x1-x0)*u*w; V.append((x,y+.16*math.sin(u*folds*6.283)*(.6+.6*t)+.03*math.sin(u*31+t*5),z))
    for j in range(nz):
        for i in range(nx): a=j*(nx+1)+i; F.append((a,a+1,a+nx+2,a+nx+1))
    me=bpy.data.meshes.new('cur'); me.from_pydata(V,[],F); me.update()
    for p in me.polygons: p.use_smooth=True
    me.materials.append(mat('velvet',col,.75,sheen=1,bump=.12,bscale=80)); o=link(bpy.data.objects.new('cur',me))
    zt=z1+(z0-z1)*.62; xe=x0+(x1-x0)*.60; g=mat('gold','#f2b84b',.3,metal=.8)
    tube([(x0,y-.1,zt+.12),((x0+xe)/2,y-.32,zt-.05),(xe,y-.22,zt+.02)],.07,g); ell((xe*.98+x0*.02,y-.3,zt-.1),(.11,.11,.15),m=g)
    return o
def leaves(pts,n,seed=0,cols=('#4f9a62','#2f7a5c','#8fbf5f'),s=.17):
    S=bez(pts,n); rnd=random.Random(seed); ms=[mat('lf%d'%i,c,.8,sheen=.4) for i,c in enumerate(cols)]
    tube(pts,.05,mat('vine','#5c4a34',.9))
    for q in S:
        for k in range(3): ell(q+Vector((rnd.uniform(-.13,.13),rnd.uniform(-.16,.02),rnd.uniform(-.13,.13))),(s*rnd.uniform(.7,1.1),s*.22,s*.5),(rnd.uniform(-30,30),rnd.uniform(0,360),rnd.uniform(-40,40)),m=rnd.choice(ms),seg=12)

def theatre_small(loc,s):
    L=Vector(loc); w=mat('wood','#a8683f',.75,bump=.5,bscale=9)
    P=lambda x,y,z:L+Vector((x,y,z))*s
    box(P(0,0,.12),(2.6*s,1.5*s,.3*s),m=w); 
    for x in(-1.15,1.15): cone(P(x,-.5,1.05),.10*s,.09*s,1.8*s,m=w)
    V=curtain(L.x-1.15*s,L.x-.15*s,L.y-.35*s,L.z+.27*s,L.z+1.9*s,'#d8495a',4); curtain(L.x+1.15*s,L.x+.15*s,L.y-.35*s,L.z+.27*s,L.z+1.9*s,'#d8495a',4)
    box(P(0,.6,1.0),(2.4*s,.05*s,1.8*s),m=mat('bk','#2d4a78',.9))
    ro=mat('roof','#3f9a93',.8,sheen=.4,bump=.6,bscale=12)
    cone(P(0,-.1,2.35),1.75*s,.06*s,1.15*s,(0,0,45),m=ro,seg=8,bevel=.05*s); ell(P(0,-.1,3.0),.14*s,m=mat('gb','#ffcf62',.25,metal=.8,emit=.6))
    for k in range(7): a=-1.2+k*.4; lantern(P(a,-.95-.2*(1-abs(a)/1.3),1.75-.13*(1-abs(a)/1.3)),.075*s,['#ffd36b','#ff9f5a','#ffb347'][k%3],e=5,light_=k%2==0)
    light('POINT',P(0,-.4,1.2),60*s,'#ffc27a',.4)

def home(por):
    s=bpy.context.scene; sky('#17296a','#7a55b8','#ff9f8a',h0=-.02,h1=.52,strength=.85)
    f=lambda x,y: .35*math.sin(x*.35+1)*math.cos(y*.22)+.035*max(0,y-2)**1.35+.05*noise.noise(Vector((x,y,0)))
    pw=lambda y:.55+.05*y; px=lambda y: .3+1.5*math.sin(y*.24+.2)-.2*y*.3
    def paint(p):
        c=mix(lin('#3f8f63'),lin('#2f6f78'),(p.y-2)/22); d=abs(p.x-px(p.y)); 
        return mix(lin('#e8c391'),c,sstep(pw(p.y)*.7,pw(p.y),d+.12*noise.noise(p*3)))
    terrain(f,-14,14,-4,26,170,paint,fur=.17,count=230000,rad=.02)
    for (x,y,r,c) in [(-13,34,9,'#4f5f96'),(4,40,11,'#5a5a9a'),(17,33,9,'#46588e')]: ell((x,y,-2),(r,5,r*.75),m=mat('hill',c,1,sheen=.6,bump=.5,bscale=8))
    stars(70,48,-34,34,13,34); moon((-8.5,46,18.5) if not por else (-6,46,23),2.3)
    cloud((8,38,17),1.7,'#e7b8d8',1); cloud((-15,40,13),1.5,'#f0b9b0',2); cloud((3,42,25),1.3,'#a99fdc',3)
    theatre_small((-2.6,13,f(-2.6,13)-.05),1.35)
    tx=5.4 if not por else 3.9
    tree((tx,7.5,f(tx,7.5)),4.2,2.1,('#2f7f6b','#7fc48a'),3,lanterns=5,emit=26); tree((-7.6,9,f(-7.6,9)),4.4,2.0,('#7a4a92','#e58ab8'),5,lanterns=3,emit=22)
    tree((8.8,14,f(8.8,14)),4,1.9,('#b5527c','#ffb0a0'),8,count=40000); tree((-11,16,f(-11,16)),4,2,('#2f6f80','#6fb9b0'),9,count=40000); tree((2.6,20,f(2.6,20)),3,1.6,('#7a4a92','#d98ac8'),10,count=40000)
    for i,(x,y,q,c) in enumerate([(-3.6,1.6,.8,'#e8604f'),(-4.3,2.2,.55,'#f2915a'),(4.1,1.2,.75,'#a765d6'),(4.8,1.9,.5,'#e8604f'),(-1.2,8.5,.6,'#f2915a')]): mushroom((x,y,f(x,y)),q,c,glow=.35,seed=i)
    scatter(f,75,(-7,7),(-1,10),4,['#ff9fc0','#fff0c4','#a9b8ff','#ffb86b','#ffffff'],avoid=lambda x,y:abs(x-px(y))<pw(y)+.25)
    light('SUN',(6,-10,9),1.5,'#ffd0a0',.2,(0,8,0)); light('AREA',(-6,-6,8),500,'#8fb0ff',8,(0,6,0)); light('AREA',(0,24,9),1500,'#ff9f7a',10,(0,10,1))
    if por: cam((0,-9.2,3.1),(0,8,4.3),lens=30)
    else: cam((0,-9.2,2.7),(0,8,3.1),lens=32)

def stage(por):
    sky('#141c4a','#3b3f86','#a56aa8',h0=-.05,h1=.6,strength=.7)
    stars(60,40,-26,26,5,32,3); moon((4.5,38,15) if not por else (3,38,19),2.0); cloud((-7,36,13),1.6,'#8f86cc',4); cloud((9,36,9),1.4,'#b48ac4',5)
    for (x,y,r,c) in [(-10,28,7,'#35457f'),(8,30,8,'#3d4687')]: ell((x,y,-1.5),(r*1.7,4,r*.42),m=mat('hill',c,1,sheen=.6,emit=.12))
    for i,(x,y,c) in enumerate([(-4.6,12,('#1f5a6b','#4f9a92')),(4.9,12,('#5a3a86','#b878c0')),(-1.4,17,('#5a3a86','#c07ab0')),(2.2,18,('#1f5a6b','#4f9a92'))]): tree((x,y,-1.6),4.4,1.7,c,20+i,count=40000); light('POINT',(x*.8,y-4,3.2),160,'#ffb98a' if i%2 else '#9fc0ff',1)
    box((0,7.2,-1.2),(40,3,.6),m=mat('bush','#24406a',1,sheen=.5)); blob([((-9+i*1.5,7,-.35+.25*math.sin(i*2.1)),(1.1,.7,.62+.2*math.sin(i*1.7))) for i in range(13)],lambda p:mix(lin('#1f5560'),lin('#4a9a86'),p.z+.3),voxel=.07,smooth=3,fur=.13,count=50000,furr=.012)
    # planks
    rnd=random.Random(2)
    H=4.55 if not por else 7.6; W=4.7 if not por else 3.1
    for i in range(24 if not por else 18):
        x=(-7.2 if not por else -5.3)+i*.62; c=mix(lin('#b87445'),lin('#8f5432'),rnd.random()); m=mat('pl','#b87445',.75,bump=.35,bscale=7,coat=0); m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(*c,1)
        box((x,1.0,-.1),(.60,9.5,.2),m=m,bevel=.03)
    box((0,-3.7,-1.5),(16,.3,3.0),m=mat('lip','#7a4329',.6,bump=.5,bscale=8))
    curtain(-W-1.0,-W+1.75,-.2,.0,H,'#c93a4e',7); curtain(W+1.0,W-1.75,-.2,.0,H,'#c93a4e',7)
    # swag
    V=[];F=[];nx,nz=160,14; sw=5
    for j in range(nz+1):
        t=j/nz
        for i in range(nx+1):
            u=i/nx; d=.45+.62*abs(math.sin(u*sw*math.pi)); V.append((-W-1+(2*W+2)*u,-.45-.16*math.sin(t*9)*(.3+t),H+.25-d*t*1.15))
    for j in range(nz):
        for i in range(nx): a=j*(nx+1)+i; F.append((a,a+1,a+nx+2,a+nx+1))
    me=bpy.data.meshes.new('sw'); me.from_pydata(V,[],F); me.update(); [setattr(p,'use_smooth',True) for p in me.polygons]; me.materials.append(mat('velvet2','#b32f49',.75,sheen=1)); link(bpy.data.objects.new('sw',me))
    leaves([(-W-1,-.75,H+.1),(-W/2,-.8,H-.02),(0,-.8,H+.12),(W/2,-.8,H-.02),(W+1,-.75,H+.1)],70,1)
    n=9 if not por else 7
    for k in range(n):
        x=-W+.2+(2*W-.4)*k/(n-1); z=H-.95-.28*math.sin(k/(n-1)*math.pi); lantern((x,-.95,z),.15,['#ffd36b','#ff9f5a','#ffb347'][k%3],rope=H-z,e=16)
    for x in(-W-.1,W+.1): mushroom((x,-2.9,0),.75,'#a765d6' if x<0 else '#e8604f',glow=.4,seed=2); flower((x*.9,-3.1,.0),.28,'#fff0c4'); flower((x*.84,-2.9,0),.22,'#ff9fc0')
    light('AREA',(0,-6,8),700,'#ffe0b0',4,(0,0,.5)); light('SPOT',(0,-5,9),1600,'#ffe6b8',.8,(0,.6,0)); light('AREA',(0,9,6),420,'#8f9fff',6,(0,0,1))
    if por: cam((0,-14,3.0),(0,2,3.2),lens=45)
    else: cam((0,-11.5,2.5),(0,2,2.05),lens=36)

def glade(por):
    sky('#3fa9f0','#a9e2ff','#ffe3c0',h0=-.02,h1=.55,strength=1.0)
    f0=lambda x,y: .25*math.sin(x*.4+2)*math.cos(y*.25)+.03*max(0,y-3)**1.4
    PZ=f0(-1.2,9.6); f=lambda x,y: f0(x,y)*(1-W_(x,y))+(PZ-.12)*W_(x,y)
    W_=lambda x,y: sstep(1.55,1.0,math.hypot((x+1.2)/3.6,(y-11.5)/2.1))
    def paint(p):
        c=mix(lin('#8cc26a'),lin('#5fb08a'),(p.y-1)/20)
        # pond
        d=math.hypot((p.x+1.2)/3.6,(p.y-11.5)/2.1)+.08*noise.noise(p*1.5); return mix(lin('#e8d3a0'),c,sstep(1.0,1.15,d))
    terrain(f,-13,13,-4,24,170,paint,fur=.15,count=220000,rad=.02)
    pz=PZ+.0
    ell((-1.2,11.5,pz),(3.5,2.05,.03),m=mat('wat','#7fd0dc',.08,coat=.6))
    lp=mat('lily','#4f9f6a',.7)
    for (x,y) in [(-2.7,11),(.1,11.2),(-.7,12.2)]: ell((x,y,pz+.05),(.42,.3,.03),m=lp); 
    flower((-2.6,10.9,pz-.25),.3,'#ffc0d8')
    for (x,y,r,c) in [(-12,34,9,'#9fc7b8'),(5,40,12,'#b7cfc8'),(17,33,9,'#a4c4a8')]: ell((x,y,-2),(r,5,r*.72),m=mat('hill',c,1,sheen=.6,bump=.4,bscale=8))
    cloud((-8,40,17),2.2,'#fff8f0',1,.3); cloud((9,42,20),2.0,'#fff1ea',2,.3); cloud((1,44,26),1.7,'#fff8f0',7,.3)
    # rainbow
    for i,c in enumerate(['#ff9a9a','#ffc78a','#fff0a0','#a8e0a8','#9fd0f0','#c5b0ee']):
        r=15-i*.55; tube([(4+r*math.cos(a*math.pi/12),37,-1+r*.98*math.sin(a*math.pi/12)) for a in range(13)],.28,mat('rb%d'%i,c,1,alpha=.55,emit=.25))
    tree((-6.4,7.5,f(-6.4,7.5)),4.0,2.1,('#f08aa8','#ffd0d8'),31,trunk='#8a6248'); tree((6.5,8.5,f(6.5,8.5)),4.2,2.1,('#5fa85a','#b8dc7a'),32,trunk='#8a6248')
    tree((-9.8,14,f(-9.8,14)),4,1.9,('#6fb06a','#c8e08a'),33,count=40000,trunk='#8a6248'); tree((4.4,17,f(4.4,17)),3.4,1.6,('#f2a05f','#ffd890'),34,count=40000,trunk='#8a6248'); tree((10,16,f(10,16)),4,1.9,('#f08aa8','#ffd0d8'),35,count=40000,trunk='#8a6248')
    for i,(x,y,q,c) in enumerate([(-4.4,1.6,.7,'#e8604f'),(-5.0,2.3,.5,'#f2915a'),(4.7,1.4,.7,'#f2915a'),(5.2,2.1,.45,'#e8604f')]): mushroom((x,y,f(x,y)),q,c,seed=i)
    scatter(f,110,(-7,7),(-1,9),9,['#ff9fc0','#ffffff','#a99cff','#ffd35c','#ff8f7a'],avoid=lambda x,y:math.hypot((x+1.2)/3.9,(y-11.5)/2.5)<1)
    light('SUN',(-8,-9,10),3.2,'#fff0d0',.2,(0,8,0)); light('AREA',(6,-6,8),350,'#bfe0ff',8,(0,6,0))
    if por: cam((0,-9.2,3.1),(0,8,4.2),lens=30)
    else: cam((0,-9.2,2.7),(0,8,3.0),lens=32)

S=dict(home=home,stage=stage,glade=glade)
if __name__=='__main__':
    n,o,w,h,spp=sys.argv[1],sys.argv[2],*map(int,sys.argv[3:6]); reset(w,h,spp,False); bpy.context.scene.cycles.adaptive_threshold=.05
    S[n](o=='p'); render(f'out/bg_{n}_{o}.png')
