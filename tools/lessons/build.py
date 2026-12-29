# Собирает data/words.json, data/lessons/NN.json и список реплик для озвучки. Запуск: python3 tools/lessons/build.py
import json,os,re,random,itertools,sys
H=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.join(H,'..','..'); sys.path.insert(0,H)
from words import W,WORDS; from content import L,WORLDS
IMG=os.path.join(ROOT,'assets/img'); COL=['red','blue','green','yellow','white','black','pink','orange','purple','brown']
ALIAS={'cat':'../cat_a_open','unicorn':'../unicorn_a_open','owl':'../owl_open','lumi':'../lumi_open','lumi_hello':'../lumi_wave_open','ticket':'../ticket','lantern_on':'../lantern_on','podium':'../podium'}
GRP={**{w:'say' for w in('hello','goodbye','yes','no','please','thank_you')},**{w:'size' for w in('big','little','long','short')},**{w:'where' for w in('in','on','under','behind','next_to','in_front_of')},**{w:'thing' for w in('box','table','bed','chair')}}
AVOID=[{'sister','girl'},{'brother','boy'},{'slow','snail'}]
def fnv(s):
    x=2166136261
    for b in s.encode(): x=((x^b)*16777619)&0xffffffff
    return format(x,'08x')
def key(s): return re.sub(r'[^a-z0-9]+','-',s.lower().replace('’','')).strip('-')[:40].strip('-')+'-'+fnv(s)[:5]
def check(p):
    for part in p.split('+'):
        m=re.match(r'^(\d+)\*(.+)$',part); part=m[2] if m else part
        bits=part.split('&'); a=bits[0]
        xs=[a.rsplit('@',1)[0]] if '@' in a else [a]
        if '@' in a:
            pos,base=a.rsplit('@',1)[1].split(':',1); assert pos in('in','on','under','behind','next','front'),p; xs.append(base)
        for b in bits[1:]: q,pos=b.split('@'); assert pos in('in','on','under'); xs.append(q)
        for x in xs:
            if re.match(r'^#\d+$',x): continue
            m=re.match(r'^(big|small)\.(.+)$',x); x=m[2] if m else x
            if ':' in x: c,x=x.split(':'); assert c in COL,p; x+='_w'
            f=os.path.join(IMG,'w',ALIAS.get(x,x)+'.webp'); assert os.path.exists(f),(p,f)
LINES={}
def line(s,v):
    assert "'" not in s,s; k=key(s); assert LINES.setdefault((v,k),s)==s; return k
def rnd(x,v='a',also=()):
    t,o=x['t'],x['o']; assert len(set(t+o))==len(t+o),x; assert len(o)>=1,x
    for p in t+o: check(p)
    k=line(x['s'],v); [line(x['s'],w) for w in also]; return dict(s=x['s'],k=k,t=t,o=o)
def frames(fr):
    for f in fr: [check(p) for p in f['cast']]
    return [dict(who=f['who'],s=f['s'],k=line(f['s'],'b' if f['who']=='owl' else 'a'),cast=f['cast']) for f in fr]
def story(st,order=False): return dict(type='story',title=st['title'],frames=frames(st['frames']),ask=[rnd(x)|({'order':True} if order and len(x['t'])>1 and re.match('First',x['s']) else {}) for x in st['ask']])
def mkboss(b,fix):
    out={}; S=b['slots']; T=b['show']
    for c in itertools.product(*[range(len(s)) for s in S]):
        w=[S[i][j][0] for i,j in enumerate(c)]; p=[S[i][j][1] for i,j in enumerate(c)]; s=b['tpl'].format(*w)
        for a,z in fix.items(): s=s.replace(a,z)
        if T:
            def sub(m):
                i=int(m[2]); v=p[i]
                if m[3]=='.': v=v.split('.')[0]
                elif m[3]==':' and m[1]!='@': v=v.split(':')[0]
                elif m[3]=='*': v=v[1:]
                elif m[1]=='@': v=v.split('@')[1].split(':')[0]
                return m[1]+v+m[3]
            sh=re.sub(r'(@?)\{(\d)\}([.:*]?)',sub,T)
            sh=sh.replace(':ball@','red:ball@') if sh.startswith(':ball') else re.sub(r'^ball@','red:ball@',sh)
        else: sh='+'.join(p)
        check(sh); out['-'.join(map(str,c))]=dict(s=s,k=line(s,'a'),p=sh)
    def tile(p):
        if re.match(r'^[a-z_]+$',p) and not os.path.exists(os.path.join(IMG,'w',ALIAS.get(p,p)+'.webp')): p+='_w'
        check(p); return p
    return dict(type='boss',slots=[[dict(w=w,p=tile(p)) for w,p in s] for s in S],out=out)
