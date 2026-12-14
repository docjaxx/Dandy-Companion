from Setup import home,base
from pathlib import Path
import json, sqlite3, time, re, os
from contextlib import closing,contextmanager
base.mkdir(parents=True,exist_ok=True)
hotfile=base/'shortcut.json'
terms=base/'Terms.txt'
history=base/'history.sqlite3'
mods={'Ctrl':2,'Alt':1,'Shift':4,'Ctrl + Shift':6,'Ctrl + Alt':3,'Alt + Shift':5,'Ctrl + Alt + Shift':7}
keys={f'F{i}':111+i for i in range(1,12)}
keys.update({chr(i):i for i in [*range(65,91),*range(48,58)]})
keys['Space']=32
default=('Ctrl','F9')
def code(pair):
    mod,k=pair
    if (mod,k) in [('Ctrl','V'),('Alt','F4'),('Ctrl','Space'),('Alt','Space')]:raise ValueError('Protected shortcut')
    return mods[mod],keys[k]
def held(pair,isdown):
    m,v=code(pair)
    return isdown(v) and all(isdown(vk) for mask,vk in [(1,18),(2,17),(4,16)] if m&mask)
def hotkey():
    try:
        pair=tuple(json.loads(hotfile.read_text()))
        code(pair)
        return pair
    except Exception:return default
def write(path,text):
    tmp=path.with_suffix('.'+str(os.getpid())+'.tmp')
    tmp.write_text(text,encoding='utf8')
    tmp.replace(path)
def setkey(pair):
    code(pair)
    write(hotfile,json.dumps(pair))
def shortcut(pair):return ' + '.join(pair)
def flag(key):return (base/key).is_file()
def setting(key,on):
    if on:(base/key).touch()
    else:(base/key).unlink(missing_ok=True)
def rules():
    return (terms if terms.exists() else home/'Terms.txt').read_text(encoding='utf-8-sig')
def pairs(text):
    result=[]
    for line in text.splitlines():
        if line.strip() and not line.lstrip().startswith('#'):
            a,sep,b=line.partition('=>')
            if not sep or not a.strip() or not b.strip():
                raise ValueError('Each entry needs an original phrase and a replacement.')
            result.append((a.strip(),b.strip()))
    return result
def save_pairs(items):
    seen=set()
    lines=[]
    for a,b in items:
        a,b=a.strip(),b.strip()
        if not (a or b):continue
        if not a or not b or '=>' in a or a.startswith('#') or '\n' in a+b:
            raise ValueError('Fill in both columns on each row. Use one phrase per cell.')
        key=' '.join(a.lower().split())
        if key in seen:raise ValueError('Repeated phrase: '+a)
        seen.add(key)
        lines.append(a+' => '+b)
    write(terms,'\n'.join(lines)+'\n')
@contextmanager
def database():
    with closing(sqlite3.connect(history,timeout=3)) as db:
        db.execute('PRAGMA secure_delete=ON')
        with db:
            db.execute('CREATE TABLE IF NOT EXISTS entries(id INTEGER PRIMARY KEY AUTOINCREMENT, stamp REAL, source TEXT, body TEXT)')
            yield db
def remember(source,text):
    if flag('history-on') and text:
        with database() as db:
            db.execute('INSERT INTO entries(stamp,source,body) VALUES (?,?,?)',(time.time(),source,text))
            db.execute('DELETE FROM entries WHERE id NOT IN (SELECT id FROM entries ORDER BY id DESC LIMIT 25)')
def entries():
    if not history.exists():return []
    with database() as db:return db.execute('SELECT id,stamp,source,body FROM entries ORDER BY id DESC').fetchall()
def remove(index=None):
    if not history.exists():return
    with database() as db:
        if index is None:db.execute('DELETE FROM entries')
        else:db.execute('DELETE FROM entries WHERE id=?',(index,))
