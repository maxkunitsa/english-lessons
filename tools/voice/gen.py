# python gen2.py <worker> <of> : speech for all lines, best of up to 4 takes by recognition
from eng import *; import json,sys,os,subprocess,time
me,of=int(sys.argv[1]),int(sys.argv[2]); OUT='../repo/assets/audio/'; LUMI,OWL=3,8
J=[]
for l in json.load(open('lines.json')): J.append(('en-'+l['v']+'/'+l['k'],'en',LUMI if l['v']=='a' else OWL,l['s']))
W=json.load(open('../repo/data/words.json'))['words']; P=json.load(open('../repo/data/prompts.json'))
FB={'yes':'Yes!','great':'Great!','well_done':'Well done!','listen_again':'Listen again.','thank_you':'Thank you!','your_turn':'Your turn!','goodbye':'Goodbye! See you soon!','hello':'Hello! I’m Lumi.','super':'Super!','new_star':'A new star for you!'}
for k,s in FB.items(): J.append(('en-a/_'+k,'en',LUMI,s)); J.append(('en-b/_'+k,'en',OWL,s.replace('Lumi','Owl')))
for w in W:
    for l in('en','uk','ru','de'): J.append((l+'/'+w['id'],l,LUMI,w[l][0].upper()*0+w[l]+'.'))
for k,d in P.items():
    if 'uk' not in d: continue
    for l in('uk','ru','de'): J.append((l+'/p_'+k,l,LUMI,d[l]))
ORD=json.load(open('order.json')); J.sort(key=lambda j:ORD.get(j[0].split('/')[1],0))
EN=[j for j in J if j[1]=='en']; J=sorted([j for j in J if j[1]!='en'],key=lambda j:(j[1],ORD.get(j[0].split('/')[1],0))) if me==2 else [j for i,j in enumerate(EN) if i%2==me]
if me==2: J=sum([[j for j in J if j[1]==l and lo<=ORD.get(j[0].split('/')[1],0)<=hi] for lo,hi in((0,1),(2,7),(8,15),(16,24)) for l in('ru','uk','de')],[])
J=[j for j in J if not os.path.exists(OUT+j[0]+'.mp3')]
S=sup(1); rl=None; r=None; log=open(f'gen2_{me}.log','a')
NUM=dict(zip('1 2 3 4 5 6 7 8 9 10'.split(),'one two three four five six seven eight nine ten'.split()))
fixn=lambda h:re.sub(r'\b\d+\b',lambda m:NUM.get(m[0],m[0]),h.replace('ß','ss'))
def small(l,n=1):
    d='sherpa-onnx-whisper-small/small-'; return so.OfflineRecognizer.from_whisper(encoder=d+'encoder.int8.onnx',decoder=d+'decoder.int8.onnx',tokens=d+'tokens.txt',language=l,num_threads=n)
def trim(x,sr):
    e=np.abs(x); w=int(sr*.02); env=np.convolve(e,np.ones(w)/w,'same'); ix=np.where(env>.006*env.max())[0]; i0=max(0,ix[0]-int(.05*sr)); i1=min(len(x),ix[-1]+int(.09*sr)); x=x[i0:i1].copy(); act=env[i0:i1]>.1*env.max()
    x*=10**(-18/20)/np.sqrt((x[act]**2).mean()); pk=np.abs(x).max(); x=np.tanh(x/.92)*.92 if pk>.92 else x
    f=int(.008*sr); x[:f]*=np.linspace(0,1,f); x[-3*f:]*=np.linspace(1,0,3*f); return np.r_[np.zeros(int(.09*sr)),x,np.zeros(int(.18*sr))].astype(np.float32)
for key,l,sid,s in J:
    if l!=rl: r=(small if l in('en','de') else rec)(l,1); rl=l
    t=s.replace('’',"'"); word=len(t.split())<3; best=None
    for sp in ((.72,.8,.66,.88) if word else (.70,.76,.66,.84)):
        x,sr=sgen(S,t,l,sid,sp,16)
        if not len(x): continue
        x=trim(x,sr); h=fixn(hear(r,x,sr)); q=sim(t,h)
        if nz(t).replace(' ','')==nz(h).replace(' ',''): q=1
        if nz(h).startswith(nz(t)) and len(nz(h))>1.8*len(nz(t)): q=.9    # распознаватель зациклился на коротком слове
        if best is None or q>best[0]: best=(q,x,sr,h,sp)
        if q>=.97: break
    q,x,sr,h,sp=best; p=OUT+key+'.mp3'; os.makedirs(os.path.dirname(p),exist_ok=True); tmp=f'/tmp/g{me}.wav'; sf.write(tmp,x,sr)
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',tmp,'-ac','1','-ar','44100','-b:a','72k','-id3v2_version','0','-write_xing','0',p],check=True)
    print(round(q,2),sp,round(len(x)/sr,2),key,'|',t,'|',h,file=log,flush=True)
print('done',me)
