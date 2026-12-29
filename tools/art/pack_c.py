from lib import *
import time
V=Vector
# ---------- helpers ----------
def grp(loc=(0,0,0),rot=(0,0,0),s=1,parent=None):
    g=link(bpy.data.objects.new('g',None)); g.location=loc; g.rotation_euler=[R(a) for a in rot]; g.scale=(s,)*3
    if parent: g.parent=parent
    return g
_mc={}
def M(col,rough=.7,**k):
    k={**dict(sheen=.35,bump=.2,bscale=30),**k}; return mat('m'+col,col,rough,**k)
def gloss(col,**k): return mat('g'+col,col,.2,coat=.7,**k)
def wool(o,col,L=.03,count=6000,rad=.005,comb=(0,-.15,-.45)):
    "bake modifiers+scale, paint (col = hex or fn(local p)) and felt it"
    dg=bpy.context.evaluated_depsgraph_get(); dg.update(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear()
    me.transform(Matrix.Diagonal((*o.scale,1))); o.scale=(1,1,1)
    if o.type=='CURVE':
        n=link(bpy.data.objects.new('w',me)); n.location=o.location; n.rotation_euler=o.rotation_euler; n.parent=o.parent; bpy.data.objects.remove(o); o=n
    else: o.data=me
    ca=me.color_attributes.get('Col') or me.color_attributes.new('Col','FLOAT_COLOR','POINT')
    f=col if callable(col) else (lambda p,c=lin(col):c)
    for v,c in zip(me.vertices,ca.data):
        k=1+.1*noise.noise(v.co*5); q=f(v.co); c.color=(q[0]*k,q[1]*k,q[2]*k,1)
    me.color_attributes.active_color=ca; me.materials.clear(); me.materials.append(mat('wool',attr=True,rough=.95,sheen=.35,sss=.05)); me.update()
    if L: felt(o,L,count,rad,comb=comb)
    return o
def lathe(prof,m=None,seg=48,wave=0,nw=9,loc=(0,0,0),rot=(0,0,0),sy=1,parent=None,sub=4):
    P=bez([(r,0,z) for r,z in prof],(len(prof)-1)*sub+1) if sub>1 else [V((r,0,z)) for r,z in prof]; vs=[];F=[]; n=len(P)
    for i,p in enumerate(P):
        for k in range(seg):
            a=k/seg*2*math.pi; r=max(p.x,.001)*(1+wave*(i/(n-1))**1.5*math.sin(a*nw)); vs.append((r*math.cos(a),r*math.sin(a)*sy,p.z))
    for i in range(n-1):
        for k in range(seg): F.append((i*seg+k,i*seg+(k+1)%seg,(i+1)*seg+(k+1)%seg,(i+1)*seg+k))
    me=bpy.data.meshes.new('lathe'); me.from_pydata(vs,[],F); me.update()
    for f in me.polygons: f.use_smooth=True
    import bmesh
    bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
    o=link(bpy.data.objects.new('lathe',me)); o.location=loc; o.rotation_euler=[R(a) for a in rot]
    if m: me.materials.append(m)
    if parent: o.parent=parent
    return o
def puff(pts,depth,loc=(0,0,0),rot=(0,0,0),m=None,vox=.03,it=6,parent=None,s=1):
    "extruded XZ polygon, softened"
    import bmesh
    me=bpy.data.meshes.new('puff'); bm=bmesh.new(); f=bm.faces.new([bm.verts.new((x*s,-depth/2,z*s)) for x,z in pts])
    e=bmesh.ops.extrude_face_region(bm,geom=[f]); bmesh.ops.translate(bm,vec=(0,depth,0),verts=[v for v in e['geom'] if isinstance(v,bmesh.types.BMVert)])
    bmesh.ops.triangulate(bm,faces=bm.faces[:]); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
    o=link(bpy.data.objects.new('puff',me)); q=o.modifiers.new('r','REMESH'); q.mode='VOXEL'; q.voxel_size=vox; q=o.modifiers.new('s','SMOOTH'); q.iterations=it; q.factor=.5
    dg=bpy.context.evaluated_depsgraph_get(); me2=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data=me2
    for f in me2.polygons: f.use_smooth=True
    o.location=loc; o.rotation_euler=[R(a) for a in rot]
    if m: me2.materials.append(m)
    if parent: o.parent=parent
    return o
def star_pts(r,q=.5,n=5): return [((r if i%2==0 else r*q)*math.sin(i*math.pi/n),(r if i%2==0 else r*q)*math.cos(i*math.pi/n)) for i in range(2*n)]
def heart_pts(r): return [(r*.0625*16*math.sin(t)**3,r*.0625*(13*math.cos(t)-5*math.cos(2*t)-2*math.cos(3*t)-math.cos(4*t))) for t in [k/36*2*math.pi for k in range(36)]]
def crescent(r):
    a=[(r*math.sin(R(t)),r*math.cos(R(t))) for t in range(115,375,8)]  # opens to the top right
    b=[(r*.38+r*.80*math.sin(R(t)),r*.18+r*.80*math.cos(R(t))) for t in range(346,142,-8)]
    return a+b
def moon2(loc,r,rot=0,parent=None): return puff(crescent(r),r*.35,loc,(0,rot,0),mat('mo','#ffc22e',.6,emit=.35,emitcol='#ffae12',sheen=.2),vox=r*.05,parent=parent)
def sun(loc,r,face=False,rays=12,parent=None,half=False):
    g=grp(loc,parent=parent); m=mat('sun','#ffc93a',.6,emit=.45,emitcol='#ffb01e',sheen=.4,bump=.3); m2=mat('ray','#ff9a2e',.6,emit=.35,emitcol='#ff8a1e',sheen=.4)
    ell((0,0,0),(r,r*.4,r),m=m,parent=g)
    for k in range(rays):
        a=k/rays*2*math.pi+.01
        if half and math.sin(a)<-.1: continue
        cone((1.42*r*math.cos(a),0,1.42*r*math.sin(a)),r*.17,.01,r*.5,(0,90-math.degrees(a),0),m2,parent=g,seg=16)
    return g
def drop(loc,r,rot=(0,0,0),col='#4fb6ff',parent=None): return lathe([(0,r*1.9),(r*.28,r*1.1),(r*.85,r*.1),(r*.85,-r*.6),(r*.4,-r*.95),(0,-r)],mat('dr',col,.12,coat=1,emit=.25),16,loc=loc,rot=rot,parent=parent)
def flake(loc,r,parent=None):
    g=grp(loc,parent=parent); m=mat('sn','#8fd3ff',.5,emit=.35,emitcol='#6cc0ff')
    for k in range(6):
        a=k*math.pi/3+.5; d=V((math.cos(a),0,math.sin(a))); n=V((-d.z,0,d.x)); tube([(0,0,0),d*r],r*.09,m,parent=g)
        for s in(-1,1): tube([d*r*.55,d*r*.85+n*s*r*.28],r*.07,m,parent=g)
def cloudy(loc,s,parent=None,count=22000,c0='#cfd6ff',c1='#ffffff'):
    rnd=random.Random(3); o=blob([((k*.30,rnd.uniform(-.2,.1),.45+rnd.uniform(-.05,.14)),(.42*(1.15-abs(k)/7),.4,.36*(1.15-abs(k)/6)),(0,0,0)) for k in range(-4,5)],lambda p:mix(lin(c0),lin(c1),p.z/.7),voxel=.04,smooth=4,fur=.06,count=count)
    o.location=loc; o.scale=(s,)*3; o.parent=parent; return o
def note(loc,s,col,rot=0,double=False,parent=None):
    g=grp(loc,(0,rot,0),s,parent); m=gloss(col,emit=.15)
    for x in ((0,.5) if double else (0,)): ell((x,0,0),(.17,.09,.13),(0,-20,0),m,parent=g,seg=16); tube([(x+.15,0,.02),(x+.15,0,.72)],.035,m,parent=g)
    if double: box((.40,0,.70),(.57,.09,.13),(0,0,0),m,parent=g)
    else: tube([(.15,0,.70),(.26,0,.55),(.40,0,.46),(.36,0,.28)],.05,m,parent=g,taper=[1.2,1.1,.9,.2])
def torus(loc,R0,r,m,rot=(0,0,0),parent=None,sy=1): 
    g=tube([(R0*math.cos(k*math.pi/6),R0*sy*math.sin(k*math.pi/6),0) for k in range(12)],r,m,cyclic=True,parent=parent); g.location=loc; g.rotation_euler=[R(a) for a in rot]; return g
def cyl(a,b,r,m,parent=None,r2=None): return tube([a,b],r,m,parent=parent,taper=[1,(r2 or r)/r])
# ---------- doll ----------
SK=dict(light='#f8cdb0',peach='#f0b890',tan='#d99a6c',brown='#9c6242',deep='#6f4430')
HX,HY,HZ=.54,.49,.50
def fy(x,z,off=.012): return min(-HY*math.sqrt(max(.05,1-(x/HX)**2-(z/HZ)**2)),-.12-.36*math.sqrt(max(.0,1-(x/.43)**2-((z+.17)/.31)**2)))-off
def patch(top,bot,w,col,off,parent,n=24,cx=0,rough=.5):
    vs=[];F=[];m=6
    for i in range(n+1):
        u=-1+2*i/n
        for j in range(m+1): x=cx+u*w; z=top(u)+(bot(u)-top(u))*j/m; vs.append((x,fy(x,z,off),z))
    for i in range(n):
        for j in range(m): a=i*(m+1)+j; F.append((a,a+1,a+m+2,a+m+1))
    me=bpy.data.meshes.new('p'); me.from_pydata(vs,[],F); o=link(bpy.data.objects.new('p',me)); me.materials.append(mat('pt'+col,col,rough)); o.parent=parent
    for f in me.polygons: f.use_smooth=True
    return o
def fcurve(fn,x0,x1,r,col,parent,off=.01,n=7,taper=True):
    P=[]
    for i in range(n): x=x0+(x1-x0)*i/(n-1); u=2*i/(n-1)-1; z=fn(u); P.append((x,fy(x,z,off),z))
    return tube(P,r,mat('fc',col,.6),taper=[.5]+[1]*(n-2)+[.5] if taper else None,parent=parent)
def mouthd(kind,g,z=-.215):
    lip='#7a2f3a'
    circ=lambda u:math.sqrt(max(0,1-u*u))
    if kind=='smile': fcurve(lambda u:z-.045+.075*u*u,-.15,.15,.015,lip,g)
    elif kind=='flat': fcurve(lambda u:z,-.10,.10,.015,lip,g)
    elif kind in('big','laugh'):
        w,h=(.19,.17) if kind=='big' else (.24,.23)
        t=lambda u:z+.05+.03*u*u; b=lambda u:z+.05+.03*u*u-h*circ(u)
        patch(t,b,w,'#7c1f34',.012,g); patch(lambda u:t(u*.86)-.002,lambda u:t(u*.86)-.055*circ(u*.9),w*.86,'#fffaf0',.02,g); patch(lambda u:z+.05-h+.012+.075*circ(u)*(h/.17),lambda u:z+.05-h*circ(u*.55)+.012,w*.5,'#f2808f',.02,g)
        fcurve(t,-w,w,.013,lip,g,off=.016)
    elif kind=='sad': fcurve(lambda u:z+.0-.085*u*u,-.15,.15,.018,lip,g)
    elif kind=='wail':
        t=lambda u:z+.06*circ(u*.98)+.0-.06*u*u; b=lambda u:z-.07-.05*u*u+.035*(1-u*u); patch(t,b,.17,'#7c1f34',.012,g); fcurve(t,-.17,.17,.014,lip,g,off=.016)
        patch(lambda u:z-.0+.0*u,lambda u:z-.04-.02*u*u,.09,'#f2808f',.02,g)
    elif kind in('o','yawn','sing'):
        w,h=dict(o=(.10,.12),yawn=(.145,.185),sing=(.13,.15))[kind]; c=z-.03
        patch(lambda u:c+h*circ(u),lambda u:c-h*circ(u),w,'#6d1a2e',.012,g); patch(lambda u:c-h*.45+h*.25*circ(u),lambda u:c-h*.93*circ(u*.66),w*.66,'#f2808f',.02,g)
        if kind!='o': patch(lambda u:c+h*.93*circ(u*.6),lambda u:c+h*.60,w*.6,'#fffaf0',.02,g)
        P=[]
        for k in range(12): a=k*math.pi/6; x=w*math.cos(a);q=c+h*math.sin(a); P.append((x,fy(x,q,.014),q))
        tube(P,.016,mat('lp','#c4596a',.5),cyclic=True,parent=g)
    elif kind=='teeth':  # chattering / gritted
        h=.06; w=.17; patch(lambda u:z+h*circ(u*.9),lambda u:z-h*circ(u*.9),w,'#fffaf0',.014,g)
        P=[]
        for k in range(12): a=k*math.pi/6; x=(w+.01)*math.cos(a);q=z+(h+.01)*math.sin(a); P.append((x,fy(x,q,.016),q))
        tube(P,.015,mat('lp',lip,.5),cyclic=True,parent=g); m=mat('tl','#9aa3bd',.6)
        fcurve(lambda u:z+.014*math.sin(u*14),-.15,.15,.007,'#8b93ad',g,off=.02,n=15)
        for k in range(-2,3): x=k*.056; tube([(x,fy(x,z+.05,.018),z+.045),(x,fy(x,z-.05,.018),z-.045)],.005,m,parent=g)
    elif kind=='tongue':
        t=lambda u:z+.05-.02*u*u; b=lambda u:z+.04-.13*circ(u)
        patch(t,b,.16,'#7c1f34',.012,g); fcurve(t,-.16,.16,.013,lip,g,off=.016)
        ell((0,-.475,z-.10),(.085,.045,.15),(-12,0,0),mat('tg','#ff7d92',.35,coat=.3),parent=g); tube([(0,-.52,z-.02),(0,-.525,z-.16)],.007,mat('tg2','#d9566e',.6),parent=g)
    elif kind=='grr':
        t=lambda u:z+.055-.10*u*u; b=lambda u:z-.035-.07*u*u
        patch(t,b,.15,'#fffaf0',.014,g); P=[(-.15+.30*i/6,t(-1+i/3)) for i in range(7)]+[(.15-.30*i/6,b(1-i/3)) for i in range(7)]
        tube([(x,fy(x,q,.016),q) for x,q in P],.014,mat('lp',lip,.5),cyclic=True,parent=g)
        for k in range(-1,2): x=k*.07; tube([(x,fy(x,t(x/.15),.018),t(x/.15)),(x,fy(x,b(x/.15),.018),b(x/.15))],.006,mat('tl','#9aa3bd',.6),parent=g)
def hairdo(style,col,g,tie='#ff6f61',fq=1,fur=.05):
    E=lambda l,s,r=(0,0,0):(l,s,r); c=lin(col); d=mix(c,(0,0,0),.25); lt=mix(c,(1,.9,.8),.22)
    P=[E((0,.07,.07),(.575,.50,.52)),E((0,.17,-.10),(.52,.38,.42))]
    curtain=lambda:[('path',[(.0,-.24,.49),(s*.24,-.41,.38),(s*.46,-.30,.17),(s*.55,-.12,-.05)],.10,.065) for s in(-1,1)]
    side=lambda:[('path',[(-.22,-.22,.50),(.08,-.43,.38),(.38,-.38,.24),(.55,-.14,.0)],.12,.07),('path',[(-.22,-.24,.48),(-.40,-.34,.28),(-.55,-.12,.0)],.10,.06)]
    bangs=lambda:[E((x*.15,-.40+.03*abs(x)**1.7,.31-.012*x*x),(.11,.09,.15),(0,x*7,0)) for x in(-3,-2,-1,0,1,2,3)]
    rnd=random.Random(7); n=16000; ties=[]
    if style=='buns':
        P+=curtain(); 
        for s in(-1,1): P.append(E((s*.43,.04,.56),(.235,.22,.22))); ties.append(((s*.345,.04,.445),.155,(0,s*38,0)))
        n=20000
    elif style=='braids':
        P+=curtain()
        for s in(-1,1):
            P+=[E((s*(.54+.02*k+(.03 if k%2 else -.02)),-.10-.03*k,-.14-.145*k),(.13-.006*k,.115,.115),(0,s*28*(1 if k%2 else -1),0)) for k in range(6)]; ties.append(((s*.655,-.27,-.955),.07,(0,0,0))); P.append(E((s*.66,-.28,-1.04),(.075,.075,.10)))
        n=21000
    elif style=='pony':
        P+=side()+[('path',[(.12,.30,.48),(.50,.36,.68),(.86,.34,.42),(.88,.28,-.08),(1.0,.26,-.42)],lambda t:.09+.13*math.sin(math.pi*min(1,t*1.05)**.8),0)]; ties.append(((.30,.33,.60),.12,(0,50,0))); n=21000
    elif style=='bob': P+=bangs()+[('path',[(s*.44,-.12,.22),(s*.57,-.12,-.08),(s*.52,-.16,-.40)],.13,.13) for s in(-1,1)]+[E((0,.18,-.28),(.54,.34,.26))]; n=20000
    elif style=='long':
        P+=side()+[('path',[(s*.46,-.06,.2),(s*.60,-.05,-.15),(s*.62,.0,-.55),(s*.70,-.02,-.86)],.14,.09) for s in(-1,1)]+[E((0,.24,-.42),(.56,.26,.44))]; n=24000
    elif style=='short': P+=[('path',[(-.36,-.24,.42),(-.12,-.40,.40),(.16,-.45,.35),(.36,-.38,.30)],.12,.08),E((-.40,-.24,.26),(.13,.12,.14)),E((.46,-.18,.22),(.10,.12,.16)),('path',[(-.1,-.2,.5),(.1,-.3,.57),(.24,-.38,.54)],.10,.05)]
    elif style=='messy':
        P+=bangs()
        for k in range(17):
            a=rnd.uniform(-.2,3.35); b=rnd.uniform(-.45,.6); q=V((math.cos(a)*.50,-.05+b*.45,.10+.46*max(-.1,math.sin(a)))); e=V((q.x*1.0,b*.5,q.z)).normalized(); P.append(('path',[q,q+e*.14,q+e*.25+V((.07,0,.0))],.12,.035))
        n=20000
    elif style=='capmess': P+=bangs()+[('path',[(s*.44,-.10,.12),(s*.60,-.06,.02),(s*.72,-.08,-.10+.1*k)],.12,.03) for s in(-1,1) for k in(0,1)]+[E((0,.2,-.2),(.56,.38,.36))]
    elif style=='afro':
        for k in range(46):
            a=k*2.4; t=1-1.35*(k/45); r_=math.sqrt(max(0,1-t*t)); q=V((r_*math.cos(a)*.60,.12+r_*math.sin(a)*.5,.12+t*.52)); 
            if q.y<-.22 and q.z<.33: continue
            P.append(E(q,(.17,.17,.17)))
        n=26000
    elif style=='gbun': P+=curtain()+[E((0,.06,.68),(.25,.23,.21))]; ties.append(((0,.06,.55),.19,(0,0,0))); n=20000
    elif style=='gramps': P=[E((0,.20,-.02),(.565,.36,.36)),E((-.5,.02,-.02),(.09,.15,.17)),E((.5,.02,-.02),(.09,.15,.17))]; n=9000
    elif style=='tuft': P=[('path',[(-.08,-.18,.46),(.02,-.30,.54),(.12,-.32,.46),(.05,-.36,.38)],.06,.03)]; n=1500
    elif style=='up':   # frightened: hair on end
        P+=curtain()+[('path',[(x*.13,-.08,.42),(x*.19,-.08,.70),(x*.26,-.08,.98-.035*x*x)],.13,.02) for x in(-3,-2,-1,0,1,2,3)]+[('path',[(s*.48,.0,.2),(s*.74,0,.38),(s*.92,0,.52)],.13,.02) for s in(-1,1)]; n=24000
    def paint(p): return mix(mix(c,d,.5+.5*math.sin(p.x*26+p.y*9+3*noise.noise(p*3))),lt,.55*sstep(.25,.6,p.z)*(.5+.5*math.sin(p.x*19)))
    blob(P,paint,voxel=.027,smooth=4,fur=fur,count=int(n*fq),parent=g,furr=.006,name='hair')
    for l,r,ro in ties: torus(l,r,.04,M(tie),ro,g)
def limb(pts,r0,r1,bands,end,g,fq=1,shoe=None,foot=(0,-1,0),skin='#fff',thumb=None,fingers=False):
    S=bez(pts,28); cols=[(t,lin(c)) for t,c in bands]; e=S[-1]; dr=(S[-1]-S[-4]).normalized(); P=[('path',pts,r0,r1)]; sk=lin(skin); sh=lin(shoe) if shoe else sk
    if end=='hand':
        P.append((e,(r1*1.22,)*3,(0,0,0))); th=V(thumb) if thumb else V((0,-1,.35)); th=(th-dr*th.dot(dr)).normalized(); P.append(('path',[e,e+th*r1*1.3+dr*r1*.4,e+th*r1*1.75+dr*r1*.9],r1*.5,r1*.38))
        if fingers:
            sd=dr.cross(th).normalized()
            for k in range(4): b=e+th*(k-1.5)*r1*.55+dr*r1*.6; P.append(('path',[b,b+dr*r1*.7+th*(k-1.5)*r1*.12,b+dr*r1*1.35+th*(k-1.5)*r1*.3],r1*.36,r1*.31))
    else:
        f=V(foot).normalized(); P.append(('path',[e-f*r1*.25,e+f*r1*.6,e+f*r1*1.25],r1*1.12,r1*1.05))
    def paint(p):
        i=min(range(28),key=lambda k:(S[k]-p).length_squared); t=i/27
        if end!='hand' and (((p-e).dot(V(foot).normalized())>r1*.75 and (p-e).dot(dr)>-r1*1.5) or (p-e).dot(dr)>-r1*.55): return sh
        c=sk
        for a,q in cols:
            if t<=a: c=q;break
        return c
    return blob(P,paint,voxel=.024 if not fingers else .017,smooth=4,fur=.026,count=int(5200*fq),parent=g,furr=.0055,name='limb')
ARM=lambda s:[(s*.24,0,1.02),(s*.42,-.03,.86),(s*.50,-.12,.64)]
LEG=lambda s:[(s*.14,0,.56),(s*.15,0,.34),(s*.15,0,.11)]
MAIN=dict(skin='peach',hair='#6b3d22',style='buns',iris='#7a4522',top='#ff6b5e',bottom='dress',legc=None,sock='#fff6e8',shoe='#c23b4b',sleeve=.42,trim='#ffe9c9')
def doll(loc=(0,0,0),rot=(0,0,0),s=1,hs=1,arms=None,legs=None,feet=((0,-1,0),(0,-1,0)),skin='peach',hair='#6b3d22',style='buns',iris='#6b3f22',top='#ff6b5e',bottom='pants',botc='#3d63b8',legc=None,sock=None,shoe='#c23b4b',sleeve=1,trim=None,
    eyes='open',mouth='smile',brow='soft',look=(0,0),hr=(0,0,0),hw=None,hoff=(0,0,0),body=True,head=True,blushc='#ff7d7d',blush=1,skirt_rot=(0,0,0),tie='#ff6f61',fq=1,bust=False,eyer=.118,lash=True,belly=1,browc=None,parent=None,thumbs=(None,None),stripe=None,bare=False,legr=.115):
    g=grp(loc,rot,s,parent); sk=SK.get(skin,skin); a=arms or (ARM(-1),ARM(1)); l=legs or (LEG(-1),LEG(1)); g['x']=1
    if body:
        tc=lin(top); tr=lin(trim) if trim else None; bc=lin(botc)
        def tp(p):
            if bottom in('pants','shorts') and p.z<.70: return bc
            if tr and p.z>1.045 : return tr
            if stripe and int((p.z+2)/.095)%2: return lin(stripe)
            return tc
        blob([((0,0,.76),(.30*belly,.25*belly,.30),(0,0,0)),((0,0,.98),(.245,.20,.22),(0,0,0))],tp,voxel=.026,smooth=4,fur=.028,count=int(9000*fq),parent=g,furr=.0055,name='torso')
        cone((0,0,1.14),.13,.12,.16,m=mat('nk',sk,.9),parent=g)
        for i,A in enumerate(a):
            if A: limb(A,.105,.085,[(sleeve,top)],'hand',g,fq,skin=sk,thumb=thumbs[i])
        if not bust:
            for i,L in enumerate(l):
                if not L: continue
                bands=[(1,botc)] if bottom=='pants' else ([(.5,botc)] if bottom=='shorts' else [])
                if legc: bands=[(1,legc)]
                elif sock: bands=bands+[(.62,sk),(1,sock)]
                limb(L,.135 if bottom!='dress' else legr,.10,bands,'foot',g,fq,shoe=sk if bare else shoe,foot=feet[i],skin=sk)
        if bottom in('dress','skirt'):
            c=top if bottom=='dress' else botc; hz=.36
            o=lathe([(.262,.86),(.33,.72),(.43,.55),(.53,hz),(.50,hz-.02),(.30,.50),(.02,.55)],wave=.045,nw=8,parent=g,rot=skirt_rot,sy=.88)
            c0=lin(c); wt=lin(trim or c); wool(o,lambda p:mix(c0,wt,sstep(hz+.07,hz+.045,p.z)),.03,int(11000*fq),.0055)
            torus((0,0,.865),.262,.03,M(trim or '#ffe9c9'),parent=g,sy=.88)
    h=None
    if head:
        h=grp((V((0,-.02,1.12+.50*hs))+V(hoff)),hr,hs,g)
        if hw is not None:
            bpy.context.view_layer.update(); w=g.matrix_world.to_3x3().normalized(); h.rotation_euler=(w.inverted()@Euler([R(x) for x in hw]).to_matrix()).to_euler()
        c=lin(sk); dk=mix(c,lin('#c0503c'),.30)
        P=[((0,0,0),(HX,HY,HZ),(0,0,0)),((0,-.12,-.17),(.43,.36,.31),(0,0,0))]+[((q*.55,-.05,-.05),(.085,.06,.11),(0,0,0)) for q in(-1,1)]+[((0,-.495,-.085),(.05,.045,.042),(0,0,0))]
        hb=blob(P,lambda p:mix(c,dk,.8*sstep(.09,.04,(p-V((0,-.53,-.085))).length)),voxel=.026,smooth=3,fur=0,parent=h,name='head',blush=[(V((q*.33,-.37,-.14)),.15*blush,blushc) for q in(-1,1)])
        felt(hb,.013,int(15000*fq),.005,1,lighten=1.12,clear=[(V((0,-.56,-.16)),.40)]+[(V((q*.195,-.46,.015)),eyer*1.02) for q in(-1,1)]+[(V((x,-.45,-.22)),.07) for x in(-.1,0,.1)])
        for i,q in enumerate((-1,1)):
            md=eyes[i] if isinstance(eyes,tuple) else eyes
            if md: eye((q*.195,-.437,.015),eyer,iris,md,look=(look[0]-q*.05,look[1]),yaw=q*20,tilt=q*4,side=q,lash=lash,parent=h)
        bc=browc or '#%02x%02x%02x'%tuple(int(int(hair.lstrip('#')[i:i+2],16)*.8) for i in(0,2,4))
        if brow:
            fn=dict(soft=lambda u:.19-.028*u*u,up=lambda u:.265-.04*u*u,sad=lambda u:.215-.055*u,angry=lambda u:.155+.075*u,flat=lambda u:.18+0*u)[brow]
            for q in(-1,1):
                f=lambda u,q=q:fn(u*q if brow in('sad','angry') else u); 
                fcurve(f,q*.195-.095,q*.195+.095,.02 if brow!='angry' else .034,bc,h,off=.02 if brow!='angry' else .055,n=5)
        if mouth: mouthd(mouth,h)
        if style: hairdo(style,hair,h,tie,fq)
    return g,h
def girl(**k): return doll(**{**MAIN,**k})
def glasses(h,col='#b5422f',r=.15):
    m=gloss(col)
    for s in(-1,1): torus((s*.195,-.565,.01),r,.018,m,(90,0,s*14),h); tube([(s*.335,-.52,.03),(s*.50,-.3,.05),(s*.56,-.06,.03)],.014,m,parent=h)
    tube([(-.06,-.60,.03),(0,-.62,.055),(.06,-.60,.03)],.017,m,parent=h)
def mustache(h,col,w=.2):
    blob([('path',[(0,-.525,-.155),(s*w*.45,-.53,-.165),(s*w*.85,-.475,-.20),(s*w*1.15,-.43,-.15)],lambda t:.058*(1-t*.72),0) for s in(-1,1)],lambda p:lin(col),voxel=.016,smooth=2,fur=.035,count=3500,parent=h,furr=.0055)
# ---------- props ----------
def capehat(h,col,brim='#ffe08a'):
    o=lathe([(.0,.70),(.27,.66),(.50,.51),(.62,.30),(.63,.20)],parent=h,loc=(0,.05,0),rot=(6,0,0)); wool(o,col,.025,9000,.0055)
    ell((0,-.58,.25),(.42,.30,.035),(12,0,0),M(brim),parent=h); ell((0,.0,.70),.05,m=M(brim),parent=h)
def mic(loc,rot,parent=None,s=1):
    g=grp(loc,rot,s,parent); cone((0,0,-.22),.05,.075,.42,m=gloss('#3a3f5c'),parent=g); ell((0,0,.06),.14,m=mat('mc','#c9cfdd',.35,metal=.6,bump=1,bscale=60),parent=g); torus((0,0,0),.10,.025,gloss('#ffc64a'),parent=g)
def bowl(loc,r,col='#3f8fd6',food='#ffb24a',parent=None):
    lathe([(0,0),(.5*r,.02*r),(.9*r,.35*r),(1.02*r,.72*r),(.95*r,.70*r),(.8*r,.40*r),(0,.2*r)],gloss(col),loc=loc,parent=parent)
    if food:
        ell(V(loc)+V((0,0,.55*r)),(.90*r,.90*r,.14*r),m=M(food),parent=parent)
def spoon(a,b,parent=None,s=1,up=(0,0,1)):
    a,b=V(a),V(b); m=mat('sp','#dfe4ee',.22,metal=.75); tube([a,b],.026*s,m,parent=parent); o=ell(b+(b-a).normalized()*.10*s,(.085*s,.13*s,.035*s),m=m,parent=parent); d=(b-a).normalized(); o.rotation_euler=d.to_track_quat('Y','Z').to_euler(); return b+(b-a).normalized()*.10*s
def glass(loc,rot,s=1,juice='#ff9a2a',parent=None,level=.75):
    g=grp(loc,rot,s,parent); m=mat('gls','#a9dcfa',.12,coat=1,emit=.12)
    lathe([(0,0),(.20,0),(.215,.03),(.28,.72)],m,parent=g,sub=1); torus((0,0,.72),.28,.018,mat('gr','#eaf8ff',.1,coat=1),parent=g); juice or (ell((0,0,.715),(.27,.27,.012),m=mat('gi','#5f9fc8',.3),parent=g),tube([(-.10,-.215,.14),(-.13,-.25,.56)],.018,mat('gh','#ffffff',.3,emit=.6),parent=g)); torus((0,0,.02),.20,.022,mat('gr','#cfeaff',.1,coat=1),parent=g)
    if juice: lathe([(0,.05),(.228,.05),(.226+.066*level,.05+.66*level),(.10,.055+.66*level),(0,.055+.66*level)],mat('ju',juice,.25,coat=.5,emit=.18),parent=g,sub=1)
    return g
def sheet(f,nu,nv,m,parent=None,thick=.03):
    vs=[f(i/nu,j/nv) for j in range(nv+1) for i in range(nu+1)]; F=[(j*(nu+1)+i,j*(nu+1)+i+1,(j+1)*(nu+1)+i+1,(j+1)*(nu+1)+i) for j in range(nv) for i in range(nu)]
    me=bpy.data.meshes.new('sh'); me.from_pydata(vs,[],F); o=link(bpy.data.objects.new('sh',me)); me.materials.append(m); o.parent=parent
    for p in me.polygons: p.use_smooth=True
    s=o.modifiers.new('s','SOLIDIFY'); s.thickness=thick; s.offset=0; return o
def window(scene,w=2.3,h=2.3,curt='#ff8f7a'):
    fm=M('#a8683c',bump=.3); y=0
    if scene=='night': top,mid,bot='#0f1a55','#1d2f86','#3a4fae'
    else: top,mid,bot='#6cc6f5','#ffd9a0','#ff9e62'
    n=24
    for k in range(n):
        t=(k+.5)/n; c=mix(lin(bot),lin(mid),t*2) if t<.5 else mix(lin(mid),lin(top),t*2-1); m=mat('sky%d'%k,'#000000',1); p=m.node_tree.nodes['Principled BSDF']; p.inputs['Emission Color'].default_value=(*c,1); p.inputs['Emission Strength'].default_value=.85; box((0,.25,-h/2+h*t),(w,.02,h/n*1.02),m=m,bevel=0)
    for s in(-1,1): box((s*w/2,.05,0),(.16,.34,h+.16),m=fm,bevel=.04); box((0,.05,s*h/2),(w+.16,.34,.16),m=fm,bevel=.04)
    box((0,-.08,-h/2-.05),(w+.5,.62,.13),m=fm,bevel=.05)
    for s in(-1,1):
        def f(u,v,s=s): 
            x0=w/2+.12; wd=.62-.30*math.sin(min(1,v*1.25)*math.pi*.5)+(.16*sstep(.7,1,v)); return (s*(x0-wd*u),-.22+.05*math.sin(u*22),h/2+.15-(h+.05)*v)
        wool(sheet(f,30,16,M(curt)),curt,.025,7000,.006)
    tube([(-w/2-.3,-.22,h/2+.2),(w/2+.3,-.22,h/2+.2)],.055,gloss('#ffc64a'))
    for s in(-1,1): ell((s*(w/2+.32),-.22,h/2+.2),.10,m=gloss('#ffc64a'))
def hill(col,w,z,h,y=.12):
    puff([(w*math.cos(t),max(-1.1-z,h*math.sin(t))) for t in [k/30*math.tau for k in range(30)]],.14,(0,y,z),m=M(col),vox=.03,it=2)
def bed(L=3.0,sheetc='#7fa8e8',head_h=1.0):
    wd=M('#b0713f',bump=.3); box((0,0,.28),(L,1.5,.26),m=wd,bevel=.06); box((-L/2,0,.62),(.16,1.6,head_h+.3),m=wd,bevel=.07); box((L/2,0,.42),(.16,1.6,.72),m=wd,bevel=.07)
    for x in(-1,1):
        for y in(-1,1): cone((x*L/2,y*.7,.08),.08,.10,.2,m=wd)
    wool(box((.02,0,.52),(L-.14,1.42,.28),bevel=.10),'#fff6ea',.02,9000,.006)
def pillow(loc,rot,s=1,col='#ffffff',parent=None):
    o=blob([((x*.30,y*.17,0),(.20,.16,.13),(0,0,0)) for x in(-1,0,1) for y in(-1,0,1)]+[((0,0,0),(.46,.28,.17),(0,0,0))],lambda p:lin(col),voxel=.03,smooth=5,fur=.022,count=7000,furr=.006); o.location=loc; o.rotation_euler=[R(a) for a in rot]; o.scale=(s,)*3; o.parent=parent; return o
# ---------- pictures ----------
F={}; CAMS={}
def pic(f=None,cam=None):
    def d(f): F[f.__name__.strip('_')]=f; CAMS[f.__name__.strip('_')]=cam; return f
    return d(f) if f else d
KID=dict(sleeve=.45,sock='#fff6e8')
@pic
def teacher():
    g=grp((.78,.55,0)); wd=M('#b97a45',bump=.3); box((.12,0,1.42),(1.75,.10,1.30),m=wd,parent=g,bevel=.04); box((.12,-.05,1.42),(1.52,.06,1.08),m=mat('bb','#2f6b4f',.9,bump=.15),parent=g,bevel=.02)
    for x in(-.55,.80): cyl((x,.05,.85),(x*1.12,.12,0),.05,wd,g)
    ch=mat('chalk','#fff7e6',1,emit=.15); 
    # chalk drawing: a flower and a sun
    tube([(.30+.17*math.cos(k*math.pi/6),-.10,1.62+.17*math.sin(k*math.pi/6)) for k in range(12)],.022,mat('cy','#ffe07a',1,emit=.2),cyclic=True,parent=g)
    for k in range(8): a=k*math.pi/4; tube([(.30+.24*math.cos(a),-.10,1.62+.24*math.sin(a)),(.30+.33*math.cos(a),-.10,1.62+.33*math.sin(a))],.02,mat('cy','#ffe07a',1,emit=.2),parent=g)
    doll((-.42,-.25,0),(0,0,8),1.18,.86,arms=(ARM(-1),[(.24,0,1.02),(.47,-.12,1.0),(.62,-.18,1.22)]),skin='light',hair='#a3522a',style='gbun',top='#7a5bc0',bottom='skirt',botc='#37407a',trim='#fff2dc',sleeve=.8,shoe='#37407a',tie='#ffc64a',mouth='smile')
    h=[o for o in bpy.data.objects if o.type=='EMPTY' and abs(o.scale.x-.86)<.001][0]; glasses(h)
    cyl((.33,-.52,1.38),(.86,.25,1.86),.030,M('#e8a355'),r2=.018); ell((.86,.25,1.86),.045,m=gloss('#e2574c'))
    # book in the other hand
    b=grp((-1.02,-.46,.80),(0,-12,15)); box((0,0,0),(.34,.10,.46),m=M('#e2574c'),parent=b); box((.03,0,0),(.32,.07,.42),m=M('#fff6e4'),parent=b)
@pic
def friend():
    doll((-.52,0,0),(0,0,10),1,arms=([(-.24,0,1.02),(-.52,-.05,1.12),(-.68,-.12,1.42)],[(.24,0,1.02),(.40,-.05,.82),(.50,-.12,.64)]),skin='light',hair='#e0a040',style='bob',top='#ffc93f',bottom='skirt',botc='#e2574c',shoe='#e2574c',mouth='big',eyes='happy',**KID)
    doll((.52,0,0),(0,0,-10),1,arms=([(-.24,0,1.02),(-.40,-.05,.82),(-.50,-.12,.64)],[(.24,0,1.02),(.52,-.05,1.12),(.68,-.12,1.42)]),skin='brown',hair='#2a1c18',style='afro',top='#35b3a0',bottom='shorts',botc='#3d5aa8',shoe='#ff8a3d',mouth='big',lash=False,**KID)
    puff(heart_pts(.24),.18,(0,-.1,2.28),(0,0,0),mat('ht','#ff4f6d',.5,sheen=.4,bump=.2),vox=.02)
@pic
def mom():
    doll((-.25,0,0),(0,0,8),1.22,.82,arms=(ARM(-1),[(.24,0,1.02),(.40,-.10,.80),(.47,-.22,.60)]),skin='light',hair='#8a4a26',style='long',top='#ef6f8e',bottom='dress',trim='#fff0e0',sleeve=.5,shoe='#a83a5e')
    puff(heart_pts(.13),.08,(-.22,-.33,1.02),(0,0,8),M('#ffffff'),vox=.014)
    doll((.62,-.22,0),(0,0,-14),.72,1.05,arms=([(-.24,0,1.02),(-.36,-.02,1.02),(-.40,-.06,1.02)],[(.24,0,1.02),(.42,-.1,.95),(.55,-.2,1.12)]),skin='light',hair='#8a4a26',style='braids',top='#ffd05a',bottom='dress',trim='#fff0e0',shoe='#e2574c',eyes='happy',mouth='big',sleeve=.45,fq=.7)
@pic
def dad():
    g,h=doll((-.25,0,0),(0,0,8),1.30,.82,arms=([(-.26,0,1.02),(-.52,-.05,1.12),(-.66,-.12,1.42)],[(.26,0,1.02),(.42,-.10,.80),(.45,-.22,.56)]),skin='light',hair='#6a3f24',style='short',top='#2f7fd8',bottom='pants',botc='#6b5238',shoe='#3a2a20',sleeve=.62,mouth=None,lash=False,belly=1.08,trim='#ffffff'); beard(h,'#6a3f24')
    doll((.64,-.22,0),(0,0,-14),.74,1.05,arms=([(-.24,0,1.02),(-.36,-.02,1.02),(-.40,-.06,1.02)],[(.24,0,1.02),(.46,-.1,1.05),(.62,-.2,1.32)]),skin='light',hair='#8a4a26',style='short',top='#ffc93f',bottom='shorts',botc='#e2574c',shoe='#3f8fd0',eyes='happy',mouth='big',lash=False,stripe='#fff3dc',fq=.7,**KID)
def beard(h,col):
    P=[('path',[(-.53,-.10,.0),(-.47,-.26,-.22),(-.26,-.38,-.40),(0,-.42,-.46),(.26,-.38,-.40),(.47,-.26,-.22),(.53,-.10,.0)],lambda t:.06+.035*math.sin(math.pi*t),0)]
    P+=[('path',[(0,-.535,-.150),(s*.12,-.525,-.165),(s*.25,-.44,-.25)],.045,.05) for s in(-1,1)]
    blob(P,lambda p:lin(col),voxel=.02,smooth=2,fur=.045,count=8000,parent=h,furr=.0055)
    patch(lambda u:-.225+.02*u*u,lambda u:-.225+.02*u*u-.10*math.sqrt(max(0,1-u*u)),.12,'#7c1f34',.04,h); patch(lambda u:-.227+.02*u*u,lambda u:-.255+.01*u*u,.09,'#fffaf0',.048,h)
@pic
def sister():
    doll((0,0,0),(0,0,-6),1.08,.92,arms=([(-.24,0,1.02),(-.50,-.05,.92),(-.31,-.18,.72)],[(.24,0,1.02),(.50,-.05,1.10),(.70,-.14,1.38)]),skin='peach',hair='#e58a32',style='pony',iris='#3f8f5a',top='#9a6be0',bottom='pants',botc='#3f6fb8',shoe='#ffffff',sleeve=.55,mouth='big',tie='#35c0a8')
    puff(star_pts(.15,.5),.08,(-.02,-.30,.98),(0,0,-6),M('#ffd45a'),vox=.014)
@pic
def brother():
    g,h=doll((0,0,0),(0,0,6),1.08,.92,arms=([(-.24,0,1.02),(-.46,-.06,.84),(-.52,-.16,.62)],[(.24,0,1.02),(.50,-.05,.90),(.52,-.20,.68)]),skin='peach',hair='#5a3420',style='capmess',top='#3fae5a',bottom='shorts',botc='#2f4a8a',shoe='#e2574c',sleeve=.45,sock='#ffffff',mouth='big',lash=False,stripe='#f4ffe8')
    capehat(h,'#e2453f','#c5322f'); ball((.78,-.25,.62),.27)
def ball(loc,r,parent=None,rot=(20,10,30)):
    cs=['#ff5a4f','#fff3dc','#3f8fe0','#fff3dc','#ffc93f','#fff3dc']; o=ell(loc,(r,)*3,rot,parent=parent)
    wool(o,lambda p:lin(cs[int((math.atan2(p.y,p.x)/math.tau%1)*6)%6]) if abs(p.z)<r*.94 else lin('#3f8fe0'),.018,7000,.005); return o
@pic
def grandma():
    g,h=doll((0,0,0),(0,0,0),1.12,.92,arms=([(-.24,0,1.02),(-.46,-.12,.84),(-.13,-.34,.80)],[(.24,0,1.02),(.46,-.12,.84),(.13,-.34,.80)]),skin='light',hair='#d5d6de',style='gbun',top='#5c8a7a',bottom='dress',trim='#f5e6d0',sleeve=.85,shoe='#6a4a5a',tie='#b77ad0',eyes='open',iris='#4a7ab8',browc='#b9bac6')
    glasses(h,'#c99a3a',.155)
    o=lathe([(.17,1.16),(.30,1.08),(.43,.92),(.50,.74),(.47,.73),(.30,.95)],wave=.05,nw=12,sy=.86,parent=g); c1,c2=lin('#a24fb0'),lin('#e3a8ea'); wool(o,lambda p:mix(c1,c2,1 if (math.floor(math.atan2(p.y,p.x)*7/math.pi)+math.floor(p.z/.12))%2 else 0),.045,11000,.006)
    ell((0,-.32,1.02),(.07,.04,.07),m=gloss('#ffc64a'),parent=g)
    # knitting
    for s in(-1,1): cyl((s*.02,-.42,.98),(s*.36,-.44,.62) if 0 else (s*-.26,-.46,1.10),.016,gloss('#ffc64a'),g)
    wool(ell((0,-.44,.70),(.20,.06,.18),parent=g),'#ff7d8f',.03,3500,.006); wool(ell((.60,-.30,.17),(.18,.18,.18),parent=g),'#ff7d8f',.04,4000,.006); tube([(.12,-.46,.60),(.34,-.52,.42),(.38,-.40,.14),(.52,-.36,.10)],.014,M('#ff7d8f'),parent=g)
@pic
def grandpa():
    g,h=doll((0,0,0),(0,0,0),1.15,.90,arms=([(-.25,0,1.02),(-.46,-.08,.84),(-.50,-.22,.66)],[(.25,0,1.02),(.44,-.16,.88),(.48,-.38,.72)]),skin='light',hair='#d5d6de',style='gramps',top='#9a7044',bottom='pants',botc='#55606e',sleeve=.86,shoe='#4a3528',mouth=None,iris='#4a7ab8',browc='#c9cad4',lash=False,belly=1.12,trim='#fff0dc')
    mustache(h,'#b9bdca',.33); fcurve(lambda u:-.29+.03*u*u,-.09,.09,.014,'#7a2f3a',h)
    o=ell((0,.02,.36),(.60,.58,.235),(8,0,0),parent=h); c1,c2=lin('#5d6f63'),lin('#849a88'); wool(o,lambda p:mix(c1,c2,1 if (math.floor(p.x/.15)+math.floor(p.y/.15))%2 else 0),.025,12000,.006); ell((0,-.50,.27),(.40,.24,.05),(14,0,0),M('#4c5c52'),parent=h); ell((0,.0,.60),.05,m=M('#4c5c52'),parent=h)
    tube([(.48,-.46,.02),(.48,-.44,.70),(.46,-.44,.88),(.36,-.44,.95),(.26,-.44,.88)],.038,gloss('#8a4a22'),parent=g)
    for z in(.93,.80,.67): ell((0,-.255-.03*(1-z),z),.026,m=gloss('#ffe2a0'),parent=g)
@pic
def baby():
    g=grp((0,0,0),(0,-28,0)); _,h=doll((0,0,0),(0,0,0),1,1,body=False,style='tuft',hair='#8a5a30',mouth=None,brow='soft',eyes='open',lash=False,hoff=(0,-.05,0),skin='light',parent=g)
    c=lin('#8fd0f5'); d=lin('#5fb0e6'); w=lin('#ffffff')
    def pt(p):
        q=math.hypot((p.x%.3)-.15,(p.z%.3)-.15); return w if q<.05 else c
    blob([('path',[(0,.0,1.0),(0,-.02,.6),(0,0,.18)],lambda t:.50-.22*t**1.6,0)],pt,voxel=.035,smooth=5,fur=.03,count=17000,parent=g,furr=.006)
    # hood
    blob([('path',[(-.40,-.10,1.13),(-.64,-.06,1.55),(-.50,-.04,1.98),(0,-.04,2.20),(.50,-.04,1.98),(.64,-.06,1.55),(.40,-.10,1.13)],.13,.13),((0,.22,1.62),(.62,.42,.60),(0,0,0))],lambda p:d if p.y<.02 else c,voxel=.033,smooth=4,fur=.03,count=14000,parent=g,furr=.006)
    for s in(-1,1): blob([('path',[(s*.44,-.28,1.12),(s*.10,-.50,.86),(-s*.30,-.44,.56)],.10,.12)],lambda p:d,voxel=.033,smooth=3,fur=.03,count=4500,parent=g,furr=.006)
    m=gloss('#ff5f7f'); ell((0,-.50,-.22),(.155,.05,.11),m=gloss('#ffe27a'),parent=h); ell((0,-.56,-.22),(.075,.05,.075),m=m,parent=h); torus((0,-.60,-.275),.085,.02,m,(80,0,0),h)
@pic
def _girl(): doll((0,0,0),(0,0,-8),1,1,arms=([(-.24,0,1.02),(-.45,-.04,.84),(-.58,-.10,.62)],[(.24,0,1.02),(.45,-.04,.84),(.58,-.10,.62)]),skin='light',hair='#f0b64a',style='braids',iris='#3f7fc0',top='#ff7eb0',bottom='dress',trim='#ffffff',tie='#4a90e0',shoe='#d8437a',**KID)
@pic
def _boy(): doll((0,0,0),(0,0,8),1,1,arms=([(-.24,0,1.02),(-.47,-.04,.90),(-.50,-.10,.66)],[(.24,0,1.02),(.50,-.05,1.12),(.70,-.12,1.40)]),skin='tan',hair='#2b1d1a',style='short',top='#ff9a2e',bottom='shorts',botc='#2f62b8',shoe='#2f9a6a',mouth='big',lash=False,stripe='#fff0d8',**KID)
@pic
def family():
    q=dict(fq=.62)
    doll((-.62,.35,0),(0,0,8),1.22,.84,arms=(ARM(-1),[(.24,0,1.02),(.42,-.06,.92),(.55,-.10,.80)]),skin='light',hair='#8a4a26',style='long',top='#ef6f8e',bottom='dress',trim='#fff0e0',sleeve=.5,shoe='#a83a5e',**q)
    _,h=doll((.62,.35,0),(0,0,-8),1.30,.84,arms=([(-.25,0,1.02),(-.42,-.06,.92),(-.55,-.10,.80)],ARM(1)),skin='light',hair='#4a2c1c',style='short',top='#3f7fd0',bottom='pants',botc='#5b4a3a',shoe='#7a4a2c',sleeve=.62,mouth=None,lash=False,**q); beard(h,'#4a2c1c')
    doll((-1.18,-.38,0),(0,0,12),.80,1.0,skin='light',hair='#e58a32',style='pony',top='#9a6be0',bottom='skirt',botc='#ffc93f',shoe='#9a6be0',mouth='big',sleeve=.5,sock='#ffffff',**q) if 0 else doll((-1.12,-.42,0),(0,0,14),.80,1.0,skin='light',hair='#e58a32',style='braids',top='#ffc93f',bottom='dress',trim='#ffffff',shoe='#e2574c',mouth='big',sleeve=.45,sock='#ffffff',**q)
    doll((1.12,-.42,0),(0,0,-14),.80,1.0,skin='light',hair='#4a2c1c',style='messy',top='#3fae5a',bottom='shorts',botc='#2f4a8a',shoe='#e2574c',mouth='big',sleeve=.45,lash=False,sock='#ffffff',stripe='#f4ffe8',**q)
    doll((0,-.55,0),(0,0,0),.62,1.12,skin='light',hair='#8a5a30',style='tuft',top='#8fd0f5',bottom='pants',botc='#8fd0f5',shoe='#8fd0f5',mouth='laugh',eyes='happy',lash=False,arms=([(-.24,0,1.02),(-.48,-.05,1.05),(-.62,-.10,1.25)],[(.24,0,1.02),(.48,-.05,1.05),(.62,-.10,1.25)]),**q)
UP=lambda s:[(s*.24,0,1.02),(s*.58,-.16,1.30),(s*.60,-.24,1.86),(s*.56,-.24,2.36)]
@pic
def team():
    u=dict(top='#e2352f',stripe=None,bottom='shorts',botc='#ffffff',trim='#ffffff',sleeve=.45,sock='#e2352f',shoe='#2b3a7a',mouth='laugh',fq=.75)
    S=[(-1.0,0,'light','#e8b04a','bob','happy',True),(0,-.30,'brown','#2a1c18','afro','open',False),(1.0,0,'peach','#5a3420','short','happy',False)]
    for i,(x,y,sk,hc,st,ey,la) in enumerate(S):
        A=(UP(-1),UP(1)); doll((x,y,0),(0,0,-x*8),1,1,arms=A,skin=sk,hair=hc,style=st,eyes=ey,lash=la,**u); puff(star_pts(.13,.5),.07,(x+(-.0 if x==0 else -x*.03),y-.285,.93),(0,0,-x*8),M('#ffd45a'),vox=.014)
# --- actions ---
def prone(yaw=0,tilt=12):
    "matrix euler: body lies along -x, belly down"
    m=Matrix(((0,0,-1),(-1,0,0),(0,1,0))); m=Euler((0,R(tilt),R(yaw))).to_matrix()@m; return tuple(math.degrees(a) for a in m.to_euler())
def water(w,d,z,parent=None,col='#2f9be0'):
    def f(u,v): x=(u-.5)*2;y=(v-.5)*2; return (x*w,y*d,z)
    vs=[];FF=[];n=64;mm=14
    prof=[(0,1)]
    for j in range(mm+1):
        t=j/mm; r=min(1,t/.72); down=max(0,(t-.72)/.28)
        for k in range(n):
            a=k/n*math.tau; e=1+.05*math.sin(a*5)+.035*math.sin(a*9+1); x=w*r*math.cos(a)*e*(1-.10*down**2); y=d*r*math.sin(a)*e*(1-.10*down**2); vs.append((x,y,z+.055*math.sin(x*5+y*3)*(1-down)+.035*math.sin(y*9-x*2)*(1-down)-down*.42))
    for j in range(mm):
        for k in range(n): FF.append((j*n+k,j*n+(k+1)%n,(j+1)*n+(k+1)%n,(j+1)*n+k))
    me=bpy.data.meshes.new('wat'); me.from_pydata(vs,[],FF); me.update()
    for p in me.polygons: p.use_smooth=True
    o=link(bpy.data.objects.new('wat',me)); me.materials.append(mat('wa',col,.12,coat=1,emit=.12,bump=.15,bscale=4)); 
    import bmesh
    bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-4); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free(); return o
