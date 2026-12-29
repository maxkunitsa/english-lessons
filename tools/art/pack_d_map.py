from scenes import *
import chars, json
from bpy_extras.object_utils import world_to_camera_view as w2c
G=.7
_ob=chars.blob
def _b(*a,**k): k['count']=k.get('count',26000)//5; k['furr']=.008; k['voxel']=.035; return _ob(*a,**k)
chars.blob=_b
TOP=lambda :set(bpy.context.scene.objects)
def group(fn,*a,**k):
    b=TOP(); fn(*a,**k); e=link(bpy.data.objects.new('grp',None))
    for o in TOP()-b:
        if o.parent is None and o is not e: o.parent=e
    return e
def put(e,p,s=1,yaw=0,lean=-18):
    e.location=p; e.scale=(s,)*3; e.rotation_euler=(Matrix.Rotation(R(lean),3,'X')@Matrix.Rotation(R(yaw),3,'Z')).to_euler(); return e
def dup(e,p,s=1,yaw=0,lean=-10):
    def rec(o,par):
        n=link(o.copy()); n.parent=par
        for c in o.children: rec(c,n)
        return n
    return put(rec(e,None),p,s,yaw,lean)
def feltify(o,col,L=.05,count=6000,rad=.012,sub=0,var=.12):
    """turn a plain mesh object (local coords, scale applied) into felt"""
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data=me
    me.transform(Matrix.Diagonal((*o.scale,1))); o.scale=(1,1,1)
    ca=me.color_attributes.new('Col','FLOAT_COLOR','POINT'); f=col if callable(col) else (lambda p,c=lin(col):c)
    for i,v in enumerate(me.vertices): c=f(v.co); n=1+var*noise.noise(v.co*4); ca.data[i].color=(c[0]*n,c[1]*n,c[2]*n,1)
    me.materials.clear(); me.materials.append(mat('ff',attr=True,rough=.95,sheen=.3)); felt(o,L,count,rad,1,comb=(0,-.1,-.3)); return o
# ---------- pieces (built at the origin, front = -y, ground z=0)
def conifer(c0,c1,seed=0,snow=False,h=2.0):
    tube([(0,0,-.2),(0,0,.5)],.12,mat('tr','#7a5540',.9)); P=[]
    for k in range(4):
        z=.45+k*h*.21; r=.62*(1-k*.21)
        P.append(((0,0,z),(r*.8,r*.8,.24))); 
        for a in range(7): t=a*.8976+k*.5; P.append(((r*.62*math.cos(t),r*.62*math.sin(t),z-.07),(r*.42,r*.42,.17)))
    P.append(((0,0,.45+h*.80),(.13,.13,.30))); a,b=lin(c0),lin(c1)
    blob(P,lambda p:mix(a,b,p.z/h*.7+.35*noise.noise(p*3)),voxel=.05,smooth=2,fur=.09,count=9000,furr=.014)
def roundtree(c0,c1,seed): tree((0,0,0),1.5,.8,(c0,c1),seed,fur=.09,count=11000)
def tower(x,y,r,h,wall,roof,rh=1.0,win=True,flag=None):
    feltify(cone((x,y,h/2),r*1.04,r*.94,h,m=mat('a',wall),seg=40,bevel=.03),wall,.035,5000,.011)
    feltify(cone((x,y,h+.02),r*1.12,r*1.12,.14,m=mat('a',wall),seg=40,bevel=.05),'#fff4e4',.03,1500,.011)
    n=blob([((x,y,h+.08+rh*t/9),(max(.045,r*1.38*(1-t/9.3)**.85),)*2+(.09,)) for t in range(10)],lambda p,c=lin(roof):mix(c,tuple(v*.75 for v in c),.5+.5*math.sin(p.z*30)),voxel=.04,smooth=2,fur=.05,count=7000,furr=.012)
    ell((x,y,h+rh+.18),.075,m=mat('gold','#ffcf62',.3,metal=.6,emit=.6),seg=16)
    if win: 
        for z in ([h*.62] if h<1.6 else [h*.40,h*.74]): window(x,y-r*1.0,z,r*.30)
def window(x,y,z,w,col='#ffd36b'):
    m=mat('win',col,.5,emit=2.2,emitcol='#ffbf4a'); f=mat('wf','#fff3dc',.8)
    ell((x,y,z+w*.7),(w*1.25,.05,w*1.25),m=f,seg=20); box((x,y,z),(w*2.5,.10,w*1.5),m=f,bevel=.02)
    ell((x,y-.035,z+w*.7),(w*.9,.05,w*.9),m=m,seg=20); box((x,y-.035,z),(w*1.8,.09,w*1.3),m=m,bevel=.02)
    box((x,y-.09,z+w*.4),(w*.16,.03,w*2.6),m=f,bevel=0)
def door(x,y,z,w,h,col='#8a4f35'):
    f=mat('df','#fff3dc',.8); d=mat('dd',col,.7,bump=.3)
    ell((x,y,z+h),(w*.65,.07,w*.65),m=f,seg=24); box((x,y,z+h/2),(w*1.3,.13,h),m=f,bevel=.02)
    ell((x,y-.05,z+h),(w*.5,.06,w*.5),m=d,seg=24); box((x,y-.05,z+h/2),(w,.11,h),m=d,bevel=.02); ell((x+w*.3,y-.13,z+h*.7),.035,m=mat('kn','#ffcf62',.3,metal=.7),seg=10)
