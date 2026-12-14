"""Offline tests for selection, opt-in preference and six-second test path."""
import sys,os,tempfile,types,unittest
from pathlib import Path
from unittest.mock import patch
from contextlib import nullcontext
import devices
class Tests(unittest.TestCase):
    def test_select(self):
        with tempfile.TemporaryDirectory() as td:
            path=Path(td)/'test.json'
            d={'index':12,'name':'Speakers (USB Output) [Loopback]','isLoopbackDevice':True,'maxInputChannels':2,'defaultSampleRate':48000}
            mic=dict(d,index=1,isLoopbackDevice=False)
            monitor=dict(d,index=2,name="Display [Loopback]")
            api=types.SimpleNamespace(get_loopback_device_info_generator=lambda:[monitor,mic,d],open=lambda **kw:kw)
            self.assertEqual(sorted(devices.eligible(api),key=devices.rank),[d,monitor])
            devices.save(path,d)
            d['index']=9
            self.assertIs(devices.selected(api,path),d)
            config=devices.capture(api,types.SimpleNamespace(paFloat32=1),d,None)
            self.assertEqual((config['input_device_index'],config['rate'],config['channels']),(9,48000,2))
            with self.assertRaises(ValueError): devices.capture(api,None,mic,None)
            api.get_loopback_device_info_generator=lambda:[monitor,mic]
            with self.assertRaises(RuntimeError): devices.selected(api,path)
    def test_startup(self):
        data={}
        fake=types.SimpleNamespace(HKEY_CURRENT_USER=1,KEY_SET_VALUE=2,REG_SZ=3,
          OpenKey=lambda *a:nullcontext(1),CreateKeyEx=lambda *a:nullcontext(1),
          QueryValueEx=lambda k,n:(data.get(n,''),3),
          SetValueEx=lambda k,n,r,t,v:data.update({n:v}),DeleteValue=lambda k,n:data.pop(n))
        with patch.dict(sys.modules,{'winreg':fake,'Setup':types.SimpleNamespace(home=Path('folder with spaces'))}):
            import preferences as p
            self.assertFalse(p.enabled())
            self.assertFalse(data)
            p.toggle()
            self.assertTrue(p.enabled())
            self.assertIn('launch.py',data[p.NAME])
            p.toggle()
            self.assertFalse(data)
if __name__=='__main__': unittest.main()
