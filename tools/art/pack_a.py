import sys
from lib import *
import chars
W=False                       # white-based mode
_blob=blob
def B(parts,paint,count=45000,fur=.05,voxel=.028,smooth=6,furr=.0075,**k):
    k['blush']=[(Vector(p),r,c) for p,r,c in k.get('blush',())]
    return _blob(parts,paint,voxel=voxel,smooth=smooth,fur=fur,count=count,furr=furr,**k)
def E(l,s,r=(0,0,0)): return (Vector(l),s,r)
V3=Vector
def C(h,w='#f4f0ea'): return lin(w if W else h)
def X(h,w='#f4f0ea'): return w if W else h
class G:
    "everything created inside becomes a child of one empty"
    def __init__(s,loc=(0,0,0),rot=(0,0,0),sc=1): s.t=(loc,rot,sc)
    def __enter__(s): s.old=set(bpy.data.objects.keys()); return s
    def __exit__(s,*a):
        g=link(bpy.data.objects.new('grp',None))
        for o in list(bpy.data.objects):
            if o.name not in s.old and o is not g and o.parent is None: o.parent=g
        g.location=s.t[0]; g.rotation_euler=[R(q) for q in s.t[1]]; g.scale=(s.t[2],)*3; s.g=g
def solid(o,col,fur=.03,count=9000,furr=.006,lighten=1.1):
    me=o.data; ca=me.color_attributes.get('Col') or me.color_attributes.new('Col','FLOAT_COLOR','POINT')
    c=lin(col); ca.data.foreach_set('color',[*c,1]*len(me.vertices)); felt(o,fur,count,furr,lighten=lighten); return o
def puff(poly,depth,col,loc=(0,0,0),rot=(0,0,0),vox=.02,smooth=5,fur=.03,count=9000,emit=0):
    "extruded xz polygon facing -y, softened to felt"
    n=len(poly); V=[(x,-depth/2,z) for x,z in poly]+[(x,depth/2,z) for x,z in poly]
    F=[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)]
    me=bpy.data.meshes.new('p'); me.from_pydata(V,[],F)
    import bmesh
    bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm,faces=bm.faces[:]); bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]); bm.to_mesh(me); bm.free()
    o=link(bpy.data.objects.new('puff',me))
    b=o.modifiers.new('r','REMESH'); b.mode='VOXEL'; b.voxel_size=vox; s=o.modifiers.new('s','SMOOTH'); s.iterations=smooth; s.factor=.5
    dg=bpy.context.evaluated_depsgraph_get(); m2=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data=m2
    for f in m2.polygons: f.use_smooth=True
    m2.materials.clear(); m2.materials.append(mat('pf',col,.85,sheen=.4,emit=emit))
    if fur: solid(o,col,fur,count)
    o.location=loc; o.rotation_euler=[R(a) for a in rot]; return o
def circ(r,n=40,a0=0): return [(r*math.cos(a0+i*2*math.pi/n),r*math.sin(a0+i*2*math.pi/n)) for i in range(n)]
def star(loc,r,col='#ffcf4a',depth=.12,emit=.3,rot=(0,0,0),fur=.02,count=3000):
    p=[]
    for i in range(10): a=math.pi/2+i*math.pi/5; q=r if i%2==0 else r*.55; p.append((q*math.cos(a),q*math.sin(a)))
    return puff(p,depth,col,loc,rot,vox=max(.012,r*.06),smooth=4,fur=fur,count=count,emit=emit)
def heartp(r): return [(r*.0625*16*math.sin(t)**3,r*.0625*(13*math.cos(t)-5*math.cos(2*t)-2*math.cos(3*t)-math.cos(4*t))) for t in [i*2*math.pi/48 for i in range(48)]]
def ear(b,t,r0,thin,n=7,r1=.035): b,t=V3(b),V3(t); return [E(b.lerp(t,k/(n-1)),(r0*(1-k/(n-1))+r1,(r0*(1-k/(n-1))+r1)*thin,r0*.5)) for k in range(n)]
def eyes(H,x,y,z,r,iris,yaw=16,mode='open',look=(0,0),lash=False,tilt=7):
    for s in(-1,1): eye(V3(H)+V3((s*x,y,z)),r,'#2b2230' if W else iris,mode,look=(-s*.06+look[0],look[1]),tilt=s*tilt,yaw=s*yaw,side=s,lash=lash)
def whisk(H,x0,x1,y,z,col='#fffaf0'):
    wm=mat('wh',X(col,'#77736e'),.5)
    for s in(-1,1):
        for k in range(3): tube([H+V3((s*x0,y,z-.05*k)),H+V3((s*(x0+x1)/2,y-.05,z+.04-.09*k)),H+V3((s*x1,y+.03,z+.05-.15*k))],.011,wm,taper=[1,.8,.3])
def ring(c,rx,ry,r,m,n=12,dz=0): tube([V3(c)+V3((rx*math.cos(t*2*math.pi/n),ry*math.sin(t*2*math.pi/n),dz*math.sin(t*2*math.pi/n))) for t in range(n)],r,m,cyclic=True)
BL='#ff7d86'
def blush(H,x,y,z,r=.16): return [] if W else [(V3(H)+V3((s*x,y,z)),r,BL) for s in(-1,1)]
def clr(H,x,y,z,r): return [(V3(H)+V3((s*x,y,z)),r) for s in(-1,1)]
SIT=[E((0,.05,.72),(.52,.48,.68)),E((0,0,1.1),(.40,.38,.42)),E((-.42,.05,.36),(.32,.46,.36)),E((.42,.05,.36),(.32,.46,.36)),
     E((-.2,-.42,.55),(.15,.16,.5)),E((.2,-.42,.55),(.15,.16,.5)),E((-.2,-.52,.13),(.18,.24,.13)),E((.2,-.52,.13),(.18,.24,.13)),E((-.54,-.38,.12),(.18,.26,.12)),E((.54,-.38,.12),(.18,.26,.12))]

# ---------------- animals
def dog():
    base,dk,cr=C('#d9995a'),C('#6b3a20','#c4beb8'),C('#fff1dc','#ffffff'); H=V3((0,-.2,1.68))
    def paint(p):
        q=p-H; c=base
        if q.length<1.05 and p.z>H.z-.6:
            m=sstep(.44,.30,math.hypot(q.x*.95,(q.z+.24)*1.05)) if q.y<-.3 else 0
            m=max(m,sstep(.13,.07,abs(q.x)) if q.y<-.15 and q.z<.5 and q.z>-.1 else 0); c=mix(c,cr,m)
            if q.y<-.15: c=mix(c,dk,.95*sstep(.31,.26,math.hypot(q.x-.30,q.z-.10)))
            return c
        if p.y<-.1: c=mix(c,cr,sstep(1.2,.7,p.x*p.x/.09+(p.z-.95)**2/.16))
        if p.z<.22 and p.y<-.2: c=mix(c,cr,sstep(.26,.14,p.z))
        if p.x>.7 and p.z>1.0: c=mix(c,cr,sstep(1.0,1.15,p.z))
        return c
    tail=[('path',[(.3,.45,.3),(.82,.4,.42),(1.05,.3,.85),(.98,.25,1.25)],.15,.10)]
    B(SIT+tail+[E(H,(.66,.58,.58)),E(H+V3((0,-.44,-.20)),(.36,.34,.25)),E(H+V3((-.14,-.56,-.25)),(.19,.18,.15)),E(H+V3((.14,-.56,-.25)),(.19,.18,.15))],paint,55000,fur=.06,
      clear=clr(H,.27,-.53,.10,.20)+[(H+V3((0,-.76,-.12)),.14)],blush=blush(H,.5,-.38,-.14))
    for s in(-1,1): B([('path',[H+V3((s*.40,.02,.46)),H+V3((s*.72,-.04,.40)),H+V3((s*.86,-.12,.0)),H+V3((s*.84,-.16,-.42))],lambda t:.13+.10*t if t<.8 else .21-.12*(t-.8),0)],lambda p:dk,14000,fur=.06,name='ear')
    eyes(H,.27,-.535,.10,.175,'#8a4f22')
    ell(H+V3((0,-.78,-.10)),(.135,.09,.095),m=mat('n','#1c1418',.2,coat=1))
    mm=mat('mo','#2a1a1c',.6); z=H+V3((0,-.76,-.29))
    for s in(-1,1): tube([z+V3((0,-.01,.09)),z+V3((s*.02,-.01,.0)),z+V3((s*.12,.0,-.05)),z+V3((s*.24,.09,.02))],.018,mm)
    ell(z+V3((0,.02,-.15)),(.095,.045,.15),(12,0,0),m=mat('tg',X('#ff7d92','#a8a29d'),.45,coat=.3))
    n=H+V3((0,.05,-.58)); ring(n,.38,.36,.06,mat('co',X('#d8433f','#98938e'),.7,sheen=.3)); ell(n+V3((0,-.44,-.10)),.10,m=mat('go',X('#ffc64a','#7d7873'),.25,metal=.7))
