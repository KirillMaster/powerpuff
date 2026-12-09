import sys,os,json,re,random,shutil,subprocess,glob
sys.path.insert(0,'D:/Pet/powerpuff/scripts')
from common import *
import forge_run,forge_check
def arm_files(o,arm):
    """returns {relpath: bytes}"""
    if arm=='O':
        return {f:g_show(o['repo'],o['tip'],f) for f in o['acc'] if '/e2e/' not in f}
    r=json.load(open(f"{OUT}/runs/{arm}/t1.json"))
    wt=r['wt']
    names=g(wt,'diff','--name-only','--diff-filter=AM','HEAD~1','HEAD').split('\n')
    names=[n for n in names if n.startswith('frontend/') and not n.startswith('frontend/.forge') and '/e2e/' not in n and n!='powerpuff.yaml']
    return {n:open(f"{wt}/{n}",'rb').read() for n in names}
def g_show(repo,rev,f):
    return subprocess.run(['git','-C',repo,'show',f'{rev}:{f}'],capture_output=True).stdout
def put(wt,files):
    for f,b in files.items():
        p=f"{wt}/{f}"; os.makedirs(os.path.dirname(p),exist_ok=True); open(p,'wb').write(b)
def testfiles(files):
    return [f for f in files if re.search(r'\.(test|spec)\.(t|j)sx?$',f)]
def coverage(o,files):
    raw=open(o['spec'],encoding='utf-8').read()
    ids=set(forge_check.R_LINE.findall(raw))|set(forge_run.YAMLKIT_ID.findall(raw))
    text='\n'.join(b.decode('utf-8','replace') for f,b in files.items() if f in testfiles(files))
    named=[r for r in ids if re.search(rf"(?<![\w-]){re.escape(r)}(?![\w])",text)]
    return len(named),len(ids),sorted(set(ids)-set(named))
def wt_of(o,kind):
    p=f"{WT}/{tag(o)}-{kind}"
    if not os.path.exists(p):
        g(o['repo'],'worktree','add','--detach',p,o['tip'] if kind=='merged' else o['base'],check=True)
        junction(f"{p}/frontend/node_modules",f"{o['repo']}/frontend/node_modules")
    return p
def clean(wt,files):
    for f in files:
        try: os.remove(f"{wt}/{f}")
        except OSError: pass
    g(wt,'checkout','-q','--','.')
def validity_red(o,arm):
    files=arm_files(o,arm); tf=testfiles(files)
    m=wt_of(o,'merged'); b=wt_of(o,'base')
    put(m,files); v=jest(m,tf); v.pop('tests'); clean(m,files)
    put(b,files); r=jest(b,tf); r.pop('tests'); clean(b,files)
    cov=coverage(o,files)
    return dict(files=tf,valid_pass=v['passed'],valid_fail=v['failed'],valid_total=v['total'],valid_suitefail=v['suite_failed'],
                red_fail=r['failed']+r['suite_failed'],red_total=r['total'],cov_named=cov[0],cov_ids=cov[1],cov_missing=cov[2],loc=sum(b.decode('utf-8','replace').count('\n') for f,b in files.items() if f in tf))
if __name__=='__main__':
    us={tag(o):o for o in units()}
    o=us[sys.argv[1]]; arm=sys.argv[2]
    out=f"{OUT}/scores"; os.makedirs(out,exist_ok=True)
    r=validity_red(o,arm if arm=='O' else f"{tag(o)}-{arm}")
    json.dump(r,open(f"{out}/{tag(o)}-{arm}.vr.json",'w'),indent=1); print(arm,{k:v for k,v in r.items() if k!='files'})
