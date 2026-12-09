import json,os,subprocess,sys,shutil
ROOT='D:/Pet/powerpuff/bench-ab'
WT=ROOT+'/wt'
OUT=ROOT+'/2026-11-28-tests-model-ab'
PICK=[('2026-11-24-019-designers',u) for u in 'F1a F1b F2 F3b F4 F5a F6 F7'.split()]+[('2026-11-24-018-quiz-home-copy',u) for u in 'U3 U5b U7'.split()]+[('2026-11-25-pp',u) for u in 'F1 F3 AU3'.split()]
PROFILE="""approved: true
stack: ts
setup: 'node -v'
gates:
  iteration: [fe-typecheck]
  unit: [fe-tests]
commands:
  fe-typecheck: 'cd frontend && npx tsc --noEmit'
  fe-tests: 'cd frontend && npx jest --ci --maxWorkers=2 --passWithNoTests --testPathIgnorePatterns=e2e/'
test_gates: [fe-tests]
protected: [powerpuff.yaml, "frontend/jest.config.*", "frontend/jest.setup.*", "frontend/tsconfig*.json"]
"""
def g(repo,*a,check=False):
    r=subprocess.run(['git','-C',repo,*a],capture_output=True,text=True,encoding='utf-8',errors='replace')
    if check and r.returncode: raise RuntimeError(r.stderr)
    return r.stdout.strip()
def units():
    inv=json.load(open(ROOT+'/inventory.json'))
    out=[]
    for run,u in PICK:
        for o in inv:
            if o['run']==run and o['unit']==u: out.append(o)
    return out
def tag(o): return o['run'][:10].replace('-','')+'-'+o['unit']
def junction(link,target):
    if not os.path.exists(link):
        B=chr(92); subprocess.run(['cmd','/c','mklink','/J',link.replace('/',B),target.replace('/',B)],capture_output=True)
import time
def jest(wt,files,timeout=600):
    out=f"{wt}/.jest-out.json"
    if os.path.exists(out): os.remove(out)
    t=time.time()
    cmd=['npx','jest','--ci','--maxWorkers=2','--json','--outputFile='+out,'--runTestsByPath']+[f[9:] if f.startswith('frontend/') else f for f in files if '/e2e/' not in f]
    r=subprocess.run(' '.join(cmd),shell=True,cwd=wt+'/frontend',capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=timeout)
    res={'secs':round(time.time()-t,1),'rc':r.returncode,'passed':0,'failed':0,'total':0,'suite_failed':0,'tests':{}}
    try:
        j=json.load(open(out,encoding='utf-8'))
    except Exception:
        res['crash']=(r.stderr or r.stdout)[-400:]; res['suite_failed']=1; return res
    for s in j['testResults']:
        if s['status']=='failed' and not s['assertionResults']: res['suite_failed']+=1
        for a in s['assertionResults']:
            res['tests'][s['name'].split('frontend')[-1]+'::'+a['fullName']]=a['status']
    st=list(res['tests'].values())
    res['passed']=st.count('passed'); res['failed']=st.count('failed'); res['total']=len(st)
    return res