def school():
    w,w2='#d9cdf0','#f1e6fa'
    feltify(box((0,.15,.75),(1.7,.95,1.5),m=mat('a',w),bevel=.06),w,.035,9000,.011)
    r=lin('#5a4ab8'); blob([((x*.12-.85,.15,1.5+.62*k/6),(.14,.62*(1-k/6.6)+.03,.10)) for x in range(15) for k in range(7)],lambda p:mix(r,lin('#4338a0'),.5+.5*math.sin(p.z*30)),voxel=.045,smooth=2,fur=.05,count=9000,furr=.012)
    door(0,-.36,0,.46,.55,'#7a3f8f'); window(-.5,-.36,.95,.13); window(.5,-.36,.95,.13); window(0,-.36,1.2,.12)
    tower(-1.15,-.05,.42,1.75,w2,'#7a4fc8',1.15); tower(1.15,-.05,.42,1.45,w2,'#3f86d0',1.05); tower(.1,.55,.46,2.15,w,'#d85a9a',1.1)
    from props import starm
    starm((.1,.55,3.58),.26,mat('s','#ffd34a',.4,emit=1.2,emitcol='#ffc23a'),depth=.1)
def mountain():
    P=[]
    for (x,y,h,r) in [(0,0,3.3,1.55),(-1.35,.1,2.1,1.1),(1.3,.2,2.4,1.15)]:
        for k in range(12): t=k/11; P.append(((x+.1*math.sin(k*2.3)*t,y,h*t),(r*(1-t)**.9+.16,)*2+(.26,)))
    g0,g1,sn=lin('#7d86a8'),lin('#a6a9c4'),lin('#ffffff')
    def paint(p):
        e=[2.15,1.45,1.65][0 if abs(p.x)<.72 else (1 if p.x<0 else 2)]+.22*math.sin(math.atan2(p.y,p.x-(0 if abs(p.x)<.72 else 1.3*math.copysign(1,p.x)))*5)
        return mix(mix(lin('#5f8a6a'),mix(g0,g1,.5+noise.noise(p*2)),sstep(.1,.7,p.z)),sn,sstep(e-.08,e+.08,p.z))
    blob(P,paint,voxel=.07,smooth=3,fur=.08,count=26000,furr=.014)
def tent(col,seed=0,flap='#fff0d8'):
    # ridge tent, opening to the front
    c,wh=lin(col),lin('#fff4e0'); V=[];F=[]; n=24; W,H,D=.85,1.25,.85
    import bmesh
    for j in range(n+1):
        for i in range(n+1):
            u=i/n*2-1; y=-D+2*D*j/n; a=abs(u); V.append((u*W*(1+.10*a*a),y,H*(1-a)-.05*math.sin(a*3.14)+.03*math.cos(j/n*6.28)))
    for j in range(n):
        for i in range(n): a=j*(n+1)+i; F.append((a,a+1,a+n+2,a+n+1))
    me=bpy.data.meshes.new('tent'); me.from_pydata(V,[],F); me.update()
    for p in me.polygons: p.use_smooth=True
    o=link(bpy.data.objects.new('tent',me)); s=o.modifiers.new('s','SOLIDIFY'); s.thickness=.05
    s=o.modifiers.new('ss','SUBSURF'); s.levels=1
    feltify(o,lambda p:c if math.sin(p.y*11)>-.2 else wh,.03,9000,.011)
    # front/back flaps
    fl=mat('flap',col,.85,sheen=.5); dk=mat('in','#5a3a2e',1); 
    for yy,mt in((-D+.10,dk),(D-.05,fl)):
        me=bpy.data.meshes.new('tri'); me.from_pydata([(-W*.98,yy,0),(W*.98,yy,0),(0,yy,H*.97)],[],[(0,1,2)]); q=link(bpy.data.objects.new('tri',me)); me.materials.append(mt)
    for s in(-1,1): 
        me=bpy.data.meshes.new('fl'); me.from_pydata([(s*W*1.0,-D+.02,0),(s*W*.42,-D-.16,0),(0,-D+.0,H*.97)],[],[(0,1,2)]); q=link(bpy.data.objects.new('fl',me)); q.modifiers.new('s','SOLIDIFY').thickness=.04; me.materials.append(mat('fw',flap,.9,sheen=.4))
    po=mat('pole','#b8804f',.8); tube([(0,-D-.02,-.05),(0,-D-.02,H+.22)],.035,po)
    me=bpy.data.meshes.new('flag'); me.from_pydata([(0,-D,H+.42),(0,-D,H+.16),(.36,-D-.05,H+.29)],[],[(0,1,2)]); q=link(bpy.data.objects.new('flag',me)); q.modifiers.new('s','SOLIDIFY').thickness=.03; me.materials.append(mat('fg','#ffcf4a' if col!='#ffc23d' else '#e8564a',.8)); tube([(0,-D,H+.1),(0,-D,H+.46)],.025,po)
def campfire(s=1):
    w=mat('log','#8a5a3a',.9,bump=.5); st=mat('stn','#b9b4c4',.9)
    for k in range(9): a=k*.698; ell((.42*math.cos(a),.42*math.sin(a),.05),(.12,.11,.10),m=st,seg=12)
    for k in range(5): a=k*1.257; tube([(.33*math.cos(a),.33*math.sin(a),.05),(-.02*math.cos(a),-.02*math.sin(a),.36)],.055,w)
    for (r,h,c,y) in [(.24,.62,'#ff7a2a',0),(.16,.44,'#ffb52e',-.12),(.09,.28,'#fff0a0',-.22)]:
        blob([((.05*math.sin(t*1.3),y,.16+h*t/7),(r*(1-t/7.4)**.8*(.8+.2*min(1,t))+.015,)*3) for t in range(8)],lambda p,c=c:lin(c),voxel=.03,smooth=2,fur=0); bpy.context.scene.objects[-1]
        o=bpy.context.object; o.data.materials.clear(); o.data.materials.append(mat('fire',c,.8,emit=1.6,emitcol=c))