def goggles(h,up=0):
    m=gloss('#ffc93f'); lens=mat('gl2','#63d2ff',.08,coat=1,alpha=.45)
    for s in(-1,1): torus((s*.195,-.55,.015+up),.155,.038,m,(90,0,s*16),h); ell((s*.195,-.545,.015+up),(.14,.03,.14),(0,0,s*16),lens,parent=h)
    tube([(-.04,-.60,.02+up),(.04,-.60,.02+up)],.03,m,parent=h)
    for s in(-1,1): tube([(s*.34,-.52,.03+up),(s*.53,-.26,.05+up),(s*.61,.05,.06+up)],.035,gloss('#e2574c'),parent=h)
@pic(cam=(0,-9,3.4))
def swim():
    girl(loc=(.55,0,.30),rot=prone(18,14),arms=([(-.24,0,1.02),(-.40,-.12,1.6),(-.36,.02,2.55)],[(.24,0,1.02),(.62,.05,1.65),(.50,.10,2.62)]),hw=(-4,0,-12),hoff=(0,.46,-.12),legs=([(-.14,0,.5),(-.16,-.05,.1),(-.16,.0,-.35)],[(.14,0,.5),(.16,.1,.1),(.16,.30,-.30)]),feet=((0,0,-1),(0,.3,-1)),bottom='shorts',botc='#ff6b5e',bare=True,sock=None,sleeve=.02,mouth='big',trim='#ff6b5e')
    h=[o for o in bpy.data.objects if o.type=='EMPTY' and o.parent and 'x' in o.parent][0]; goggles(h)
    water(2.0,1.0,.16)
    rnd=random.Random(2); wm=mat('foam','#f2fbff',.4,emit=.2)
    for (x,y,n,hh) in [(-1.75,-.35,7,.4),(1.35,.0,13,.95)]:
        for k in range(n): a=rnd.uniform(-1.1,1.1); q=rnd.uniform(.25,1)*hh; drop((x+math.sin(a)*q,y+rnd.uniform(-.15,.15),.22+math.cos(a)*q),rnd.uniform(.035,.08),(0,math.degrees(a),0),col=rnd.choice(['#bfe9ff','#6cc6ff']))
        for k in range(8): a=k*.785; ell((x+.26*math.cos(a),y+.20*math.sin(a),.22),rnd.uniform(.07,.12),m=wm,seg=16)