def mouse():
    base,pk,cr=C('#8f97a8'),C('#ffa3ad','#d9d2cd'),C('#f3f2f7','#ffffff'); H=V3((0,-.22,1.34))
    def paint(p):
        q=p-H; c=base
        if q.z>.18 and abs(q.x)>.30 and q.y<.16:
            k=math.hypot(abs(q.x)-.66,q.z-.56)
            if q.y<.09: c=mix(c,pk,sstep(.36,.30,k))
        if q.length<1 and p.z>H.z-.5:
            if q.y<-.35: c=mix(c,cr,sstep(.34,.22,math.hypot(q.x,q.z+.24)))
            return c
        if p.y<-.1: c=mix(c,cr,sstep(1.2,.8,p.x*p.x/.10+(p.z-.5)**2/.15))
        if p.z<.17 and p.y<-.35: c=mix(c,pk,.9)
        return c
    b=[E((0,.05,.5),(.48,.46,.52)),E((0,-.05,.85),(.34,.32,.34)),E((-.27,-.42,.10),(.17,.28,.11)),E((.27,-.42,.10),(.17,.28,.11))]
    for s in(-1,1): b+=[('path',[(s*.34,-.12,.82),(s*.42,-.38,.70),(s*.16,-.52,.66)],.10,.085)]
    h=[E(H,(.56,.52,.48)),E(H+V3((0,-.38,-.14)),(.30,.32,.23)),E(H+V3((0,-.60,-.12)),(.15,.15,.13))]
    for s in(-1,1): h+=[E(H+V3((s*.66,.08,.56)),(.46,.10,.46),(0,0,s*8)),E(H+V3((s*.4,.06,.32)),(.18,.12,.18))]
    B(b+h,paint,50000,fur=.045,clear=clr(H,.235,-.46,.08,.18)+[(H+V3((0,-.76,-.1)),.11)],blush=blush(H,.42,-.34,-.13,.14))
    eyes(H,.235,-.47,.08,.16,'#3a2a3a')
    ell(H+V3((0,-.77,-.08)),(.095,.08,.075),m=mat('n',X('#ff6f86','#3a3338'),.3,coat=.6)); chars.mouth(H+V3((0,-.70,-.25)),.10,open=False,r=.015)
    for s in(-1,1): box(H+V3((s*.034,-.70,-.31)),(.06,.03,.09),m=mat('to','#ffffff',.4),bevel=.015)
    whisk(H,.20,.72,-.62,-.10,'#fffaf0')
    tube([(.2,.42,.16),(.7,.45,.12),(1.12,.2,.22),(1.22,.05,.62),(1.02,.0,.92),(1.12,-.02,1.22),(1.36,-.02,1.26)],.06,mat('tl',X('#ff9ca8','#cfc8c2'),.7,sheen=.3),taper=[1.4,1.2,1,.9,.75,.6,.3])
def rabbit():
    base,pk,cr=C('#b98a62'),C('#ffb0b6','#d9d2cd'),C('#fff6ea','#ffffff'); H=V3((0,-.2,1.52))
    def paint(p):
        q=p-H; c=base
        if q.z>.55:
            if q.y<.02 and abs(abs(q.x)-(.24+.12*(q.z-.5)))<.085 and q.z<1.42: c=mix(c,pk,.95)
            return c
        if q.length<1 and p.z>H.z-.52:
            if q.y<-.3: c=mix(c,cr,sstep(.36,.26,math.hypot(q.x*.9,q.z+.22)))
            return c
        if p.y<-.1: c=mix(c,cr,sstep(1.2,.8,p.x*p.x/.11+(p.z-.55)**2/.20))
        if p.z<.2 and p.y<-.5: c=mix(c,cr,sstep(-.5,-.62,p.y))
        if p.x>.5 and p.y>.2 and p.z<.75: c=mix(c,cr,sstep(.5,.6,p.x))
        return c
    b=[E((0,.05,.58),(.52,.50,.58)),E((0,-.02,.98),(.38,.36,.38)),E((-.42,-.02,.32),(.28,.42,.32)),E((.42,-.02,.32),(.28,.42,.32)),E((-.36,-.52,.12),(.19,.38,.13)),E((.36,-.52,.12),(.19,.38,.13)),E((.62,.42,.42),(.25,.25,.25))]
    for s in(-1,1): b+=[('path',[(s*.36,-.12,.95),(s*.42,-.38,.78),(s*.17,-.50,.70)],.12,.105)]
    h=[E(H,(.60,.55,.52)),E(H+V3((-.17,-.42,-.18)),(.24,.22,.19)),E(H+V3((.17,-.42,-.18)),(.24,.22,.19))]
    for s in(-1,1): h+=[('path',[H+V3((s*.22,.05,.38)),H+V3((s*.27,.04,.85)),H+V3((s*.38,.0,1.48))],lambda t:.12+.075*math.sin(min(1,t*1.02)*math.pi*.93),0)]
    B(b+h,paint,55000,fur=.055,clear=clr(H,.25,-.49,.07,.19)+[(H+V3((0,-.63,-.1)),.10)],blush=blush(H,.44,-.36,-.16,.14))
    eyes(H,.25,-.50,.07,.17,'#6a3b22')
    ell(H+V3((0,-.64,-.09)),(.085,.06,.06),m=mat('n',X('#f0647c','#3a3338'),.3,coat=.6)); chars.mouth(H+V3((0,-.64,-.20)),.11,r=.015)
    for s in(-1,1): box(H+V3((s*.047,-.635,-.29)),(.085,.04,.14),m=mat('to','#ffffff',.35),bevel=.02)
    whisk(H,.27,.74,-.58,-.13)
def frog():
    base,dk,cr=C('#6cc04a'),C('#2f8a3a','#cfcac4'),C('#f4f3b0','#ffffff')
    def paint(p):
        c=base
        if p.y<-.2 and abs(p.x)<.62 and p.z<.86: c=mix(c,cr,sstep(1.1,.85,(p.x/.52)**2+((p.z-.45)/.46)**2))
        if p.y<-.3 and p.z>.7 and p.z<1.0: c=mix(c,cr,sstep(.93,.87,p.z+.18*p.x*p.x*-1))
        for (x,y,z,r) in [(-.25,-.3,1.40,.10),(.05,-.35,1.42,.08),(.3,-.25,1.38,.07),(-.92,-.05,.62,.11),(.92,-.05,.62,.11),(-.98,-.2,.38,.08),(.98,-.2,.38,.08),(-.78,-.12,.78,.07),(.78,-.12,.78,.07)]:
            c=mix(c,dk,.85*sstep(r,r*.7,(p-V3((x,y,z))).length*.85))
        return c
    b=[E((0,.1,.55),(.66,.58,.50)),E((0,-.18,1.02),(.78,.58,.44))]
    for s in(-1,1):
        b+=[E((s*.44,-.18,1.44),(.27,.25,.27)),E((s*.76,.1,.44),(.32,.50,.40)),E((s*.80,-.28,.13),(.22,.36,.12)),('path',[(s*.44,-.30,.75),(s*.50,-.55,.45),(s*.36,-.66,.12)],.14,.11)]
        for a in(-1,0,1):
            b+=[('path',[(s*.86,-.45,.09),(s*.86+a*.20,-.78,.07)],.075,.085),('path',[(s*.36,-.66,.09),(s*.36+a*.14,-.86,.065)],.06,.07)]
    B(b,paint,38000,fur=.022,clear=[((s*.44,-.38,1.47),.20) for s in(-1,1)],blush=[] if W else [((s*.60,-.52,.98),.14,'#ff8f7a') for s in(-1,1)])
    for s in(-1,1): eye((s*.44,-.36,1.47),.21,X('#f2b21c','#2b2230'),look=(-s*.06,0),tilt=0,yaw=s*8,side=s); ell((s*.07,-.76,1.14),(.02,.02,.02),m=mat('ns','#1f5a2a' if not W else '#55504c',.5))
    tube([(-.56,-.56,1.04),(-.38,-.70,.93),(0,-.765,.885),(.38,-.70,.93),(.56,-.56,1.04)],.028,mat('mo',X('#1d4a26','#2b2230'),.6),taper=[.7,1,1,1,.7])