def bunting(a,b,n=9,sag=.35,pole=1.2):
    a,b=Vector(a),Vector(b); po=mat('pole','#b8804f',.8); cs=['#e8564a','#ffc23d','#3f9fd8','#5fb85a','#f28ab8']
    for q in(a,b): tube([q-Vector((0,0,.1)),q+Vector((0,0,pole))],.035,po); ell(q+Vector((0,0,pole)),.06,m=mat('k','#ffcf62',.4),seg=12)
    f=lambda t:a.lerp(b,t)+Vector((0,0,pole-.05-sag*4*t*(1-t))); tube([f(t/8) for t in range(9)],.014,mat('rp','#fff3dc',.8))
    for i in range(n):
        t0,t1=(i+.12)/n,(i+.88)/n; p,q=f(t0),f(t1); m_=(p+q)/2-Vector((0,.03,.26))
        me=bpy.data.meshes.new('bn'); me.from_pydata([p,q,m_],[],[(0,1,2)]); o=link(bpy.data.objects.new('bn',me)); o.modifiers.new('s','SOLIDIFY').thickness=.025; me.materials.append(mat('bn%d'%i,cs[i%5],.85,sheen=.3))
def crooked():
    wl,wd='#f2c078','#e88f6a'; f=mat('beam','#7a4a35',.85,bump=.3)
    feltify(box((0,0,.62),(1.5,1.1,1.25),(0,-3,0),m=mat('a',wl),bevel=.05),wl,.035,8000,.011)
    feltify(box((.16,0,1.72),(1.75,1.2,1.0),(0,7,0),m=mat('a',wd),bevel=.05),wd,.035,8000,.011)
    for z,x,r,w in((1.24,.06,2,1.75),): box((x,-.02,z),(w,1.24,.10),(0,r,0),m=f,bevel=.02)
    for s in(-1,1): box((.16+s*.80,-.58,1.70),(.10,.10,1.0),(0,7,0),m=f,bevel=.02)
    c=lin('#2f8f8a'); c2=lin('#226f78')
    def P(t,u): # leaning witch-hat roof
        return ((.10-.05*t+.95*t**2.2,.0,2.18+1.55*t),(1.18*(1-t)**1.05+.05,.88*(1-t)**1.05+.05,.12))
    blob([P(t/11,0) for t in range(12)]+[((1.12,0,3.70),(.12,.10,.10))],lambda p:mix(c,c2,.5+.5*math.sin(p.z*26+p.x*3)),voxel=.05,smooth=2,fur=.06,count=12000,furr=.013)
    box((-.72,.15,2.75),(.32,.32,1.1),(0,-9,0),m=mat('ch','#c8604f',.9,bump=.6,bscale=9),bevel=.04); box((-.81,.15,3.30),(.44,.44,.12),(0,-9,0),m=mat('ch2','#a8483f',.9),bevel=.03)
    sm=mat('smoke','#fff6f0',1,sheen=.6,sss=.3,emit=.15)
    for (x,z,r) in [(-.86,3.62,.15),(-.98,3.90,.21),(-.84,4.25,.27)]: ell((x,.15,z),r,m=sm,seg=20)
    door(-.28,-.58,0,.42,.52,'#4a7f5a'); window(.36,-.57,.66,.15); window(-.22,-.62,1.66,.15); window(.55,-.62,1.58,.15); window(.22,-.80,2.42,.11)
def garden():
    # beds with cabbages, pumpkins and a fence
    soil='#9a6a48'
    for r in range(2): feltify(box((0,-.1+r*.55,.05),(1.7,.36,.16),m=mat('a',soil),bevel=.05),soil,.05,2500,.014)
    for k in range(5):
        for j in range(5): a=j*1.257; ell((-.68+k*.34+.07*math.cos(a),-.1+.07*math.sin(a),.20),(.09,.09,.08),m=mat('cab','#8fd06a' if j%2 else '#6fb858',.8,sheen=.4),seg=12)
    for k in range(4):
        x=-.6+k*.4
        for j in range(6): a=j*1.047; ell((x+.07*math.cos(a),.45+.07*math.sin(a),.24),(.09,.09,.12),m=mat('pk','#ff9a3a',.7,sheen=.3),seg=12)
        tube([(x,.45,.33),(x+.03,.44,.42)],.025,mat('st','#4f8a4a',.8))
def fence(n,sp=.24):
    w=mat('fen','#fff6e6',.8)
    for k in range(n): x=(k-(n-1)/2)*sp; box((x,0,.22),(.12,.06,.46),m=w,bevel=.025); ell((x,0,.45),(.06,.03,.07),m=w,seg=10)
    for z in(.14,.34): box((0,.03,z),(n*sp,.03,.06),m=w,bevel=.01)