@pic
def dance():
    g,h=girl(rot=(0,-8,-14),arms=([(-.24,0,1.02),(-.56,-.05,1.18),(-.78,-.10,1.55)],[(.24,0,1.02),(.58,-.05,1.05),(.88,-.12,1.16)]),legs=([(-.12,0,.56),(-.12,0,.30),(-.10,0,.06)],[(.14,0,.56),(.52,-.10,.52),(.92,-.02,.72)]),feet=((0,-1,-.1),(1,-.2,.5)),mouth='big',eyes='happy',hr=(0,8,0),skirt_rot=(0,-12,0),shoe='#ffd05a')
    P=[]
    for k in range(26): t=k/25; a=t*4.6*math.pi; q=.06+.17*t; P.append((1.12+.55*t+q*.4*math.cos(a),-.3+q*math.sin(a),1.25+.85*t+.20*math.sin(a)*(.4+t)))
    cyl((.95,-.18,1.12),(1.12,-.30,1.30),.022,gloss('#ffffff')); tube([(1.12,-.30,1.30)]+P[1:],.042,mat('rb','#3fc4e8',.4,sheen=.5,emit=.15))
    for (x,z,r) in[(-1.05,.65,.10),(1.2,.55,.12),(-1.15,1.75,.12)]: puff(star_pts(r,.42),.06,(x,-.1,z),(0,20,0),mat('s','#ffd45a',.4,emit=.4),vox=.012)
