from pack_d_map import *
import pack_d_map as M
def wood(col='#a8683f',b=.4): return mat('wd',col,.7,bump=b,bscale=8)
def planks(x0,x1,y0,y1,w,c0,c1,seed=2,coat=.0):
    rnd=random.Random(seed); n=int((x1-x0)/w)
    for i in range(n+1):
        m=mat('pl',c0,.7,bump=.3,bscale=7); m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(*mix(lin(c0),lin(c1),rnd.random()),1)
        box((x0+i*w,(y0+y1)/2,-.1),(w*.97,y1-y0,.2),m=m,bevel=.03)
def wallfelt(x0,x1,y,z0,z1,colf,holes=(),n=260,L=.05,cnt=90000):
    """felt wall in the xz plane; holes = (cx,z_bottom,half width,z_spring) arched openings"""
    nx=n; nz=int(n*(z1-z0)/(x1-x0)); V=[];F=[]
    inside=lambda x,z:any((abs(x-a)<w and b<z<s) or math.hypot(x-a,z-s)<w for a,b,w,s in holes)
    for j in range(nz+1):
        for i in range(nx+1): V.append((x0+(x1-x0)*i/nx,y,z0+(z1-z0)*j/nz))
    for j in range(nz):
        for i in range(nx):
            a=j*(nx+1)+i; q=V[a]; 
            if not inside(q[0],q[2]): F.append((a,a+1,a+nx+2,a+nx+1))
    me=bpy.data.meshes.new('wall'); me.from_pydata(V,[],F); me.update(); ca=me.color_attributes.new('Col','FLOAT_COLOR','POINT')
    for i,v in enumerate(me.vertices): c=colf(v.co.x,v.co.z); k=1+.12*noise.noise(v.co*2); ca.data[i].color=(c[0]*k,c[1]*k,c[2]*k,1)
    o=link(bpy.data.objects.new('wall',me)); me.materials.append(mat('wm',attr=True,rough=1,sheen=.3)); felt(o,L,cnt,.012,3,comb=(0,0,-.4)); return o
def archwin(cx,y,zb,w,zs,frame,glass=True):
    f=mat('fr',frame,.75,bump=.3); A=[(cx+w*math.cos(math.pi*t/14),y,zs+w*math.sin(math.pi*t/14)) for t in range(15)]
    tube([(cx+w,y,zb)]+A+[(cx-w,y,zb)],.13,f); box((cx,y-.12,zb-.06),(2*w+.55,.5,.18),m=f,bevel=.05)
    for x in(-w/3,w/3): tube([(cx+x,y+.05,zb),(cx+x,y+.05,zs+math.sqrt(w*w-x*x))],.035,f)
    k=zb+.9
    while k<zs+w*.5: h=w if k<zs else math.sqrt(max(0,w*w-(k-zs)**2)); tube([(cx-h,y+.05,k),(cx+h,y+.05,k)],.035,f); k+=.9
def jar(x,y,z,s,col,kind=0):
    g=mat('jar',col,.15,coat=1,emit=.55,emitcol=col,sss=.3); ck=mat('ck','#c89a68',.9)
    if kind==0: ell((x,y,z+.2*s),(.2*s,.2*s,.2*s),m=g,seg=24); cone((x,y,z+.45*s),.075*s,.07*s,.2*s,m=g); cone((x,y,z+.58*s),.085*s,.075*s,.09*s,m=ck)
    elif kind==1: cone((x,y,z+.22*s),.16*s,.16*s,.44*s,m=g,bevel=.04); cone((x,y,z+.48*s),.13*s,.12*s,.1*s,m=ck)
    else: cone((x,y,z+.2*s),.22*s,.05*s,.4*s,m=g,bevel=.03); cone((x,y,z+.45*s),.05*s,.05*s,.16*s,m=g); cone((x,y,z+.55*s),.06*s,.06*s,.08*s,m=ck)
