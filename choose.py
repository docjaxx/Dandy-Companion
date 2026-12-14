import time,os,sys,math
from Setup import home,model,choice,base
from devices import eligible,rank,label,save,capture
import pyaudiowpatch as pa
import numpy as np

def choose():
    base.mkdir(exist_ok=True,parents=True)
    sys.stdout.reconfigure(errors='replace')
    print('DANDY COMPANION   /   Windows WASAPI playback')
    print('Play a video with clear speech through your speakers or headphones.')
    print('The six-second test shows a local preview. It will not paste or save audio.')
    rec=None
    while True:
        with pa.PyAudio() as api:
            items=sorted(eligible(api),key=rank)
            print()
            for i,d in enumerate(items,1):
                print(f"{i:>2}   {label(d)}   |   {int(d['defaultSampleRate'])} Hz   {d['maxInputChannels']} ch   #{d['index']}")
            if not items: print('No WASAPI loopbacks found. Connect or enable a playback device.')
            value=input('Choose a number, R to refresh or Q to cancel: ').strip().lower()
            if value=='q': return False
            if not value.isdecimal() or not 1<=int(value)<=len(items): continue
            d=items[int(value)-1]
            rate=int(d['defaultSampleRate'])
            ch=int(d['maxInputChannels'])
            chunks=[]
            def audio(data,n,stamp,flags):
                if data: chunks.append(data)
                return None,pa.paContinue
            try:
                stream=capture(api,pa,d,audio)
                try:
                    for i in range(60):
                        time.sleep(.1)
                        peak=max((np.max(np.abs(np.frombuffer(a,dtype='<f4'))) for a in chunks[-6:]),default=0)
                        db=20*math.log10(max(float(peak),.00001))
                        print(f'\rTesting {6-i/10:3.1f}s    Level: {db:6.1f} dBFS   '+('#'*int(max(0,60+db)/2)).ljust(35),end='',flush=True)
                finally: stream.close()
            except Exception as e:
                print('\nCould not open this output:',e)
                continue
        print()
        raw=b''.join(chunks)
        if not raw:
            print('No audio frames arrived. Check that the playing app uses this Windows output.')
            continue
        samples=np.frombuffer(raw,dtype='<f4')
        print(f'Received {len(samples)/ch/rate:.1f}s of audio.')
        if np.max(np.abs(samples))<.0005:
            print('Silent signal. Check the Windows volume mixer or try another output.')
            continue
        if (model/'tokens.txt').is_file():
            print('Decoding the sample locally...',flush=True)
            if rec is None:
                dll=os.add_dll_directory(str(home/'runtime/Lib/site-packages/sherpa_onnx/lib'))
                import engine
                os.chdir(model)
                rec=engine.load('.')
            text=engine.decode(rec,raw,ch,rate,'')
            print('Preview:',text or 'Audio arrived but speech was not recognized.')
        else:
            print('Signal detected. Run Start Dandy Companion.cmd to install the speech model.')
        if input('Use '+label(d)+'? [Y/N] ').strip().lower() in ('yes','y'):
            save(choice,d)
            print('Saved. The next recording will use this output.')
            return True
if __name__=='__main__':
    choose()
