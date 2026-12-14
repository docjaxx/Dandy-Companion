"""Select only WASAPI loopbacks. Never silently fall back to a microphone."""
import json, re
def label(d):
    name=d['name']
    return name.decode('utf8','replace') if isinstance(name,bytes) else name
def eligible(api):
    return [d for d in api.get_loopback_device_info_generator()
            if d.get('isLoopbackDevice') and d['maxInputChannels']>0]
def rank(d):
    name=label(d).lower()
    return (0 if 'speakers' in name else 1,name)
def save(path,d):
    tmp=path.with_suffix('.tmp')
    tmp.write_text(json.dumps({'name':label(d),'index':d['index']}),encoding='utf8')
    tmp.replace(path)
def selected(api,path):
    if not path.is_file(): raise RuntimeError('Run Choose Audio.cmd first.')
    choice=json.loads(path.read_text(encoding='utf8'))
    matches=[d for d in eligible(api) if label(d)==choice['name']]
    if len(matches)==1: return matches[0]
    for d in matches:
        if d['index']==choice['index']: return d
    raise RuntimeError('Cannot identify '+choice['name']+'. Reconnect it or run Choose Audio.cmd.')
def capture(api,pa,d,callback):
    if not d.get('isLoopbackDevice'): raise ValueError('Loopback only')
    channels=int(d['maxInputChannels'])
    rate=int(d['defaultSampleRate'])
    return api.open(format=pa.paFloat32,channels=channels,rate=rate,input=True,
        input_device_index=d['index'],frames_per_buffer=1024,stream_callback=callback)
