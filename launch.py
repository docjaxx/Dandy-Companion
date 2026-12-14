import ctypes,runpy,traceback,sys,os
from pathlib import Path
if sys.stderr is None: sys.stderr=sys.stdout=open(os.devnull,'w')
try:
    runpy.run_path(str(Path(__file__).with_name('overlay.py' if '--wave' in sys.argv else 'settings.py' if '--panel' in sys.argv else 'pen.py')),run_name='__main__')
except Exception:
    ctypes.windll.user32.MessageBoxW(None,traceback.format_exc()[-1300:],'Dandy Companion | Launch error',0x10010)