def theatre():
    cr,rd,gd='#fff0d6','#d8394e','#ffc84a'; g=mat('gold',gd,.35,metal=.5,emit=.25)
    # steps
    for k in range(3): feltify(box((0,-1.05-.18*k,.36-.12*k),(2.7+.3*k,.9,.14),m=mat('a',cr),bevel=.04),'#f0c9a0',.025,4000,.011)
    box((0,.25,.2),(3.6,1.6,.4),m=mat('bs','#8a3f5a',.85,sheen=.3),bevel=.05)
    # side wings and main body
    for s in(-1,1):
        feltify(cone((s*1.62,-.15,1.25),.52,.50,2.0,m=mat('a',cr),seg=40,bevel=.03),cr,.03,6000,.011)
        c=lin(rd); blob([((s*1.62,-.15,2.28+.62*t/7),(.62*math.cos(t/7*1.5)+.04,)*2+(.10,)) for t in range(8)],lambda p:mix(c,lin('#b02a48'),.5+.5*math.sin(math.atan2(p.y+.15,p.x-s*1.62)*10)),voxel=.04,smooth=2,fur=.045,count=6000,furr=.012)
        ell((s*1.62,-.15,3.05),.11,m=g,seg=16); tube([(s*1.62,-.15,3.1),(s*1.62,-.15,3.45)],.02,g)
        me=bpy.data.meshes.new('fl'); me.from_pydata([(s*1.62,-.15,3.48),(s*1.62,-.15,3.18),(s*1.62+.42,-.22,3.33)],[],[(0,1,2)]); q=link(bpy.data.objects.new('fl',me)); q.modifiers.new('s','SOLIDIFY').thickness=.03; me.materials.append(mat('fm','#ffcf4a',.8))
        window(s*1.62,-.67,1.55,.15); window(s*1.62,-.67,.85,.15)
    feltify(box((0,.3,1.6),(2.5,1.3,2.6),m=mat('a',rd),bevel=.05),'#e8b06a',.03,8000,.011)
    ro=lin('#c23350'); blob([((x*.13-1.3,.35+.0*k,2.95+.75*k/6),(.16,.75*(1-k/6.8)+.04,.11)) for x in range(21) for k in range(7)],lambda p:mix(ro,lin('#8f2446'),.5+.5*math.sin(p.z*30)),voxel=.05,smooth=2,fur=.05,count=10000,furr=.012)
    # stage opening
    box((0,-.37,1.25),(2.15,.06,1.75),m=mat('in','#3a2a6a',.9,emit=.25,emitcol='#5a3aa8'))
    curtain(-1.12,-.10,-.52,.42,2.15,rd,5); curtain(1.12,.10,-.52,.42,2.15,rd,5)
    from props import starm
    starm((0,-.45,1.1),.30,mat('s0','#ffe27a',.5,emit=1.6,emitcol='#ffd24a'),depth=.08)
    # arch with bulbs
    A=[(1.22*math.cos(a),-.55,1.95+.95*math.sin(a)) for a in [math.pi*t/16 for t in range(17)]]
    fan=[(x*.98,-.42,z) for x,_,z in A]; me=bpy.data.meshes.new('fan'); me.from_pydata([(0,-.42,1.95)]+fan,[],[(0,i,i+1) for i in range(1,17)]); o=link(bpy.data.objects.new('fan',me)); me.materials.append(mat('fanm',rd,.8,sheen=.6)); 
    for k in range(1,8):
        a=math.pi*k/8; tube([(.1*math.cos(a),-.46,1.98+.1*math.sin(a)),(1.15*math.cos(a),-.46,1.95+.88*math.sin(a))],.025,g)
    tube([(-1.22,-.55,.42)]+A[::-1]+[(1.22,-.55,.42)],.11,mat('arch',gd,.5,metal=.3,sheen=.3))
    bl=mat('bulb','#fff6d0',.4,emit=5,emitcol='#ffe39a')
    for x,y,z in A+[(s*1.22,-.55,z) for s in(-1,1) for z in(.6,.9,1.2,1.5,1.78)]: ell((x,y-.12,z),.062,m=bl,seg=12)
    starm((0,-.62,3.12),.36,mat('s1','#ffd34a',.4,emit=1.0,emitcol='#ffc23a'),depth=.12)
    light('POINT',(0,-1.3,1.6),40,'#ffc27a',.4)
def spot(col='#ffe9a0'):
    d=mat('sd','#4a4468',.5); cone((0,0,.12),.22,.16,.2,m=d,bevel=.03); e=cone((0,-.02,.42),.22,.15,.42,(155,0,0),m=d,bevel=.03); ell((0,-.12,.60),(.19,.12,.19),(35,0,0),m=mat('sl',col,.4,emit=5,emitcol=col))
def boat(c='#e8564a'):
    blob([((-.45+k*.1,0,.10+.10*abs(k-4.5)/4.5),(.12,.22*(1-(abs(k-4.5)/5.6)**2),.13)) for k in range(10)],lambda p:lin('#fff4e0') if p.z>.17 else lin(c),voxel=.03,smooth=2,fur=.02,count=5000,furr=.008)
    tube([(0,0,.1),(0,0,1.15)],.028,mat('po','#b8804f',.8))
    for V,cc in(([(.05,0,.32),(.05,0,1.1),(.52,-.05,.34)],'#fff8ea'),([(-.05,0,.34),(-.05,0,.98),(-.38,-.04,.36)],'#ffc23d')):
        me=bpy.data.meshes.new('sl'); me.from_pydata(V,[],[(0,1,2)]); o=link(bpy.data.objects.new('sl',me)); o.modifiers.new('s','SOLIDIFY').thickness=.03; me.materials.append(mat('sm',cc,.9,sheen=.4))
def rowboat():
    blob([((-.4+k*.1,0,.08+.09*abs(k-4)/4),(.10,.20*(1-(abs(k-4)/5)**2),.10)) for k in range(9)],lambda p:lin('#c8703f'),voxel=.03,smooth=2,fur=.015,count=3000,furr=.008)
    ell((0,0,.17),(.30,.11,.04),m=mat('bi','#7a4530',.9)); box((-.05,0,.2),(.10,.34,.04),m=mat('se','#ffd9a0',.8),bevel=.01)
