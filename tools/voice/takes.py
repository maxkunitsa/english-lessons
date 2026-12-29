# pick, from several takes, the one a recogniser understands best (ru/uk)
import sys; sys.argv=['x','none']; exec(open('gen.py').read()); sys.stdout.reconfigure(line_buffering=True)
import difflib,re,shutil,io
def rec(l):
    d='sherpa-onnx-whisper-small/small-'; return so.OfflineRecognizer.from_whisper(encoder=d+'encoder.int8.onnx',decoder=d+'decoder.int8.onnx',tokens=d+'tokens.txt',language=l,num_threads=2)
src=open('gen.py').read(); body=src[src.index("for loc,(mk,sid,tx,sp) in T.items():"):]
nz=lambda s:re.sub(r'[^\w ]','',s.replace('\u0301','').lower()).strip()
for LC in('ru-RU','uk-UA'):
    r=rec(LC[:2]); mk_,sid_,tx_,sp_=T[LC]; t_=mk_(); T[LC]=(lambda t=t_:t,sid_,tx_,sp_); best={}
    for n in range(12):
        T1=T; sys.argv=['x',LC]; T[LC]=(T[LC][0],sid_,tx_,(.8,.88,.95)[n%3])
        o=sys.stdout; sys.stdout=io.StringIO(); exec(body); sys.stdout=o
        for k,s in tx_.items():
            x,sr=sf.read(f'wav/{LC}/{k}.wav',dtype='float32'); st=r.create_stream(); st.accept_waveform(sr,x); r.decode_stream(st)
            q=difflib.SequenceMatcher(None,nz(s),nz(st.result.text)).ratio()
            if q>best.get(k,(0,))[0]: best[k]=(q,st.result.text,n); shutil.copy(f'mp3/{LC}/{k}.mp3',f'mp3/{LC}/{k}.best')
    for k,b in best.items(): shutil.move(f'mp3/{LC}/{k}.best',f'mp3/{LC}/{k}.mp3'); print(LC,k,b)