def gen(ids,pool,rng,n):
    R=[]
    for w in rng.sample(ids,n):
        c=[x for x in pool if x!=w and GRP.get(x)==GRP.get(w) and WORDS[x]['pic']!=WORDS[w]['pic'] and not any({x,w}<=a for a in AVOID)]; rng.shuffle(c); o=[]
        for x in c:
            if len(o)<3 and not any({x,y_}<=a for y_ in o for a in AVOID): o.append(x)
        R.append(dict(s=WORDS[w]['q'],k=line(WORDS[w]['q'],'a'),w=w,t=[WORDS[w]['pic']],o=[WORDS[x]['pic'] for x in o]))
    return R
def main():
    idx=[]
    for w in WORDS.values():
        if w['id'] in GRP: w['g']=GRP[w['id']]
        check(w['pic']); w['k']=line(w['q'],'a'); line(w['q'],'b')
    os.makedirs(ROOT+'/data/lessons',exist_ok=True)
    for n,c in L.items():
        rng=random.Random(n); adv=c.get('adv',False); st=[]; ids=[] if adv else [w for w in WORDS if WORDS[w]['l']==n]
        st.append(dict(type='hello',frames=frames([dict(who='lumi',s=s,cast=[]) for s in c['hello']])))
        if n>1: st.append(dict(type='review',n=16 if adv else 12))
        comb=dict(type='pick',rounds=[rnd(x,also=('b',) if i<4 else ()) for i,x in enumerate(c['combine'])])
        o=dict(type='order',rounds=[rnd(x) for x in c['ordered']]) if c.get('ordered') else None
        b=mkboss(c['boss'],c['boss'].get('fix') or c.get('fix') or {})
        t=dict(type='truth',rounds=[dict(s=x['s'],k=line(x['s'],'b'),p=(check(x['p']),x['p'])[1],a=x['a']) for x in c['truth']])
        if adv: st+=[story(c['story'],c.get('story_order')),comb,b]+([o] if o else [])+[t,story(c['story2'])]
        else:
            A,B=ids[:5],ids[5:]
            st+=[dict(type='meet',words=A),dict(type='pick',word=True,rounds=gen(A,ids,rng,4)),dict(type='meet',words=B),dict(type='pick',word=True,rounds=gen(B,ids,rng,5)),b,comb]
            if o: st.append(o)
            st.append(t)
            if n>=5:
                rr=gen(ids,ids,rng,5)
                for q in rr: q['s']=WORDS[q['w']]['en']; q['k']=None
                st.append(dict(type='read',rounds=rr))
            st+=[dict(type='detect',words=c['detect']),story(c['story'],c.get('story_order'))]
            for w in c['detect']: assert w in ids
        st.append(dict(type='finish'))
        world=next(i for i,(a,z,_,_) in enumerate(WORLDS) if a<=n<=z)
        d=dict(n=n,title=c['title'],bg=c['bg'],adv=adv,world=world,words=ids,steps=st,mission=[dict(x) for x in comb['rounds'][:4]],dad=dict(title=c['dad'][0],say=c['dad'][1],do=c['dad'][2]))
        json.dump(d,open(f'{ROOT}/data/lessons/{n:02d}.json','w'),ensure_ascii=False,indent=1)
        idx.append(dict(n=n,title=c['title'],theme=W[n][0] if n in W else 'Повторение',adv=adv))
    json.dump(dict(worlds=[dict(a=a,z=z,title=t,bg=b) for a,z,t,b in WORLDS],lessons=idx,words=list(WORDS.values())),open(ROOT+'/data/words.json','w'),ensure_ascii=False,indent=0)
    json.dump([dict(v=v,k=k,s=s) for (v,k),s in LINES.items()],open('/home/user/tts/lines.json','w') if os.path.isdir('/home/user/tts') else open('/tmp/lines.json','w'),ensure_ascii=False,indent=0)
    print(len(LINES),'lines',sum(len(s) for s in LINES.values()),'chars')
main()