@pic
def sing():
    g,h=girl(rot=(0,0,8),arms=([(-.24,0,1.02),(-.60,-.06,1.02),(-.80,-.12,1.30)],[(.24,0,1.02),(.50,-.28,.98),(.27,-.62,1.13)]),mouth='sing',eyes='happy',brow='up',hr=(-6,-5,0))
    mic((.13,-.72,1.27),(-12,-28,0),g)
    note((.80,-.2,1.95),.72,'#ffc93f',10); note((1.05,-.2,1.25),.6,'#4ac0ff',-8,True); note((-1.12,-.2,1.75),.68,'#ff6fae',-12,True)
@pic
def fly():
    girl(loc=(.62,0,1.10),rot=prone(14,16),arms=([(-.24,0,1.02),(-.40,-.06,1.6),(-.34,.02,2.5)],[(.24,0,1.02),(.55,-.06,1.6),(.42,.0,2.55)]),hw=(-4,0,-14),hoff=(0,.44,-.12),legs=([(-.14,0,.5),(-.15,-.02,.1),(-.15,.05,-.25)],[(.14,0,.5),(.15,.04,.1),(.17,.12,-.28)]),feet=((0,0,-1),(0,0,-1)),mouth='big',top='#3f6fe0',bottom='shorts',botc='#ffc93f',legc=None,sock=None,trim='#ffc93f',shoe='#e2352f',sleeve=.75)
    m='#e2352f'
    def f(u,v): x=-.02+1.75*v; return (x,(u-.5)*(.5+1.0*v)*.8,1.40+.02*x+.40*v+.13*math.sin(v*6+u*3)*v-.12*(2*u-1)**2)
    wool(sheet(f,20,24,M(m)),m,.022,14000,.006)
    cloudy((-.15,-.1,-.12),.85)
    for (x,z,l) in[(1.7,1.15,.5),(1.75,.80,.35),(1.55,.5,.45)]: tube([(x,.1,z),(x+l,.1,z)],.028,mat('sw','#6fc3ff',.6,emit=.35),taper=[1,.2])
@pic
def climb():
    P=[]; rnd=random.Random(5)
    for k in range(17): z=k*.18; P.append(((1.02-.10*z+rnd.uniform(-.10,.10)+.10*math.sin(z*3),rnd.uniform(-.25,.25),z),(.50+rnd.uniform(0,.12),.50,.27),(rnd.uniform(-20,20),rnd.uniform(-20,20),rnd.uniform(0,90))))
    c1,c2=lin('#7d7a92'),lin('#b9b2c4'); blob(P,lambda p:mix(c1,c2,.5+.5*noise.noise(p*2.4)+.25*noise.noise(p*7)),voxel=.045,smooth=2,fur=.02,count=22000,furr=.007)
    wool(ell((.80,0,3.03),(.55,.45,.16)),'#6fbf4a',.07,6000,.008,comb=(0,0,.3))
    hold=['#ffc93f','#ff5a7a','#3fc4e8','#7ed957','#ff9a2e']
    for i,(x,z) in enumerate([(.44,2.26),(.40,1.30),(.50,.80),(.42,.32),(.75,1.75),(.85,1.05),(.95,2.45),(1.0,.5)]): ell((x,-.42 if x>.6 else -.30,z),(.15,.13,.10),(0,30,10),gloss(hold[i%5]),seg=16)
    girl(loc=(-.18,-.12,.28),rot=(0,0,62),hw=(-6,8,16),hoff=(-.05,.06,0),arms=([(-.24,0,1.02),(-.44,-.30,1.36),(-.40,-.62,1.95)],[(.24,0,1.02),(.40,-.30,1.05),(.34,-.62,1.10)]),legs=([(-.14,0,.56),(-.18,-.42,.62),(-.18,-.52,.24)],[(.14,0,.56),(.16,-.12,.26),(.16,-.22,-.10)]),feet=((0,-1,.1),(0,-1,.1)),mouth='big',bottom='shorts',botc='#2f62b8',shoe='#ffc93f',top='#ff6b5e',trim=None)
    m=mat('rp','#ffe08a',.8,bump=.6); tube([(-.18,-.42,1.06),(-.05,-.62,1.7),(.35,-.5,2.6),(.6,-.3,3.0)],.026,m); torus((-.18,-.12,1.02),.30,.045,M('#3a4a8a'))
