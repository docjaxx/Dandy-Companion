from pathlib import Path
import sys, os, hashlib, tarfile, shutil, urllib.request, subprocess, tempfile
from contextlib import closing
home=Path(__file__).resolve().parent
os.chdir(home)
local=Path(os.environ['LOCALAPPDATA'])
base=local/'DandyCompanion'
choice=base/'output.json'
model=base/'ParakeetV3'
url='https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/sherpa-onnx-nemo-parakeet-tdt-0.6b-v3-int8.tar.bz2'
digest='a2bc508667e1016024d4a335627c1f3d866a0b9e70a2279fed299b18e756e3d1'
files=['encoder.int8.onnx','decoder.int8.onnx','joiner.int8.onnx','tokens.txt']
legacy=local/'PlaybackPen'/'ParakeetV3'
if not all((model/f).is_file() for f in files) and all((legacy/f).is_file() for f in files):
    model=legacy
def setup():
    base.mkdir(parents=True,exist_ok=True)
    if all((model/f).is_file() for f in files): return
    print('Dandy Companion   |   Local desktop dictation\n\nFirst run downloads Parakeet V3 from GitHub (466 MiB).')
    print('Allow 1.5 GB free for download and extraction. Your audio stays on this PC.')
    print('NVIDIA Parakeet V3, CC BY 4.0, quantized by sherpa-onnx. See Readme.txt.')
    input('Press Enter to continue or close to cancel. ')
    with tempfile.TemporaryDirectory(dir=base) as temp:
        tmp=Path(temp)
        a=home/url.rsplit('/',1)[1]
        if not a.exists():
            a=tmp/'model.bz2'
            with urllib.request.urlopen(url,timeout=90) as src,a.open('wb') as dst:
                while block:=src.read(1024*512):
                    dst.write(block)
                    print(f'\rDownloading  {dst.tell()/1048576:.1f} / 466 MiB',end='',flush=True)
        print('\nChecking SHA-256...')
        with a.open('rb') as src:
            if hashlib.file_digest(src,'sha256').hexdigest()!=digest:
                raise ValueError('Model checksum mismatch. No model installed.')
        print('Unpacking the speech engine. This may take several minutes.')
        with tarfile.open(a,'r|bz2') as tar:
            for item in tar:
                name=Path(item.name).name
                if name in files and item.isfile():
                    print(name,flush=True)
                    with tar.extractfile(item) as src,(tmp/name).open('wb') as dst:
                        shutil.copyfileobj(src,dst,1024*1024)
        if not all((tmp/f).is_file() for f in files): raise ValueError('Incomplete model')
        model.mkdir(exist_ok=True)
        for f in files: os.replace(tmp/f,model/f)
if __name__=='__main__':
    setup()
    subprocess.Popen([str(home/'runtime'/'pythonw.exe'),str(home/'launch.py'),'--settings'],creationflags=subprocess.CREATE_NO_WINDOW)
