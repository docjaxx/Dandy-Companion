import os,sys
from Setup import home
if sys.platform=='win32':
    root=home/'runtime/Lib/site-packages'
    dlls=[os.add_dll_directory(str(root/k)) for k in ('PySide6','shiboken6','av.libs','sherpa_onnx/lib')]
    os.environ['QT_QPA_PLATFORM_PLUGIN_PATH']=str(root/'PySide6/plugins/platforms')
