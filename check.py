import engine,sys,wave,numpy as np
from pathlib import Path
rules="git hub => GitHub"
assert engine.fix("GIT HUB, git hub. git hubble",rules)=="GitHub, GitHub. git hubble"
assert not engine.decode(None,bytes(48000*8),2,48000,rules)
rec=engine.load(sys.argv[1])
with wave.open(sys.argv[2]) as w:
    assert w.getframerate()==24000 and w.getsampwidth()==2
    raw=np.frombuffer(w.readframes(w.getnframes()),dtype='<i2').astype('f')/32768
for rate,channels,repeats in [(24000,1,1),(48000,2,1),(48000,2,7)]:
    samples=np.tile(np.repeat(raw,channels*rate//24000),repeats)
    text=engine.decode(rec,samples.tobytes(),channels,rate,rules)
    assert text
    print(rate,channels,len(text),text[:160],flush=True)