def fish():
    base,dk,fin=C('#ff8a2a'),C('#e0561c','#c9c4be'),C('#ffcf3a','#dbd6d0')
    def paint(p):
        c=base; x,z=p.x,p.z
        if x>-.38 and x<.9:
            r=round((x+.1)/.17); zz=z+(.11 if r%2 else 0); dz=zz-.22*round(zz/.22); dx=x+.1-r*.17
            c=mix(c,dk,.75*sstep(.035,.012,abs(math.hypot(dx-.04,dz)-.10))*(dx>0))
        c=mix(c,C('#ffe6b0','#ffffff'),.8*sstep(-.25,-.55,z)); c=mix(c,dk,.8*sstep(.05,.02,abs(math.hypot(x+1.0,z*.8)-.68)) if abs(z)<.52 else 0)
        return c
    with G((0,0,1),(0,0,24)):
        B([E((0,0,0),(1.0,.44,.70)),E((-.35,0,0),(.66,.46,.62)),E((.80,0,0),(.38,.20,.28)),E((-.98,-.02,-.06),(.13,.17,.10)),E((-.96,-.02,-.19),(.12,.15,.08))],paint,42000,fur=.03,clear=[((-.52,-.42,.18),.24)],blush=[] if W else [((-.62,-.42,-.18),.15,'#ff5d5d')])
        def fp(p): return mix(fin,dk,.55*max(0,math.sin(math.atan2(p.z,p.x-.7 if p.x>.7 else 9)*22)) if p.x>.95 else .5*max(0,math.sin(p.x*34+p.z*9)))
        T=[]
        for a in(-46,-28,28,46): T.append(E((1.02+.42*math.cos(R(a)),0,.52*math.sin(R(a))*1.15),(.50,.075,.20),(0,-a,0)))
        B(T+[E((1.0,0,0),(.24,.10,.18))],fp,16000,fur=.03,name='tail')
        B([E((x,0,.66+.18*math.sin((x+.5)*2.8)),(.17,.07,.32),(0,24,0)) for x in(-.35,-.15,.05,.25,.45)]+[E((.05,0,-.72),(.16,.07,.26),(0,150,0)),E((.22,0,-.68),(.15,.07,.24),(0,140,0))],fp,16000,fur=.03,name='dors')
        with G((.02,-.44,-.12),(28,18,-26)): B([E((.18,0,.10),(.28,.06,.10),(0,-25,0)),E((.2,0,0),(.30,.06,.10)),E((.18,0,-.10),(.28,.06,.10),(0,25,0))],fp,7000,fur=.025,name='pec')
        eye((-.52,-.44,.18),.23,X('#2f86c9','#2b2230'),look=(-.08,0),tilt=0,yaw=-14,side=-1)
        tube([(-1.08,-.07,-.12),(-.94,-.24,-.16),(-.78,-.37,-.10)],.022,mat('mo',X('#8a2f18','#2b2230'),.6))
def bird():
    base,dk,cr=C('#3f9be8'),C('#2467b8','#cbc6c0'),C('#fff3d6','#ffffff'); bk=mat('bk',X('#ffab2e','#8b8680'),.45,coat=.4)
    H=V3((0,-.22,1.52))
    def paint(p):
        q=p-H; c=base
        if p.y<-.1: c=mix(c,cr,sstep(1.1,.85,(p.x/.42)**2+((p.z-.80)/.42)**2))
        if p.y<-.3: c=mix(c,cr,.95*max(sstep(.26,.20,math.hypot(abs(q.x)-.22,q.z+.02)),0))
        if p.y>.6: c=mix(c,dk,.8)
        return c
    with G((0,0,0),(0,0,-16)):
        b=[E((0,.05,.86),(.56,.60,.54)),E((0,-.10,1.2),(.45,.44,.42)),E(H,(.52,.48,.47))]
        for i,a in enumerate((-16,0,16)): b.append(('path',[H+V3((0,-.02,.42)),H+V3((.05*(i-1),-.01,.56)),H+V3((.17*(i-1),.04,.74-.10*abs(i-1)))],.085,.03))
        for a in(-1,0,1): b.append(E((.16*a,.86,.80),(.12,.46,.07),(18,0,-a*13)))
        B(b,paint,45000,fur=.045,clear=clr(H,.22,-.42,.05,.19)+[(H+V3((0,-.5,-.1)),.12)],blush=blush(H,.37,-.34,-.13,.12))
        for s in(-1,1):
            P=[]
            for (a,L,w) in [(58,.95,.15),(36,1.0,.16),(14,.88,.16),(-8,.68,.15)]: a_=R(a); P.append(E((s*(.42+L*.5*math.cos(a_)),.10,1.02+L*.5*math.sin(a_)),(L*.55,.075,w),(0,-s*a,0)))
            B(P,lambda p:mix(base,dk,sstep(.70,1.05,math.hypot(abs(p.x)-.35,p.z-1.0)*1.25)),17000,fur=.04,name='wing')
            for dy in(0,): tube([(s*.18,-.05,.42),(s*.20,-.08,.10)],.045,bk)
            for a in(-1,0,1): tube([(s*.20,-.08,.08),(s*.20+a*.13,-.30,.05)],.045,bk,taper=[1,.8])
        eyes(H,.22,-.425,.05,.165,'#3b2a20',yaw=14)
        with G(H+V3((0,-.47,-.09)),(0,0,0)): o=cone((0,-.19,-.03),.19,.015,.46,(100,0,0),bk); o.scale=(1,.85,1); 
def horse():
    base,mn,hf,cr=C('#b5672f'),X('#43241a','#b7b1ab'),C('#3a2a26','#8d8883'),C('#fff1de','#ffffff')
    mm=[mat('mn%d'%i,c,.85,sheen=.5,bump=.6,bscale=38) for i,c in enumerate([mn,X('#5c3322','#c4beb8')])]
    legs=[(-.27,-.35),(.27,-.42),(-.27,1.05),(.27,1.0)]
    def paint(p):
        c=mix(base,cr,sstep(.52,.44,p.z)*(1 if p.y<.3 else 1)); return mix(c,hf,sstep(.24,.19,p.z))
    def lock(P,i,r=.085): tube(P,r,mm[i%2],taper=[.7,1.15,1,.75,.15][:len(P)])
    with G((0,0,0),(0,0,-58)):
        b=[E((0,.35,1.22),(.45,.86,.45)),E((0,-.22,1.28),(.42,.42,.46)),E((0,.95,1.26),(.44,.42,.46)),('path',[(0,-.30,1.35),(0,-.58,1.80),(0,-.72,2.2)],.36,.27)]
        for x,y in legs: b+=[('path',[(x,y,1.1),(x,y-.03,.6),(x,y,.14)],.20,.125),E((x,y-.03,.12),(.165,.18,.13))]
        B(b,paint,45000,fur=.035)
        rnd=random.Random(5)
        for i in range(22):
            k=i/21; q=V3((0,-.62,2.62)).lerp(V3((0,.10,1.62)),k)+V3((0,.14*math.sin(k*3.1),0)); f=.02*(-1)**i
            for s in((-1,1) if i%2 else (-1,)): lock([q,q+V3((s*.14,.05,.06)),q+V3((s*(.30+f),.04,-.16)),q+V3((s*(.35+f),.02,-.36)),q+V3((s*(.33-f),-.02,-.54))],i)
        T=V3((0,1.30,1.45))
        for i in range(9):
            u,w=rnd.uniform(-.14,.14),rnd.uniform(-.1,.1); lock([T,T+V3((u,.22,.12)),T+V3((u,.42+w,-.18)),T+V3((u*1.3,.46+w,-.62)),T+V3((u*1.2,.36+w,-1.02+w))],i,.10)
        HD=V3((0,-.80,2.34))
        with G(HD,(0,0,24)):
            def hp(p):
                c=base; c=mix(c,C('#f6cfae','#e6e1db'),sstep(-.36,-.50,p.z+.25*(p.y+.3)*0))
                if p.y<-.1: c=mix(c,cr,sstep(.10,.06,abs(p.x))*sstep(-.42,-.36,p.z)*sstep(.40,.3,p.z))
                if p.z>.42 and p.y<.0 and abs(p.x)>.1: c=mix(c,C('#ffb8a0','#d9d2cd'),.8*sstep(.09,.05,abs(abs(p.x)-.29)))
                return c
            h=[E((0,0,.06),(.42,.42,.42)),('path',[(0,-.14,0),(0,-.36,-.28),(0,-.50,-.56)],.36,.26),E((0,-.54,-.60),(.29,.25,.22))]
            for s in(-1,1): h+=ear((s*.25,.04,.36),(s*.33,.02,.80),.14,.6)
            B(h,hp,28000,fur=.03,clear=clr((0,0,0),.30,-.30,.06,.17),name='head')
            for s in(-1,1): eye((s*.285,-.315,.07),.165,X('#7a4420','#2b2230'),look=(-s*.06,0),tilt=s*5,yaw=s*30,side=s,lash=True); ell((s*.13,-.765,-.53),(.045,.03,.055),(0,s*20,0),m=mat('ns','#5a3024' if not W else '#4a4542',.6))
            tube([(-.17,-.70,-.68),(-.08,-.765,-.735),(.08,-.765,-.735),(.17,-.70,-.68)],.018,mat('mo','#4a2620' if not W else '#2b2230',.6))
            for i,x in enumerate((-.14,-.03,.08,.17)): lock([V3((x*.4,.0,.46)),V3((x*.8,-.26,.50)),V3((x*1.1,-.41,.40)),V3((x*1.2,-.47,.27))],i,.08)
