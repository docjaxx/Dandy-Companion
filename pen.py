"""Dandy Companion for Windows x64. No microphone input or saved recordings."""
import os,sys,time,threading,ctypes as c,traceback
from ctypes import wintypes as w
from Setup import home,model,base,choice,files
import subprocess,preferences,devices,options,mmap,struct
U=c.WinDLL('user32',use_last_error=True)
K=c.WinDLL('kernel32',use_last_error=True)
P=c.c_void_p
def bind(lib,name,ret,*args):
    fn=getattr(lib,name)
    fn.restype=ret
    fn.argtypes=args
    return fn
box=bind(U,'MessageBoxW',c.c_int,P,c.c_wchar_p,c.c_wchar_p,w.UINT)
def tell(msg):
    box(None,msg,'Dandy Companion',0x10040)
def error():
    tell(traceback.format_exc()[-1200:]+'\n\nFor a missing DLL, see Readme.txt.')
mutex=bind(K,'CreateMutexW',P,P,w.BOOL,c.c_wchar_p)(None,False,'Local\\PlaybackPen_1')
running=c.get_last_error()==183
open_settings=bind(K,'CreateEventW',P,P,w.BOOL,w.BOOL,c.c_wchar_p)(None,False,False,'Local\\DandyCompanionPanel13')
if running:
    if '--settings' in sys.argv:
        if open_settings and c.get_last_error()==183:
            bind(K,'SetEvent',w.BOOL,P)(open_settings)
        else: tell('Quit the older Dandy Companion or Playback Pen from its tray menu first.')
    sys.exit()
wait_panel=bind(K,'WaitForSingleObject',w.DWORD,P,w.DWORD)
try:
    if not all((model/f).is_file() for f in files): raise RuntimeError('Run Start Dandy Companion.cmd to install the speech model.')
    dll=os.add_dll_directory(str(home/'runtime/Lib/site-packages/sherpa_onnx/lib'))
    import engine,pystray,pyaudiowpatch as pa
    from PIL import Image,ImageDraw
except Exception:
    error()
    sys.exit(1)
foreground=bind(U,'GetForegroundWindow',P)
openclip=bind(U,'OpenClipboard',w.BOOL,P)
alloc=bind(K,'GlobalAlloc',P,w.UINT,c.c_size_t)
lock=bind(K,'GlobalLock',P,P)
unlock=bind(K,'GlobalUnlock',w.BOOL,P)
free=bind(K,'GlobalFree',P,P)
put=bind(U,'SetClipboardData',P,w.UINT,P)
exclude=bind(U,'RegisterClipboardFormatW',w.UINT,c.c_wchar_p)('ExcludeClipboardContentFromMonitorProcessing')
key=bind(U,'GetAsyncKeyState',c.c_short,c.c_int)
def down(k): return bool(key(k)&0x8000)
def send(fmt,raw):
    h=alloc(0x42,len(raw))
    if not h: raise MemoryError()
    try:
        ptr=lock(h)
        if not ptr: raise c.WinError()
        c.memmove(ptr,raw,len(raw))
        unlock(h)
        if not put(fmt,h): raise c.WinError()
        h=None
    finally:
        if h: free(h)
def copy(text):
    for _ in range(20):
        if openclip(icon._hwnd): break
        time.sleep(.025)
    else: raise RuntimeError('Clipboard busy. Use Copy last from the tray menu.')
    try:
        if not U.EmptyClipboard(): raise c.WinError()
        if exclude: send(exclude,bytes(4))
        send(13,(text+'\0').encode('utf-16le'))
    finally: U.CloseClipboard()
    return U.GetClipboardSequenceNumber()
def badge(color):
    im=Image.open(home/'OK.png').convert('RGBA')
    if color:
        ImageDraw.Draw(im).ellipse((43,43,71,71),fill=color,outline='#172233',width=3)
    return im