def block(loc,s,col,rot=0,shape=None):
    box(loc,(s,s,s),(0,0,rot),M(col,bump=.1),bevel=.05); a=R(rot); f=V((math.sin(a),-math.cos(a),0)); p=V(loc)+f*(s/2)
    pts=dict(star=star_pts(s*.32,.5),heart=heart_pts(s*.30),dot=[(s*.27*math.cos(k*.5236),s*.27*math.sin(k*.5236)) for k in range(12)],tri=[(-s*.28,-s*.22),(s*.28,-s*.22),(0,s*.28)])[shape or 'star']; puff(pts,.05,p,(0,0,rot),M('#fff6e4'),vox=.012,it=3)
@pic
def play():
    girl(loc=(-.55,0,-.42),rot=(0,0,30),arms=([(-.24,0,1.02),(-.44,-.36,.90),(-.20,-.72,1.0)],[(.24,0,1.02),(.44,-.36,.90),(.20,-.72,1.0)]),legs=([(-.16,0,.52),(-.38,-.40,.52),(-.42,-.85,.52)],[(.16,0,.52),(.36,-.40,.52),(.34,-.80,.52)]),feet=((0,-.4,1),(0,-.4,1)),mouth='big',look=(.12,.0),hw=(-2,0,16))
    s=.42; x=.72; block((x-.24,-.30,s/2),s,'#3f8fe0',8,'star'); block((x+.24,-.25,s/2),s,'#ffc93f',-6,'heart'); block((x,-.27,s*1.5),s,'#e2453f',4,'dot'); block((x+.02,-.27,s*2.5),s,'#4fbf5a',-8,'tri'); block((x-.03,-.30,s*3.5+.02),s,'#a56be0',10,'heart')
    block((-.18,-.74,.60),.34,'#3fc4b0',20,'star')
    block((1.42,-.50,s/2),s,'#ff8a3d',-20,'dot')
@pic
def draw():
    wd=M('#b97a45',bump=.3); g=grp((.80,.10,0),(0,0,-24))
    for s in(-1,1): cyl((s*.62,-.02,0),(s*.12,.12,2.35),.05,wd,g)
    cyl((0,.8,0),(0,.12,2.2),.05,wd,g); box((0,-.10,.80),(1.45,.16,.09),m=wd,parent=g); box((0,-.06,1.42),(1.35,.07,1.12),(-5,0,0),M('#fffaf0',bump=.05),parent=g)
    q=grp((0,-.115,1.42),(-5,0,0),1,g)
    box((.12,0,-.22),(.44,.03,.34),m=M('#ff8a5a'),parent=q,bevel=.01); puff([(-.32,0),(.32,0),(0,.30)],.04,(.12,0,-.05),m=M('#d8433f'),vox=.012,it=2,parent=q); box((.12,-.02,-.28),(.12,.02,.22),m=M('#7a4a2c'),parent=q,bevel=.005)
    ell((.42,0,.34),(.13,.02,.13),m=M('#ffc93f'),parent=q)
    for k in range(8): a=k*.785; tube([(.42+.17*math.cos(a),0,.34+.17*math.sin(a)),(.42+.24*math.cos(a),0,.34+.24*math.sin(a))],.016,M('#ffc93f'),parent=q)
    tube([(-.55,0,-.44),(-.2,0,-.42),(.2,0,-.45),(.58,0,-.42)],.045,M('#5fbf4a'),parent=q); tube([(-.40,-.01,-.38),(-.40,-.01,-.05)],.022,M('#5fbf4a'),parent=q); ell((-.40,0,.0),(.10,.03,.10),m=M('#ff5fa0'),parent=q)
    girl(loc=(-.62,-.45,0),rot=(0,0,34),hw=(-2,0,22),look=(.10,.0),arms=([(-.24,0,1.02),(-.42,-.12,.82),(-.38,-.34,.78)],[(.24,0,1.02),(.40,-.36,1.06),(.32,-.72,1.18)]),mouth='smile')
    a,b=V((-.02,-.92,1.02)),V((.40,-.22,1.42)); cyl(a,b,.036,gloss('#ffc93f')); d=(b-a).normalized(); cyl(b,b+d*.09,.044,mat('fe','#dfe4ee',.3,metal=.7)); cyl(b+d*.08,b+d*.24,.055,M('#ff5fa0'),r2=.012)
    pl=grp((-.92,-.98,.86),(18,8,12)); wool(ell((0,0,0),(.33,.04,.25),parent=pl),'#d9a066',.01,2500)
    for k,c in enumerate(['#e2453f','#3f8fe0','#ffc93f','#4fbf5a','#a56be0']): a=k*1.0+.4; ell((.21*math.cos(a),-.05,.15*math.sin(a)),(.065,.03,.055),m=gloss(c),parent=pl,seg=16)
def pony(col='#b9713f',mane='#fff0d2',rock=True,count=26000):
    c=lin(col); mz=lin('#f6d6b0'); H=V((-1.0,0,1.62)); E=lambda l,s,r=(0,0,0):(l,s,r)
    P=[E((.05,0,.98),(.72,.34,.36)),E((-.45,0,1.05),(.34,.32,.36)),E((.55,0,1.02),(.36,.34,.36)),('path',[(-.52,0,1.1),(-.74,0,1.38),(-.92,0,1.62)],.27,.22),E(H,(.27,.24,.26)),('path',[H,H+V((-.22,0,-.10)),H+V((-.38,0,-.18))],.21,.17)]
    P+=[('path',[H+V((.08,s*.14,.18)),H+V((.10,s*.17,.36))],.08,.03) for s in(-1,1)]
    for x,dx in((-.52,-.16),(.58,.18)):
        for s in(-1,1): P.append(('path',[(x,s*.19,.85),(x+dx*.6,s*.21,.5),(x+dx,s*.22,.17)],.15,.115))
    def pt(p):
        k=c; 
        if p.x<-1.22: k=mz
        if p.z<.26: k=lin('#5a3422')
        return k
    blob(P,pt,voxel=.032,smooth=5,fur=.03,count=count,furr=.006,name='pony')
    for s in(-1,1): eye((-1.10,s*.225,1.68),.075,'#4a2a18','open',yaw=0 if s<0 else 180); ell((-1.42,s*.10,1.49),(.02,.025,.028),m=mat('n','#6a4030',.6))
    tube([(-1.44,-.12,1.40),(-1.34,-.19,1.375),(-1.24,-.20,1.41)],.012,mat('m','#6a4030',.6))
    mm=mane; rnd=random.Random(1); L=[]
    for k in range(9):
        t=k/8; b=V((-1.02,0,1.92)).lerp(V((-.42,0,1.36)),t); L.append(('path',[b+V((0,.0,0)),b+V((.16,-.12,.03)),b+V((.17,-.25,-.16)),b+V((.20,-.27,-.34))],.10,.035))
    L.append(('path',[(-1.0,0,1.90),(-1.16,-.03,1.93),(-1.24,-.05,1.80)],.10,.04))
    L.append(('path',[(.88,0,1.15),(1.12,0,1.22),(1.24,0,.9),(1.22,0,.55)],lambda t:.08+.09*math.sin(math.pi*t),0))
    blob(L,lambda p:lin(mm),voxel=.026,smooth=3,fur=.06,count=11000,furr=.007)
    rd=gloss('#e2453f'); tube([(-1.32,-.215,1.62),(-1.28,-.245,1.45),(-1.25,-.22,1.36)],.025,rd); tube([(-1.27,-.24,1.48),(-1.05,-.255,1.50),(-.88,-.24,1.72)],.022,rd); tube([(-1.27,-.24,1.44),(-.8,-.40,1.42),(-.35,-.34,1.62)],.022,rd)
    wool(ell((.05,0,1.26),(.33,.35,.13)),'#e2453f',.02,4000,.005)
    if rock:
        for s in(-1,1): tube([(-1.25,s*.24,.30),(-.7,s*.24,.09),(0,s*.24,.02),(.7,s*.24,.09),(1.25,s*.24,.30)],.075,gloss('#3f8fe0'))
        for x in(-.7,.72): cyl((x,-.26,.09),(x,.26,.09),.05,gloss('#ffc93f'))
@pic(cam=(-2.2,-9,2.2))
def ride():
    pony(); girl(loc=(.08,0,.86),rot=(0,0,-78),s=.92,hw=(-2,0,-22),arms=([(-.24,0,1.02),(-.36,-.30,.92),(-.14,-.56,.90)],[(.24,0,1.02),(.40,-.30,.92),(.18,-.58,.92)]),legs=([(-.18,0,.52),(-.44,-.10,.30),(-.44,-.02,-.08)],[(.18,0,.52),(.44,-.14,.30),(.44,-.02,-.08)]),mouth='big',bottom='shorts',botc='#3f62b8',shoe='#7a4a2c',trim=None,sleeve=.5)
@pic
def throw():
    girl(loc=(-.45,0,0),rot=(0,6,42),hw=(-2,4,26),look=(.14,.05),arms=([(-.24,0,1.02),(-.52,.20,1.02),(-.76,.32,1.18)],[(.24,0,1.02),(.36,-.44,1.18),(.30,-.88,1.42)]),legs=([(-.14,0,.56),(-.16,.20,.32),(-.16,.42,.10)],[(.14,0,.56),(.15,-.22,.34),(.15,-.38,.10)]),mouth='big',bottom='shorts',botc='#3f62b8')
    ball((1.42,-.55,1.98),.30)
    for k in(-1,0,1): p=V((1.42,-.55,1.98)); d=V((-.80,-.0,-.52)).normalized(); n=V((.52,0,-.80))*k*.17; tube([p+d*.40+n,p+d*(.78-.1*abs(k))+n+V((0,0,-.03))],.03,mat('sp','#6fc3ff',.6,emit=.35),taper=[1,.15])
@pic
def catch():
    A=lambda q:[(q*.24,0,1.02),(q*.60,-.12,1.40),(q*.62,-.20,1.98),(q*.40,-.24,2.46)]
    girl(loc=(0,0,.25),rot=(0,-5,6),look=(.06,.34),hr=(-8,0,0),arms=(A(-1),A(1)),thumbs=((1,-.4,0),(-1,-.4,0)),legs=([(-.14,0,.56),(-.32,-.10,.36),(-.42,.10,.10)],[(.14,0,.56),(.30,-.10,.32),(.40,-.02,.02)]),feet=((-.2,-1,-.3),(.3,-1,-.2)),mouth='big',brow='up',bottom='shorts',botc='#3f62b8')
    ball((-.12,-.26,2.94),.34)
    for k in(-1,0,1): P=[(.24,2.98),(.66,3.10),(1.02,3.02),(1.30,2.72)]; tube([(x-.10*k*0+.02*k,-.2,z+.15*k) for x,z in P],.034,mat('sp','#6fc3ff',.6,emit=.35),taper=[1,.8,.5,.12])
def tutu(g,c1='#ffb3cf',c2='#ff86b2'):
    for j,(z,r,dr,c) in enumerate([(.80,.92,-.02,c1),(.74,.98,.08,'#ffd3e3'),(.68,.92,.20,c2)]):
        vs=[];FF=[];n=180;mm=8
        for i in range(mm+1):
            t=i/mm; q=.22+(r-.22)*t
            for k in range(n): a=k/n*math.tau; vs.append((q*math.cos(a),q*math.sin(a),z-dr*t*t+t**1.3*.05*math.sin(a*20+j)))
        for i in range(mm):
            for k in range(n): FF.append((i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k))
        me=bpy.data.meshes.new('t'); me.from_pydata(vs,[],FF); [setattr(f,'use_smooth',True) for f in me.polygons]; me.materials.append(mat('tl',c,.7,sheen=.8,sss=.2)); o=link(bpy.data.objects.new('t',me)); o.parent=g; s=o.modifiers.new('s','SOLIDIFY'); s.thickness=.012
@pic(cam=(0,-9.5,1.5))
def ballet():
    A=lambda s:[(s*.24,0,1.04),(s*.70,-.02,1.32),(s*.84,-.04,1.86),(s*.52,-.06,2.36),(s*.14,-.08,2.52)]
    g,h=girl(loc=(0,0,.12),arms=(A(-1),A(1)),legs=([(-.10,0,.56),(-.08,0,.10),(-.04,0,-.42)],[(.12,0,.56),(.52,-.10,.28),(.08,-.10,.02)]),feet=((0,-.05,-1),(-.7,0,-1)),bottom='shorts',botc='#ff7fae',top='#ff7fae',trim='#ffd3e3',legc='#ffd9e2',shoe='#ff5f98',sleeve=.03,eyes='closed',mouth='smile',tie='#ff5f98')
    tutu(g); puff(star_pts(.10,.5),.05,(0,-.23,.95),m=gloss('#ffd45a'),vox=.012,parent=g)
@pic
def get_up():
    bed(3.0); pillow((-1.05,.1,.80),(0,-28,90),1.25)
    girl(loc=(-.55,-.05,.10),rot=(0,0,14),arms=([(-.24,0,1.02),(-.66,-.04,1.22),(-.88,-.06,1.72)],[(.24,0,1.02),(.66,-.04,1.22),(.88,-.06,1.72)]),legs=(None,None),top='#8fc6ff',bottom='pants',botc='#8fc6ff',trim='#ffffff',sleeve=.8,mouth='yawn',eyes='happy',brow='up')
    c1,c2=lin('#ff8a6b'),lin('#ffd08a'); blob([((.35,0,.72),(1.08,.76,.22),(0,0,0)),((-.25,-.05,.80),(.42,.72,.20),(0,0,0)),((.75,-.15,.80),(.5,.2,.18),(0,0,0)),((.7,.2,.80),(.5,.2,.18),(0,0,0)),((.4,-.70,.52),(1.0,.12,.28),(0,0,0))],lambda p:c2 if int((p.x+5)/.24)%2 else c1,voxel=.04,smooth=4,fur=.03,count=20000,furr=.006)
    sun((.98,.9,1.95),.42)
@pic(cam=(0,-9,4.2))
def sleep():
    bed(3.0,head_h=.9); pillow((-.88,.0,.80),(0,-10,90),1.45)
    girl(loc=(-.86,-.12,1.05),body=False,hw=(-52,-38,-14),hoff=(0,0,-1.62),eyes='closed',mouth='smile',brow='soft')
    c1,c2=lin('#5566c8'),lin('#8fa0f0'); 
    def pt(p): 
        if p.x<-.36: return lin('#ffffff')
        return lin('#ffe08a') if math.hypot((p.x%.42)-.21,((p.y+p.z)%.42)-.21)<.07 else c1
    blob([((.45,0,.74),(1.02,.78,.24),(0,0,0)),((-.18,-.05,.86),(.38,.58,.28),(0,0,0)),((.35,.0,.90),(.8,.32,.22),(0,0,0)),((1.1,0,.92),(.2,.3,.22),(0,0,0)),((.42,-.72,.50),(.98,.10,.30),(0,0,0))],pt,voxel=.04,smooth=4,fur=.03,count=20000,furr=.006)
    moon2((.72,.8,2.15),.46,0)
    for (x,z,r) in[(-.15,2.28,.12),(1.42,2.35,.10),(.15,1.75,.08),(1.38,1.62,.08)]: puff(star_pts(r,.45),.05,(x,.8,z),m=mat('s','#ffc22e',.4,emit=.35,emitcol='#ffae12'),vox=.012)