def rainbow(r=1.0):
    for i,c in enumerate(['#ff6f7a','#ffab5a','#ffe36a','#7fd07f','#6fb8f0','#a98ae8']):
        q=r-i*.085; tube([(q*math.cos(a*math.pi/12),0,q*math.sin(a*math.pi/12)) for a in range(13)],.047,mat('rb%d'%i,c,.9,sheen=.5))
    for s in(-1,1): cloud((s*(r-.2),-.05,.04),.20,'#ffffff',int(s+2))
def bridge(L=1.5,W=.92):
    w=mat('bw','#c98a58',.8,bump=.4,bscale=9); d=mat('bd','#8a5438',.8)
    for s in(-1,1):
        tube([(-L/2-.1,s*W/2,.12),(0,s*W/2,.36),(L/2+.1,s*W/2,.12)],.05,d)
        for k in(-1,0,1): tube([(k*L*.45,s*W/2,-.1),(k*L*.45,s*W/2,.22+.14*(k==0))],.06,w)
# ---------- layout, all in percent of the picture (u right, v down)
LAY={
'l':dict(con=[(58,49,.8,0),(62,52,.78,1),(66.5,48.5,.85,2),(68.5,54.5,.7,1),(56.5,55,.6,2),(73,78.5,.66,1),(76.5,79.8,.66,0),(79.5,78.5,.6,2),(94.5,68,.7,0),(94,61,.7,1)],path=[(12,82),(19,88),(29,85),(39,89),(50,86.5),(61,89),(72,87),(82,86.5),(88.5,79),(87,69),(79,62.5),(69,61.5),(58,58.5),(48,61),(38,60.5),(29,58.5),(20,61),(12.5,55),(11,44),(17,36),(27,36),(37,34),(47,36.5),(57,35),(66,36.5),(75,35)],
 box=(50,51,47.5,46),inlets=[(3,71,7.5),(98,44,10)],
 reg=[(24,80),(64,80),(80,58),(30,56),(22,30),(68,28)],
 lake=(36.5,51,6.8,3.6),river=[(75,48),(73,55),(73.5,63),(76,68),(80,72),(85,74.5),(90,75.5),(100,77)],
 ob=dict(uni=(26,79.5,.80),uni2=(41,80.5,.58),rain=(13.5,73,.9),school=(60,80.2,.78),mount=(81,51.5,.80),t1=(20,52.5,.84),t2=(12.8,48,.0),t3=(50.5,53,.84),fire=(28,53.5,.72),house=(27,29.5,.92),gard=(42,28.5,.75),fence=(42,31.6,.8),theat=(70,28,.86),sp1=(57.5,29,.75),sp2=(83,29,.75),boat=(95.5,45,1.0),bunt=((29,45.5),(45,45.5)))),
'p':dict(con=[(64,49,.78,0),(68,46,.8,1),(63.5,54,.7,2),(76,77,.66,1),(80.5,79,.6,0),(95,66,.72,0),(94,59,.72,1)],path=[(12,84),(21,90),(33,87.5),(45,90),(57,87.5),(69,89.5),(81,87),(88.5,80),(87.5,71),(80,65),(69,62),(57,58),(45,60),(34,60.5),(23,58),(13.5,52.5),(11,43.5),(16,36.5),(27,34.5),(38,36.5),(49,33.5),(60,35.5),(70,33.5),(79,34)],
 box=(50,51,47,46.5),inlets=[(2,69,8),(99,46,10.5)],
 reg=[(22,80),(65,80),(80,58),(30,54),(22,30),(68,28)],
 lake=(39,51.5,9,3.3),river=[(72,48),(69,55),(69.5,62),(73,67),(78,70),(84,73),(90,74.5),(100,76)],
 ob=dict(uni=(25,81,.84),uni2=(41,82,.56),rain=(14,72,1.0),school=(63,81.5,.86),mount=(79,53,.86),t1=(23,51.5,.86),t2=(12.8,48,.0),t3=(56.5,52.5,.80),fire=(33,46,.8),house=(24,29,.98),gard=(43,27.5,.72),fence=(43,30.1,.8),theat=(69.5,27.5,1.0),sp1=(51.5,29,.8),sp2=(88.5,29,.75),boat=(95,47,1.0),bunt=((39,45),(56,45)))),
}
GC=['#a5d977','#b7a6e6','#3f8f58','#d3dc72','#e8a95e','#b9689e']   # ground colour of the regions
def build(o):
    L=LAY[o]; sc=bpy.context.scene; por=o=='p'; W,H=(12,16) if por else (16,12); el=R(56); D=26.7; T=Vector((0,0,G))
    c=cam(T+Vector((0,-math.cos(el),math.sin(el)))*D,T,lens=60); bpy.context.view_layer.update()
    Rm=c.matrix_world.to_3x3(); C=c.location.copy()
    def W3(u,v,z=G):
        a=max(sc.render.resolution_x,sc.render.resolution_y); d=Vector(((u/100-.5)*sc.render.resolution_x/a*36,(.5-v/100)*sc.render.resolution_y/a*36,-60)); d=Rm@d; t=(z-C.z)/d.z; return C+d*t
    Ri=np.array(Rm.transposed()); Cn=np.array(C); asp=H/W
    def scr(P):
        q=(P-Cn)@Ri.T; f=60/36*max(W,H)/W; return np.c_[50+100*f*q[:,0]/-q[:,2],50-100*f*q[:,1]/-q[:,2]/asp]   # percent
    # path (world), even arc length
    pw=bez([W3(u,v) for u,v in L['path']],600); ps=scr(np.array([tuple(p) for p in pw])); px=np.c_[ps[:,0],ps[:,1]*asp]
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(px,axis=0),axis=1))]; idx=[int(np.argmin(abs(s-s[-1]*(.012+.976*k/23)))) for k in range(24)]
    pts=[pw[i] for i in idx]; Pn=np.array([tuple(p)[:2] for p in pw])
    rc=np.array([[u,v*asp] for u,v in L['reg']]); rvs=np.array([tuple(p)[:2] for p in bez([W3(*q) for q in L['river']],200)])
    lk=L['lake']; bx=L['box']; rnd=random.Random(4)
    # nearest path sixth decides the region as well as the region centre
    seg=np.array([min(5,int(k/600*6)) for k in range(600)])
    def grid(x0,x1,y0,y1,n):
        nx=n; ny=int(n*(y1-y0)/(x1-x0)); xs,ys=np.meshgrid(np.linspace(x0,x1,nx+1),np.linspace(y0,y1,ny+1)); return nx,ny,np.c_[xs.ravel(),ys.ravel()]
    def dmin(A,B):
        out=np.full(len(A),9e9); w=np.zeros(len(A),int)
        for i in range(0,len(A),4000): d=np.linalg.norm(A[i:i+4000,None]-B[None],axis=2); w[i:i+4000]=d.argmin(1); out[i:i+4000]=d.min(1)
        return out,w
    ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
    a=W3(-14,112,0); b=W3(114,-14,0); x1=max(abs(a.x),abs(b.x))+1.5; nx,ny,XY=grid(-x1,x1,a.y,b.y,420)
    nz=lambda f,k=0:np.array([noise.noise(Vector((x*f,y*f,k))) for x,y in XY])
    n1,n2,n3=nz(.55),nz(1.6,3),nz(5,7)
    P3=np.c_[XY,np.full(len(XY),G)]; uv=scr(P3); q=np.c_[uv[:,0],uv[:,1]*asp]
    # island signed distance in percent of the width (negative inside)
    hx,hy=bx[2],bx[3]*asp; rr=17; dq=np.maximum(np.abs(q-np.array([bx[0],bx[1]*asp]))-np.array([hx-rr,hy-rr]),0); sd=np.linalg.norm(dq,axis=1)-rr+n1*3.2+n2*1.0
    for (u,v,r) in L['inlets']: di=r-np.linalg.norm(q-np.array([u,v*asp]),axis=1)+n2*1.2; sd=np.log(np.exp(sd/1.5)+np.exp(di/1.5))*1.5
    up=1-ss(-3.4,-.4,sd)              # 1 inland .. 0 beach
    dp,wp=dmin(XY,Pn); dr,_=dmin(XY,rvs); dl=np.sqrt(((q[:,0]-lk[0])/lk[2])**2+((q[:,1]-lk[1]*asp)/(lk[3]*asp))**2)+n2*.10
    z=np.where(sd<0,.18+(G-.18)*up,.18-.6*ss(0,2,sd)); z+=up*.10*n1*ss(.4,1.0,dp)
    rw=.36; z-=up*.22*(1-ss(rw*.7,rw*1.5,dr)); z-=.20*(1-ss(.85,1.08,dl))
    # colours
    reg=np.array([lin(h) for h in GC]); mixw=np.zeros((len(XY),6))
    for k in range(6):
        d1=np.linalg.norm((q-rc[k])*[1,1.35],axis=1); mixw[:,k]=np.exp(-(d1+n1*7+n2*3)/2.6+20)
    mixw/=mixw.sum(1)[:,None]; col=mixw@reg
    col*=(1+.22*n2+.12*n3)[:,None]; sand=np.array(lin('#f4dcaa'))
    def lay(c,t): 
        nonlocal col; col=col*(1-t[:,None])+np.array(lin(c))*t[:,None]
    lay('#f4dcaa',ss(-2.6,-1.2,sd)); lay('#e9d3a2',(1-ss(1.05,1.25,dl))); lay('#e9d3a2',(1-ss(rw*1.3,rw*1.8,dr))*up)
    lay('#3f9fd0',(1-ss(rw*.9,rw*1.15,dr))*up); lay('#3f9fd0',1-ss(.93,1.02,dl))
    pwid=.40; lay('#fff0cf',(1-ss(pwid*.95,pwid*1.12,dp+.05*n3))); lay('#caa878',ss(pwid*.98,pwid*1.10,dp+.05*n3)*(1-ss(pwid*1.12,pwid*1.34,dp+.05*n3)))
    def mesh(name,XYZ,nx,ny,col,L_,cnt,rad,keep=None,comb=(.05,-.1,.3)):
        F=[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(ny) for i in range(nx) if keep is None or keep[j*(nx+1)+i]]
        me=bpy.data.meshes.new(name); me.from_pydata([tuple(map(float,v)) for v in XYZ],[],F); me.update(); me.polygons.foreach_set('use_smooth',[True]*len(F))
        ca=me.color_attributes.new('Col','FLOAT_COLOR','POINT'); ca.data.foreach_set('color',np.c_[col,np.ones(len(col))].astype(np.float32).ravel())
        ob=link(bpy.data.objects.new(name,me)); me.materials.append(mat('g',attr=True,rough=1,sheen=.2)); felt(ob,L_,cnt,rad,3,comb=comb,lighten=1.08); return ob
    # raised path cushion
    z+=.07*(1-ss(pwid*.6,pwid*1.15,dp))*(1)
    br=(1-ss(.45,.8,dr))*(1-ss(pwid*1.0,pwid*1.3,dp)); z=z*(1-br)+(G+.12)*br   # the path crosses the river on a bridge
    isl=mesh('island',np.c_[XY,z],nx,ny,col,.10,int(FUR*330000),.017,keep=sd<3)
    gz=lambda x,y:float(z[np.argmin((XY[:,0]-x)**2+(XY[:,1]-y)**2)])
    def A(u,v): p=W3(u,v); p.z=gz(p.x,p.y); return p
    # sea
    wv=.05*np.sin(XY[:,1]*3.2+1.5*np.sin(XY[:,0]*.8)+n1*4)
    sc0=mix(lin('#2f8fc8'),lin('#2f8fc8'),0); t=ss(0,9,sd+n1*2); sea=np.array(lin('#6fd0dc'))*(1-t)[:,None]+np.array(lin('#2f7fc4'))*t[:,None]
    crest=ss(.55,.95,np.sin(XY[:,1]*3.2+1.5*np.sin(XY[:,0]*.8)+n1*4))*.35; sea=sea*(1-crest[:,None])+np.array(lin('#8fd8ee'))*crest[:,None]
    foam=np.exp(-((sd-1.1+n3*.5)/.55)**2)*.9; sea=sea*(1-foam[:,None])+np.array(lin('#ffffff'))*foam[:,None]
    mesh('sea',np.c_[XY,wv+.05],nx,ny,sea,.09,int(FUR*260000),.018,keep=(sd>-3),comb=(.35,-.05,.05))
    wm=mat('wave','#ffffff',1,sheen=.6,emit=.08)
    k=0
    for _ in range(4000):
        if k>=26: break
        i=rnd.randrange(len(XY)); u,v=uv[i]
        if not(1<u<99 and 1<v<99) or sd[i]<2.6 or any((XY[i][0]-a)**2+(XY[i][1]-b)**2<.8 for a,b in PLACED): continue
        PLACED.append(tuple(XY[i])); k+=1; x,y=XY[i]; s_=rnd.uniform(.16,.26)
        for j in(-1,0,1): tube([(x+(j-.5)*s_*1.7+s_*.85*math.cos(t),y,.10+s_*.42*math.sin(t)) for t in [math.pi*q_/4 for q_ in range(5)]],s_*.24,wm)
    # water of the lake
    wat=mat('wat','#4fb4dc',.12,coat=.5); l0=W3(lk[0],lk[1]); 
    ell((l0.x,l0.y,G-.10),(lk[2]/100*W*.985,lk[3]/100*W*asp/math.sin(el)*.985,.02),m=wat,seg=48)
    O=L['ob']; P=lambda k:A(*O[k][:2])
    # 1 meadow
    put(group(rainbow),P('rain'),O['rain'][2],0,-22)
    put(group(lambda:chars.unicorn('a','happy')),P('uni'),O['uni'][2],0,-20); put(group(lambda:chars.unicorn('b','happy')),P('uni2'),O['uni2'][2],0,-20)
    # 2 school
    put(group(school),P('school'),O['school'][2],0,-20)
    # 3 mountain, forest, bridge
    put(group(mountain),P('mount'),O['mount'][2],0,-12)
    dd=np.array([np.linalg.norm(rvs-Pn[k],axis=1).min() for k in range(600)]); 
    for i in [k for k in range(60,400) if dd[k]<.08 and dd[k]==dd[max(0,k-15):k+16].min()]:
        tg=pw[i+6]-pw[i-6]; e=group(bridge); e.location=(pw[i].x,pw[i].y,G-.02); e.rotation_euler=(0,0,math.atan2(tg.y,tg.x))
    # 4 camp
    put(group(tent,'#e8564a'),P('t1'),O['t1'][2],-12,-14); put(group(tent,'#3f9fd8'),P('t3'),O['t3'][2],14,-14)
    if O['t2'][2]: put(group(tent,'#ffc23d'),P('t2'),O['t2'][2],8,-14)
    put(group(campfire),P('fire'),O['fire'][2],0,-10); p=W3(lk[0]+1,lk[1]); p.z=G-.10; put(group(rowboat),p,1.0,20,0)
    a_,b_=[A(*q_) for q_ in O['bunt']]; group(bunting,a_,b_,9,.25,.85)
    # 5 house
    put(group(crooked),P('house'),O['house'][2],0,-18); put(group(garden),P('gard'),O['gard'][2],0,-8); put(group(fence,10),P('fence'),O['fence'][2],0,-8)
    # 6 theatre
    put(group(theatre),P('theat'),O['theat'][2],0,-20)
    for k_ in('sp1','sp2'): put(group(spot),P(k_),O[k_][2],25 if k_=='sp1' else -25,-5)
    p=W3(*O['boat'][:2],z=.05); put(group(boat),p,O['boat'][2],-8,-8)
    # vegetation, kept away from the path, water and big things
    big=[(O[k_][0],O[k_][1],r) for k_,r in dict(uni=10,uni2=9,rain=8,school=17,mount=15,t1=7,t3=7,fire=4,house=9,gard=7,theat=16,sp1=2.5,sp2=2.5).items()]+[(lk[0],lk[1]+lk[3],lk[2]+3),((O['bunt'][0][0]+O['bunt'][1][0])/2,O['bunt'][0][1],12)]
    def ok(u,v,i,r,m=.62):
        if sd[i]>-3 or dp[i]<m or dr[i]<.6 or dl[i]<1.3: return False
        for (a,b,q_) in big:
            if abs(u-a)<q_ and -q_*1.25/asp<v-b<8.5: return False
        return True
    con=[group(conifer,*c_) for c_ in(('#1f6a4f','#4fa06a'),('#2f7a48','#7fc070'),('#1f5f5a','#4f9a8a'))]; 
    rt=dict(pink=group(roundtree,'#f08ab0','#ffd3e0',1),green=group(roundtree,'#5fae5a','#b8e07a',2),lil=group(roundtree,'#8a6ad0','#c8b0f0',3),oran=group(roundtree,'#e07a3a','#ffc45a',4),plum=group(roundtree,'#a8408a','#f08ac0',5))
    for e in con+list(rt.values()): e.location=(0,-60,0)
    rs=scr(np.c_[rvs,np.full(200,G)]); kinds=[['pink','green'],['lil','pink'],con,['green',con[1]],['oran','oran'],['plum','lil']]; tr=[]; cnt=[0]*6
    for (u,v,s_,k_) in L['con']: dup(con[k_],A(u,v),s_,rnd.uniform(0,360)); tr.append(tuple(A(u,v))[:2])
    lim=[4,5,26,7,7,6]
    for _ in range(9000):
        i=rnd.randrange(len(XY)); u,v=uv[i]; k_=int(np.argmax(mixw[i])); r=1.0 if k_==2 else 1.25
        s_=rnd.uniform(.62,.85) if k_==2 else rnd.uniform(.5,.66)
        if cnt[k_]>=lim[k_] or not ok(u,v,i,0,.70) or any((XY[i][0]-a)**2+((XY[i][1]-b)*.9)**2<(.62 if k_==2 else 1.0)**2 for a,b in tr): continue
        # a tree must not stick up over the path behind it
        hh=s_*2.2*.62/W*100/asp; w_=s_*.6/W*100+3.2
        if ((np.abs(rs[:,0]-u)<w_-1)&(rs[:,1]<v+1)&(rs[:,1]>v-hh)).any(): continue
        if ((np.abs(ps[:,0]-u)<w_)&(ps[:,1]<v+1)&(ps[:,1]>v-hh-4.6/asp)).any(): continue
        tr.append(tuple(XY[i])); cnt[k_]+=1; e=rnd.choice(kinds[k_]); e=rt[e] if isinstance(e,str) else e; dup(e,(XY[i][0],XY[i][1],float(z[i])-.03),s_*(1 if k_==2 else 1),rnd.uniform(0,360) if k_==2 else rnd.uniform(-20,20))
    fl=[['#ff7fb0','#ffffff','#a98aff','#ffd34a','#ff6f6f'],['#ffffff','#ffd34a'],['#ff7a5a','#ffffff'],['#ffffff','#ff8f4a'],['#ffe25a','#ff6a4a'],['#ffd34a','#ffc0e0']]
    prot={}
    def fproto(c_):
        if c_ not in prot: prot[c_]=group(flower,(0,0,0),.24,c_); prot[c_].location=(0,-60,0)
        return prot[c_]
    cnt=[0]*6; lim=[75,14,10,14,22,18]; fp=[]
    for _ in range(15000):
        i=rnd.randrange(len(XY)); u,v=uv[i]; k_=int(np.argmax(mixw[i])); q_=XY[i]
        if cnt[k_]>=lim[k_] or sd[i]>-3 or dp[i]<.56 or dr[i]<.55 or dl[i]<1.3 or any((q_[0]-a)**2+(q_[1]-b)**2<.06 for a,b in fp) : continue
        fp.append(tuple(q_)); cnt[k_]+=1; dup(fproto(rnd.choice(fl[k_])),(q_[0],q_[1],float(z[i])),rnd.uniform(.8,1.25),rnd.uniform(-20,20),-48)
    for (u,v,c_,s_) in [(L['reg'][2][0]-14,L['reg'][2][1]-2,'#e8604f',.5),(L['reg'][2][0]-12,L['reg'][2][1]-1,'#f2915a',.36)]:
        p=A(u,v); mushroom(p,s_,c_)
    # light: warm late morning from the upper left
    world('#a9c8ff',.62); light('SUN',(-7,-3,10),3.3,'#fff0d4',.2,(0,0,0)).data.angle=R(9); light('AREA',(8,-14,12),900,'#ffe0c8',10,(0,0,0))
    bpy.context.view_layer.update(); out=[]; ov=[]
    for k_,p in enumerate(pts):
        q_=w2c(sc,c,Vector((p.x,p.y,G+.05))); out.append([round(q_.x*100,2),round((1-q_.y)*100,2)])
    dg=bpy.context.evaluated_depsgraph_get()
    for k_ in range(0,600,4):
        p=Vector((pw[k_].x,pw[k_].y,G+.09)); d=p-C; hit,loc,_,_,ob,_=sc.ray_cast(dg,C,d.normalized(),distance=d.length-.12)
        if hit: ov.append((k_//25+1,ob.name,(ob.parent.children[0].name if ob.parent else '')))
    print('BLOCKED',o,sorted(set(ov)))
    json.dump(out,open(f'out2/d/path_{o}.json','w'))
PLACED=[]
if __name__=='__main__':
    o,w,h,spp=sys.argv[1],*map(int,sys.argv[2:5]); FUR=float(sys.argv[5]) if len(sys.argv)>5 else 1
    reset(w,h,spp,False); bpy.context.scene.cycles.adaptive_threshold=.05; build(o); render(f'out2/d/map_{o}.png')
