from lib import *
def E(l,s,r=(0,0,0)): return (l,s,r)
def mouth(p,w,parent=None,col='#5a2a35',open=False,r=.014):
    x,y,z=p; m=mat('mo',col,.6)
    if open:
        ell((x,y+.005,z-.055),(w*.55,.05,.075),m=mat('mi','#7c2138',.5),parent=parent); ell((x,y-.022,z-.095),(w*.34,.035,.035),m=mat('tg','#f08a98',.5),parent=parent)
    tube([(x-w,y+.03,z+.02),(x-w*.5,y-.005,z-.035),(x,y-.01,z+.012)],r,m,parent=parent); tube([(x+w,y+.03,z+.02),(x+w*.5,y-.005,z-.035),(x,y-.01,z+.012)],r,m,parent=parent)
def cheeks(ps,r,col='#ff8f8f',parent=None):
    for p in ps: ell(p,(r,r*.35,r*.7),m=mat('ch',col,1,alpha=.42),parent=parent)

def cat(v='a',mode='open'):
    a=v=='a'
    base,dark,light_=(lin('#f0923e'),lin('#c85f1e'),lin('#fff0da')) if a else (lin('#6f7fa6'),lin('#48567f'),lin('#f7f5ff'))
    pink=lin('#ff9fa6')
    H=Vector((0,-.18,1.72)) if a else Vector((-.42,-.5,1.62))
    head=[E(H,(.74,.62,.60)),E(H+Vector((-.33,-.16,-.17)),(.34,.34,.29)),E(H+Vector((.33,-.16,-.17)),(.34,.34,.29)),E(H+Vector((0,-.46,-.16)),(.24,.2,.17))]
    ears=[]
    for s in(-1,1):
        for t in range(7):
            k=t/6; ears.append(E(H+Vector((s*(.43+.13*k),-.02,.38+.42*k)),(.235*(1-k)+.035,.12*(1-k)+.035,.12)))
    if a:
        body=[E((0,.05,.72),(.54,.5,.70)),E((0,.0,1.12),(.40,.38,.42)),E((-.42,.05,.36),(.32,.46,.36)),E((.42,.05,.36),(.32,.46,.36)),
          E((-.2,-.42,.55),(.15,.16,.5)),E((.2,-.42,.55),(.15,.16,.5)),E((-.2,-.52,.13),(.18,.24,.13)),E((.2,-.52,.13),(.18,.24,.13)),E((-.52,-.38,.12),(.18,.26,.12)),E((.52,-.38,.12),(.18,.26,.12)),
          ('path',[(.35,.45,.2),(.85,.45,.22),(1.12,.2,.55),(1.02,.1,1.0),(1.22,.05,1.3)],.15,.13)]
    else:
        body=[E((.25,.12,.92),(.86,.46,.45),(0,0,18)),E((-.3,-.12,1.05),(.44,.42,.44)),E((.85,.32,.95),(.42,.42,.42)),
          ('path',[(-.5,-.38,.95),(-.52,-.42,.5),(-.52,-.46,.13)],.17,.15),('path',[(-.12,-.2,.9),(-.08,-.2,.5),(-.08,-.24,.13)],.17,.15),
          ('path',[(.72,.05,.85),(.78,.02,.5),(.74,-.02,.13)],.21,.15),('path',[(1.05,.4,.85),(1.12,.4,.5),(1.08,.36,.13)],.21,.15),
          E((-.52,-.54,.11),(.18,.23,.11)),E((-.08,-.32,.11),(.18,.23,.11)),E((.74,-.1,.11),(.18,.23,.11)),E((1.08,.28,.11),(.18,.23,.11)),
          ('path',[(1.1,.45,1.05),(1.5,.6,1.35),(1.52,.6,1.9),(1.22,.55,2.25),(1.0,.5,2.12)],.14,.11)]
    def paint(p):
        q=p-H; c=base
        if q.length<1.05 and p.z>H.z-.62 :
            # stripes on forehead
            st=max(0,1-abs(abs(q.x)-.20)/.055) if q.z>.22 and q.y<.1 else 0
            st=max(st,max(0,1-abs(q.x)/.06) if q.z>.18 and q.y<.1 else 0)
            sd=max(0,1-abs((q.z+.08)-.16*round((q.z+.08)/.16))/.045) if abs(q.x)>.56 and q.z<.2 and q.z>-.3 else 0
            if a: c=mix(c,dark,.9*max(st,sd))
            m=sstep(.42,.24,math.hypot(q.x*.95,(q.z+.22)*1.15)) if q.y<-.28 else 0
            if not a: m=max(m,sstep(.13,.06,abs(q.x)-.05*(1-q.z)) if q.y<-.2 and q.z<.45 else 0)
            c=mix(c,light_,m)
            if q.z>.44 and q.y<-.06:
                k=(q.z-.38)/.42; 
                if abs(abs(q.x)-(.43+.13*k))<.13*(1-k): c=mix(c,pink,.85)
            return c
        if a:
            if p.y<-.1 and p.x*p.x/.09+(p.z-.95)**2/.16<1.2: c=mix(c,light_,sstep(1.2,.7,p.x*p.x/.09+(p.z-.95)**2/.16))
            if p.z<.2 and p.y<-.2: c=mix(c,light_,sstep(.24,.12,p.z))
            s=p.z if p.x<.75 else p.z*1.0+p.x*.3
            if p.y>-.25 or abs(p.x)>.5: c=mix(c,dark,.85*max(0,1-abs(s-.26*round(s/.26))/.055)) if (p.y>-.1) else c
            if p.x>1.0 and p.z>1.15: c=mix(c,light_,sstep(1.12,1.22,p.z))
        else:
            if p.z<.34 and p.x<1.35: c=mix(c,light_,sstep(.36,.26,p.z))
            if p.x<-.25 and p.y<-.3 and p.z<1.35: c=mix(c,light_,sstep(-.25,-.4,p.y))
            if p.x<1.15 and p.z>2.05 and p.y>.3: c=mix(c,light_,.95)
        return c
    root=blob(body+head+ears,paint,voxel=.026,smooth=7,fur=.075,count=130000,clear=[(H+Vector((s*.27,-.53,.04)),.205) for s in(-1,1)]+[(H+Vector((0,-.65,-.13)),.10)],blush=[(H+Vector((s*.50,-.42,-.16)),.17,'#ff7d86') for s in(-1,1)])
    r=.185
    for s in(-1,1): eye(H+Vector((s*.27,-.535,.04)),r,'#5fae4a' if a else '#e8a72c',mode,look=(-s*.06,.0),tilt=s*7,yaw=s*16,side=s,lash=not a)
    ell(H+Vector((0,-.69,-.09)),(.068,.05,.046),m=mat('n','#e8657a',.3,coat=.6))
    mouth(H+Vector((0,-.69,-.18)),.11,open=mode=='happy')
    wm=mat('wh','#fffaf0',.5)
    for s in(-1,1):
        for k in range(3): tube([H+Vector((s*.27,-.62,-.17-.05*k+.03)),H+Vector((s*.55,-.68,-.13-.08*k+.04)),H+Vector((s*.86,-.62,-.12-.13*k+.05))],.008,wm,taper=[1,.8,.2])
    # collar + charm
    if a:
        n=H+Vector((0,.05,-.56)); tube([n+Vector((.36*math.cos(t*math.pi/6),.34*math.sin(t*math.pi/6)-.02,-.02)) for t in range(12)],.05,mat('co','#2f7f86',.7,sheen=.3),cyclic=True)
        ell(n+Vector((0,-.43,-.07)),.085,m=mat('go','#ffc64a',.25,metal=.9))
    else:
        n=H+Vector((.06,.04,-.50)); tube([n+Vector((.38*math.cos(t*math.pi/6),.36*math.sin(t*math.pi/6),.07*math.cos(t*math.pi/6))) for t in range(12)],.06,mat('co','#e2574c',.7,sheen=.3),cyclic=True)
        for s in(-1,1): ell(n+Vector((s*.13,-.42,-.05)),(.14,.06,.09),(0,s*20,0),m=mat('bo','#e2574c',.7,sheen=.3))
        ell(n+Vector((0,-.45,-.05)),.055,m=mat('bk','#ffd36a',.3,metal=.8))