colors=[badge(x) for x in [None,'#ff2638','#ffa500']]
panel=None
def picker():
    global panel
    try:
        hwnd=bind(U,'FindWindowW',P,c.c_wchar_p,c.c_wchar_p)(None,'Dandy Companion — Settings')
        if hwnd:
            bind(U,'ShowWindow',w.BOOL,P,c.c_int)(hwnd,9)
            bind(U,'SetForegroundWindow',w.BOOL,P)(hwnd)
        elif panel is None or panel.poll() is not None:
            panel=subprocess.Popen([str(home/'runtime'/'pythonw.exe'),str(home/'launch.py'),'--panel'],cwd=home)
    except Exception: error()
end=threading.Event()

last=''
wave=mmap.mmap(-1,32,tagname='Local\\DandyWave'+str(os.getpid()))
waveproc=None
def show_wave(phase=0,level=0,elapsed=0):
    wave[:12]=struct.pack('=iff',phase,level,elapsed)
def prepare_wave():
    global waveproc
    if not options.flag('hide-wave') and (waveproc is None or waveproc.poll() is not None):
        waveproc=subprocess.Popen([str(home/'runtime'/'pythonw.exe'),str(home/'launch.py'),'--wave',str(os.getpid())],cwd=home)

limit=120
def status(i,label):
    icon.icon=colors[i]
    icon.title='Dandy Companion | '+label
def quit_app():
    if panel is not None and panel.poll() is None:
        hwnd=bind(U,'FindWindowW',P,c.c_wchar_p,c.c_wchar_p)(None,'Dandy Companion — Settings')
        if hwnd: bind(U,'PostMessageW',w.BOOL,P,w.UINT,w.WPARAM,w.LPARAM)(hwnd,16,0,0)
    end.set()
    icon.stop()
def copy_last():
    try:
        if last:
            copy(last)
            icon.notify('Last transcript copied.')
        else: icon.notify('No transcript in memory.')
    except Exception: error()
def clear():
    global last
    last=''
def help_msg():
    tell('Click a text field. Use the shortcut in Settings > Controls. Hold and release, or press once to start and again to stop in toggle mode. Esc cancels during capture.\n\nHand = ready    Red dot = recording    Amber dot = working\n\nAll sounds on that output are included. Results replace your clipboard. No Enter key is sent. Right-click the tray icon for options.')
item=pystray.MenuItem
icon=pystray.Icon('DandyCompanion',colors[2],'Dandy Companion | Loading',pystray.Menu(
    item('Settings...',picker,default=True),
    item('How to use',help_msg),
    item('Copy last transcript',copy_last),
    item('Forget last transcript',clear),
    item('Quit',quit_app)))
def hot_event():
    msg=w.MSG()
    return bool(U.PeekMessageW(c.byref(msg),None,0x312,0x312,1))
