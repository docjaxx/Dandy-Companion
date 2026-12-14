import re
def fix(text, rules):
    for line in rules.splitlines():
        if line.startswith('#') or '=>' not in line: continue
        a,b = [s.strip() for s in line.split('=>',1)]
        if a and b:
            text = re.sub(r'(?<!\w)'+r'\s+'.join(map(re.escape,a.split()))+r'(?!\w)',lambda m:b,text,flags=re.I)
    return text