def unicorn(v='a',mode='open'):
    a=v=='a'
    base=lin('#fdf3f1') if a else lin('#f6cfa8'); sh=lin('#e9cfe6') if a else lin('#e2a57c'); hoof=lin('#c78bd0') if a else lin('#8a5a4a')
    mane=['#f27aa8','#b678e0','#6fb2f0','#ffc9dd'] if a else ['#2fa79a','#74d3b8','#1d6f8a','#d4f2c8']
    d=1 if a else -1   # facing direction: a -> left(-x), b -> right(+x)
    def X(p): return Vector((p[0]*d,p[1],p[2]))
    H=X((-.62,-.42,1.88)) if a else X((-.66,-.44,1.62))
    head=[E(H,(.54,.50,.53)),E(H+X((-.12,-.36,-.17)),(.33,.32,.27),(0,0,18*d)),E(H+X((-.15,-.50,-.20)),(.27,.22,.21))]
    ears=[]
    for s in(-1,1):
        for t in range(6):
            k=t/5; ears.append(E(H+Vector((s*(.34+.10*k),.06,.36+.36*k)),(.125*(1-k*.8),.07*(1-k*.6)+.01,.1)))
    if a:
        body=[E(X((.28,.1,.98)),(.78,.47,.46),(0,0,14*d)),E(X((-.32,-.1,1.1)),(.42,.4,.44)),E(X((.82,.26,1.0)),(.44,.44,.45)),
          ('path',[X((-.42,-.12,1.2)),X((-.52,-.2,1.45)),X((-.6,-.3,1.7))],.34,.32),
          ('path',[X((-.52,-.32,1.0)),X((-.55,-.36,.55)),X((-.56,-.38,.16))],.19,.16),('path',[X((-.12,-.16,.95)),X((-.1,-.16,.55)),X((-.1,-.18,.16))],.19,.16),
          ('path',[X((.66,-.02,.9)),X((.74,-.04,.55)),X((.70,-.06,.16))],.23,.165),('path',[X((1.04,.34,.9)),X((1.12,.34,.55)),X((1.08,.32,.16))],.23,.165)]
        for q in [(-.56,-.38),(-.1,-.18),(.70,-.06),(1.08,.32)]: body.append(E(X((q[0],q[1],.1)),(.195,.195,.11)))
    else: # resting on the grass
        body=[E(X((.32,.12,.55)),(.88,.52,.50),(0,0,14*d)),E(X((-.30,-.08,.72)),(.44,.42,.48)),E(X((.86,.28,.52)),(.5,.48,.46)),
          ('path',[X((-.42,-.12,.9)),X((-.55,-.24,1.2)),X((-.62,-.32,1.45))],.35,.32),
          ('path',[X((-.42,-.42,.35)),X((-.82,-.62,.20)),X((-1.12,-.66,.15))],.20,.15),('path',[X((-.12,-.42,.3)),X((-.3,-.72,.2)),X((-.66,-.92,.14))],.2,.15),
          ('path',[X((.95,-.1,.4)),X((.7,-.45,.2)),X((.32,-.58,.15))],.27,.155)]
        for q in [(-1.18,-.66),(-.72,-.94),(.26,-.60)]: body.append(E(X((q[0],q[1],.14)),(.17,.17,.15)))
    def paint(p):
        q=p-H; c=base
        if q.length<.95 and p.z>H.z-.5:
            qx=q.x*d
            if q.y<-.35: c=mix(c,lin('#ffd9e2') if a else lin('#fff0dc'),sstep(-.38,-.55,q.y)*sstep(.0,-.1,q.z))
            if q.z>.36 and q.y<.06 and abs(q.x)>.26: c=mix(c,lin('#f9a9c0'),.7)
            if not a and q.y<-.2 and abs(q.x*d+.08)<.07 and q.z<.3: c=mix(c,lin('#fff6e8'),.85)
            return c
        if a:
            c=mix(c,hoof,sstep(.23,.18,p.z))
            c=mix(c,sh,.35*sstep(.9,.6,p.z))
        else:
            for h in [(-1.18,-.66),(-.72,-.94),(.26,-.60)]:
                hh=X((h[0],h[1],.14)); c=mix(c,hoof,sstep(.24,.17,(p-hh).length))
            c=mix(c,sh,.35*sstep(.5,.2,p.z))
            # freckles on the rump
            for (fx,fy,fz) in [(.7,-.2,.8),(.9,-.2,.7),(1.05,-.15,.85),(.82,-.12,.95),(1.15,-.1,.65),(.62,-.25,.62)]:
                f=X((fx,fy,fz)); c=mix(c,lin('#fff3df'),sstep(.085,.05,math.hypot(p.x-f.x,p.z-f.z)) if p.y<.2 else 0)
        return c
    blob(body+head+ears,paint,voxel=.026,smooth=8,fur=.045,count=140000,clear=[(H+Vector((s*.265-.055*d,-.44+(.05 if s==d else 0),.05)),.185) for s in(-1,1)]+[(H+X((-.18,-.71,-.26)),.10)],blush=[(H+Vector((s*.40-.05*d,-.36+(.06 if s==d else 0),-.15)),.15,'#ff7fa6') for s in(-1,1)])
    hr=Vector((-.12*d,-.36,0))
    for s in(-1,1):
        off=Vector((s*.265-.055*d,-.455+(.05 if s==d else 0),.05)); eye(H+off,.155,'#7a55c9' if a else '#2f8f7a',mode,look=(-s*.05,0),tilt=s*7,yaw=s*20-8*d,lash=True,side=s)
    N=H+X((-.18,-.71,-.17))
    for s in(-1,1): ell(N+Vector((s*.085,-.02,.01)),(.022,.02,.03),m=mat('ns','#b5667c',.6))
    mouth(N+Vector((0,-.02,-.10)),.10,open=mode=='happy',r=.012)
    # horn: spiral of shrinking tori
    gold=mat('horn','#ffcf62',.22,metal=.75,emit=.25,emitcol='#ffb84a'); base_=H+Vector((-.03*d,-.20,.46)); ax=Vector((-.10*d,-.22,1)).normalized()
    n=13
    for i in range(n):
        k=i/(n-1); r=.105*(1-k)+.014; o=ell(base_+ax*(.62*k),(r,r,r*.62+.012),m=gold,seg=24); o.rotation_euler=(ax.to_track_quat('Z','Y').to_matrix()@Euler((R(16),0,k*7)).to_matrix()).to_euler()
    # mane locks (felt coils)
    ms=[mat('mn%d'%i,c,.85,sheen=.5,bump=.6,bscale=38) for i,c in enumerate(mane)]
    rnd=random.Random(5)
    def lock(pts,r,m,taper=None): tube(pts,r,m,taper=taper or [.55,1.15,1,.75,.12][:len(pts)] )
    top=H+Vector((.0,.05,.47))
    # forelock
    for i,(x,z,mx) in enumerate([(-.10,-.03,-.30),(.0,-.02,-.12),(.10,-.02,.16),(.16,-.05,.36)]):
        lock([top+Vector((x*.4,-.02,.02)),top+Vector((x+mx*.35,-.27,.02)),top+Vector((x+mx*.75,-.42,-.12)),top+Vector((x+mx*1.05,-.44,-.27)),top+Vector((x+mx*1.3,-.40,-.33))],.085,ms[i%4])
    # side curtain following the neck on the back side
    back=1*d
    for i in range(15):
        k=i/14; b=top.lerp(X((-.02,.02,1.42)) if a else X((-.02,.02,1.05)),k)+Vector((back*(.12+.22*math.sin(k*3.1)),.06,0)); w=rnd.uniform(-.05,.05); L=.50+.18*rnd.random()
        fr=-.34 if i%2 else -.05
        lock([b+Vector((-back*.12,0,.06)),b+Vector((back*.14,fr*.6,.02)),b+Vector((back*(.27+w),fr,-L*.4)),b+Vector((back*(.18+w),fr-.05,-L*.8)),b+Vector((back*(.36+w),fr-.07,-L*1.02))],.098,ms[i%4])
    # tail
    T=X((1.2,.42,1.15)) if a else X((1.3,.4,.62))
    for i in range(9):
        w=rnd.uniform(-.12,.12); u=rnd.uniform(-.12,.12)
        if a: P=[T,T+X((.22,.02+u*.5,.16+w*.4)),T+X((.42+w,u,-.12)),T+X((.36+w,u-.06,-.55)),T+X((.58+w*1.6,u-.1,-.88+w))]
        else: P=[T,T+X((.26,-.05+u,.18+w)),T+X((.42+w*.5,-.25+u,-.10)),T+X((.24+w,-.55+u,-.38)),T+X((-.02+w,-.80+u,-.42))]
        lock(P,.10,ms[i%4])
    if a: # flower behind the ear
        f=H+Vector((-.36*d,-.10,.40))
        for k in range(5): ell(f+Vector((.085*math.cos(k*1.257),-.05,.085*math.sin(k*1.257))),(.06,.03,.06),m=mat('fl','#ffe27a',.7,sheen=.4),seg=16)
        ell(f+Vector((0,-.075,0)),.042,m=mat('fc','#f2703f',.6),seg=16)

