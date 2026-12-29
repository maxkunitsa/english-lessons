import sherpa_onnx as so, numpy as np, subprocess, os, sys
def kok():
    d='kokoro-en-v0_19/'; return so.OfflineTts(so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(kokoro=so.OfflineTtsKokoroModelConfig(model=d+'model.onnx',voices=d+'voices.bin',tokens=d+'tokens.txt',data_dir=d+'espeak-ng-data'),num_threads=2)))
def pip(d,n): return so.OfflineTts(so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(vits=so.OfflineTtsVitsModelConfig(model=f'{d}/{n}.onnx',tokens=f'{d}/tokens.txt',data_dir=f'{d}/espeak-ng-data'),num_threads=2)))
class PP:
    def __init__(s): 
        from piper import PiperVoice; s.v=PiperVoice.load('vits-piper-uk_UA-ukrainian_tts-medium/uk_UA-ukrainian_tts-medium.onnx')
    def generate(s,t,sid,speed):
        from piper import SynthesisConfig; import types
        cs=list(s.v.synthesize(t,SynthesisConfig(speaker_id=sid,length_scale=1/speed)))
        return types.SimpleNamespace(samples=np.concatenate([c.audio_float_array for c in cs]),sample_rate=cs[0].sample_rate)
EN=dict(cat='Cat.',unicorn='Unicorn.',ask_cat='The cat, please.',ask_uni='The unicorn, please.',hello="Hello! I'm Lumi.",thanks='Thank you!',bye='Goodbye!',again='Again?',tap='Listen. Tap the animal.',listen_again='Listen again.',done='All done!')
T={'en-US':(kok,1,EN,.88),'en-US-b':(kok,6,{k:EN[k] for k in('ask_cat','ask_uni','thanks')},.9),
'uk-UA':(PP,int(os.environ.get('UK','0')),dict(cat='кіт.',unicorn='єдинорі\u0301г.',ask_cat='дай кота\u0301, будь ла\u0301ска.',ask_uni='дай єдиноро\u0301га, будь ла\u0301ска.',tap='послу\u0301хай і торкни\u0301ся твари\u0301нки.'),.88),
'ru-RU':(lambda:pip('vits-piper-ru_RU-dmitri-medium','ru_RU-dmitri-medium'),0,dict(cat='кот.',unicorn='единорог.',ask_cat='Дай кота, пожалуйста.',ask_uni='Дай единорога, пожалуйста.',tap='Послушай и коснись животного.'),.85),
'de-CH':(lambda:pip('vits-piper-de_DE-thorsten-high','de_DE-thorsten-high'),0,dict(cat='die Katze.',unicorn='das Einhorn.',ask_cat='Gib mir bitte die Katze.',ask_uni='Gib mir bitte das Einhorn.',tap='Hör zu und tippe auf das Tier.'),.9)}
import soundfile as sf
def chime(p,notes,g=.11,d=1.6):
    sr=44100; n=int(sr*(g*len(notes)+d)); x=np.zeros(n)
    for i,f in enumerate(notes):
        t=np.arange(n-int(i*g*sr))/sr; y=sum(a*np.sin(2*np.pi*f*h*t)*np.exp(-t*(2.6+h)) for h,a in((1,1),(2.0,.35),(3.01,.16))); x[int(i*g*sr):]+=y*np.minimum(1,t/.006)
    x*=.30/np.abs(x).max(); sf.write('wav/'+p+'.wav',x,sr); os.makedirs('mp3/sfx',exist_ok=True); subprocess.run(['ffmpeg','-y','-loglevel','error','-i','wav/'+p+'.wav','-b:a','96k','mp3/sfx/'+p+'.mp3'],check=True)
chime('chime',[523.25,659.25,783.99,1046.5]); chime('pling',[783.99,1174.66],.07,.7)

for loc,(mk,sid,tx,sp) in T.items():
    if len(sys.argv)>1 and loc not in sys.argv[1:]: continue
    t=mk(); os.makedirs('mp3/'+loc,exist_ok=True); os.makedirs('wav/'+loc,exist_ok=True)
    for k,s in tx.items():
        a=t.generate(s,sid=sid,speed=1.0 if (loc,k)==('ru-RU','tap') else sp); x=np.array(a.samples,np.float32); sr=a.sample_rate
        e=np.abs(x); w=int(sr*.02); env=np.convolve(e,np.ones(w)/w,'same'); idx=np.where(env>.006*env.max())[0]; i0=max(0,idx[0]-int(.12*sr)); i1=min(len(x),idx[-1]+int(.10*sr)); x=x[i0:i1]
        act=env[i0:i1]>.1*env.max(); x*=10**(-19/20)/np.sqrt((x[act]**2).mean()); pk=np.abs(x).max()
        if pk>.9: x=np.tanh(x/.9)*.9
        f=int(.01*sr); x[:f]*=np.linspace(0,1,f); x[-f*3:]*=np.linspace(1,0,f*3)
        x=np.r_[np.zeros(int(.12*sr)),x,np.zeros(int(.3*sr))]; p=f'wav/{loc}/{k}.wav'; sf.write(p,x,sr)
        subprocess.run(['ffmpeg','-y','-loglevel','error','-i',p,'-ar','44100','-ac','1','-b:a','96k',f'mp3/{loc}/{k}.mp3'],check=True)
        print(loc,k,round(len(x)/sr,2),round(float(pk),2))
