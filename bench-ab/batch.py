import sys,json,os,threading,queue,time,traceback
from common import *
from t1 import run_t1
us={tag(o):o for o in units()}
OP6=['20261124-F3b','20261124-F1a','20261124-F4','20261124-U7','20261125-F3','20261124-F6']
jobs=[(t,'S',1) for t in us if t!='20261124-F3b']+[(t,'S',2) for t in us]+[(t,'O',2) for t in OP6]
q=queue.Queue(); [q.put(j) for j in jobs]
spent=[0.0]; lock=threading.Lock()
def total():
    s=0
    for f in os.popen(f'dir /b /s "{OUT.replace("/",chr(92))}\runs\t1.json" 2>nul').read().split():
        pass
    return s
def worker():
    while True:
        try: t,a,k=q.get_nowait()
        except queue.Empty: return
        n=f"{t}-{a}{k}"
        if os.path.exists(f"{OUT}/runs/{n}/t1.json"): continue
        with lock:
            if spent[0]>45: print('BUDGET STOP',flush=True); return
        try:
            r=run_t1(us[t],a,k)
            with lock: spent[0]+=r['t1_cost']
            print(n,r['t1_cost'],r['wall'],r['red_on_base'],r['stage'],f"spent={spent[0]:.2f}",flush=True)
        except Exception: traceback.print_exc()
ths=[threading.Thread(target=worker) for _ in range(2)]
[t.start() for t in ths]; [t.join() for t in ths]
print('BATCH DONE',flush=True)