def lumi(mode='open',pose='idle',glow=1.0):
    base=lin('#3fb8a6'); deep=lin('#1f7f86'); belly=lin('#fff0bd'); H=Vector((0,-.2,1.60))
    parts=[E(H,(.72,.64,.62)),E(H+Vector((0,-.42,-.20)),(.44,.34,.29)),E(H+Vector((-.14,-.66,-.10)),(.13,.1,.1)),E(H+Vector((.14,-.66,-.10)),(.13,.1,.1)),
      E((0,.05,.66),(.56,.52,.64)),E((0,-.03,1.0),(.42,.40,.4)),E((-.36,-.36,.16),(.24,.34,.17)),E((.36,-.36,.16),(.24,.34,.17)),E((-.42,.0,.34),(.28,.36,.32)),E((.42,.0,.34),(.28,.36,.32)),
      ('path',[(.2,.45,.28),(.72,.55,.2),(1.12,.30,.25),(1.28,.0,.55),(1.22,-.12,.88)],.25,.07)]
    if pose=='wave': arms=[[(.42,-.12,1.02),(.74,-.25,1.12),(.92,-.34,1.48)],[(-.42,-.12,1.0),(-.62,-.36,.86),(-.50,-.52,.72)]]
    elif pose=='offer': arms=[[(.42,-.15,1.0),(.52,-.46,.98),(.32,-.74,1.02)],[(-.42,-.15,1.0),(-.52,-.46,.98),(-.32,-.74,1.02)]]
    elif pose=='cheer': arms=[[(.42,-.12,1.02),(.74,-.22,1.16),(.90,-.28,1.52)],[(-.42,-.12,1.02),(-.74,-.22,1.16),(-.90,-.28,1.52)]]
    else: arms=[[(.42,-.12,1.0),(.62,-.36,.86),(.46,-.52,.74)],[(-.42,-.12,1.0),(-.62,-.36,.86),(-.46,-.52,.74)]]
    for A in arms: parts.append(('path',A,.145,.125))
    for s in(-1,1):
        for t in range(6):
            k=t/5; parts.append(E(H+Vector((s*(.60+.28*k),.02,.20+.20*k)),(.12*(1-k)+.03,.06,.15*(1-k)+.03)))
    def paint(p):
        c=base; q=p-H
        if p.z<1.02 and p.y<-.05 and abs(p.x)<.6:
            k=p.x**2/.12+(p.z-.62)**2/.24
            if p.y>-.62 : c=mix(c,belly,sstep(1.1,.85,k) if (p.y<-.2 and abs(p.x)<.36) else 0)
        if q.length<1 and p.z>H.z-.6:
            if q.y<-.4: c=mix(c,lin('#9fe6cf'),sstep(-.45,-.66,q.y)*.75)
            for (fx,fz) in [(-.12,.46),(.10,.50),(0,.36),(.26,.42),(-.28,.40)]: c=mix(c,lin('#a8f0d2'),.8*sstep(.055,.03,math.hypot(q.x-fx,q.z-fz)) if q.y<0 else 0)
            if abs(q.x)>.66 and q.y<.02 and q.z>.08: c=mix(c,lin('#ffc9a0'),.7)
        if p.y>.1 and p.x<.6: c=mix(c,deep,.35)
        if p.x>.7 and p.z<.9 and p.y>-.3: c=mix(c,deep,.7*max(0,1-abs(p.x*.8+p.z-.24*round((p.x*.8+p.z)/.24))/.05))
        return c
    blob(parts,paint,voxel=.026,smooth=7,fur=.042,count=130000,clear=[(H+Vector((s*.285,-.55,.085)),.225) for s in(-1,1)]+[(H+Vector((0,-.75,-.23)),.12)],blush=[(H+Vector((s*.52,-.42,-.15)),.17,'#ff9a86') for s in(-1,1)])
    for s in(-1,1): eye(H+Vector((s*.285,-.56,.085)),.195,'#e88a1c',mode,look=(-s*.06,0),tilt=s*7,yaw=s*15,side=s)
    for s in(-1,1): ell(H+Vector((s*.10,-.765,-.05)),(.025,.02,.02),m=mat('ns','#17595c',.5))
    mouth(H+Vector((0,-.78,-.225)),.15,open=mode=='happy',col='#17595c')
    hm=mat('hn','#ffe3a1',.45,sss=.3)
    for s in(-1,1): tube([H+Vector((s*.25,.0,.50)),H+Vector((s*.33,.0,.66)),H+Vector((s*.44,-.02,.76))],.095,hm,taper=[1.15,.9,.18])
    cr=mat('cr','#ffa44a',.8,sheen=.5,bump=.4)
    for i,(y,z,r) in enumerate([(-.12,.60,.10),(.10,.62,.13),(.32,.52,.12),(.46,.32,.11)]): ell(H+Vector((0,y,z)),(.045,r,r*1.1),m=cr)
    # wings
    wm=mat('wg','#ffc07a',.7,sheen=.4,sss=.4,bump=.3)
    wp=[]
    for s in(-1,1):
        for (ang,L,w) in [(58,.62,.17),(30,.60,.17),(2,.50,.15)]:
            a_=R(ang); wp.append(((s*(.40+L*.75*math.cos(a_)),.50,1.0+L*.75*math.sin(a_)),(L*.62,.06,w),(0,-s*ang,0)))
    blob(wp,lambda p:mix(lin('#ff9f4d'),lin('#ffd98a'),(abs(p.x)-.5)/.6),voxel=.022,smooth=4,fur=.035,count=40000,name='wings')
    # glowing tail lantern-bud and heart
    e=mat('gl','#ffd873',.4,emit=5*glow,emitcol='#ffb640'); T=Vector((1.21,-.13,1.02))
    ell(T,(.15,.15,.19),m=e); 
    for k in range(4): ell(T+Vector((.10*math.cos(k*1.57+.6),.10*math.sin(k*1.57+.6),-.12)),(.075,.075,.12),(0,0,0),m=mat('sep','#2f9a7a',.8,sheen=.3),seg=16)
    light('POINT',T+Vector((0,-.25,.1)),14*glow,'#ffb84a',.15)
    light('POINT',(0,-1.0,.6),7*glow,'#ffcf6a',.3)

