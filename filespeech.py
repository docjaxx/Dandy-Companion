"""Bounded streaming decoder for local audio files only."""
import av,numpy as np
from pathlib import Path
formats={'wav':'wav','mp3':'mp3','flac':'flac','m4a':'mov','aac':'aac','mp4':'mov','ogg':'ogg','opus':'ogg','wma':'asf','webm':'matroska'}
def segments(path,cancel):
    path=Path(path)
    kind=formats.get(path.suffix[1:].lower())
    if not kind:raise ValueError('Unsupported file format.')
    # Pass bytes from the selected file, with external URL protocols disabled.
    with path.open('rb') as fh,av.open(fh,format=kind,options={'protocol_whitelist':'pipe'}) as source:
        if not source.streams.audio:raise ValueError('No audio track found.')
        rate=16000
        duration=(source.duration or 0)/av.time_base
        res=av.AudioResampler(format='flt',layout='mono',rate=rate)
        buf=bytearray()
        def frames():
            for frame in source.decode(audio=0):
                if cancel():return
                yield from res.resample(frame)
            yield from res.resample(None)
        total=0
        for f in frames():
            if cancel():return
            buf.extend(f.to_ndarray().tobytes())
            while len(buf)>=rate*26*4:
                # Select a quiet boundary and keep all remaining samples.
                w=np.frombuffer(buf,dtype='<f4',offset=20*rate*4,count=rate*6).reshape(-1,800)
                cut=4*(20*rate+800*int(np.argmin((w*w).mean(axis=1)))+400)
                del w
                total+=cut/(4*rate)
                yield bytes(buf[:cut]),total,duration
                del buf[:cut]
        if buf and not cancel():yield bytes(buf),total+len(buf)/(4*rate),duration
def transcribe(path,rec,rules,cancel,progress):
    import engine
    words=[]
    for raw,elapsed,duration in segments(path,cancel):
        if cancel():return ''
        text=engine.decode(rec,raw,1,16000,'')
        if text:words.append(text)
        progress(elapsed,duration)
    return '' if cancel() else engine.fix(' '.join(words),rules)
