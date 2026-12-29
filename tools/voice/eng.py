import sherpa_onnx as so, numpy as np, soundfile as sf, glob, re, difflib, librosa
from speechmos import dnsmos
ST=glob.glob('dl_sherpa*/*supertonic*/')[0]; KO='dl_kokoro-multi-lang-v1_0/kokoro-multi-lang-v1_0/'
def sup(n=3): return so.OfflineTts(so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(supertonic=so.OfflineTtsSupertonicModelConfig(duration_predictor=ST+'duration_predictor.int8.onnx',text_encoder=ST+'text_encoder.int8.onnx',vector_estimator=ST+'vector_estimator.int8.onnx',vocoder=ST+'vocoder.int8.onnx',tts_json=ST+'tts.json',unicode_indexer=ST+'unicode_indexer.bin',voice_style=ST+'voice.bin'),num_threads=n)))
def kok(n=3): return so.OfflineTts(so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(kokoro=so.OfflineTtsKokoroModelConfig(model=KO+'model.onnx',voices=KO+'voices.bin',tokens=KO+'tokens.txt',data_dir=KO+'espeak-ng-data',lexicon=KO+'lexicon-us-en.txt',dict_dir=KO+'dict'),num_threads=n)))
def sgen(t,text,lang,sid,speed=1.0,steps=16):
    g=so.GenerationConfig(); g.sid=sid; g.speed=speed; g.num_steps=steps; g.extra={'lang':lang}; a=t.generate(text,g); return np.array(a.samples,np.float32),a.sample_rate
def rec(l,n=3):
    d='sherpa-onnx-whisper-turbo/turbo-'; return so.OfflineRecognizer.from_whisper(encoder=d+'encoder.int8.onnx',decoder=d+'decoder.int8.onnx',tokens=d+'tokens.txt',language=l,num_threads=n)
def hear(r,x,sr):
    x=np.r_[np.zeros(int(.3*sr),np.float32),x,np.zeros(int(.5*sr),np.float32)]; s=r.create_stream(); s.accept_waveform(sr,x); r.decode_stream(s); return s.result.text.strip()
nz=lambda s:re.sub(r'[^\w ]','',s.replace('\u0301','').lower().replace('ё','е')).strip()
def sim(a,b): return difflib.SequenceMatcher(None,nz(a),nz(b)).ratio()
def mos(x,sr):
    y=librosa.resample(x,orig_sr=sr,target_sr=16000); y=np.clip(y/max(1e-6,np.abs(y).max())*.7,-1,1); y=np.tile(np.r_[y,np.zeros(3000)],4)
    r=dnsmos.run(y.astype(np.float32),sr=16000); return round(float(r['sig_mos']),2),round(float(r['ovrl_mos']),2)
