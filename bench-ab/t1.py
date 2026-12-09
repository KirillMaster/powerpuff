import sys,os,json,subprocess,time,shutil
from common import *
from mkwt import mk
def run_t1(o,arm,k):
    name=f"{tag(o)}-{arm}{k}"
    p=f"{WT}/{name}"
    if not os.path.exists(p):
        g(o['repo'],'worktree','add','--detach',p,o['base'],check=True)
        junction(f"{p}/frontend/node_modules",f"{o['repo']}/frontend/node_modules")
        open(p+'/powerpuff.yaml','w').write(PROFILE)
        g(p,'add','powerpuff.yaml'); g(p,'-c','user.name=bench','-c','user.email=b@b','commit','-qm','bench profile')
    d=f"{OUT}/runs/{name}"; os.makedirs(d,exist_ok=True)
    spec=f"{d}/spec.md"; shutil.copy(o['spec'],spec)
    cmd=[sys.executable,ROOT+'/bench_t1.py',spec,'--repo',p,'--engine','plain','--model','opus','--max-usd','3','--assume-defaults','--max-fix-rounds','0']
    if arm=='S': cmd+=['--model-tests','sonnet']
    t=time.time()
    r=subprocess.run(cmd,capture_output=True,text=True,encoding='utf-8',errors='replace')
    wall=round(time.time()-t,1)
    open(d+'/driver.log','w',encoding='utf-8').write(r.stdout[-6000:]+'\n---\n'+r.stderr[-3000:])
    try: st=json.load(open(p+'/.forge/state.json',encoding='utf-8'))
    except Exception: st={}
    cost=st.get('cost',{}); bs=cost.get('by_stage',{})
    t1=sum(v for k2,v in bs.items() if k2.startswith('plain-tests'))
    acc=[l.strip() for l in open(p+'/.forge/acceptance-files.txt',encoding='utf-8') if l.strip()] if os.path.exists(p+'/.forge/acceptance-files.txt') else []
    res=dict(name=name,unit=tag(o),arm=arm,k=k,wt=p,wall=wall,t1_cost=round(t1,4),by_stage=bs,acc=acc,status=st.get('status'),red_on_base=st.get('red_on_base'),stage=st.get('stage'),rc=r.returncode,tail=r.stdout[-300:])
    json.dump(res,open(d+'/t1.json','w'),indent=1)
    return res
if __name__=='__main__':
    us={tag(o):o for o in units()}
    res=run_t1(us[sys.argv[1]],sys.argv[2],int(sys.argv[3]))
    print(json.dumps({k:v for k,v in res.items() if k!='by_stage'}))