def owl(mode='open'):
    base=lin('#8a5c8e'); lt=lin('#f7dfc6'); dk=lin('#5b3a69'); H=Vector((0,-.12,1.42))
    parts=[E((0,.02,.72),(.62,.54,.70)),E(H,(.68,.56,.54)),E((-.6,0,.75),(.16,.36,.5),(0,8,0)),E((.6,0,.75),(.16,.36,.5),(0,-8,0))]
    for s in(-1,1):
        for t in range(6): k=t/5; parts.append(E(H+Vector((s*(.40+.17*k),-.02,.34+.34*k)),(.16*(1-k)+.02,.10*(1-k)+.02,.12)))
    def paint(p):
        q=p-H; c=base
        if p.z>H.z-.42:
            for s in(-1,1):
                k=math.hypot(q.x-s*.27,q.z-.0); 
                if q.y<-.2: c=mix(c,lt,sstep(.36,.30,k))
            if q.z>.42: c=mix(c,dk,.7)
        else:
            if p.y<-.15 and abs(p.x)<.46:
                c=mix(c,lt,sstep(.46,.38,abs(p.x)))
                row=round(p.z/.17); xo=(.09 if row%2 else 0); dx=abs(p.x-xo-.18*round((p.x-xo)/.18)); dz=p.z-row*.17
                c=mix(c,lin('#c98a6a'),.8*sstep(.055,.035,math.hypot(dx,dz+dx*.5)))
            if abs(p.x)>.52: c=mix(c,dk,.55+.4*math.sin(p.z*22))
        return c
    blob(parts,paint,voxel=.026,smooth=6,fur=.07,count=130000,clear=[(H+Vector((s*.265,-.49,.02)),.23) for s in(-1,1)],blush=[(H+Vector((s*.42,-.4,-.27)),.13,'#ff9a86') for s in(-1,1)])
    for s in(-1,1): eye(H+Vector((s*.265,-.50,.02)),.205,'#f0a21e',mode,look=(-s*.05,0),tilt=s*7,yaw=s*10,side=s,lash=True)
    cone(H+Vector((0,-.62,-.12)),.075,.005,.2,(196,0,0),mat('bk','#ffb347',.4,coat=.5))
    for s in(-1,1):
        for k in(-1,0,1): ell((s*.24+k*.085,-.5,.06),(.055,.13,.06),m=mat('ft','#ffb347',.5))
    sc=mat('sc','#2fa08f',.9,sheen=.5,bump=.9,bscale=26); sc2=mat('sc2','#ffd06a',.9,sheen=.5,bump=.9,bscale=26)
    n=Vector((0,-.05,.98)); tube([n+Vector((.60*math.cos(t*math.pi/6),.55*math.sin(t*math.pi/6),0)) for t in range(12)],.11,sc,cyclic=True)
    tube([n+Vector((.28,-.5,0)),n+Vector((.36,-.62,-.22)),n+Vector((.33,-.66,-.48))],.105,sc,taper=[.9,1,1.1]); 

