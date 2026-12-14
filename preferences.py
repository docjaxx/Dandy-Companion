"""Opt-in Windows sign-in launch. No writes on import or on status checks."""
import winreg,subprocess
from Setup import home
KEY=r'Software\Microsoft\Windows\CurrentVersion\Run'
NAME='Dandy Companion'
COMMAND=subprocess.list2cmdline([str(home/'runtime'/'pythonw.exe'),str(home/'launch.py')])
def enabled():
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER,KEY) as k:
            return winreg.QueryValueEx(k,NAME)[0]==COMMAND
    except OSError: return False

def toggle():
    if registered():
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER,KEY,0,winreg.KEY_SET_VALUE) as k:
            winreg.DeleteValue(k,NAME)
    else:
        if len(COMMAND)>259: raise ValueError('Move Dandy Companion to a shorter folder path first.')
        with winreg.CreateKeyEx(winreg.HKEY_CURRENT_USER,KEY,0,winreg.KEY_SET_VALUE) as k:
            winreg.SetValueEx(k,NAME,0,winreg.REG_SZ,COMMAND)

def paste_enabled():
    from Setup import base
    return not (base/'clipboard-only').exists()
def set_paste(value):
    from Setup import base
    flag=base/'clipboard-only'
    if value: flag.unlink(missing_ok=True)
    else: flag.touch()
def registered():
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER,KEY) as k:
            return bool(winreg.QueryValueEx(k,NAME)[0])
    except OSError: return False