def unicorn_w():
    M={'#fdf3f1':'#f4f0ea','#e9cfe6':'#dcd7d2','#c78bd0':'#a9a39e','#ffd9e2':'#e9e4df','#f9a9c0':'#d9d2cd','#f27aa8':'#e6dfe0','#b678e0':'#dad4de','#6fb2f0':'#d3dae0','#ffc9dd':'#f2ebe6','#7a55c9':'#2b2230','#ffe27a':'#e8e2da','#f2703f':'#a9a39e','#ffcf62':'#ffc840'}
    patched(lambda:chars.unicorn('a'),M,.045)
def patched(f,M,fur):
    ol,om,ob,oe=chars.lin,chars.mat,chars.blob,chars.eye; sh=dict(a=0)
    chars.lin=lambda h:ol(M.get(h,h)); chars.mat=lambda n,c=None,*a,**k:om(n,M.get(c,c),*a,**{q:(M.get(v,v) if isinstance(v,str) else v) for q,v in k.items()})
    chars.eye=lambda l,r,i,*a,**k:oe(l,r,M.get(i,i),*a,**k)
    def nb(*a,**k): k.update(count=55000,furr=.0075,blush=()); return ob(*a,**k)
    chars.blob=nb
    try: f()
    finally: chars.lin,chars.mat,chars.blob,chars.eye=ol,om,ob,oe
def cat_w(): patched(lambda:chars.cat('a'),{'#f0923e':'#f4f0ea','#c85f1e':'#bdb7b1','#fff0da':'#ffffff','#ff9fa6':'#d9d2cd','#5fae4a':'#2b2230','#e8657a':'#3a3338','#2f7f86':'#98938e','#ffc64a':'#7d7873','#fffaf0':'#77736e'},.07)
def snail_(slow=False):
    sk,cr=lin('#f0c27a'),lin('#fff0cc')
    with G((0,0,0),(0,0,14)):
        def pt(p): return mix(sk,cr,sstep(.16,.06,p.z)*.9 if p.x>-.9 else 0)
        B([('path',[(1.45,0,.08),(.9,0,.14),(0,0,.18),(-.7,0,.20)],.06,.24),E((.2,0,.12),(1.0,.36,.17)),('path',[(-.55,0,.2),(-.95,-.02,.4),(-1.05,-.05,.85)],.27,.27),E((-1.07,-.08,1.0),(.38,.35,.35)),
           ('path',[(-1.20,-.1,1.2),(-1.32,-.14,1.62)],.065,.06),('path',[(-.92,-.1,1.2),(-.80,-.14,1.62)],.065,.06)],pt,36000,fur=.03,blush=[((-1.28,-.36,.93),.10,BL),((-.84,-.40,.93),.10,BL)])
        for x in(-1.33,-.79): eye((x,-.17,1.72),.19,'#4a9a5a',look=(-.05,0),yaw=-6,tilt=0,side=-1,flat=.75)
        tube([(-1.24,-.42,.93),(-1.17,-.46,.87),(-1.02,-.47,.86),(-.93,-.44,.92)],.022,mat('mo','#6a3020',.6))
        S=V3((.28,0,.98)); pts=[];tp=[];n=40
        for i in range(n): k=i/(n-1); a=.7-k*2.65*2*math.pi+math.pi*.0; r=.66*(1-k)**1.05+.02; pts.append(S+V3((r*math.cos(a),-.30*k-.04,r*math.sin(a)))); tp.append((1-k)*.78+.24)
        ell(S+V3((0,.02,0)),(.80,.34,.80),m=mat('s0','#a8402f',.8,sheen=.4,bump=.4)); 
        tube(pts,.235,mat('s1','#f0705a',.75,sheen=.5,bump=.5,bscale=26),taper=tp)
        tube([p+V3((0,-.235*t*.93,0)) for p,t in zip(pts,tp)],.035,mat('s2','#ffd9a0',.8,sheen=.4))
    if slow:
        m=mat('tr','#5fbdf0',.12,coat=1,emit=.2)
        for i,(x,r) in enumerate([(1.80,.30),(2.36,.25),(2.82,.19),(3.16,.13)]): ell((x,.42+.12*(x-1.7),.03),(r,r*.8,.05),m=m)
def snail(): snail_()
def slow(): snail_(True)
def streaks(L,col='#ffffff',emit=.5,r=.045):
    for (x,y,z,l) in L: tube([(x,y,z),(x+l*.5,y,z),(x+l,y,z)],r,mat('sk',col,.7,emit=emit),taper=[1.1,1,.1])
def fast():   # rabbit at full stretch, running to the left
    base,pk,cr=lin('#b98a62'),lin('#ffb0b6'),lin('#fff6ea')
    def paint(p):
        c=base
        if p.z<.80 and abs(p.y)<.4 and p.x>-.6 and p.x<.7: c=mix(c,cr,sstep(.80,.68,p.z))
        if p.x>1.02 and p.z>.95: c=mix(c,cr,.95)
        if p.x<-1.45 and p.z<.62 or p.x>1.35 and p.z<.5: c=mix(c,cr,.9)
        return c
    with G((0,0,.15),(0,0,12)):
        B([E((0,0,.98),(.85,.42,.40),(0,-4,0)),E((.62,0,1.0),(.48,.44,.46)),E((-.6,0,1.08),(.40,.38,.40)),E((1.18,.05,1.22),(.22,.22,.22)),
           ('path',[(-.70,-.24,.95),(-1.15,-.28,.72),(-1.62,-.28,.66)],.17,.12),('path',[(-.65,.24,.95),(-1.05,.26,.80),(-1.5,.26,.86)],.17,.12),
           ('path',[(.75,-.28,.85),(1.15,-.32,.52),(1.68,-.30,.40)],.25,.12),('path',[(.75,.28,.85),(1.10,.30,.60),(1.55,.30,.58)],.25,.12)],paint,42000,fur=.045)
        with G((-1.05,-.12,1.50),(0,-6,-38)):
            def hp(p):
                c=base
                if p.z>.3 and p.y>.3 and abs(abs(p.x)-.24)<.08 and p.z>.45: c=mix(c,pk,.0)
                if p.y<-.3: c=mix(c,cr,sstep(.36,.26,math.hypot(p.x*.9,p.z+.22)))
                return c
            h=[E((0,0,0),(.56,.52,.49)),E((-.15,-.40,-.17),(.23,.21,.18)),E((.15,-.40,-.17),(.23,.21,.18))]
            for s in(-1,1): h+=[('path',[(s*.20+.05,.12,.34),(s*.22+.42,.50,.62),(s*.22+.85,.98,.76)],lambda t:.12+.075*math.sin(t*math.pi*.93),0)]
            B(h,hp,26000,fur=.045,clear=clr((0,0,0),.235,-.46,.07,.18),blush=blush((0,0,0),.42,-.34,-.15,.13))
            for s in(-1,1): eye((s*.235,-.47,.07),.16,'#6a3b22',look=(-.10,0),tilt=s*7,yaw=s*16,side=s)
            ell((0,-.60,-.08),(.08,.06,.055),m=mat('n','#f0647c',.3)); chars.mouth(V3((0,-.60,-.19)),.12,open=True,r=.015)
    streaks([(1.75,-.2,1.55,1.1),(1.95,-.2,1.22,1.5),(2.05,-.2,.90,1.15),(1.95,-.2,.35,1.25)],'#58b4f2',.35,.075)
    B([E((1.75+.27*i,-.1,.12+.05*(i%2)),(.24-.035*i,.2,.19-.03*i)) for i in range(4)],lambda p:lin('#efe3cf'),9000,fur=.06,name='dust')

# ---------------- colour props
def yarn_w():
    global W
    rnd=random.Random(7); m=[mat('y%d'%i,c,.9,sheen=.5,bump=.9,bscale=60) for i,c in enumerate(['#f4f0ea','#ebe6df','#fbf8f3'])]
    ell((0,0,1),.90,m=m[1])
    dirs=[(0,-.35,1),(1,-.5,.35),(-.75,-.75,.5),(.35,-.9,-.6),(-1,-.1,.1),(.1,-1,.35),(-.4,.2,-1),(.8,.5,.4)]
    for j,d in enumerate(dirs):
        ax=V3(d).normalized(); q=ax.to_track_quat('Z','Y')
        for i in range(-3,4):
            h=i*.105; r=math.sqrt(.93**2-h*h)+.022*(j%4); 
            tube([V3((0,0,1))+q@V3((r*math.cos(t*math.pi/8),r*math.sin(t*math.pi/8),h)) for t in range(16)],.056,m[(i+j)%3],cyclic=True,res=3)
    tube([(.30,-.62,.42),(.62,-.80,.12),(.98,-.80,.06),(1.35,-.6,.06),(1.55,-.85,.06),(1.30,-1.05,.06),(1.12,-.86,.06),(1.45,-.72,.12),(1.85,-.9,.06)],.056,m[0])