def shelf(x,y,w,levels,seed,side):
    """bookcase; its floor at z=0"""
    rnd=random.Random(seed); wd=wood('#8a5236'); H=levels*.95+.2; bk=['#c8485a','#4f7fc8','#e0a63f','#5a9a6a','#8a5ab8','#d8784a','#3f9a9a']
    b=TOP()
    box((0,.3,H/2),(w,.06,H),m=mat('sb','#5a3428',.9),bevel=0)
    for s in(-1,1): box((s*w/2,0,H/2),(.12,.62,H+.1),m=wd,bevel=.03)
    for k in range(levels+1): box((0,0,.1+k*.95),(w,.6,.10),m=wd,bevel=.03)
    box((0,-.02,H+.08),(w+.3,.75,.14),m=wd,bevel=.05)
    for k in range(levels):
        z=.15+k*.95; q=-w/2+.12; mode=0
        while q<w/2-.22:
            if rnd.random()<.22 and q<w/2-.5: jar(q+.22,-.05,z,1.05,rnd.choice(['#5fe0c0','#ff8fc0','#ffc24a','#9a8aff','#7ad0ff']),rnd.randrange(3)); q+=.48
            else: t=rnd.uniform(.10,.17); h=rnd.uniform(.52,.74); c=rnd.choice(bk); box((q+t/2,-.02,z+h/2),(t*.94,.42,h),(0,rnd.choice([0,0,0,5]),0),m=mat('bk',c,.8,sheen=.4),bevel=.02); box((q+t/2,-.235,z+h*.72),(t*.95,.02,.05),m=mat('bg','#ffd98a',.5),bevel=0); q+=t+.01
    e=link(bpy.data.objects.new('sh',None))
    for o in TOP()-b:
        if o.parent is None and o is not e: o.parent=e
    e.location=(x,y,0); e.rotation_euler=(0,0,R(side)); return H
def candle(loc,s=1,l=True):
    x,y,z=loc; cone((x,y,z),.075*s,.07*s,.5*s,m=mat('wax','#fff0d4',.5,sss=.4,emit=.35,emitcol='#ffca7a'),bevel=.02); cone((x,y,z-.27*s),.05*s,.14*s,.07*s,m=mat('ch','#f2b84b',.3,metal=.8))
    ell((x,y,z+.36*s),(.05*s,.05*s,.12*s),m=mat('fl','#ffd070',.5,emit=9,emitcol='#ffb84a'),seg=14)
    if l: light('POINT',(x,y-.15,z+.4*s),14,'#ffb457',.2)
def rug(x,y,a,b,cols):
    import bmesh
    me=bpy.data.meshes.new('rug'); bm=bmesh.new(); bmesh.ops.create_grid(bm,x_segments=160,y_segments=100,size=1); bm.to_mesh(me); bm.free()
    k=[v for v in me.vertices]; ca=me.color_attributes.new('Col','FLOAT_COLOR','POINT'); C=[lin(c) for c in cols]
    for v in k:
        x_,y_=v.co.x,v.co.y; r=max(abs(x_),abs(y_)); f=r/max(1e-6,math.hypot(x_,y_)); v.co=(x_*f*a,y_*f*b,.05*(1-r**8)); ca.data[v.index].color=(*C[min(len(C)-1,int(r*len(C)*.999))],1)
    o=link(bpy.data.objects.new('rug',me)); o.location=(x,y,0); me.materials.append(mat('rm',attr=True,rough=1,sheen=.4)); felt(o,.09,70000,.014,3,comb=(0,-.1,.2))

