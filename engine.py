from pathlib import Path
import re
import numpy as np
import sherpa_onnx

def load(path):
    paths = {key:str(Path(path)/(key+'.int8.onnx')) for key in ('encoder','decoder','joiner')}
    return sherpa_onnx.OfflineRecognizer.from_transducer(
        **paths,tokens=str(Path(path)/'tokens.txt'),num_threads=4,
        model_type='nemo_transducer')

from replacements import fix

def decode(rec, data, channels, rate, rules):
    x = np.frombuffer(data,dtype='<f4').reshape(-1,channels).mean(axis=1)
    if len(x) < rate*.2 or np.max(np.abs(x)) < .0005: return ''
    x = np.clip(x*min(8,.9/np.max(np.abs(x))),-1,1)
    # Split at the quietest 50 ms between 20 and 26 seconds.
    parts=[]
    while len(x):
        cut=len(x)
        if cut>rate*28:
            n=rate//20
            w=x[n*400:n*520].reshape(-1,n)
            cut=int(n*(400+np.argmin((w*w).mean(axis=1)))+n//2)
        clip,x=x[:cut],x[cut:]
        if np.max(np.abs(clip))<.0005: continue
        s=rec.create_stream()
        s.accept_waveform(rate,clip)
        rec.decode_stream(s)
        parts.append(s.result.text.strip())
    return fix(' '.join(parts).strip(), rules)