def balloon_w():
    ell((0,0,2.0),(.92,.92,1.08),m=mat('bl','#f6f3ee',.18,coat=1,sss=.1),seg=64)
    cone((0,0,.90),.15,.05,.16,m=mat('bl2','#e6e1da',.3,coat=.6)); ell((-.36,-.80,2.42),(.14,.05,.24),(0,28,0),m=mat('hl','#ffffff',.3,emit=1.2))
    tube([(0,0,.85),(.10,0,.55),(-.12,0,.2),(.12,0,-.15),(-.08,0,-.5),(.05,0,-.8)],.03,mat('st','#cfcac4',.8))
def bow_w():
    w,g=lin('#f4f0ea'),lin('#c9c4be')
    def paint(p): 
        k=abs(math.sin(math.atan2(p.z-1,abs(p.x))*9)); return mix(w,g,.55*sstep(.35,.0,k)*sstep(.95,.35,abs(p.x)))
    for s in(-1,1):
        P=[]
        for i in range(22):
            t=i/21*2*math.pi; q=.5-.5*math.cos(t); r=1.1*q; z=.52*math.sin(t)*q**.6; P.append(E((s*(.12+r),0,1+z*1.05),(.11,.27*(.5+.5*q)+.05,.11)))
        P+=[E((s*(.45+.12*k),.10,1),(.25,.07,.10+.075*k)) for k in range(5)]
        B(P,paint,22000,fur=.03,voxel=.026,name='loop')
        B([E((s*(.12+.10*i),-.02,.86-.15*i),(.10+.028*i,.085,.13),(0,-s*32,0)) for i in range(7)],lambda p:mix(w,g,.25*(math.sin(p.x*30)>.5)),11000,fur=.03,name='tail')
    B([E((0,-.16,1),(.23,.22,.25))],lambda p:lin('#ffffff'),6000,fur=.03)
def pencil(L):
    r=.26; y=mat('pb','#ffc22e',.45,coat=.4); y2=mat('pb2','#f09a1c',.45,coat=.4); wd=mat('wd','#f3cfa0',.8,bump=.2); ld=mat('ld','#2b2733',.4); fe=mat('fe','#aebbd0',.3,metal=.6); er=mat('er','#ff7f95',.8,sheen=.4)
    x0=-L/2; tip=.42; e=.16; f=.13; bl=L-tip-e-f
    o=cone((x0+tip/2,0,0),.02,r*.97,tip,(0,90,0),wd,smooth=True); o=cone((x0+.075,0,0),.0,r*.35,.17,(0,90,0),ld)
    cone((x0+tip+bl/2,0,0),r,r,bl,(0,90,0),y,seg=6,smooth=False,bevel=.02)
    cone((x0+tip+bl+f/2,0,0),r*.98,r*.98,f,(0,90,0),fe)
    for k in(-1,1): ring_=tube([(x0+tip+bl+f/2+k*.045,r*math.cos(t*math.pi/4),r*math.sin(t*math.pi/4)) for t in range(8)],.018,fe,cyclic=True)
    ell((x0+tip+bl+f+e*.35,0,0),(e*.65,r*.94,r*.94),m=er)
def pencil_long(): pencil(4.8)
def pencil_short(): pencil(1.2)

# ---------------- signs
WD,WD2='#8a5a3a','#b57f4e'
def arrowp(s=1): return [(x*s,z*s) for x,z in [(-.92,-.22),(.02,-.22),(.02,-.60),(.95,0),(.02,.60),(.02,.22),(-.92,.22)]]
def sign(rot):
    w=mat('w',WD,.8,bump=.8,bscale=9); w2=mat('w2','#6b4229',.85,bump=.8,bscale=9)
    cone((0,.12,.75),.13,.11,3.3,m=w2,seg=20,bevel=.03); 
    for i,z in enumerate((-.52,0,.52)): box((0,0,1.85+z*1.42),(2.5,.16,.70),m=w,bevel=.07)
    puff(arrowp(1.12),.22,'#ffc400',(0,-.17,1.85),(0,-rot,0),vox=.028,smooth=4,fur=.02,count=5000,emit=.55)
    for x in(-1.1,1.1):
        for z in(-.74,.74): ell((x,-.09,1.85+z),.05,m=mat('nl','#d9b48a',.4,metal=.6))
    B([E((.22*i,-.12*(i%2),-.86+.04*(i%2)),(.24,.24,.17)) for i in(-2,-1,0,1,2)],lambda p:mix(lin('#3f9a4f'),lin('#9ad65a'),(p.z+1)/.4),12000,fur=.10,furr=.011)
def arrow_right(): sign(0)
def arrow_left(): sign(180)
def arrow_up(): sign(90)
def arrow_down(): sign(-90)
def bridge():
    wa=mat('wa','#2f8fe0',.12,coat=1,bump=.5,bscale=4,emit=.12); hi=mat('hi','#c9efff',.4,emit=.4)
    ell((0,0,-.12),(2.15,1.35,.10),m=wa,seg=64)
    rnd=random.Random(2)
    for (x,y) in [(-.75,-.95),(.1,-1.12),(.8,-.85),(-.2,-.62),(.45,-.35)]: tube([(x-.24,y,.0),(x-.08,y-.05,.0),(x+.08,y+.04,.0),(x+.26,y,.0)],.022,hi,taper=[.3,1,1,.3])
    B([E((s*2.0,y,.0),(.52,.42,.24)) for s in(-1,1) for y in(-.55,0,.55)],lambda p:mix(lin('#3f9a4f'),lin('#9ad65a'),p.z/.25),22000,fur=.09,furr=.011)
    pl=[mat('p%d'%i,c,.8,bump=.6,bscale=9) for i,c in enumerate(['#d08a4e','#b8713a','#dd9c60'])]; rl=mat('rl','#e2574c',.75,sheen=.4,bump=.3)
    f=lambda a:V3((1.75*math.sin(a),0,1.75*(math.cos(a)-math.cos(R(68)))*.72+.16)); A=[R(-68+i*136/14) for i in range(15)]
    for i,a in enumerate(A): p=f(a); box((p.x,0,p.z),(.225,1.05,.10),(0,math.degrees(math.atan(math.tan(a)*.72)),0),m=pl[i%3],bevel=.03)
    for y in(-.52,.52):
        tube([f(a)+V3((0,y,-.10)) for a in A],.085,pl[1]); tube([f(a)+V3((0,y,.56)) for a in A],.075,rl)
        for a in A[1::3]+[A[0],A[-1]]: q=f(a)+V3((0,y,0)); tube([q,q+V3((0,0,.62))],.062,rl); ell(q+V3((0,0,.68)),.095,m=mat('kb','#ffd35f',.5))

# ---------------- Lumi
TEAL,DEEP,MINT='#3fb8a6','#1f7f86','#b4f2d6'
def lhead(eyem='open',look=(0,0),mo='smile',brow=None,bigear=0,lidded=False,er=.195):
    base=lin(TEAL)
    P=[E((0,0,0),(.72,.64,.62)),E((0,-.42,-.20),(.44,.34,.29)),E((-.14,-.66,-.10),(.13,.1,.1)),E((.14,-.66,-.10),(.13,.1,.1))]
    ex=[]
    for s in(-1,1):
        if s==bigear:
            ex=[E((s*1.0,.0,.26),(.46,.10,.56),(0,s*22,0)),E((s*.72,.0,.12),(.2,.12,.22))]; P+=ex; continue
        for t in range(6): k=t/5; P.append(E((s*(.60+.28*k),.02,.20+.20*k),(.12*(1-k)+.03,.06,.15*(1-k)+.03)))
    def paint(q):
        c=base
        if q.y<-.4: c=mix(c,lin('#9fe6cf'),sstep(-.45,-.66,q.y)*.75)
        for (fx,fz) in [(-.12,.46),(.10,.50),(0,.36),(.26,.42),(-.28,.40)]: c=mix(c,lin('#a8f0d2'),.8*sstep(.055,.03,math.hypot(q.x-fx,q.z-fz)) if q.y<0 else 0)
        if bigear and q.x*bigear>.68 and q.y<.03: c=mix(c,lin('#ffb489'),.95*sstep(1.0,.75,((q.x-bigear*1.0)/.35)**2+((q.z-.26)/.45)**2)); return c
        if abs(q.x)>.66 and q.y<.02 and q.z>.08: c=mix(c,lin('#ffc9a0'),.7)
        return c
    B(P,paint,42000,fur=.042,clear=clr((0,0,0),.285,-.55,.085,.215)+[(V3((0,-.75,-.23)),.12)],blush=[(V3((s*.52,-.42,-.15)),.17,'#ff9a86') for s in(-1,1)],name='lhead')
    for s in(-1,1): eye((s*.285,-.56,.085),er,'#e88a1c',eyem,look=(-s*.06+look[0],look[1]),tilt=s*7,yaw=s*15,side=s)
    if eyem!='open':
        dk=mat('dk','#12303a',.4)
        for s in(-1,1):
            q=1 if eyem=='happy' else -1; tube([(s*.285-.17,-.60,.07-q*.05),(s*.285-.09,-.655,.07+q*.05),(s*.285+.09,-.655,.07+q*.05),(s*.285+.17,-.60,.07-q*.05)],.032,dk,taper=[.6,1,1,.6])
    if brow:
        for s in(-1,1): tube([(s*.13,-.60,.34+brow*.09),(s*.28,-.60,.37),(s*.44,-.52,.34-brow*.07)],.032,mat('br','#146068',.8),taper=[1,1,.5])
    for s in(-1,1): ell((s*.10,-.765,-.05),(.025,.02,.02),m=mat('ns','#17595c',.5))
    mc='#0f4448'; m=V3((0,-.78,-.225)); mm=mat('mo',mc,.6)
    if mo=='smile': chars.mouth(m,.16,col=mc,r=.02)
    elif mo=='open': 
        ell(m+V3((0,.0,-.03)),(.15,.06,.105),m=mat('mi','#7c2138',.5)); ell(m+V3((0,-.03,-.085)),(.09,.04,.045),m=mat('tg','#f08a98',.5)); tube([m+V3((-.2,.05,.055)),m+V3((-.1,-.0,.035)),m+V3((.1,-.0,.035)),m+V3((.2,.05,.055))],.022,mm)
    elif mo=='o': ell(m+V3((0,.0,-.02)),(.065,.05,.075),m=mat('mi','#7c2138',.5))
    elif mo in('frown','flat'): d=.05 if mo=='frown' else .0; tube([m+V3((-.15,.04,-.03-d)),m+V3((-.06,0,.0)),m+V3((.06,0,.0)),m+V3((.15,.04,-.03-d))],.022,mm)
    hm=mat('hn','#ffe3a1',.45,sss=.3)
    for s in(-1,1): tube([(s*.25,0,.50),(s*.33,0,.66),(s*.44,-.02,.76)],.095,hm,taper=[1.15,.9,.18])
    cr=mat('cr','#ffa44a',.8,sheen=.5,bump=.4)
    for (y,z,r) in [(-.12,.60,.10),(.10,.62,.13),(.32,.52,.12),(.50,.30,.11),(.58,.06,.10)]: ell((0,y,z),(.045,r,r*1.1),m=cr)
