import sys,os,json,threading,queue,traceback
from common import *
from score import validity_red
from mutate import run_mut
us=units(); q=queue.Queue(); [q.put(o) for o in us]
OP6=['20261124-F3b','20261124-F1a','20261124-F4','20261124-U7','20261125-F3','20261124-F6']
def work():
    while True:
        try: o=q.get_nowait()
        except queue.Empty: return
        t=tag(o); arms=['O','S1','S2']+(['O2'] if t in OP6 else [])
        try:
            os.makedirs(OUT+'/scores',exist_ok=True)
            for a in arms:
                p=f"{OUT}/scores/{t}-{a}.vr.json"
                if os.path.exists(p): continue
                r=validity_red(o,a if a=='O' else f"{t}-{a}"); json.dump(r,open(p,'w'),indent=1)
            mp=f"{OUT}/scores/{t}.mut.json"
            if not os.path.exists(mp):
                r=run_mut(o,arms); json.dump(r,open(mp,'w'),indent=1)
            print('done',t,flush=True)
        except Exception: traceback.print_exc(); sys.stdout.flush()
ths=[threading.Thread(target=work) for _ in range(2)]
[x.start() for x in ths]; [x.join() for x in ths]
print('SCORE DONE',flush=True)
