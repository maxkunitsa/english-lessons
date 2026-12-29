import sherpa_onnx as so, soundfile as sf, glob, os,sys
d='sherpa-onnx-whisper-small/small-'; 
for loc in sys.argv[1:]:
    r=so.OfflineRecognizer.from_whisper(encoder=d+'encoder.int8.onnx',decoder=d+'decoder.int8.onnx',tokens=d+'tokens.txt',language=loc[:2],num_threads=3)
    for f in sorted(glob.glob(f'wav/{loc}/*.wav')):
        x,sr=sf.read(f,dtype='float32'); s=r.create_stream(); s.accept_waveform(sr,x); r.decode_stream(s); print(loc,os.path.basename(f)[:-4],'=>',s.result.text)
