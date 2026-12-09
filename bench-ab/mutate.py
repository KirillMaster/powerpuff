import sys,os,json,re,random
from common import *
from score import *
OPS=[(r'===','!=='),(r'!==','==='),(r'&&','||'),(r'\|\|','&&'),(r'(?<=\s)>=(?=\s)','<'),(r'(?<=\s)<=(?=\s)','>'),(r'(?<=[\w\)\]])\s>\s','<='),(r'(?<=[\w\)\]])\s<\s','>='),(r'\btrue\b','false'),(r'\bfalse\b','true'),(r'\bif \(!','if ('),(r'\.length > 0','.length === 0'),(r'\breturn (?!null|undefined)[^;]{1,60};','return undefined;')]
OPS.append((r'''(?<![\w])(['"])[^'"\n${}\\]{3,}\1''', '"__mut__"'))
def is_src(f): return re.search(r'\.(ts|tsx)$',f) and not re.search(r'(__tests__|\.test\.|\.spec\.|/e2e/|test-utils|\.d\.ts)',f)
def added_lines(o):
    d=g(o['repo'],'diff','-U0',o['base'],o['tip'],'--','*.ts','*.tsx')
    cur=None; res={}
    for l in d.split('\n'):
        if l.startswith('+++ b/'): cur=l[6:]
        elif l.startswith('@@') and cur:
            m=re.search(r'\+(\d+)(?:,(\d+))?',l); s=int(m.group(1)); n=int(m.group(2) or 1)
            if is_src(cur) and cur.startswith('frontend/'): res.setdefault(cur,set()).update(range(s,s+n))
    return res
def candidates(o):
    m=wt_of(o,'merged'); c=[]
    for f,lines in added_lines(o).items():
        try: src=open(f"{m}/{f}",encoding='utf-8').read().split('\n')
        except OSError: continue
        for ln in sorted(lines):
            if ln>len(src): continue
            t=src[ln-1]; s=t.strip()
            if ' from ' in t or s.startswith(('//','*','/*','import ','} from ','} from ','export type','type ','interface ')) or ' from ' in t or 'testid' in t.lower() and False or 'className' in t and '&&' not in t and '||' not in t: continue
            for pat,rep in OPS:
                for mt in re.finditer(pat,t):
                    c.append((f,ln,mt.start(),mt.end(),rep))
    return c
def pick(o,n=24):
    c=candidates(o); rnd=random.Random(tag(o))
    rnd.shuffle(c)
    seen={};out=[]
    for x in c:  # at most 3 per file/line group first for spread
        k=(x[0],x[1])
        if seen.get(k,0)>=1: continue
        seen[k]=1; out.append(x)
    out=out[:n]
    return sorted(out)
def run_mut(o,arms):
    m=wt_of(o,'merged'); muts=pick(o)
    afs={a:arm_files(o,a if a=='O' else f"{tag(o)}-{a}") for a in arms}
    base={}
    for a in arms:
        put(m,afs[a]); b=jest(m,testfiles(afs[a])); base[a]={k for k,v in b['tests'].items() if v=='passed'}
        clean(m,list(afs[a]))
    res=[]
    for (f,ln,s,e,rep) in muts:
        p=f"{m}/{f}"; orig=open(p,'rb').read(); src=orig.decode('utf-8').split('\n')
        line=src[ln-1]; src[ln-1]=line[:s]+rep+line[e:]
        open(p,'wb').write('\n'.join(src).encode('utf-8'))
        row=dict(file=f,line=ln,op=f"{line[s:e].strip()}->{rep.strip()}",k={})
        try:
            for a in arms:
                put(m,afs[a]); r=jest(m,testfiles(afs[a]))
                msg=r.get('crash','')
                row['k'][a]=1 if any(r['tests'].get(k)!='passed' for k in base[a]) else 0
                if r['suite_failed'] and r['total']==0: row['k'][a]=-1 if base[a] else 0  # crashed: maybe syntax invalid
        finally:
            open(p,'wb').write(orig)
        res.append(row)
        clean(m,[x for a in arms for x in afs[a]])
    return res
if __name__=='__main__':
    us={tag(o):o for o in units()}; o=us[sys.argv[1]]; arms=sys.argv[2:]
    r=run_mut(o,arms)
    os.makedirs(f"{OUT}/scores",exist_ok=True)
    json.dump(r,open(f"{OUT}/scores/{tag(o)}.mut.json",'w'),indent=1)
    print(tag(o),len(r),{a:sum(1 for x in r if x['k'][a]==1) for a in arms})