def school_bg(por):
    sky('#20307a','#8a5cc0','#ffab8f',h0=-.05,h1=.45,strength=1.0); s=bpy.context.scene
    X=7.2 if not por else 5.0; HH=7.6 if not por else 11.5; Y=6
    wins=[(-3.0,1.7,1.05,4.6),(0,1.7,1.05,4.6),(3.0,1.7,1.05,4.6)] if not por else [(-1.55,2.2,1.05,6.6),(1.55,2.2,1.05,6.6)]
    c,c2,wn=lin('#7f6fb8'),lin('#6f5fa8'),lin('#9a6a4a')
    def col(x,z):
        if z<1.25: return wn if (x*2)%1>.06 else lin('#7a4f38')
        r=int(z/.55); return c2 if (z/.55)%1<.07 or ((x/1.1+.5*(r%2))%1)<.04 else mix(c,lin('#8f7fc8'),(math.sin(r*7.3+int(x/1.1+.5*(r%2)+50)*3.7)+1)/2)
    wallfelt(-X-1,X+1,Y,0,HH,col,wins); box((0,Y-.1,1.28),(2*X+2,.25,.14),m=wood('#8a5236'),bevel=.04)
    for w in wins: archwin(w[0],Y-.05,w[1],w[2],w[3],'#e8c89a')
    # side walls + vaulted ribs
    sw=mat('sw','#6f5fa8',1,sheen=.4,bump=.4,bscale=6)
    for q in(-1,1): box((q*(X+.2),1,HH/2),(.3,12,HH+1),m=sw,bevel=0)
    rb=mat('rib','#d8b48a',.8,bump=.3)
    for x in ([-4.55,-1.5,1.5,4.55] if not por else [-3.1,0,3.1]):
        tube([(x,Y-.2,1.3),(x,Y-.2,HH-1.4)],.13,rb); ell((x,Y-.25,HH-1.5),(.24,.24,.2),m=rb)
        tube([(x,Y-.2,HH-1.5),(x*.98,Y-1.4,HH-.3),(x*.95,Y-3.4,HH+.25)],.13,rb)
    # view outside
    for (x,y,r,k) in [(-9,30,9,'#4f4f98'),(6,34,11,'#5a56a4'),(18,30,8,'#46488e')]: ell((x,y,-3),(r,4,r*.72),m=mat('hill',k,1,sheen=.6,emit=.1,emitcol=k))
    stars(60,44,-22,22,7,24,5); moon((-7.6,42,13) if not por else (-4.2,42,16),1.5); cloud((7,38,10),1.2,'#e7a8c8',4)
    planks(-X-.6,X+.6,-7,Y,.62,'#a8683f','#84492f',4)
    lv=5 if not por else 7
    if not por: shelf(-6.05,3.6,2.0,lv,3,62); shelf(6.05,3.6,2.0,lv,8,-62)
    else: shelf(-4.15,3.4,1.9,lv,3,66); shelf(4.15,3.4,1.9,lv,8,-66)
    box((0,3,HH+.10),(2*X+3,7.5,.3),m=mat('ceil','#5c4a94',1,sheen=.4,bump=.3,bscale=5),bevel=0)
    for y in(1.2,3.4): box((0,y,HH-.1),(2*X+2,.3,.35),m=wood('#8a5236'),bevel=.05)
    rnd=random.Random(6)
    from props import starm
    P=[(-4.9,3,5.2),(-3.7,4,6.1),(-2.4,2.4,5.75),(-1.1,3.8,6.45),(.2,2.6,5.85),(1.4,4,6.35),(2.6,2.6,5.7),(3.8,3.8,6.2),(4.9,2.8,5.3)] if not por else [(-3.2,3,7.2),(-2.3,4,8.9),(-1.3,2.4,7.9),(-.4,3.6,9.4),(.6,2.6,8.2),(1.6,3.8,9.1),(2.5,2.8,7.7),(3.2,3.4,8.7)]
    for i,p in enumerate(P):
        rp=mat('rope','#d8b48a',.7)
        if i%2==0: lantern(p,.27,['#ffd36b','#ff9fb0','#8fe0d0','#ffb347','#c0a0ff'][i//2],rope=HH+.3-p[2],e=26)
        else: tube([(p[0],p[1],p[2]+.2),(p[0],p[1],HH+.3)],.012,rp); starm(p,.34,mat('sl','#ffd86a',.5,emit=1.9,emitcol='#ffc040'),depth=.12); light('POINT',(p[0],p[1]-.4,p[2]),12,'#ffb457',.25)
    # corner pieces: cauldron-like pot with bubbles, stack of books
    k=.0; xx=5.0 if not por else 3.15; yy=.7
    for i,(cl,w) in enumerate([('#c8485a',.95),('#4f7fc8',.85),('#e0a63f',.75)]): box((-xx,yy,.12+i*.22),(w,.65,.2),(0,0,i*9-8),m=mat('b',cl,.8,sheen=.5),bevel=.04); box((-xx+.02,yy-.04,.12+i*.22),(w*.97,.64,.13),(0,0,i*9-8),m=mat('pg','#fff0d4',.9),bevel=.01)
    jar(-xx,yy,.68,1.5,'#5fe0c0',0)
    feltify(ell((xx,yy,.5),(.62,.6,.5),m=mat('a','#4a4470')),'#4a4470',.03,9000,.01); tube([(xx+.5*math.cos(a*math.pi/6),yy+.48*math.sin(a*math.pi/6),.9) for a in range(12)],.08,mat('rim','#6a62a0',.6),cyclic=True)
    ell((xx,yy,.88),(.46,.44,.06),m=mat('br','#8af0b0',.3,emit=1.2,emitcol='#5fe0a0'))
    for (a,b,r) in [(-.2,1.05,.13),(.15,1.2,.10),(0,1.5,.075),(.22,1.75,.05)]: ell((xx+a,yy-.05,b),r,m=mat('bu','#a8ffd0',.2,emit=.8,emitcol='#7af0b8',coat=1),seg=20)
    light('AREA',(0,Y+3,5),900,'#ff9fa0',6,(0,0,0)); light('AREA',(0,-7,8),950,'#ffd6a0',7,(0,3,2.0)); light('AREA',(-4,-4,7),200,'#a8b0ff',5,(0,4,3))
    if por: cam((0,-11.2,4.0),(0,4,4.5),lens=39)
    else: cam((0,-9.4,3.1),(0,4,2.95),lens=33)

def road_bg(por):
    sky('#5aa0f0','#ffc878','#ff9440',h0=-.03,h1=.62,strength=1.35)
    px=lambda y:(2.6*math.sin(y*.30-.5)*(1-y/75) if y>0 else 2.6*math.sin(-.5)+(.55)*y*0)+.9-.02*y
    def f(x,y):
        b=.45*math.sin(x*.28+1)*math.cos(y*.20)+.055*max(0,y-4)+.75*sstep(5,11,abs(x))+1.1*math.exp(-((y-26)/5)**2)*math.exp(-((x-9)/7)**2)+1.0*math.exp(-((y-20)/4)**2)*math.exp(-((x+9)/6)**2)
        w=math.exp(-((x-px(y))/2.4)**2); return b*(1-w)+w*(.055*max(0,y-4)+.12*math.sin(y*.35))
    pw=lambda y:.95-.006*y
    def paint(p):
        c=mix(lin('#8fbf4f'),lin('#5f9a5f'),(p.y-1)/26); c=mix(c,lin('#e8c85a'),.35*sstep(-.1,.5,noise.noise(p*.35))); d=abs(p.x-px(p.y))+.10*noise.noise(p*3)
        return mix(lin('#f4d8a0'),c,sstep(pw(p.y)*.85,pw(p.y)*1.05,d))
    terrain(f,-17,17,-5,42,230,paint,fur=.15,count=280000,rad=.02)
    # the far mountain
    Pm=[]
    for (x,h,r) in [(2.0,19,8.5),(-6.5,11.5,6.5),(11,13,7)]:
        for k in range(30): t=k/29; Pm.append(((x+.35*math.sin(k*.95)*t,56+(1-t)*0,h*t-1),(r*(1-t)**.92+.55,)*2+(1.2,)))
    def pm(p):
        e=11.2+.9*math.sin(p.x*1.7)+.5*math.sin(p.x*4); c=mix(lin('#7a78b0'),lin('#b094b8'),.5+.5*noise.noise(p*.4)); c=mix(lin('#7a9a86'),c,sstep(0,4,p.z)); return mix(c,lin('#fff4ec'),sstep(e-.3,e+.3,p.z+(4.0 if abs(p.x-2)>5 else 0)))
    blob(Pm,pm,voxel=.32,smooth=3,fur=.32,count=60000,furr=.05)
    for (x,y,r,k) in [(-20,46,11,'#8fa88a'),(21,48,12,'#97a886'),(-9,50,7,'#a4b08c'),(12,47,6,'#a0ae88')]: ell((x,y,-1.5),(r,5,r*.55),m=mat('hill',k,1,sheen=.6,bump=.4,bscale=8))
    cloud((-11,52,19),2.2,'#fff0dc',1,.35); cloud((13,52,22),2.4,'#ffe6cc',2,.35); cloud((-3,54,27) if por else (-20,54,15),2.0,'#fff0dc',5,.3)
    if por: cloud((8,54,32),1.9,'#fff0dc',7,.3)
    # forest at the edges
    con=[group(conifer,*c_) for c_ in(('#2f6a4a','#7aa85a'),('#3f7a48','#a8c060'),('#2a6058','#6a9a70'))]; 
    for e in con: e.location=(0,-90,0)
    rnd=random.Random(5); k0=5.2 if not por else 3.7
    for s in(-1,1):
        for i in range(26):
            y=8.5+i*1.0+rnd.uniform(-.5,.5); x=s*(k0+.5+.17*y+rnd.uniform(0,3.6)); dup(rnd.choice(con),(x,y,f(x,y)-.05),rnd.uniform(1.3,2.0),rnd.uniform(0,360),0)
    x=-k0-.6; tree((x,3.2,f(x,3.2)),3.0,1.5,('#e08a3a','#ffd070'),3,count=40000); x=k0+1.4; tree((x,5.0,f(x,5.0)),3.4,1.7,('#6f9a4a','#d0d070'),6,count=40000)
    # wooden signpost without words, stones along the road
    w=wood('#b07a4a'); sx=-2.6 if por else -3.9; z=f(sx,1.6); tube([(sx,1.6,z-.2),(sx+.03,1.6,z+1.5)],.075,w)
    for (dz,a,s) in [(1.28,6,1),(.92,-7,-1)]: box((sx+s*.18,1.5,z+dz),(.85,.09,.26),(0,a,0),m=w,bevel=.04); o=cone((sx+s*.66,1.5,z+dz-s*.05),.16,.0,.2,(0,90*s,0),m=w,seg=4)
    st=mat('stn','#c4b8b8',.9,bump=.5)
    for i in range(16):
        y=-1.5+i*1.5; s=(-1)**i; x=px(y)+s*(pw(y)+.28); ell((x,y,f(x,y)+.03),(rnd.uniform(.13,.24),.15,rnd.uniform(.09,.15)),(0,0,rnd.uniform(0,90)),m=st,seg=16)
    scatter(f,80,(-8,8),(-1,12),4,['#fff0c4','#ff9f6a','#ffffff','#ffd35c','#e88ab0'],avoid=lambda x,y:abs(x-px(y))<pw(y)+.3)
    light('SUN',(-10,-4,5.5),3.6,'#ffc98a',.2,(0,8,0)); light('AREA',(6,-8,8),420,'#ffd8c0',8,(0,6,0))
    if por: cam((0,-9.4,3.6),(0,10,4.6),lens=30)
    else: cam((0,-9.4,3.2),(0,10,3.6),lens=32)

def camp_bg(por):
    sky('#3aa4f6','#8fd6ff','#fff0c8',h0=-.04,h1=.5,strength=1.2)
    # lake on the right, further back
    lx,ly,la,lb=(5.8,14,6.4,5.4) if not por else (4.7,14.5,5.2,5.4); LZ=.35
    D=lambda x,y:math.hypot((x-lx)/la,(y-ly)/lb)
    f0=lambda x,y:.22*math.sin(x*.4+2)*math.cos(y*.25)+.02*max(0,y-3)**1.2
    def f(x,y): w=sstep(1.35,1.0,D(x,y)); return f0(x,y)*(1-w)+(LZ-.12)*w
    def paint(p):
        c=mix(lin('#9ccb5a'),lin('#6fb070'),(p.y-1)/22); d=D(p.x,p.y)+.05*noise.noise(p*1.2); return mix(lin('#f0dca8'),c,sstep(1.03,1.15,d))
    terrain(f,-15,15,-5,30,200,paint,fur=.15,count=240000,rad=.02)
    ell((lx,ly,LZ),(la*.985,lb*.985,.03),m=mat('wat','#58b8e0',.07,coat=.6,bump=.05,bscale=3),seg=64)
    for (x,y,r,c) in [(-14,36,9,'#8fbf9a'),(3,42,13,'#a8cfc0'),(18,34,9,'#94c4a0')]: ell((x,y,-2),(r,5,r*.66),m=mat('hill',c,1,sheen=.6,bump=.4,bscale=8))
    cloud((-9,42,19),2.2,'#fff8f0',1,.3); cloud((8,42,21),2.2,'#fffaf4',2,.3); cloud((0,46,29),1.9,'#fff8f0',7,.3)
    light('AREA',(0,24,14),500,'#fff0d0',6,(-14,40,2))
    S=1.75
    T=[(-5.9,8.2,'#e8564a',-24,2.0),(-3.6,13,'#ffb32e',-20,1.9),(-8.8,13.4,'#8a6ad0',-24,1.9)] if not por else [(-3.6,8.2,'#e8564a',-20,1.7),(-2.6,13.8,'#ffb32e',-14,1.7),(-6.2,14,'#8a6ad0',-20,1.7)]
    for (x,y,c,yw,s_) in T: put(group(tent,c,0,c),(x,y,f(x,y)-.03),s_,yw,0)
    # bunting between tall poles, across the top of the camp
    if not por: B=[((-9.2,6.6),(-3.3,9.6),3.7),((-3.3,9.6),(-.5,10.6),3.6)]
    else: B=[((-5.4,6.6),(-1.9,10.4),4.0),((-1.9,10.4),(.4,9.4),3.9)]
    for a,b,h in B: group(bunting,(a[0],a[1],f(*a)),(b[0],b[1],f(*b)),11,.55,h)
    con=[group(conifer,*c_) for c_ in(('#1f6a4f','#5fae6a'),('#2f7a48','#8fc870'),('#1f5f5a','#5fa08a'))]
    for e in con: e.location=(0,-90,0)
    rnd=random.Random(8)
    for i in range(12): x=-13+i*1.15+rnd.uniform(-.3,.3); y=18+rnd.uniform(-1.5,3); dup(con[i%3],(x,y,f(x,y)-.05),rnd.uniform(1.6,2.2),rnd.uniform(0,360),0) if D(x,y)>1.12 else None
    for i in range(9): x=-3+i*2.0; y=24+rnd.uniform(-.8,2.2); dup(con[i%3],(x,y,f(x,y)-.05),rnd.uniform(1.4,1.9),rnd.uniform(0,360),0)
    e=(7.6,8.6,9.6) if not por else (5.0,5.7,6.9)
    for x,y,s_ in((e[0],6.2,2.3),(e[0]+2.3,7.6,2.5)): dup(con[int(y)%3],(x,y,f(x,y)-.05),s_,40*y,0)
    x=-9.2 if not por else -6.1; dup(con[0],(x,5.2,f(x,5.2)),2.4,30,0) if not por else None
    # jetty and row boats
    jx,jy=(2.5,8.9) if not por else (1.9,9.4); w=wood('#c08a58')
    for i in range(9): box((jx+i*.10,jy+i*.42,LZ+.22),(1.0,.38,.08),(0,0,-13),m=w,bevel=.02)
    for i in(0,4,8):
        for s in(-1,1): tube([(jx+i*.10+s*.5,jy+i*.42,LZ-.3),(jx+i*.10+s*.5,jy+i*.42,LZ+.5)],.07,w)
    put(group(rowboat),(jx+2.3,jy+2.6,LZ-.02),2.3,18,0); put(group(boat,'#3f8fd8'),(lx+.4,ly+1.6,LZ),1.7,-15,0)
    # campfire with log seats in the front right corner
    cx,cy=(5.0,2.6) if not por else (3.0,2.6); z=f(cx,cy); put(group(campfire),(cx,cy,z),1.15,0,0); light('POINT',(cx,cy-.4,z+.7),30,'#ff9a4a',.3)
    lg=mat('log','#96643f',.9,bump=.6,bscale=9); en=mat('en','#f0cfa0',.8)
    for (dx,dy,a) in [(-1.15,.55,62),(1.15,.7,-58),(0,1.35,0)]:
        g=group(lambda:(cone((0,0,.2),.2,.2,1.15,(0,90,0),m=lg,bevel=.03),[cone((s*.58,0,.2),.165,.165,.02,(0,90,0),m=en) for s in(-1,1)])); g.location=(cx+dx,cy+dy,f(cx+dx,cy+dy)-.03); g.rotation_euler=(0,0,R(a))
    scatter(f,75,(-8,8),(-1.5,9),9,['#ffffff','#ffd35c','#ff8f7a','#a99cff'],avoid=lambda x,y:math.hypot(x-cx,y-cy)<1.7)
    light('SUN',(-7,-9,10),3.2,'#fff2d6',.2,(0,8,0)); light('AREA',(6,-6,8),320,'#bfe0ff',8,(0,6,0))
    if por: cam((0,-9.2,3.3),(0,8,4.2),lens=30)
    else: cam((0,-9.2,2.9),(0,8,3.0),lens=32)

def house_bg(por):
    world('#5a5a90',.35); X=6.6 if not por else 4.3; HH=7.4 if not por else 10.8; Y=5
    a,b,wn,gd=lin('#3f8f8a'),lin('#4fa398'),lin('#f0dcc0'),lin('#f4c86a')
    def col(x,z):
        if z<1.55: return mix(wn,lin('#c8a888'),1 if (x/1.1)%1<.05 or abs(z-1.25)<.03 or abs(z-.3)<.03 else 0)
        c=a if (x/.62)%2<1 else b
        u=((x/.62)%1-.5)*.62; v=((z/.8+(.5 if (x/.62)%2<1 else 0))%1-.5)*.8; r=math.hypot(u,v*.9); t=math.atan2(v,u)
        return mix(c,gd,.62*sstep(.012,-.012,r-.13*(.72+.28*math.cos(5*t))))
    wallfelt(-X-1,X+1,Y,0,HH,col,n=460,L=.03,cnt=110000); box((0,Y-.08,1.58),(2*X+2,.2,.13),m=wood('#8a5236'),bevel=.04); box((0,Y-.08,.12),(2*X+2,.2,.24),m=wood('#8a5236'),bevel=.04)
    sw=mat('sw','#46968f',1,sheen=.4)
    for q in(-1,1): box((q*(X+.3),0,HH/2),(.3,12,HH+1),m=sw,bevel=0)
    for k in(-1,1) if por else (-1,0,1): box((k*(2.4 if por else 3.4),1,HH-.1),(.4,10,.4),(0,k*2,0),m=wood('#7a4a35'),bevel=.06)
    planks(-X-.6,X+.6,-7,Y,.62,'#b87445','#94552f',7)
    # fireplace on the left
    box((0,2.5,HH+.12),(2*X+3,7.5,.2),m=mat('ceil','#f0dcc0',1,sheen=.3),bevel=0)
    fx=-4.05 if not por else -2.55; br=mat('brk','#c86a55',.9,bump=.6,bscale=8); rnd=random.Random(3)
    feltify(box((fx,Y-.5,HH/2+1.2),(1.75,.9,HH-2.2),(0,1.2,0),m=mat('a','#e8b89a'),bevel=.05),'#e8c0a0',.03,16000,.012)
    for r in range(9):
        for k in range(8):
            x=fx-1.22+k*.35+(.17 if r%2 else 0); z=.14+r*.26
            if abs(x-fx)<.72 and z<1.45-.35*(abs(x-fx)/.72)**2: continue
            if abs(x-fx)>1.3: continue
            m=mat('bk',rnd.choice(['#c86a55','#b85a4c','#d87f64']),.9,bump=.5,bscale=8); box((x,Y-.62,z),(.33,1.05,.24),m=m,bevel=.035)
    box((fx,Y-1.02,.75),(1.5,.4,1.5),m=mat('bl','#2a1a22',1),bevel=0); box((fx,Y-.72,2.46),(3.0,1.35,.2),(0,-1.5,0),m=wood('#7a4a30'),bevel=.05); box((fx,Y-1.45,.06),(2.9,1.0,.14),m=mat('hs','#b8a8b0',.9,bump=.4),bevel=.04)
    e=group(campfire); e.location=(fx,Y-1.45,.12); e.scale=(1.1,.7,1.5); light('POINT',(fx,Y-1.9,.8),60,'#ff8a3a',.35); light('POINT',(fx+.6,Y-3,1.2),55,'#ffa050',.5)
    candle((fx-1.1,Y-1.0,2.85),1.1,True); candle((fx-.8,Y-.9,2.8),.9,False)
    # mantel clock (no numbers) and a round frame
    box((fx+.05,Y-1.0,2.95),(.62,.3,.75),(0,4,0),m=wood('#a8583f'),bevel=.1); ell((fx+.05,Y-1.17,3.0),(.23,.03,.23),m=mat('cf','#fff4dc',.6)); k=mat('kh','#3a2a30',.6); tube([(fx+.05,Y-1.22,3.0),(fx+.05,Y-1.22,3.15)],.015,k); tube([(fx+.05,Y-1.22,3.0),(fx+.16,Y-1.22,2.95)],.015,k)
    ell((fx+1.0,Y-.95,2.78),(.14,.14,.2),m=mat('vs','#5a7fd0',.3,coat=.6)); 
    for (dx,c) in [(-.12,'#ff9fc0'),(.02,'#ffd35c'),(.15,'#ff8f6a')]: flower((fx+1.0+dx,Y-.97,2.9),.24,c)
    # stairs on the right, rising to the right
    sx=2.3 if not por else 1.35; wd=wood('#a8653f'); rd=mat('run','#c84a56',.95,sheen=.6); n=11 if not por else 9; dx,dz=.43,.40
    if por: dx,dz=.36,.46
    for i in range(n):
        x=sx+i*dx; z=i*dz; box((x,Y-.75,(z+dz)/2),(dx,1.4,z+dz),m=mat('ri','#f0dcc0',.85,sheen=.3),bevel=.01); box((x-.03,Y-.78,z+dz),(dx+.09,1.5,.09),m=wd,bevel=.03); box((x-.05,Y-.78,z+dz+.03),(dx+.02,.75,.06),m=rd,bevel=.02)
    def rail(i): return (sx+i*dx,Y-1.45,i*dz+dz+.95)
    for i in range(n): x,y,z=rail(i); tube([(x,y,z-.95),(x,y,z)],.045,mat('ba','#fff0d8',.7)); ell((x,y,z-.5),(.075,.075,.13),m=mat('ba2','#fff0d8',.7),seg=12)
    tube([rail(-.3),rail(n/2),rail(n)],.085,wd); p=rail(-.5); box((p[0],p[1],.72),(.24,.24,1.45),m=wd,bevel=.04); ell((p[0],p[1],1.58),.18,m=mat('gk','#f2b84b',.35,metal=.7))
    # pictures along the stairs: simple shapes
    for j,(x,z,w,h,c,k) in enumerate([(1.0,4.9,.95,1.15,'#ffd0a0',0),(2.55,5.5,.8,.8,'#bfe0f0',1),(-1.3,5.3,.85,.85,'#d8c0f0',1)] if not por else [(-.2,6.1,.95,1.15,'#ffd0a0',0),(1.3,7.4,.85,.85,'#bfe0f0',1),(-.6,8.2,.8,.8,'#d8c0f0',1)]):
        if k: ell((x,Y-.08,z),(w*.62,.10,h*.62),m=mat('gf','#e8b04a',.4,metal=.5)); ell((x,Y-.14,z),(w*.5,.08,h*.5),m=mat('pi',c,.9))
        else: box((x,Y-.1,z),(w*1.2,.14,h*1.15),(0,-5,0),m=mat('gf','#e8b04a',.4,metal=.5),bevel=.05); box((x,Y-.17,z),(w,.06,h*.95),(0,-5,0),m=mat('pi',c,.9),bevel=0)
        for t in range(3): ell((x+(t-1)*w*.16,Y-.23,z-.1+(.18 if t==1 else 0)*w),(w*.12,.03,w*.17),m=mat('hl',['#ff8f7a','#ffcf5a','#5fae7a'][(t+j)%3],.9),seg=14)
    # rug, armchair at the left front edge, floor lamp at the right
    rug(0,.4,3.1 if not por else 2.3,1.7,['#f4dcb0','#d8606a','#f4dcb0','#3f6fa8','#f0b85a','#d8606a'])
    ax=-4.75 if not por else -2.95; ay=.5; c=lin('#4a9a94')
    def chair():
        blob([((x,.42,z),(.24,.2,.24)) for x in(-.45,-.15,.15,.45) for z in(.5,.8,1.1,1.4)]+[((x,.44,1.68),(.22,.18,.22)) for x in(-.3,0,.3)]+[((s_*.66,-.45+k*.2,z),(.18,.2,.18)) for s_ in(-1,1) for k in range(5) for z in(.3,.55,.8)]+[((x,y,.36),(.25,.25,.2)) for x in(-.45,-.15,.15,.45) for y in(-.4,-.15,.1)],lambda p:mix(c,lin('#3a7f86'),.5+.5*noise.noise(p*2)),voxel=.04,smooth=3,fur=.04,count=40000,furr=.009)
        feltify(ell((0,-.16,.66),(.50,.46,.13),m=mat('a','#ffcf7a')),'#ffcf7a',.03,8000,.009); feltify(ell((.05,.16,1.02),(.32,.13,.30),(-14,0,8),m=mat('a','#e8707a')),'#e8707a',.03,6000,.009)
        for x in(-.6,.6): cone((x,-.45,.08),.05,.08,.2,m=wood('#7a4a30'))
    g=group(chair); g.location=(ax,ay,0); g.scale=(1.2,)*3; g.rotation_euler=(0,0,R(32))
    lx=5.0 if not por else 3.25; ly=.9; bz=mat('bz','#c89040',.35,metal=.7); cone((lx,ly,.06),.36,.3,.12,m=bz,bevel=.03); tube([(lx,ly,.1),(lx-.06,ly,1.3),(lx,ly,2.35)],.05,bz)
    cone((lx,ly,2.6),.62,.32,.72,m=mat('ls','#ffcf8a',.8,emit=1.5,emitcol='#ffb45a'),bevel=.03); light('POINT',(lx,ly-.75,2.4),45,'#ffb45a',.4)
    for (x,y,z,s) in ([(-1.6,3.6,6.0,.22),(1.9,3.4,6.15,.22)] if not por else [(-.9,3.6,8.9,.24),(1.4,3.4,9.2,.24)]): lantern((x,y,z),s,'#ffc06a',rope=HH-z,e=40)
    light('AREA',(1.5,-7,7),800,'#ffe2c0',6,(0,3,2)); light('AREA',(-4,-5,6),160,'#b0b8ff',4,(1,4,2)); 
    if por: cam((0,-11.2,3.6),(0,4,4.1),lens=40)
    else: cam((0,-9.4,3.0),(0,4,2.75),lens=34)

S=dict(school=school_bg,road=road_bg,camp=camp_bg,house=house_bg)
if __name__=='__main__':
    n,o,w,h,spp=sys.argv[1],sys.argv[2],*map(int,sys.argv[3:6]); reset(w,h,spp,False); bpy.context.scene.cycles.adaptive_threshold=.05
    S[n](o=='p'); render(f'out2/d/bg_{n}_{o}.png')