@pic
def eat():
    girl(loc=(0,.0,0),bust=True,arms=([(-.24,0,1.02),(-.52,-.26,.84),(-.44,-.62,.80)],[(.24,0,1.02),(.62,-.34,1.04),(.44,-.74,1.36)]),mouth='sing',brow='up',look=(.05,-.1),hr=(0,0,4),bottom='shorts',botc='#ff6b5e')
    o=spoon((.52,-.80,1.30),(.20,-.68,1.38)); ell(o+V((0,0,.05)),(.07,.09,.05),m=M('#ffb24a'))
    wool(cone((0,-.45,.52),.92,.92,.12,seg=64,bevel=.04),'#e9b77c',.0,10); bowl((-.10,-.72,.58),.42,'#3f8fe0','#ffb24a')
    rnd=random.Random(1)
    for k in range(9): a=k*2.4; q=.09*math.sqrt(k); ell((-.10+q*math.cos(a),-.72+q*math.sin(a),.86),(.07,.06,.05),(0,0,k*40),M(['#ff5a4f','#fff0c8','#7ed957'][k%3]),seg=16)
    for k in range(3): tube([(-.35+k*.22,-.72,1.0),(-.31+k*.22,-.72,1.08),(-.37+k*.22,-.72,1.17)],.018,mat('st','#ffffff',1,emit=.3),taper=[.3,1,.2])
@pic
def drink():
    g,h=girl(bust=True,arms=([(-.24,0,1.02),(-.56,-.40,.80),(-.30,-.86,.78)],[(.24,0,1.02),(.56,-.40,.80),(.30,-.86,.78)]),mouth='o',eyes='open',look=(0,-.28),brow='up',bottom='shorts',botc='#ff6b5e',thumbs=((1,-.3,.5),(-1,-.3,.5)))
    glass((0,-.84,.32),(0,0,0),1.15,'#ff8f1f',level=.85); tube([(.10,-.84,.42),(.10,-.82,1.12),(.10,-.76,1.32),(.0,-.545,1.375)],.040,gloss('#e2352f'))
    ell((.32,-.88,1.14),(.17,.03,.17),(0,0,20),gloss('#ff9a2a')); torus((.32,-.88,1.14),.16,.02,gloss('#ffd06a'),(90,0,20))
@pic
def wash():
    girl(loc=(0,.12,0),bust=True,arms=([(-.24,0,1.02),(-.50,-.40,.96),(-.15,-.84,1.13)],[(.24,0,1.02),(.50,-.40,.96),(.15,-.84,1.13)]),thumbs=((0,0,1),(0,0,1)),mouth='smile',look=(0,-.25),bottom='shorts',botc='#ff6b5e')
    lathe([(0,.10),(.35,.12),(.72,.35),(.86,.72),(.80,.74),(.64,.46),(0,.34)],gloss('#ffffff'),loc=(0,-.62,0),sy=.8); ell((0,-.62,.60),(.72,.58,.03),m=mat('w','#5fc4ff',.1,coat=1,emit=.15))
    fm=mat('fo','#ffffff',.35,emit=.22,coat=.4); rnd=random.Random(4)
    for k in range(34): a=rnd.uniform(0,6.28); q=rnd.uniform(0,.30); ell((q*math.cos(a)*1.15,-.86+q*.5*math.sin(a),.84+rnd.uniform(-.10,.11)*(1-q)),rnd.uniform(.05,.10),m=fm,seg=16)
    for k in range(18): a=k*.349; ell((.60*math.cos(a),-.62+.46*math.sin(a),.64),rnd.uniform(.07,.13),m=fm,seg=16)
    bb=mat('bub','#bfeaff',.05,coat=1,emit=.2)
    for (x,z,r) in[(.62,1.25,.11),(-.62,1.32,.13),(.80,1.60,.08),(-.80,1.66,.07),(.48,1.02,.07)]: ell((x,-.75,z),r,m=bb); ell((x-r*.35,-.75-r*.85,z+r*.35),r*.16,m=mat('h','#ffffff',.3,emit=1))
    s=gloss('#c9d2e0',metal=.5); tube([(.70,-.30,.72),(.70,-.30,1.10),(.60,-.50,1.22),(.46,-.64,1.12)],.055,s) if 0 else None
    box((-.72,-.78,.80),(.28,.17,.11),(0,0,18),gloss('#ff8fc0'),bevel=.05)
@pic(cam=(0,-9,4.0))
def read():
    girl(loc=(0,.1,-.36),arms=([(-.24,0,1.02),(-.58,-.30,.84),(-.66,-.74,.86)],[(.24,0,1.02),(.58,-.30,.84),(.66,-.74,.86)]),legs=([(-.16,0,.52),(-.60,-.40,.50),(-.12,-.80,.48)],[(.16,0,.52),(.60,-.40,.50),(.12,-.86,.50)]),feet=((1,-.2,0),(-1,-.2,0)),look=(0,-.36),mouth='smile',hr=(12,0,0),brow='up',thumbs=((1,0,.6),(-1,0,.6)))
    g=grp((0,-.86,.62),(-40,0,0),1.06)
    for s in(-1,1):
        box((s*.34,.05,.0),(.70,.04,.80),(0,0,s*12),M('#3f62c8'),parent=g,bevel=.02)
        box((s*.33,-.03,.0),(.64,.09,.72),(0,0,s*12),M('#fffaf0',bump=.05),parent=g,bevel=.025)
        q=grp((s*.33,-.085,.0),(0,0,s*12),1,g)
        if s<0: sun((0,0,.14),.105,rays=8,parent=q); tube([(-.24,0,-.20),(-.08,0,-.13),(.08,0,-.20),(.24,0,-.14)],.035,M('#5fbf4a'),parent=q)
        else:
            puff(heart_pts(.12),.03,(0,0,.16),m=M('#ff5a7a'),vox=.01,parent=q)
            for k in range(3): tube([(-.22,0,-.05-.10*k),(.22 if k<2 else .05,0,-.05-.10*k)],.014,M('#8b93ad'),parent=q)
@pic
def brush():
    g,h=girl(bust=True,arms=([(-.24,0,1.02),(-.46,-.06,.84),(-.44,-.22,.66)],[(.24,0,1.02),(.62,-.40,1.0),(.60,-.80,1.22)]),mouth='teeth',eyes='happy',brow='up',bottom='shorts',botc='#ff6b5e',hr=(0,-4,-4))
    a,b=V((1.06,-.80,1.20)),V((-.26,-.70,1.27)); d=(b-a).normalized(); cyl(a,b,.050,gloss('#2fb5e8')); hd=grp(b-d*.17,(0,0,0)); box((0,0,0),(.46,.12,.09),(0,3,0),gloss('#2fb5e8'),parent=hd,bevel=.03)
    for i in range(7):
        for j in range(3): cyl((-.19+i*.063,-.035+j*.035,.03),(-.19+i*.063,-.035+j*.035,.20),.027,M('#ffffff' if i%2 else '#7fe0c0'),hd)
    fm=mat('fo','#ffffff',.35,emit=.25,coat=.4); rnd=random.Random(4)
    for k in range(26): a=rnd.uniform(0,6.28); q=rnd.uniform(.6,1.1); x=.22*q*math.cos(a);z=-.25+.12*q*math.sin(a); ell((x,fy(x,z,.02),z),rnd.uniform(.03,.062),m=fm,parent=h,seg=12)
    for (x,z,r) in[(-.62,1.42,.09),(-.74,1.62,.06),(-.52,1.2,.06)]: ell((x,-.6,z),r,m=mat('bub','#d6f3ff',.05,coat=1,emit=.2))
@pic
def cook():
    g,h=girl(loc=(0,.1,0),bust=True,arms=([(-.24,0,1.02),(-.58,-.36,.90),(-.52,-.70,.84)],[(.24,0,1.02),(.60,-.30,1.10),(.40,-.62,1.28)]),mouth='big',style='braids',top='#ffffff',bottom='shorts',botc='#ffffff',trim='#ff6b5e',sleeve=.8,look=(0,-.12)) if 0 else girl(loc=(0,.1,0),bust=True,arms=([(-.24,0,1.02),(-.62,-.36,.92),(-.60,-.62,.84)],[(.24,0,1.02),(.66,-.26,1.08),(.50,-.62,1.24)]),mouth='big',top='#ffffff',bottom='shorts',botc='#ffffff',trim='#ff6b5e',sleeve=.8,look=(0,-.12))
    o=blob([((0,.05,.66),(.36,.34,.30),(0,0,0))]+[((.33*math.cos(k*1.047),.05+.30*math.sin(k*1.047),.86),(.26,.25,.22),(0,0,0)) for k in range(6)]+[((0,.05,.98),(.32,.3,.18),(0,0,0))],lambda p:lin('#ffffff'),voxel=.03,smooth=4,fur=.022,count=14000,parent=h,furr=.006)
    torus((0,.04,.50),.34,.085,M('#ffffff'),(6,0,0),h)
    m=gloss('#e2453f'); lathe([(0,.0),(.44,.0),(.50,.06),(.52,.52),(.56,.55),(.52,.58),(.47,.54),(.46,.12),(0,.10)],m,loc=(0,-.72,.30),sub=2)
    for s in(-1,1): tube([(s*.50,-.72,.70),(s*.66,-.72,.72),(s*.66,-.72,.60),(s*.50,-.72,.58)],.035,gloss('#3a3f5c'))
    ell((0,-.72,.80),(.47,.47,.06),m=M('#ff9a3d'))
    for k,(x,y,c) in enumerate([(-.2,-.9,'#7ed957'),(.12,-.98,'#fff0c8'),(.22,-.72,'#e2352f'),(-.05,-.78,'#7ed957'),(-.28,-.68,'#fff0c8')]): ell((x,y,.86),(.08,.07,.05),m=M(c),seg=16)
    cyl((.50,-.70,1.36),(.16,-.76,.84),.032,M('#c98a50')); ell((.50,-.70,1.38),.05,m=M('#c98a50'))
    for k in(-1,0,1): tube([(k*.22-.1,-.95,1.0),(k*.22-.05,-.95,1.10),(k*.22-.12,-.95,1.22)],.024,mat('st','#ffffff',1,emit=.3),taper=[.3,1,.2])
@pic
def morning():
    window('morning'); sun((0,.17,-.32),.52,rays=16); hill('#6fbf4a',1.12,-1.12,.72,.10); hill('#8fd35a',.75,-1.14,.42,.02)
    for (x,z,s) in[(-.62,.72,.14),(.66,.52,.12)]:
        for k in(-1,0,1): ell((x+k*s,.10,z+(s*.35 if k==0 else 0)),(s*.95,.05,s*(.75 if k else 1)),m=mat('c','#fffaf2',.9,emit=.35),seg=16)
    rooster((-.72,-.32,-1.14),.62)
def rooster(loc,s):
    g=grp(loc,(0,0,20),s); w=lin('#fff4e0'); rd=gloss('#e2352f'); 
    blob([((0,0,.36),(.34,.26,.30),(0,-10,0)),('path',[(.14,0,.45),(.24,0,.72),(.25,0,.92)],.21,.165),('path',[(-.24,0,.45),(-.46,0,.70),(-.62,0,.62)],.14,.05),('path',[(-.24,0,.45),(-.38,0,.86),(-.60,0,.90)],.13,.05)],lambda p:lin('#2f8a6a') if p.x<-.33 else (lin('#e88a3a') if p.x<.14 and p.z<.55 else w),voxel=.03,smooth=3,fur=.045,count=9000,parent=g,furr=.008)
    for k,(x,z,r) in enumerate([(.15,1.09,.075),(.26,1.13,.085),(.37,1.09,.07)]): ell((x,0,z),(r,.045,r*1.2),m=rd,parent=g)
    cone((.49,0,.90),.07,.005,.18,(0,100,0),gloss('#ffb02e'),parent=g); ell((.42,0,.76),(.05,.04,.09),m=rd,parent=g)
    for y in(-1,1): ell((.36,y*.125,.96),.036,m=mat('e','#1a1220',.2,coat=1),parent=g); cyl((.02,y*.1,.12),(.02,y*.1,-.02),.028,gloss('#ffb02e'),g)
@pic
def night():
    window('night',curt='#6a55b8'); moon2((.10,.12,.22),.56,0); hill('#22366e',1.12,-1.15,.55,.10)
    m=mat('s','#ffd05a',.4,emit=.6,emitcol='#ffc23a')
    for (x,z,r) in[(-.62,.70,.13),(.62,.85,.10),(-.58,.05,.09),(.66,-.10,.11),(-.25,-.38,.07),(.30,-.48,.08),(-.18,.95,.07)]: puff(star_pts(r,.45),.05,(x,.12,z),m=m,vox=.011,it=3)
# --- feelings ---
def bustg(**k): return girl(**{**dict(bust=True,bottom='shorts',botc='#ff6b5e'),**k})
@pic
def happy():
    bustg(arms=([(-.24,0,1.02),(-.60,-.05,1.12),(-.80,-.12,1.45)],[(.24,0,1.02),(.60,-.05,1.12),(.80,-.12,1.45)]),mouth='laugh',eyes='happy',brow='up',blush=1.25)
    b=grp((.98,-.1,2.05)); lathe([(0,.36),(.22,.28),(.30,.02),(.16,-.26),(.03,-.36),(0,-.36)],mat('bl','#ffc93f',.15,coat=1,emit=.1),parent=b); tube([(0,0,-.36),(-.06,0,-.55),(-.13,0,-.62)],.012,mat('st','#ffffff',.6),parent=b)
@pic
def sad():
    g,h=bustg(arms=([(-.24,0,1.02),(-.40,-.02,.80),(-.36,-.14,.58)],[(.24,0,1.02),(.40,-.02,.80),(.36,-.14,.58)]),mouth='wail',brow='sad',look=(0,-.15),hr=(8,0,0),lash=False)
    for s in(-1,1):
        P=[(s*.20,-.12),(s*.225,-.20),(s*.245,-.30)]; tube([(x,fy(x,z,.03),z) for x,z in P],.042,mat('dr','#5fc0ff',.1,coat=1,emit=.35),parent=h,taper=[.6,1,1.2]); drop((s*.27,-.42,-.42),.085,parent=h); drop((s*.40,-.46,-.62),.07,parent=h)
    cloudy((0,-.1,2.22),.62,count=9000,c0='#5f6a92',c1='#a3adcc')
    for x,z in((-.62,2.05),(.62,2.05),(-.78,1.72),(.78,1.72)): drop((x,-.1,z),.06)
@pic
def tired():
    g,h=bustg(arms=([(-.24,0,1.02),(-.62,-.22,.98),(-.24,-.62,1.18)],[(.24,0,1.02),(.40,-.18,.80),(.16,-.36,.76)]) if 0 else ([(-.24,0,1.02),(-.40,-.20,.80),(-.12,-.40,.80)],[(.24,0,1.02),(.40,-.20,.80),(.12,-.40,.80)]),mouth='yawn',eyes='open',brow='sad',hr=(4,-12,0),look=(0,-.3),lash=False,blush=.6)
    lids(h,.55); p=pillow((0,-.42,.70),(90,-8,0),1.0,'#9fc4ff',g); bags(h)
