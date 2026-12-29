from lib import *
def tix():
    g=mat('g','#ffd35f',.5,metal=.1,sheen=.4,bump=.35,bscale=24); d=mat('d','#e58a2e',.7); w=mat('w','#fff3d0',.7)
    import bmesh
    box((0,0,0),(2.3,.10,1.15),m=g,bevel=.05)
    for s in(-1,1):
        for k in range(5): ell((s*1.15,0,-.44+k*.22),(.075,.12,.075),m=mat('hole%d%d'%(s,k),'#e8a13a',.8),seg=16)
    for (a,b) in [((-.95,-.07,.44),(.95,-.07,.44)),((-.95,-.07,-.44),(.95,-.07,-.44))]:
        n=17
        for k in range(n): t=k/(n-1); ell((a[0]+(b[0]-a[0])*t,-.07,a[2]),(.035,.02,.016),m=d,seg=8)
    starm((0,-.09,0),.36,mat('s','#ff7f6b',.5,sheen=.4,bump=.3)); 
    for s in(-1,1): starm((s*.72,-.07,0),.15,w)
def starm(loc,r,m,depth=.12,puff=True):
    import bmesh
    V=[(0,-depth*1.2,0),(0,depth*.6,0)];F=[]
    for i in range(10): a=math.pi/2+i*math.pi/5; q=r if i%2==0 else r*.52; V.append((q*math.cos(a),0,q*math.sin(a)))
    for i in range(10): a=2+i;b=2+(i+1)%10; F+= [(0,a,b),(1,b,a)]
    me=bpy.data.meshes.new('star'); me.from_pydata(V,[],F); o=link(bpy.data.objects.new('star',me)); o.location=loc; me.materials.append(m)
    b=o.modifiers.new('r','REMESH'); b.mode='VOXEL'; b.voxel_size=r*.05; s=o.modifiers.new('s','SMOOTH'); s.iterations=8; s.factor=.6
    dg=bpy.context.evaluated_depsgraph_get(); me2=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data=me2
    for f in me2.polygons: f.use_smooth=True
    return o
def star():
    o=starm((0,0,1.2),1.05,mat('s','#ffc93f',.4,metal=.25,sheen=.3,emit=.35,emitcol='#ffb430'),depth=.42)
    ca=o.data.color_attributes.new('Col','FLOAT_COLOR','POINT')
    for v,c in zip(o.data.vertices,ca.data): c.color=(*lin('#ffcf4a'),1)
    felt(o,.05,60000,.005,lighten=1.5)
    for s in(-1,1): eye((s*.26,-.40,1.22),.11,'#7a3b10','open')
    tube([(-.12,-.44,.99),(0,-.47,.94),(.12,-.44,.99)],.018,mat('m','#8a3b20',.6))
def lan(on):
    d=mat('cap','#7a4a35',.5,bump=.3); g=mat('gold','#f2b84b',.3,metal=.8)
    ell((0,0,1.1),(.80,.80,.92),m=mat('gl','#ffc65a' if on else '#6f7da8',.35,sss=.3,emit=1.5 if on else 0,emitcol='#ffac3a',coat=.3))
    for k in range(8): a=k*math.pi/4+.2; tube([(.3*math.cos(a),.3*math.sin(a),1.98),(.84*math.cos(a),.84*math.sin(a),1.1),(.3*math.cos(a),.3*math.sin(a),.22)],.035,g)
    cone((0,0,2.04),.42,.22,.24,m=d,bevel=.04); cone((0,0,.16),.30,.42,.2,m=d,bevel=.04)
    tube([(-.2,0,2.14),(-.3,0,2.45),(0,0,2.68),(.3,0,2.45),(.2,0,2.14)],.04,g)
    starm((0,-.86,1.1),.34,mat('st','#fff1c0' if on else '#9aa5c8',.5,emit=2.2 if on else 0,emitcol='#fff0b8'),depth=.08)
    if on: light('POINT',(0,-2,1.2),120,'#ffb347',.4)