FN=dict(cat_a=lambda m:cat('a',m),cat_b=lambda m:cat('b',m),unicorn_a=lambda m:unicorn('a',m),unicorn_b=lambda m:unicorn('b',m),owl=lambda m:owl(m),
  lumi=lambda m:lumi(m),lumi_wave=lambda m:lumi(m,'wave'),lumi_offer=lambda m:lumi(m,'offer'),lumi_cheer=lambda m:lumi(m,'cheer'))
CAMX=dict(cat_a=.1,cat_b=.32,unicorn_a=.25,unicorn_b=-.22)
def shot(n,mode,path,size=700,spp=48):
    reset(size,size,spp); FN[n](mode); charlights()
    x=CAMX.get(n,0); z=1.18 if n!='unicorn_a' else 1.42
    if n=='unicorn_b': z=1.28
    if n.startswith('lumi') or n=='owl': z=1.2
    L={'unicorn_a':98,'unicorn_b':90,'cat_b':98,'cat_a':108}.get(n,100)
    cam((x,-9.5,2.0),(x,0,z),lens=L)
    render(path)
if __name__=='__main__':
    size=int(sys.argv[1]); spp=int(sys.argv[2])
    for a in sys.argv[3:]:
        n,m=a.split(':'); shot(n,m,f'out/{n}_{m}.png',size,spp)