def lids(h,cover,skin='#eab089'):
    "half-closed eyelids"
    for s in(-1,1):
        g=grp((s*.195,-.437,.015),(0,0,s*20),1,h); r=.118; n=24; vs=[];FF=[];mm=8; zl=r*1.2*(1-2*cover)
        import bmesh
        me=bpy.data.meshes.new('lid'); bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=32,v_segments=20,radius=1)
        for v in bm.verts: v.co=V((v.co.x*r*1.10,v.co.y*r*.80,v.co.z*r*1.22))
        bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,0,zl),plane_no=(-s*.30,0,-1),clear_outer=True); bm.to_mesh(me); bm.free()
        for f in me.polygons: f.use_smooth=True
        o=link(bpy.data.objects.new('lid',me)); me.materials.append(mat('ld',skin,.8)); o.parent=g; s_=o.modifiers.new('s','SOLIDIFY'); s_.thickness=.012
        tube([(q*r,-r*y,zl-s*q*r*.30) for q,y in((-1.05,.30),(-.5,.74),(0,.88),(.5,.74),(1.05,.30))],.014,mat('dk','#2a1820',.5),parent=g)
def bags(h):
    for s in(-1,1): fcurve(lambda u:-.155+.02*u*u,s*.195-.08,s*.195+.08,.012,'#a8687a',h)
@pic
def hungry():
    bustg(arms=([(-.24,0,1.02),(-.50,-.12,.80),(-.10,-.33,.76)],[(.24,0,1.02),(.50,-.12,.80),(.10,-.33,.70)]),mouth='tongue',brow='sad',look=(.12,.35),hr=(0,5,6),loc=(-.45,0,0),lash=False)
    # empty plate, spoon and fork, thought bubble with food
    for (x,z,r) in[(.32,1.98,.055),(.48,2.12,.085)]: ell((x,-.2,z),(r,r*.5,r),m=mat('th','#c9dcff',.8,emit=.15))
    o=blob([((x,0,z),(r,.16,r),(0,0,0)) for x,z,r in[(0,0,.50),(-.40,.0,.34),(.42,.02,.36),(-.2,.24,.34),(.22,.24,.34),(-.2,-.22,.32),(.22,-.22,.32)]],lambda p:lin('#c9dcff'),voxel=.04,smooth=4,fur=.02,count=9000,furr=.006); o.location=(1.08,.1,2.32)
    burger((1.08,-.38,2.20),1.0)
    g=grp((.72,-.62,.76),(42,0,0),1.12); lathe([(0,0),(.30,0),(.50,.07),(.52,.10),(.48,.09),(.29,.03),(0,.03)],gloss('#ffffff'),parent=g); torus((0,0,.095),.49,.022,gloss('#3f8fe0'),parent=g)
    s=mat('sp','#dfe4ee',.22,metal=.75); spoon((1.46,-.62,.42),(1.46,-.55,.98),s=1.5)
def burger(loc,s):
    g=grp(loc,(12,0,0),s); b=M('#d98a3a'); lathe([(0,-.13),(.30,-.13),(.37,-.06),(.36,.0),(0,.0)],b,parent=g); lathe([(0,.0),(.36,.0),(.40,.05),(.36,.10),(0,.10)],M('#6b3a22'),parent=g)
    lathe([(0,.10),(.30,.10),(.44,.12),(.43,.15),(0,.15)],M('#6fce45'),wave=.09,nw=11,parent=g); lathe([(0,.14),(.34,.14),(.38,.18),(.34,.21),(0,.21)],M('#e8402f'),parent=g)
    lathe([(0,.20),(.36,.20),(.40,.26),(.34,.40),(.18,.49),(0,.51)],b,parent=g)
    for x,y,z in((-.16,-.24,.42),(.02,-.29,.40),(.19,-.23,.42),(-.07,-.14,.48),(.11,-.13,.48),(-.26,-.24,.34),(.28,-.24,.33)): ell((x,y,z),(.028,.02,.018),(30,0,20),M('#fff3cf'),parent=g,seg=10)
def chickenleg(loc,s):
    g=grp(loc,(0,35,0),s); c1,c2=lin('#b5622a'),lin('#e2954a'); blob([((0,0,.10),(.24,.18,.27),(0,0,0)),('path',[(0,0,0),(0,0,-.22)],.15,.06)],lambda p:mix(c1,c2,.5+.5*noise.noise(p*6)),voxel=.025,smooth=3,fur=.015,count=4000,parent=g,furr=.006)
    m=M('#fff6e4'); cyl((0,0,-.2),(0,0,-.44),.045,m,g)
    for x in(-1,1): ell((x*.045,0,-.46),.06,m=m,parent=g,seg=16)
@pic
def scared():
    g,h=bustg(arms=([(-.24,0,1.02),(-.62,-.22,1.06),(-.48,-.44,1.38)],[(.24,0,1.02),(.62,-.22,1.06),(.48,-.44,1.38)]),mouth='wail',brow='up',eyes='open',eyer=.150,style='up',iris='#7a4522',lash=False,blush=.4,thumbs=((0,0,1),(0,0,1)))
    for s in(-1,1): drop((s*.78,-.2,1.85),.07,(0,s*30,0),parent=g)
    for s in(-1,1):
        for k in range(2): x=s*(1.0+.14*k); tube([(x,0,.80),(x+s*.05,0,.95),(x-s*.05,0,1.10),(x+s*.05,0,1.25),(x,0,1.40)],.022,mat('sh','#6fc3ff',.6,emit=.35),taper=[.3,1,1,1,.3])
@pic
def angry():
    g,h=bustg(arms=([(-.24,0,1.02),(-.52,-.16,.82),(-.20,-.36,.84),(.16,-.36,.90)],[(.24,0,1.02),(.52,-.20,.80),(.20,-.44,.80),(-.20,-.42,.86)]),mouth='grr',brow='angry',eyes='open',blushc='#ff2f1f',blush=1.7,skin='#f2a184',hr=(6,0,0),lash=False,look=(0,-.08))
    for s in(-1,1):
        o=blob([((s*(.70+.14*k),-.05,1.72+.13*k),(.10+.045*k,.08,.09+.04*k),(0,0,0)) for k in range(4)],lambda p:lin('#b9c6e8'),voxel=.025,smooth=3,fur=.03,count=3000,parent=g,furr=.006)
@pic
def thirsty():
    bustg(loc=(-.42,0,0),arms=([(-.24,0,1.02),(-.52,-.20,.98),(-.20,-.44,1.10)],[(.24,0,1.02),(.58,-.24,.90),(.86,-.48,1.10)]),mouth='tongue',brow='sad',look=(.05,-.1),lash=False,blush=1.5,hr=(0,6,0))
    lids([o for o in bpy.data.objects if o.type=='EMPTY' and o.parent and 'x' in o.parent][0],.33)
    glass((.66,-.55,1.42),(0,148,0),.95,None); drop((.98,-.55,.60),.05)
    sun((1.02,.4,2.30),.36)
@pic
def cold():
    g,h=bustg(arms=([(-.24,0,1.02),(-.50,-.16,.80),(-.18,-.36,.80),(.16,-.34,.92)],[(.24,0,1.02),(.50,-.20,.78),(.18,-.44,.76),(-.18,-.40,.88)]),mouth='teeth',brow='sad',top='#ffffff',botc='#ffffff',sleeve=.86,trim=None,skin='#eec6c0',blushc='#ff5f8f',eyes='open',lash=False)
    c1,c2=lin('#2f6fe0'),lin('#8fc4ff'); blob([('path',[(.44*math.cos(a),.36*math.sin(a)-.02,1.16) for a in [k*math.tau/12 for k in range(13)]],.125,.125),('path',[(.22,-.36,1.10),(.30,-.50,.86),(.27,-.50,.52)],.12,.13)],lambda p:c1 if int((p.x*1.0+p.z*(1.0 if p.z<1.02 else 0)+5)/.13)%2 else c2,voxel=.03,smooth=3,fur=.035,count=11000,parent=g,furr=.006)
    c=lin('#2f6fe0'); 
    o=lathe([(0,.68),(.28,.62),(.50,.46),(.60,.26),(.60,.22)],parent=h,loc=(0,.05,.06)); wool(o,'#2f6fe0',.03,9000,.006); torus((0,.05,.29),.575,.085,M('#8fc4ff',bump=.8),parent=h,sy=.92); wool(ell((0,.05,.86),(.17,.17,.17),parent=h),'#ffffff',.06,4000,.007)
    for (x,z,r) in[(-.95,1.95,.20),(.98,2.1,.17),(-1.0,1.05,.15),(1.02,1.35,.21),(-.72,2.42,.13),(1.0,.70,.13)]: flake((x,-.3,z),r)
    for s in(-1,1): x=s*.70; tube([(x,-.2,.62),(x+s*.05,-.2,.74),(x-s*.03,-.2,.86),(x+s*.05,-.2,.98)],.02,mat('sh','#6fc3ff',.6,emit=.35),taper=[.3,1,1,.3])
@pic
def hot():
    g,h=bustg(loc=(-.25,0,0),arms=([(-.24,0,1.02),(-.42,-.05,.80),(-.40,-.18,.60)],[(.24,0,1.02),(.56,-.26,.96),(.66,-.52,1.16)]),mouth='tongue' if 0 else 'wail',brow='sad',eyes='open',skin='#f59a7c',blushc='#ff3f2f',blush=1.6,sleeve=.03,top='#ffd45a',botc='#ffd45a',trim=None,lash=False)
    lids(h,.42,'#ee8c6e')
    for (x,z,r) in[(-.30,.30,.07),(.33,.22,.075),(-.48,-.02,.065),(.02,.36,.06),(.47,-.12,.06)]: drop((x,fy(x,z,.05) if abs(x)<.4 else -.32,z),r,parent=h)
    for (x,z) in((-.82,1.95),(-.90,1.45)): drop((x,-.2,z),.075,(0,-25,0))
    f=grp((.45,-.62,1.18),(0,24,-10)); m1,m2=M('#3fc4b0'),M('#fff3dc')
    for k in range(9): a=R(-64+k*16); puff([(-.02,.10),(.02,.10),(.092,.62),(0,.67),(-.092,.62)],.03,(0,-.012*(k%2),0),(0,math.degrees(a),0),m1 if k%2 else m2,vox=.013,it=2,parent=f)
    cyl((0,0,-.14),(0,0,.14),.035,gloss('#b0713f'),f)
    sun((-.98,.4,2.42),.34) if 0 else sun((.92,.5,2.42),.36)
@pic
def surprised():
    bustg(loc=(0,.1,0),arms=([(-.24,0,1.02),(-.62,-.12,1.10),(-.82,-.26,1.40)],[(.24,0,1.02),(.62,-.12,1.10),(.82,-.26,1.40)]),mouth='sing' if 0 else 'o',brow='up',eyer=.142,look=(0,-.12))
    c=M('#7a5bd0',bump=.1); y=-.72; box((0,y,.30),(.80,.62,.56),m=c,bevel=.04); box((0,y-.02,.30),(.17,.62,.58),m=M('#ffd45a'),bevel=.02)
    box((.0,y+.05,.575),(.70,.5,.02),m=mat('in','#3a2a70',.9),bevel=0); g=grp((.62,y-.05,.62),(0,58,0)); box((.0,0,.0),(.88,.68,.15),m=c,parent=g,bevel=.04); box((0,-.01,.01),(.18,.69,.155),m=M('#ffd45a'),parent=g,bevel=.02)
    for s in(-1,1): torus((s*.14,0,.15),.12,.035,M('#ffd45a'),(90,s*20,0),g)
    for (x,z,r,cc) in[(-.22,.82,.13,'#ffd45a'),(.12,.92,.15,'#ff6fae'),(-.02,.68,.12,'#4ac0ff')]: puff(star_pts(r,.45),.07,(x,y-.1,z),(0,x*60,0),mat('s',cc,.4,emit=.3),vox=.013)
    for a in(-32,0,32): t=R(a); tube([(.72*math.sin(t),0,2.52+.0*a-.22*(1-math.cos(t))),(1.0*math.sin(t),0,2.80-.30*(1-math.cos(t)))],.035,mat('ex','#ffa51e',.5,emit=.2),taper=[.5,1])
# --- body parts ---
SKB='#f3bd96'
def skinblob(P,count=30000,fur=.03,voxel=.03,smooth=5,blush=(),paint=None,parent=None,clear=()):
    c=lin(SKB); return blob(P,paint or (lambda p:c),voxel=voxel,smooth=smooth,fur=fur,count=count,furr=.006,blush=blush,parent=parent,clear=clear)
@pic
def _head():
    g,h=doll(body=False,skin='peach',hair='#6b3d22',style='short',iris='#3f8f5a',mouth='smile',hr=(0,0,10),lash=False,fq=1.6); cone((0,0,1.10),.17,.20,.26,m=mat('nk',SK['peach'],.9),bevel=.05)
def handparts(O,s=1,mir=1,curl=0):
    E=lambda l,q,r=(0,0,0):(V(O)+V((l[0]*s*mir,l[1]*s,l[2]*s)),tuple(k*s for k in q),r); T=lambda pts,a,b:('path',[V(O)+V((x*s*mir,y*s,z*s)) for x,y,z in pts],a*s,b*s)
    P=[E((0,0,0),(.42,.17,.42)),E((-.24,0,-.10),(.18,.16,.30)),E((.26,-.02,-.18),(.20,.17,.26)),T([(0,.02,-.3),(0,.03,-.75)],.27,.25)]
    for (x,z,ax,L) in[(-.31,.30,-16,.42),(-.11,.38,-5,.56),(.10,.38,5,.60),(.30,.32,14,.52)]:
        a=R(ax); P.append(T([(x,0,z-.1),(x+math.sin(a)*L*.55,-curl*.5,z+math.cos(a)*L*.55),(x+math.sin(a)*L,-curl,z+math.cos(a)*L)],.115,.10))
    P.append(T([(.26,-.02,-.22),(.52,-.05,.02),(.72,-.06,.26)],.14,.115)); return P
@pic
def hand():
    skinblob(handparts((0,0,1)),34000,.028,.024,4,blush=[(V((0,-.18,.95)),.30,'#ff8f8f')])
    for P in ([(-.22,.90),(.0,.96),(.22,1.12)],[(-.24,1.08),(.0,1.14),(.16,1.26)],[(.16,.62),(.06,.84),(.20,1.06)]): tube([(x,-.187 if abs(x)<.15 else -.17,z) for x,z in P],.014,mat('l','#cf8468',.8),taper=[.3,1,.3])
    wool(cone((0,.03,.22),.33,.33,.26,bevel=.06),'#ff6b5e',.035,6000,.006)