def record(rec,pair,toggle):
    global last
    target=foreground()
    keep=options.flag('history-on')
    overlay=not options.flag('hide-wave')
    if overlay:prepare_wave()
    level=0.
    paste=preferences.paste_enabled()
    start=time.monotonic()
    def guard():
        nonlocal target
        if foreground()!=target: target=None
    chunks=[]
    dropped=False
    def audio(data,n,stamp,flags):
        nonlocal dropped,level
        if flags & pa.paInputOverflow: dropped=True
        if data:
            chunks.append(data)
            if overlay:level=max(level,float(engine.np.max(engine.np.abs(engine.np.frombuffer(data,dtype='<f4')))))
        return (None,pa.paContinue)
    with pa.PyAudio() as audio_api:
        dev=devices.selected(audio_api,choice)
        channels=int(dev['maxInputChannels'])
        rate=int(dev['defaultSampleRate'])
        stream=devices.capture(audio_api,pa,dev,audio)
        try:
            status(1,'Recording | Esc cancels')
            while toggle or options.held(pair,down):
                if toggle and hot_event():break
                if overlay:
                    show_wave(1,level,time.monotonic()-start)
                    level*=.74
                guard()
                if end.is_set() or down(27): return
                if time.monotonic()-start>=limit:
                    icon.notify('Two-minute limit reached. Processing this clip.')
                    break
                time.sleep(.015)
        finally:
            stream.close()
    if end.is_set(): return
    elapsed=time.monotonic()-start
    show_wave()
    if not chunks:
        tell('No audio frames arrived from '+devices.label(dev)+'. Open Settings from the tray and run the test with a video playing.')
        return
    if dropped: icon.notify('Audio skipped. Check transcript before using it.')
    status(2,'Transcribing locally')
    if overlay:show_wave(2,0,elapsed)
    rules=options.rules()
    result=[]
    def run():
        try: result.append(engine.decode(rec,b''.join(chunks),channels,rate,rules))
        except Exception as e: result.append(e)
    task=threading.Thread(target=run,daemon=True)
    task.start()
    while task.is_alive():
        guard()
        if end.wait(.03): return
    show_wave()
    if isinstance(result[0],Exception): raise result[0]
    if not result[0]:
        tell('No speech recognized from '+devices.label(dev)+'. Try Test audio in Settings.')
        return
    last=result[0]
    if keep:
        try:options.remember('Desktop',last)
        except Exception:icon.notify('Could not save the transcript to history.')
    sequence=copy(last)
    for _ in range(40):
        guard()
        if not any(down(k) for k in [16,17,18,91,92,options.code(pair)[1]]): break
        time.sleep(.025)
    else: paste=False
    if end.is_set(): return
    if paste and preferences.paste_enabled() and target and target==foreground() and sequence==U.GetClipboardSequenceNumber():
        for vk,flags in [(17,0),(86,0),(86,2),(17,2)]:
            U.keybd_event(vk,0,flags,0)
    else: icon.notify('Automatic paste skipped. Use Copy last transcript if needed.')
def worker(tray):
    active=None
    slot=1
    def configure(pair):
        nonlocal active,slot
        if pair==active:return True
        mod,vk=options.code(pair)
        new=3-slot
        if not U.RegisterHotKey(None,new,0x4000|mod,vk):return False
        if active:U.UnregisterHotKey(None,slot)
        active,slot=pair,new
        return True
    def ready():
        status(0,'Ready | '+options.shortcut(active)) if active else status(2,'Choose a shortcut in Controls')
    try:
        tray.visible=True
        if '--settings' in sys.argv or not choice.exists(): picker()
        prepare_wave()
        os.chdir(model)
        rec=engine.load('.')
        requested=options.hotkey()
        if not configure(requested):
            if configure(options.default):
                options.setkey(active)
                tell('Saved shortcut unavailable. Using Ctrl + F9 instead.')
            else:
                picker()
                tell('Shortcut unavailable. Choose another in Controls.')
        ready()
        if active:tray.notify('Ready. '+options.shortcut(active)+' captures your selected playback device.')
        poll=0.
        while not end.wait(.015):
            if open_settings and wait_panel(open_settings,0)==0: picker()
            if time.monotonic()>=poll:
                pair=options.hotkey()
                if pair!=requested:
                    requested=pair
                    if not configure(pair):
                        if active:
                            options.setkey(active)
                            requested=active
                        tell('Shortcut unavailable. '+(('Still using '+options.shortcut(active)+'.') if active else 'Choose another shortcut.'))
                    else:tray.notify('Shortcut changed to '+options.shortcut(pair))
                    ready()
                poll=time.monotonic()+.30
            if hot_event() and active:
                toggle=options.flag('toggle-mode')
                if toggle or options.held(active,down):
                    try: record(rec,active,toggle)
                    except Exception:
                        show_wave()
                        error()
                    finally:show_wave()
                    if not end.is_set():ready()
                while hot_event():pass
    except Exception: error()
    finally:
        show_wave()
        if active:U.UnregisterHotKey(None,slot)
        if not end.is_set():tray.stop()
try: icon.run(setup=worker)
except Exception: error()
