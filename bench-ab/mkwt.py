import sys,os
from common import *
def mk(o,name,commit):
    p=f"{WT}/{name}"
    if os.path.exists(p): return p
    g(o['repo'],'worktree','add','--detach',p,commit,check=True)
    junction(f"{p}/frontend/node_modules",f"{o['repo']}/frontend/node_modules")
    return p
if __name__=='__main__':
    for o in units():
        t=tag(o)
        p=mk(o,t+'-merged',o['tip'])
        print(t,p)