def lumi(arms,feet=None,pel=.60,lr=(.25,.165),head=(0,0,0),hoff=(0,0,0),rot=(0,0,0),loc=(0,0,0),lean=(0,0,0),ts=1,tail=None,**hk):
    """arms: [(pts,hand,scale)], feet: [(knee,foot,pitch)] relative to pelvis"""
    base,deep,belly=lin(TEAL),lin(DEEP),lin('#fff0bd')
    feet=feet or [((-.28,-.04,-.28),(-.30,-.10,-.48),0),((.28,-.04,-.28),(.30,-.10,-.48),0)]
    with G(loc,rot):
      with G((0,0,pel),lean):
        P=[E((0,.05,.28),(.50,.46,.50)),E((0,-.03,.70),(.38,.36,.36))]
        for i,(k,f,pi) in enumerate(feet):
            s=-1 if i==0 else 1; P+=[('path',[(s*.24,.02,.05),k,f],*lr),E(V3(f)+V3((0,-.13*math.cos(R(pi)),-.02+.13*math.sin(R(pi)))),(.20,.31,.145),(-pi,0,0))]
        T=tail or [(0,.35,.0),(ts*.50,.62,-.12),(ts*.98,.50,-.05),(ts*1.20,.25,.25),(ts*1.14,.15,.58)]
        P.append(('path',T,.22,.07))
        def paint(p):
            c=base
            if p.y<-.12 and abs(p.x)<.40: c=mix(c,belly,sstep(1.1,.88,p.x**2/.115+(p.z-.33)**2/.20))
            if p.y>.12: c=mix(c,deep,.35)
            for (k,f,pi) in feet:
                if (p-V3(f)).length<.42: c=mix(c,lin('#7fdcc0'),.75*sstep(-.16,-.26,(p.y-f[1])*math.cos(R(pi))-(p.z-f[2])*math.sin(R(pi))))
            return c
        B(P,paint,42000,fur=.042,name='lbody')
        for (y,z,r) in [(.36,.86,.10),(.50,.62,.11),(.56,.36,.11),(.52,.12,.10)]: ell((0,y,z),(.045,r,r*1.1),m=mat('cr','#ffa44a',.8,sheen=.5,bump=.4))
        for A in arms:
            pts,hand,sc=(list(A)+['paw',1])[:3] if len(A)<3 else A
            h=V3(pts[-1]); d=(h-V3(pts[-2])).normalized(); Q=[('path',pts,.145,.12*min(sc,1.25))]; r=.15*sc; pad=None
            sx=1 if h.x>0 else -1
            if hand=='paw': Q.append(E(h,(r*1.05,r*1.05,r*1.05)))
            elif hand=='palm':
                Q.append(E(h+V3((0,0,.02)),(r*1.05,r*.55,r*1.05))); pad=h
                for a in(-34,-11,12,35): Q.append(E(h+V3((math.sin(R(a))*r*1.45,0,math.cos(R(a))*r*1.45)),(r*.33,r*.36,r*.62),(0,a,0)))
                Q.append(E(h+V3((-sx*r*1.15,-.0,.0)),(r*.55,r*.36,r*.32),(0,sx*35,0)))
            elif hand=='thumb': Q+=[E(h,(r*1.15,r*1.0,r*.95)),('path',[h+V3((-sx*r*.3,0,r*.5)),h+V3((-sx*r*.4,-.02,r*2.1))],r*.46,r*.42)]
            elif hand=='point': Q+=[E(h,(r,r,r)),('path',[h,h+d*r*2.3],r*.42,r*.36)]
            elif hand=='press': Q+=[E(h,(r*.42,r*.8,r*1.0)),E(h+V3((0,-.03,r*1.1)),(r*.36,r*.62,r*.95))]
            def ap(p,h=h,r=r,pad=pad,hand=hand,d=d):
                c=mix(base,lin(MINT),sstep(r*2.0,r*1.25,(p-h).length*(.4 if hand=='point' and (p-h).dot(d)>0 else 1)))
                if pad is not None and p.y<h.y-r*.2:
                    c=mix(c,lin('#ffc39a'),.95*sstep(r*.75,r*.55,math.hypot(p.x-h.x,p.z-h.z)))
                    for a in(-34,-11,12,35): c=mix(c,lin('#ffc39a'),.95*sstep(r*.27,r*.18,math.hypot(p.x-h.x-math.sin(R(a))*r*1.65,p.z-h.z-math.cos(R(a))*r*1.65)))
                return c
            B(Q,ap,13000 if sc<1.5 else 18000,fur=.032,voxel=.024,smooth=5,name='arm')
        wp=[]
        for s in(-1,1):
            for (a,L,w) in [(58,.56,.16),(30,.54,.16),(2,.46,.14)]: a_=R(a); wp.append(E((s*(.26+L*.75*math.cos(a_)),.50,.60+L*.75*math.sin(a_)),(L*.62,.06,w),(0,-s*a,0)))
        B(wp,lambda p:mix(lin('#ff9f4d'),lin('#ffd98a'),(abs(p.x)-.4)/.6),14000,fur=.035,voxel=.024,smooth=4,name='wings')
        t=V3(T[-1])+V3((0,0,.13)); ell(t,(.14,.14,.18),m=mat('gl','#ffd05a',.4,emit=1.6,emitcol='#ffb640'))
        for k in range(4): ell(t+V3((.09*math.cos(k*1.57+.6),.09*math.sin(k*1.57+.6),-.12)),(.07,.07,.11),m=mat('sep','#2f9a7a',.8,sheen=.3),seg=16)
        with G(V3((0,-.24,1.22))+V3(hoff),head): lhead(**hk)
def arm(s,*p): return [(s*.34,-.08,.74)]+[(s*a,b,c) for a,b,c in p]
REST=lambda s:(arm(s,(.60,-.16,.50),(.58,-.30,.22)),'paw',1)
def badge(loc,kind,r=.46,rot=(0,0,0)):
    with G(loc,rot):
        ok=kind=='yes'; puff(circ(r),.16,'#35b34a' if ok else '#e23b35',vox=.026,fur=.03,count=10000,emit=.12)
        k=r/.46
        P=[(-.27,-.0),(-.18,.10),(-.07,-.01),(.19,.24),(.28,.14),(-.07,-.20)] if ok else [(0,.09),(.17,.26),(.26,.17),(.09,0),(.26,-.17),(.17,-.26),(0,-.09),(-.17,-.26),(-.26,-.17),(-.09,0),(-.26,.17),(-.17,.26)]
        puff([(x*k,z*k) for x,z in P],.12,'#ffffff',(0,-.11,0),vox=.016,smooth=3,fur=.015,count=4000,emit=.35)
