import sys, json, numpy as np, soundfile as sf, sherpa_onnx
M="/home/claude/tts/sherpa-onnx-streaming-zipformer-en-20M-2023-02-17/"
def words(path):
    r=sherpa_onnx.OnlineRecognizer.from_transducer(tokens=M+"tokens.txt",encoder=M+"encoder-epoch-99-avg-1.int8.onnx",decoder=M+"decoder-epoch-99-avg-1.int8.onnx",joiner=M+"joiner-epoch-99-avg-1.int8.onnx",num_threads=2,sample_rate=16000,feature_dim=80,decoding_method="greedy_search")
    a,sr=sf.read(path,dtype="float32")
    if a.ndim>1:a=a.mean(1)
    if sr!=16000:
        import subprocess;subprocess.run(["ffmpeg","-v","error","-y","-i",path,"-ar","16000","-ac","1","/tmp/al.wav"],check=True);a,sr=sf.read("/tmp/al.wav",dtype="float32")
    s=r.create_stream(); s.accept_waveform(16000,a); s.accept_waveform(16000,np.zeros(8000,dtype="float32")); s.input_finished()
    while r.is_ready(s): r.decode_stream(s)
    res=r.get_result_all(s) if hasattr(r,'get_result_all') else r.get_result(s)
    toks=res.tokens; ts=res.timestamps
    out=[]; cur=""; t0=None
    for tk,t in zip(toks,ts):
        if tk.startswith("▁") or tk.startswith(" "):
            if cur: out.append((cur,t0))
            cur=tk.lstrip("▁ "); t0=t
        else: cur+=tk
    if cur: out.append((cur,t0))
    return out
if __name__=="__main__":
    print(words(sys.argv[1]))