def sack():
    c0,c1=lin('#7a4fa8'),lin('#a377d0'); 
    o=blob([((0,0,.75),(1.0,.8,.80)),((0,0,1.35),(.66,.55,.5)),((0,0,1.75),(.42,.36,.3)),((-.3,0,2.08),(.34,.26,.24),(0,-25,0)),((.3,0,2.08),(.34,.26,.24),(0,25,0)),((0,-.05,2.12),(.32,.28,.2))],lambda p:mix(c0,c1,.4+.3*math.sin(p.x*9+p.z*1.5)*(p.z>1.2)+.25*(p.z/2)),voxel=.03,smooth=5,fur=.03,count=70000)
    tube([(.47*math.cos(t*math.pi/6),.40*math.sin(t*math.pi/6),1.72+.03*math.sin(t*2)) for t in range(12)],.06,mat('rope','#ffcf62',.6,metal=.3,bump=.6),cyclic=True)
    for s in(-1,1): tube([(s*.05,-.42,1.72),(s*.22,-.6,1.5),(s*.16,-.72,1.22)],.045,mat('rope2','#ffcf62',.6,metal=.3)); ell((s*.16,-.73,1.16),(.09,.09,.12),m=mat('ta','#ff7f6b',.8,sheen=.5))
    starm((0,-.80,.78),.30,mat('s','#ffd36b',.5,sheen=.4),depth=.10); starm((-.52,-.62,1.02),.13,mat('s2','#ffd36b',.5),depth=.05)
    box((.62,-.60,1.12),(.26,.05,.22),(0,14,-30),m=mat('patch','#2fa08f',.9,bump=.5),bevel=.03)
def piano():
    w=mat('w','#d8574e',.35,coat=.6,bump=.05); d=mat('d','#a8383f',.4,coat=.5); iv=mat('iv','#fff6e4',.3,coat=.5); bk=mat('bk','#2a2036',.3,coat=.5); g=mat('g','#f2b84b',.3,metal=.8)
    box((0,.25,1.15),(2.5,.6,1.7),m=w,bevel=.08); box((0,-.25,.95),(2.4,.75,.22),m=w,bevel=.06); box((0,.25,2.05),(2.7,.75,.14),m=d,bevel=.05); box((0,.0,.25),(2.5,.9,.2),m=d,bevel=.05)
    for s in(-1,1): cone((s*1.1,-.5,.5),.09,.12,.85,m=d,bevel=.02); box((s*1.17,-.28,1.12),(.14,.72,.22),m=d,bevel=.04)
    for k in range(10): box((-.99+k*.22,-.36,1.09),(.205,.50,.07),m=iv,bevel=.015)
    for k in (0,1,3,4,5,7,8): box((-.88+k*.22,-.25,1.15),(.11,.30,.07),m=bk,bevel=.012)
    box((0,-.09,1.62),(1.0,.05,.62),(-8,0,0),m=iv,bevel=.02)
    for i in range(3): tube([(-.4,-.15,1.78-i*.15),(.4,-.15,1.78-i*.15)],.008,bk)
    for (x,z) in [(-.25,1.74),(0,1.62),(.24,1.70)]: ell((x,-.16,z),(.05,.02,.04),m=bk,seg=12); tube([(x+.045,-.16,z),(x+.045,-.16,z+.17)],.009,bk)
    for s in(-1,1): starm((s*.9,-.08,1.62),.17,g,depth=.05)
def tutu():
    pk=mat('b','#f27a9c',.6,sheen=.7,bump=.15); g=mat('g','#ffcf62',.3,metal=.7)
    o=blob([((0,0,1.55),(.42,.30,.40)),((0,0,1.25),(.36,.27,.30)),((-.2,-.02,1.88),(.24,.24,.22)),((.2,-.02,1.88),(.24,.24,.22))],lambda q:lin('#f27a9c'),voxel=.025,smooth=5,fur=.02,count=40000)
    for s in(-1,1): tube([(s*.27,-.1,2.02),(s*.30,-.03,2.35),(s*.24,.16,2.1)],.035,pk)
    for j,(z,r,dr,c,al) in enumerate([(1.14,1.12,.05,'#ffd3df',1),(1.02,1.26,.16,'#ffb3c9',1),(.90,1.34,.30,'#ff97b6',1),(.78,1.28,.44,'#ffc4d5',1)]):
        V=[];F=[];n=240;mm=10
        for i in range(mm+1):
            t=i/mm; q=.26+(r-.26)*t
            for k in range(n): a=k/n*2*math.pi; w=t**1.4*(.085*math.sin(a*22+j*1.3)+.03*math.sin(a*9)); V.append((q*math.cos(a),q*math.sin(a)*.9,z-dr*t*t+w))
        for i in range(mm):
            for k in range(n): F.append((i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k))
        me=bpy.data.meshes.new('t'); me.from_pydata(V,[],F); [setattr(f,'use_smooth',True) for f in me.polygons]; me.materials.append(mat('tl%d'%j,c,.7,sheen=.8,sss=.2)); q=link(bpy.data.objects.new('t',me)); so=q.modifiers.new('s','SOLIDIFY'); so.thickness=.015
    tube([(.37*math.cos(t*math.pi/6),.29*math.sin(t*math.pi/6),1.17) for t in range(12)],.05,g,cyclic=True)
    starm((0,-.34,1.62),.17,g,depth=.05)
    for s in(-1,1): ell((s*.13,-.36,1.17),(.13,.05,.085),(0,s*18,0),m=pk)