def lumi_yes():
    lumi([(arm(1,(.74,-.24,.66),(.98,-.42,.92)),'thumb',1.35),(arm(-1,(.80,-.20,.72),(1.02,-.36,1.08)),'paw',1.05)],eyem='happy',mo='open',ts=1,tail=[(0,.35,0),(.5,.6,-.15),(.95,.5,-.2),(1.25,.3,-.02),(1.32,.2,.25)])
    badge((-1.10,-.45,2.10),'yes',.52)
def lumi_no():
    lumi([(arm(1,(.66,-.42,.20),(.20,-.74,.34),(-.30,-.72,.60)),'paw',1.15),(arm(-1,(.66,-.40,.20),(.20,-.58,.34),(-.32,-.64,.60)),'paw',1.15)],head=(0,14,10),hoff=(0,0,.10),eyem='closed',mo='frown',brow=-.8)
    badge((-1.12,-.35,2.2),'no',.48)
def lumi_please():
    lumi([(arm(1,(.60,-.42,.36),(.085,-.86,.50)),'press',1.35),(arm(-1,(.60,-.42,.36),(.085,-.86,.50)),'press',1.35)],head=(-16,0,0),hoff=(0,.06,.12),look=(0,.24),mo='o',brow=1.1,er=.215)
def lumi_thanks():
    lumi([(arm(1,(.68,-.36,.40),(.22,-.68,.46)),'paw',1.25),(arm(-1,(.78,-.32,.52),(.98,-.60,.84)),'paw',1.15)],head=(6,-7,0),hoff=(0,0,.08),eyem='happy',mo='smile')
    puff(heartp(.44),.24,'#ef3f55',(-1.06,-.72,2.02),(0,-8,0),vox=.026,fur=.03,count=12000,emit=.15)
def lumi_bye():
    lumi([(arm(1,(.80,-.02,.86),(1.22,.02,1.62)),'palm',1.5),(arm(-1,(.62,-.30,.62),(.50,-.36,.86)),'paw',1.1)],rot=(0,0,144),feet=[((-.28,-.24,-.24),(-.28,-.38,-.44),14),((.28,.10,-.30),(.28,.28,-.42),-34)],head=(0,0,-106),eyem='happy',mo='open',tail=[(0,.35,0),(-.1,.75,-.18),(-.42,1.05,-.15),(-.72,1.0,.1),(-.80,.9,.38)])
    # bundle on a stick over the far shoulder
    with G((.42,.25,-.12)):
        tube([(.35,-.55+.2,1.42),(.98,-.42,1.85),(1.42,-.45,2.12)],.045,mat('stk','#8a5a3a',.8,bump=.5))
        B([E((1.36,-.45,1.72),(.38,.34,.34)),E((1.40,-.45,2.02),(.13,.13,.14)),E((1.24,-.45,2.18),(.15,.07,.08),(0,40,0)),E((1.58,-.45,2.16),(.15,.07,.08),(0,-40,0))],
          lambda p:mix(lin('#e8504a'),lin('#fff2dc'),sstep(.075,.05,math.hypot((p.x+10)%.26-.13,(p.z+10)%.26-.13))) ,16000,fur=.03)
def lumi_stand():
    lumi([(arm(1,(.58,-.06,.46),(.60,-.08,.12)),'paw',1),(arm(-1,(.58,-.06,.46),(.60,-.08,.12)),'paw',1)],pel=1.12,feet=[((-.24,0,-.50),(-.25,-.04,-.98),0),((.24,0,-.50),(.25,-.04,-.98),0)],hoff=(0,0,.12),head=(-4,0,0),tail=[(0,.35,0),(.5,.6,-.35),(.95,.5,-.5),(1.15,.3,-.3),(1.12,.2,.0)])
    ell((0,0,-.04),(.95,.62,.06),m=mat('mat','#f2a63c',.9,sheen=.6,bump=.5))
def stool(z=.62,r=.62):
    m=mat('sw','#a8673a',.7,bump=.5,bscale=9); B([E((0,0,z),(r,r*.9,.15))],lambda p:lin('#e8504a'),12000,fur=.035)
    for a in(45,135,225,315): x,y=math.cos(R(a)),math.sin(R(a)); tube([(x*r*.62,y*r*.55,z-.05),(x*r*.86,y*r*.76,.02)],.085,m)
    ring((0,0,.28),r*.70,r*.62,.04,m)
def lumi_sit():
    with G((0,.1,0)): stool(.78,.92)
    lumi([(arm(1,(.60,-.30,.46),(.40,-.56,.26)),'paw',1),(arm(-1,(.60,-.30,.46),(.40,-.56,.26)),'paw',1)],pel=1.05,feet=[((-.30,-.52,-.02),(-.32,-.70,-.42),8),((.30,-.52,-.02),(.32,-.70,-.42),8)],tail=[(0,.4,.05),(.55,.65,.0),(1.05,.5,.1),(1.28,.25,.38),(1.22,.15,.70)])
def lumi_jump():
    lumi([(arm(1,(.80,-.14,.95),(1.02,-.22,1.42)),'palm',1.25),(arm(-1,(.80,-.14,.95),(1.02,-.22,1.42)),'palm',1.25)],pel=2.0,feet=[((-.42,-.42,-.02),(-.40,-.30,-.38),-20),((.42,-.42,-.02),(.40,-.30,-.38),-20)],eyem='open',mo='open',look=(0,.05))
    ell((0,0,0),(.95,.5,.03),m=mat('sh','#6d6fa8',.9,alpha=.85))
    m=mat('ln','#ffd35f',.7,emit=.5)
    for x,z,l in[(-.42,.42,.55),(0,.32,.62),(.42,.42,.55)]: tube([(x,0,z),(x,0,z+l*.5),(x,0,z+l)],.05,m,taper=[.3,1,1])
def ribbon(c,r,a0,a1,h,z0,z1,col,head=.42,ry=.62):
    n=60; V=[];F=[]
    def P(k,dz=0,dr=0): a=R(a0+(a1-a0)*k); return V3(c)+V3(((r+dr)*math.cos(a),(r+dr)*ry*math.sin(a),z0+(z1-z0)*k+dz))
    ke=1-head/(abs(R(a1-a0))*r*.8)
    pr=[(k/n*ke,h/2) for k in range(n+1)]+[(ke,h*1.15),(ke+(1-ke)*.33,h*.77),(ke+(1-ke)*.66,h*.39),(1,.01)]
    for k,w in pr: V+=[P(k,w),P(k,-w)]
    for i in range(len(pr)-1): F.append((2*i,2*i+1,2*i+3,2*i+2))
    me=bpy.data.meshes.new('rb'); me.from_pydata(V,[],F); o=link(bpy.data.objects.new('rb',me)); me.materials.append(mat('rb',col,.8,sheen=.5,bump=.3,emit=.15)); s=o.modifiers.new('s','SOLIDIFY'); s.thickness=.09; b=o.modifiers.new('b','BEVEL'); b.width=.03; b.segments=2; return o
def lumi_turn():
    lumi([(arm(1,(.70,-.05,.74),(1.02,-.05,.92)),'paw',1.1),(arm(-1,(.72,.0,.60),(1.10,.02,.44)),'paw',1.1)],rot=(0,0,138),head=(0,0,-88),lean=(0,5,0),feet=[((-.26,-.02,-.28),(-.26,-.08,-.48),0),((.30,.02,-.24),(.36,.18,-.36),-20)],eyem='open',mo='open',tail=[(0,.35,0),(.1,.75,-.15),(-.2,1.05,-.1),(-.5,1.05,.2),(-.55,.98,.45)])
    ribbon((0,0,0),1.5,35,338,.26,.22,.60,'#ffb400',head=.95,ry=.85)
def lumi_stop():
    lumi([(arm(-1,(.66,-.50,.60),(.74,-1.05,.86)),'palm',2.3),(arm(1,(.72,-.26,.60),(.98,-.42,.72)),'paw',1.15)],mo='flat',brow=-.9,ts=1,tail=[(0,.35,0),(.5,.6,-.15),(.9,.5,-.2),(1.15,.3,-.05),(1.22,.2,.2)])
    with G((1.04,-.45,0)):
        tube([(0,0,.75),(0,0,1.4),(0,0,1.9)],.05,mat('stk','#d9dfea',.5)); o=circ(.60,8,math.pi/8); puff(o,.12,'#ffffff',(0,0,2.25),vox=.024,smooth=2,fur=.02,count=7000,emit=.2); puff([(x*.84,z*.84) for x,z in o],.12,'#e0302e',(0,-.05,2.25),vox=.024,smooth=2,fur=.02,count=8000,emit=.12)
        box((0,-.13,2.25),(.62,.05,.17),m=mat('br','#ffffff',.7,emit=.3),bevel=.03)