@pic(cam=(-7.5,-6.0,6.0))
def foot():
    P=[('path',[(.42,0,1.15),(.42,0,.75),(.40,0,.42)],.25,.24),((.50,0,.26),(.30,.25,.26),(0,0,0)),('path',[(.42,0,.38),(.0,-.02,.32),(-.40,-.02,.20)],.27,.22),((-.42,-.02,.17),(.24,.40,.17),(0,0,0))]
    T=[(-.98,-.34,.175,.0),(-1.02,-.075,.115,0),(-.97,.135,.105,0),(-.88,.325,.098,0),(-.75,.49,.09,0)]
    P+=[((x,y,r*1.0),(r*1.2,r*1.02,r),(0,0,0)) for x,y,r,_ in T]+[('path',[(-.44,y*.8,.15),(x+r*.4,y,r*.95)],r*.78,r*.74) for x,y,r,_ in T]
    skinblob(P,32000,.013,.018,1,blush=[(V((x-.08,y,r)),.17,'#ff7f7f') for x,y,r,_ in T]+[(V((.62,-.15,.2)),.25,'#ff8f8f')])
    for x,y,r,_ in T: ell((x-r*.60,y,r*1.66),(r*.52,r*.60,r*.24),(0,-34,0),gloss('#ff5f8f'),seg=16)
    wool(cone((.42,0,1.18),.32,.32,.26,bevel=.06),'#4a90e0',.035,6000,.006)
@pic
def arm():
    # flexed arm: shoulder left-bottom, elbow right-bottom, fist/hand on top
    P=[('path',[(-1.05,0,.62),(-.45,0,.42),(.22,0,.30)],.31,.24),((-.42,0,.60),(.36,.23,.23),(0,6,0)),('path',[(.22,0,.30),(.40,0,.74),(.34,0,1.16)],.24,.175)]
    P+=[(p[0],p[1],p[2]) if p[0]!='path' else p for p in handparts((.32,0,1.60),.66,-1)]
    skinblob(P,32000,.026,.026,3,blush=[(V((.32,-.05,.18)),.22,'#ff8f8f')])
    wool(ell((-1.02,0,.63),(.40,.37,.40),(0,0,0)),lambda p:lin('#ffffff') if p.x>.24 else lin('#3f8fe0'),.035,11000,.006)
@pic(cam=(-2.5,-9,2.0))
def leg():
    P=[('path',[(.10,0,2.45),(-.02,0,1.85),(-.10,0,1.38)],.40,.29),((-.15,0,1.36),(.28,.27,.27),(0,0,0)),('path',[(-.08,0,1.36),(.10,0,.92),(.16,0,.36)],.27,.18),((.17,0,1.0),(.27,.25,.34),(0,0,0)),('path',[(.18,0,.20),(-.10,-.02,.17),(-.36,-.04,.13)],.175,.15),((.24,0,.17),(.17,.16,.17),(0,0,0))]
    T=[(-.56,-.15,.095),(-.58,-.02,.07),(-.555,.07,.064),(-.52,.145,.058),(-.46,.205,.052)]
    P+=[((x,y,r*1.05),(r*1.2,r,r),(0,0,0)) for x,y,r in T]+[((-.34,0,.11),(.20,.20,.11),(0,0,0))]
    skinblob(P,32000,.026,.022,2,blush=[(V((-.30,-.08,1.38)),.24,'#ff8f8f')])
    wool(lathe([(.10,2.72),(.46,2.68),(.52,2.50),(.54,2.12),(.50,2.10),(.42,2.20)],loc=(.12,0,0),rot=(0,0,0)),lambda p:lin('#ffffff') if p.z<2.19 else lin('#ff6b5e'),.03,12000,.006)
@pic
def _eye():
    skinblob([((0,.18,0),(1.02,.42,.80),(0,0,0))],26000,.03,.035,4,blush=[],clear=[(V((x,-.15,0)),.36) for x in(-.3,0,.3)])
    wh=mat('wh','#ffffff',.15,coat=1); 
    ell((0,-.14,0),(.72,.22,.47),m=wh,seg=64); ell((0,-.27,0),(.36,.13,.37),m=mat('ir','#2f9be8',.15,coat=1,emit=.15),seg=48); 
    for k in range(20): a=k*math.tau/20; tube([(.20*math.cos(a),-.402,.20*math.sin(a)),(.31*math.cos(a),-.355,.32*math.sin(a))],.010,mat('i2','#8fd4ff',.3,emit=.2))
    ell((0,-.33,0),(.19,.10,.20),m=mat('pu','#0f0a14',.08,coat=1)); w=mat('hl','#ffffff',.3,emit=2.5); ell((-.12,-.425,.14),(.085,.02,.09),m=w); ell((.12,-.42,-.12),(.04,.015,.045),m=w)
    dk=mat('dk','#241420',.5); U=[(-.80,-.06,-.04),(-.52,-.22,.31),(0,-.32,.49),(.52,-.22,.31),(.80,-.06,-.04)]; tube(U,.055,dk,taper=[.5,1,1.1,1,.5]); tube([(-.78,-.08,-.06),(-.45,-.22,-.34),(0,-.28,-.47),(.45,-.22,-.34),(.78,-.08,-.06)],.028,mat('lo','#c07a62',.7),taper=[.5,1,1,1,.5])
    for k in range(7): x=-.72+k*.24; t=x/.75; z=.49-.45*t*t; tube([(x,-.24,z),(x*1.14,-.42,z+.16),(x*1.32,-.48,z+.36-.10*abs(t))],.036,dk,taper=[1,.8,.12])
    blob([('path',[(-.72,-.18,.92),(-.2,-.24,1.10),(.35,-.24,1.08),(.80,-.16,.86)],lambda t:.06+.07*math.sin(math.pi*min(1,t*1.1)**.7),0)],lambda p:lin('#6b3d22'),voxel=.025,smooth=3,fur=.07,count=5000,furr=.008)
@pic(cam=(-1.2,-9.5,.55))
def nose():
    c=lin('#f6c6a2'); d=lin('#dd9068'); 
    P=[((0,.34,.92),(1.0,.30,.98),(0,0,0)),('path',[(0,.10,1.62),(0,-.02,1.25),(0,-.20,.92),(0,-.34,.66)],lambda t:.15+.21*t**1.5,0),((0,-.40,.62),(.38,.34,.33),(0,0,0))]+[((s*.40,-.12,.52),(.25,.27,.22),(0,0,0)) for s in(-1,1)]
    def pt(p):
        k=math.hypot(p.x/.72,(p.z-.62)/.42) if p.z<.8 else abs(p.x)/(.72-.42*sstep(.7,1.7,p.z)); return mix(c,d,.75*sstep(-.02,.10,p.y)*sstep(1.35,.8,k)*sstep(1.75,1.4,p.z))
    skinblob(P,32000,.022,.028,3,paint=pt,blush=[(V((0,-.72,.70)),.34,'#ff9a86')]+[(V((s*.72,.0,.55)),.26,'#ff8f8f') for s in(-1,1)])
    for s in(-1,1): ell((s*.215,-.50,.395),(.125,.15,.075),(24,s*-16,s*20),mat('ns','#5e2420',.9))
@pic
def _mouth():
    w=1.0; lip=mat('lip','#e23b52',.25,coat=.6,bump=.08); circ=lambda u:math.sqrt(max(0,1-u*u))
    def Y(x): return -.30+.22*x*x
    def flat(top,bot,W,m,off,n=40,mm=8):
        vs=[];FF=[]
        for i in range(n+1):
            u=-1+2*i/n
            for j in range(mm+1): x=u*W; z=top(u)+(bot(u)-top(u))*j/mm; vs.append((x,Y(x)+off,z))
        for i in range(n):
            for j in range(mm): a=i*(mm+1)+j; FF.append((a,a+1,a+mm+2,a+mm+1))
        me=bpy.data.meshes.new('f'); me.from_pydata(vs,[],FF); o=link(bpy.data.objects.new('f',me)); me.materials.append(m)
        for f in me.polygons: f.use_smooth=True
    t=lambda u:.12+.30*u*u; b=lambda u:.12+.30*u*u-.62*circ(u)
    flat(t,b,w,mat('in','#6d1a2e',.8),.12)
    for k in range(8):
        x=-.70+k*.20; u=x; z=t(u); q=.135 if abs(k-3.5)<1 else .115; h=.24 if abs(k-3.5)<1 else .20-.05*(abs(k-3.5)-1.5)*.5
        box((x,Y(x)+.02,z-h*.45),(.19,.12,h),(0,-math.degrees(math.atan(.6*x)),math.degrees(math.atan(.44*x))),mat('tt','#fffdf6',.15,coat=.8),bevel=.05)
    ell((0,-.16,-.36),(.42,.12,.17),m=mat('tg','#ff8296',.35,coat=.4))
    U=[(-1.08,.44),(-.70,.36),(-.30,.30),(0,.215),(.30,.30),(.70,.36),(1.08,.44)]; tube([(x,Y(x)-.03,z) for x,z in U],.13,lip,taper=[.35,.85,1.15,.95,1.15,.85,.35],res=8)
    L=[(-1.08,.42),(-.78,-.12),(-.36,-.44),(0,-.53),(.36,-.44),(.78,-.12),(1.08,.42)]; tube([(x,Y(x)-.03,z) for x,z in L],.14,lip,taper=[.3,.8,1.15,1.3,1.15,.8,.3],res=8)
@pic
def ear():
    P=[('path',[(-.28,-.02,-.30),(-.30,.0,.10),(-.22,-.05,.62),(.10,-.10,.90),(.46,-.10,.76),(.60,-.08,.36),(.50,-.06,-.06),(.28,-.08,-.38),(.06,-.08,-.68),(-.18,-.05,-.72),(-.28,-.02,-.5)],.15,.17),((.12,.12,.12),(.50,.14,.72),(0,14,0)),((-.05,.05,-.52),(.24,.18,.27),(0,0,0)),
       ('path',[(-.10,-.02,.42),(.16,-.08,.58),(.34,-.07,.36),(.26,-.05,.0),(.08,-.05,-.22)],.075,.09),('path',[(-.27,-.02,.06),(-.14,-.10,-.08),(-.16,-.08,-.24)],.10,.10)]
    c=lin(SKB); d=lin('#d07c62'); 
    def pt(p):
        k=sstep(-.10,.02,p.y); return mix(c,d,.85*k if (p.x-.12)**2/.16+(p.z-.12)**2/.36<1 else 0)
    skinblob(P,30000,.022,.022,11,paint=pt,blush=[(V((-.05,-.2,-.6)),.28,'#ff8f8f')])
    ell((-.02,-.03,-.03),(.10,.05,.13),m=mat('hole','#5a2620',.9)); 
    ell((-.05,-.20,-.72),.085,m=gloss('#ffc64a',metal=.5)); puff(star_pts(.15,.5),.07,(-.05,-.22,-.92),m=gloss('#ffc64a'),vox=.013)
@pic
def hair():
    g,h=doll(bust=True,arms=(None,None),top='#2fb5a8',bottom='shorts',botc='#2fb5a8',skin='peach',hair='#f2a93b',style=None,mouth='smile',eyes='happy',brow='soft',browc='#b5701c'); ms=[mat('h%d'%k,c,.55,sheen=.5,bump=.7,bscale=45) for k,c in enumerate(['#f2a02c','#ffc24a','#e0851f','#ffd678','#f7b03a'])]
    blob([((0,.10,.10),(.62,.52,.56),(0,0,0)),((0,.36,-.45),(.66,.16,1.0),(0,0,0))],lambda p:lin('#d98420'),voxel=.035,smooth=4,fur=.03,count=9000,parent=h,furr=.006)
    rnd=random.Random(6); n=0
    for layer in range(2):
        N=26
        for k in range(N):
            t=k/(N-1); a=math.pi*(-.13+1.26*t); ca,sa=math.cos(a),math.sin(a); sg=1 if ca>0 else -1; R0=.64+.13*layer; w=.05*math.sin(k*2.1+layer*2); L=-1.62-.12*layer+.22*ca*ca+rnd.uniform(-.07,.07)
            X=lambda q,dx=0:(ca*R0*q+dx); Y=lambda q:.06+sa*.50*q+.0*layer
            P=[V((ca*.05,-.06+.14*sa,.63+.03*layer)),V((X(.72),Y(.72),.50+.03*layer)),V((X(1.0),Y(1),.10)),V((X(1.05,.05+w),Y(1),-.40)),V((X(1.16,-.05+w),Y(1),-.85)),V((X(1.30,.05+w),Y(1),-1.25)),V((X(1.42,-.02),Y(1),L)),V((X(1.42,sg*.16),Y(1)-.03,L-.05)),V((X(1.42,sg*.20),Y(1)-.05,L+.10))]
            tube(P,.098,ms[n%5],taper=[.6,1.05,1.1,1.1,1.1,1.0,.85,.5,.15],parent=h); n+=1
    for s,m in((-1,1),(1,3),(-1,0),(1,4)):
        q=.08 if n%2 else 0; n+=1; tube([(0,-.22+q,.60),(s*.20,-.44+q*.5,.47),(s*.42,-.42+q,.26+q),(s*.60,-.26+q,-.02)],.095,ms[m],taper=[.7,1.1,1,.6],parent=h)
    bw=gloss('#ff5f8f'); c=V((.36,-.40,.62))
    for s in(-1,1): ell(c+V((s*.17,0,.03)),(.18,.08,.13),(0,-s*20,0),bw,parent=h)
    ell(c+V((0,-.05,0)),.075,m=bw,parent=h)
    cb=grp((.80,-.52,-.62),(0,-14,0),1.05,h); cm=gloss('#3fb8ef'); box((0,0,.10),(.78,.10,.15),m=cm,parent=cb,bevel=.05)
    for k in range(9): cyl((-.34+k*.085,0,.05),(-.34+k*.085,0,-.20),.022,cm,cb)
# ---------- shot ----------
def fit(loc,margin=.90):
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); A=[]
    for o in bpy.context.scene.objects:
        if o.type not in('MESH','CURVE'): continue
        e=o.evaluated_get(dg); me=e.to_mesh(); n=len(me.vertices)
        if n: c=np.empty(n*3,np.float32); me.vertices.foreach_get('co',c); m=np.array(e.matrix_world); A.append(c.reshape(-1,3)@m[:3,:3].T+m[:3,3])
        e.to_mesh_clear()
    A=np.concatenate(A); ce=(A.min(0)+A.max(0))/2; loc=V(loc)+V((ce[0],0,ce[2]-1)); o=cam(loc,ce,60); bpy.context.view_layer.update()
    i=np.array(o.matrix_world.inverted()); P=A@i[:3,:3].T+i[:3,3]; u=P[:,0]/-P[:,2]; v=P[:,1]/-P[:,2]; w=max(u.max()-u.min(),v.max()-v.min()); L=margin*36/w; o.data.lens=L; o.data.shift_x=(u.max()+u.min())/2*L/36; o.data.shift_y=(v.max()+v.min())/2*L/36
    return ce
def shot(n,size,spp,out):
    t=time.time(); reset(size,size,spp); F[n](); ce=fit(CAMS[n] or (0,-9.5,2.0)); world('#8fa3d8',.55); S=1.25
    for l,e,c,z in [((-3.5,-5,4.2),560,'#ffe6c4',3),((4.5,-3.5,1.6),200,'#c3cfff',3),((2.5,4,3.5),560,'#ffc27a',2),((-3.5,3.5,2),330,'#9fd8ff',2)]: light('AREA',V(l)+V((ce[0],0,ce[2])),e,c,z,target=ce)
    t1=time.time(); render(f'{out}/{n}.png'); print('DONE',n,round(t1-t,1),round(time.time()-t1,1),flush=True)
if __name__=='__main__':
    out='out2' if int(sys.argv[1])>400 else 'low_c'; os.makedirs(out,exist_ok=True); L=sys.argv[3:] or list(F)
    if L==['list']: print(' '.join(F)); sys.exit()
    for n in L:
        try: shot(n,int(sys.argv[1]),int(sys.argv[2]),out)
        except Exception as e: import traceback; print('FAIL',n); traceback.print_exc()