def stump():
    c=mat('b','#8a6248',.95,bump=1,bscale=10); cone((0,0,.32),1.28,1.12,.66,m=c,seg=40,bevel=.06); t=mat('t','#e8c190',.8,bump=.2,bscale=12)
    cone((0,0,.66),1.08,1.06,.05,m=t,seg=40,bevel=.02)
    for r in(.3,.55,.8): tube([(r*math.cos(k*math.pi/6)*(1+.03*math.sin(k*3)),r*math.sin(k*math.pi/6),.69) for k in range(12)],.012,mat('ring','#b98a5a',.9),cyclic=True)
    rnd=random.Random(4); P=[]
    for k in range(20): a=rnd.uniform(3.3,6.1); z=rnd.uniform(.0,.62); P.append(((1.2*math.cos(a),1.2*math.sin(a),z),(rnd.uniform(.14,.3),.12,rnd.uniform(.07,.16)),(0,0,math.degrees(a)+90)))
    blob(P,lambda p:mix(lin('#4f9a4f'),lin('#a5cf62'),p.z/.6),voxel=.03,smooth=2,fur=.07,count=50000,furr=.008)
    from scenes import flower,mushroom
    mushroom((-1.15,-.8,0),.42,'#e8604f'); 
    for (x,y,q) in [(1.05,-.85,'#ff9fc0'),(.80,-1.0,'#fff0c4'),(-.72,-1.05,'#a99cff')]: flower((x,y,-.05),.2,q)
def podium():
    w=mat('w','#3f8f8a',.6,sheen=.3,bump=.15); g=mat('g','#f2b84b',.3,metal=.8); cone((0,0,.33),1.22,1.16,.6,m=w,seg=48,bevel=.05)
    cone((0,0,.65),1.22,1.22,.10,m=mat('t','#e8574f',.8,sheen=.7),seg=48,bevel=.03)
    for z in(.60,.06): tube([(1.22*math.cos(k*math.pi/8),1.22*math.sin(k*math.pi/8),z) for k in range(16)],.045,g,cyclic=True)
    for k in range(-3,4): a=R(-90+k*24); o=starm((1.2*math.cos(a),1.2*math.sin(a),.33),.17,g,depth=.05); o.rotation_euler=(0,0,a+math.pi/2)
def cloud():
    rnd=random.Random(3); blob([((k*.30,rnd.uniform(-.2,.1),.45+rnd.uniform(-.05,.14)*(1-abs(k)/6)),(.42*(1.15-abs(k)/7),.4,.36*(1.15-abs(k)/6)),(0,0,0)) for k in range(-5,6)],lambda p:mix(lin('#d9d3ff'),lin('#ffffff'),p.z/.7),voxel=.03,smooth=4,fur=.06,count=90000)
P=dict(cloud=(cloud,(0,-9,1.6),(0,0,.45),88,760),ticket=(tix,(0,-9,1.3),(0,0,0),110,900),star=(star,(0,-9,1.6),(0,0,1.2),105,700),lantern_on=(lambda:lan(1),(0,-9,1.9),(0,0,1.35),95,700),lantern_off=(lambda:lan(0),(0,-9,1.9),(0,0,1.35),95,700),sack=(sack,(0,-9,2.4),(0,0,1.15),105,760),piano=(piano,(-3.2,-9,3.2),(0,0,1.1),95,800),tutu=(tutu,(0,-9,2.6),(0,0,1.32),108,700),stump=(stump,(0,-9,2.3),(0,0,.3),92,760),podium=(podium,(0,-9,2.3),(0,0,.3),98,760))
if __name__=='__main__':
    for n in sys.argv[2:]:
        f,l,t,le,s=P[n]; q=.5 if len(sys.argv[1])<3 and int(sys.argv[1])<20 else 1; reset(int(s*q),int(s*q),int(sys.argv[1])); f(); charlights(.6 if 'lantern' in n else 1); cam(l,t,lens=le); render(f'out/{n}.png')