def lumi_clap():
    lumi([(arm(1,(.66,-.42,.34),(.20,-.90,.48)),'press',1.5),(arm(-1,(.66,-.42,.34),(.20,-.90,.48)),'press',1.5)],eyem='happy',mo='open',hoff=(0,.04,.12),head=(-6,0,0),tail=[(0,.35,0),(.4,.6,-.2),(.8,.6,-.3),(1.05,.45,-.25),(1.18,.35,-.05)])
    for (x,z,r,a) in [(-1.02,1.42,.25,-20),(1.02,1.42,.25,20),(-1.12,.80,.18,-10),(1.12,.80,.18,10),(-1.28,1.98,.17,10),(1.28,1.98,.17,-10)]: star((x,-1.1,z),r,'#ffc010',.10,.6,(0,a,0))
    m=mat('ln','#ffd23e',.7,emit=.5)
def lumi_look():
  with G((0,0,0),(0,0,26)):
    lumi([(arm(1,(.72,-.46,.72),(.52,-.98,1.18)),'paw',1.1),(arm(-1,(.72,-.46,.72),(.52,-.98,1.18)),'paw',1.1)],mo='smile',hoff=(0,0,.04))
    b=mat('bn','#7a4a35',.6,sheen=.3,bump=.3); g=mat('gd','#f2b84b',.3,metal=.8); z=1.94
    for s in(-1,1):
        o=cone((s*.27,-1.02,z),.20,.27,.52,(90,0,0),b,bevel=.03); 
        tube([(s*.27+.275*math.cos(t*math.pi/6),-1.29,z+.275*math.sin(t*math.pi/6)) for t in range(12)],.04,g,cyclic=True)
        ell((s*.27,-1.27,z),(.24,.06,.24),m=mat('ls','#4fb4ee',.05,coat=1,emit=.35)); ell((s*.27-.08,-1.335,z+.09),(.06,.012,.05),(0,30,0),m=mat('hl','#ffffff',.3,emit=2)); ell((s*.27+.08,-1.335,z-.09),(.03,.012,.03),m=mat('hl','#ffffff',.3,emit=2))
    box((0,-1.0,z),(.18,.28,.14),m=b,bevel=.03)
def lumi_listen():
    lumi([(arm(1,(.90,-.10,.70),(1.22,-.14,1.08)),'palm',1.35),REST(-1)],head=(0,9,0),bigear=1,look=(.22,.05),mo='smile',ts=-1)
    for i,r in enumerate((.30,.56,.82)):
        a=[R(q) for q in(-42,-21,0,21,42)]; tube([(1.36+r*math.cos(q),-.1,2.02+r*math.sin(q)) for q in a],.085,mat('wv',['#ffb400','#ff8a1c','#f2551c'][i],.7,sheen=.4,emit=.35),taper=[.7,1,1,1,.7])
def lumi_touch():
    lumi([(arm(1,(.62,-.30,.70),(1.02,-.46,.92)),'point',1.2),REST(-1)],rot=(0,0,14),head=(0,0,20),look=(.24,.03),mo='open',ts=-1)
    star((1.62,-.40,1.72),.60,'#ffc010',.30,.7,(0,8,0),fur=.02,count=5000); light('POINT',(1.4,-1.1,1.5),8,'#ffcf5a',.2)
    m=mat('ry','#ffb820',.7,emit=.7)
    for k in range(7): a=R(-75+k*33); tube([(1.62+.72*math.cos(a),-.35,1.72+.72*math.sin(a)),(1.62+.92*math.cos(a),-.35,1.72+.92*math.sin(a))],.05,m)
STRIDE=[((-.24,-.42,-.30),(-.25,-.74,-.60),24),((.24,.20,-.36),(.25,.66,-.56),-48)]
BT=[(0,.35,.12),(.0,.82,.12),(.02,1.18,.26),(.04,1.36,.56),(.04,1.30,.86)]
def lumi_walk():
    lumi([(arm(-1,(.54,.14,.46),(.56,.34,.26)),'paw',1),(arm(1,(.54,-.30,.46),(.54,-.58,.42)),'paw',1)],pel=.80,lr=(.23,.15),rot=(0,0,66),head=(0,0,-32),feet=STRIDE,mo='smile',tail=BT)
    B([E((.42*i,.05*(i%2),-.10),(.42,.52-.05*abs(i),.10)) for i in range(-3,4)],lambda p:lin('#d9a566'),14000,fur=.04,name='path')
    for (x,y,c) in [(-1.25,-.42,'#ff9fc0'),(1.35,-.40,'#fff0c4')]:
        for k in range(5): ell((x+.085*math.cos(k*1.257),y-.02,.12+.085*math.sin(k*1.257)),(.065,.03,.065),m=mat('fl',c,.8,sheen=.4),seg=14)
        ell((x,y-.05,.12),(.045,.03,.045),m=mat('fc','#ffc22e',.7),seg=12); tube([(x,y+.01,-.05),(x,y+.01,.1)],.02,mat('st','#3f8a55',.9))
def lumi_run():
    lumi([(arm(-1,(.60,.24,.66),(.60,.52,.44),),'paw',1.05),(arm(1,(.60,-.42,.52),(.52,-.82,.80)),'paw',1.05)],pel=.92,lr=(.23,.15),rot=(0,0,68),lean=(26,0,0),head=(-22,0,-34),feet=[((-.24,-.56,-.12),(-.25,-1.0,-.34),36),((.24,.46,-.22),(.25,1.0,-.10),-85)],mo='open',tail=[(0,.35,.12),(0,.8,.30),(.02,1.12,.55),(.04,1.25,.88),(.04,1.15,1.15)])
    streaks([(-1.50,-.2,2.25,-.8),(-1.62,-.2,1.62,-1.0),(-1.55,-.2,1.12,-.85)],'#58b4f2',.35,.08)
    B([E((-1.10-.28*i,-.1,.10+.07*(i%2)),(.27-.04*i,.2,.22-.03*i)) for i in range(4)],lambda p:lin('#efe3cf'),9000,fur=.06,name='dust')
def lumi_go():
    lumi([(arm(-1,(.54,.12,.48),(.56,.28,.28)),'paw',1),(arm(1,(.60,-.36,.52),(.58,-.70,.66)),'paw',1.1)],pel=.80,lr=(.23,.15),rot=(0,0,58),head=(0,0,-32),feet=STRIDE,mo='open',tail=BT)
    with G((1.92,.15,0)):
        d=mat('ps','#4a5168',.6,bump=.2); cone((0,.05,.75),.075,.075,1.5,m=d); cone((0,.05,.06),.34,.26,.14,m=d,bevel=.03)
        box((0,.05,2.05),(1.05,.34,1.12),m=mat('bx','#3a4058',.7,sheen=.3),bevel=.16); ell((0,-.13,2.05),(.42,.10,.42),m=mat('gr','#00a82c',.35,coat=.6,emit=.55,emitcol='#00d235')); ring_=tube([(.45*math.cos(t*math.pi/6),-.12,2.05+.45*math.sin(t*math.pi/6)) for t in range(12)],.05,mat('rm','#c9d2e4',.5),cyclic=True); light('POINT',(0,-.8,2.05),12,'#4dff7a',.2)

# ---------------- render
VIEW={'pencil_long':'ortho','pencil_short':'ortho','bow_w':(0,-9,1.3),'bridge':(-2.0,-9,3.6),'horse':(0,-9,1.0),'horse_w':(0,-9,1.0),'yarn_w':(0,-9,2.0),'slow':(0,-9,3.0),'lumi_turn':(0,-9,3.2),'lumi_walk':(0,-9,2.0),'snail':(0,-9,1.2)}
def shot(n,size,spp,path):
    global W
    W=n.endswith('_w'); f=globals().get(n) or globals()[n[:-2]]
    reset(size,size,spp); f(); charlights()
    s=bpy.context.scene; v=VIEW.get(n,(0,-9,1.3)); 
    if v=='ortho':
        c=cam((0,-9,2.2),(0,0,0)); c.data.type='ORTHO'; c.data.ortho_scale=4.95; s.render.resolution_y=int(size*.14); s.render.resolution_percentage=160
    else:
        c=cam(v,(0,0,.6),lens=100); bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); co=[]
        for o in s.objects:
            if o.type in('MESH','CURVE'):
                e=o.evaluated_get(dg); me=e.to_mesh(); st=max(1,len(me.vertices)//1500)
                for i in range(0,len(me.vertices),st): co.extend(e.matrix_world@me.vertices[i].co)
                e.to_mesh_clear()
        l,_=c.camera_fit_coords(dg,co); c.location=l; c.location+=c.rotation_euler.to_matrix()@V3((0,0,1))*(l.length*.055)
    render(path)
if __name__=='__main__':
    size,spp,d=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]; os.makedirs(d,exist_ok=True); import time
    for n in sys.argv[4:]:
        t=time.time()
        try: shot(n,size,spp,f'{d}/{n}.png'); print('OK',n,round(time.time()-t,1),flush=True)
        except Exception as e:
            import traceback; traceback.print_exc(); print('FAIL',n,flush=True)
