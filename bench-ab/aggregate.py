import json,os,glob,random,statistics as st
from common import *
us=units()
def lj(p):
    try: return json.load(open(p,encoding='utf-8'))
    except Exception: return None
def opus_cost(o):
    s=lj(f"{o['run_dir']}/forge/{o['unit']}/state.json") if 'run_dir' in o else None
    p=f"{o['spec'].rsplit('/',1)[0]}/state.json"; s=lj(p) or {}
    return sum(v for k,v in (s.get('cost',{}).get('by_stage') or {}).items() if k.startswith('plain-tests'))
rows={}
for o in us:
    t=tag(o); R={'cost_O':opus_cost(o)}
    mut=lj(f"{OUT}/scores/{t}.mut.json") or []
    arms=['O','S1','S2','O2']
    for a in arms:
        vr=lj(f"{OUT}/scores/{t}-{a}.vr.json")
        if not vr: continue
        m={}
        m['valid']=vr['valid_pass']/vr['valid_total'] if vr['valid_total'] else 0.0
        m['red']=1.0 if vr['red_fail']>0 else 0.0
        m['cov']=vr['cov_named']/vr['cov_ids'] if vr['cov_ids'] else 1.0
        m['ntests']=vr['valid_total']
        if a!='O':
            r=lj(f"{OUT}/runs/{t}-{a}/t1.json")
            if r: m['cost']=r['t1_cost']; m['wall']=r['wall']; m['driver_red']=r['red_on_base']
        R[a]=m
    ok=[x for x in mut if all(v!=-1 for v in x['k'].values())]
    kill=[x for x in ok if any(v==1 for v in x['k'].values())]
    for a in arms:
        if a in R and kill and all(a in x['k'] for x in kill): R[a]['mut']=sum(x['k'][a] for x in kill)/len(kill)
    R['nmut']=(len(ok),len(kill))
    rows[t]=R
def S(R,k):
    v=[R[a][k] for a in ('S1','S2') if a in R and k in R[a]]
    return sum(v)/len(v) if v else None
def boot(d,n=10000):
    rnd=random.Random(1); m=[]
    for _ in range(n): m.append(sum(rnd.choice(d) for _ in d)/len(d))
    m.sort(); return m[int(.025*n)],m[int(.975*n)]
out=['| unit | valid O | valid S | red O | red S | cov O | cov S | mut O | mut S | $ O | $ S | s S |','|'+'---|'*12]
f=lambda x:'-' if x is None else f"{x:.2f}"
D={k:[] for k in ('valid','red','cov','mut','cost')}; N={k:[] for k in ('valid','red','cov','mut')}
for t,R in rows.items():
    if 'O' not in R: continue
    o=R['O']; vals={k:S(R,k) for k in ('valid','red','cov','mut','cost','wall')}
    out.append(f"| {t} | {f(o['valid'])} | {f(vals['valid'])} | {f(o['red'])} | {f(vals['red'])} | {f(o['cov'])} | {f(vals['cov'])} | {f(o.get('mut'))} | {f(vals['mut'])} | {f(R['cost_O'])} | {f(vals['cost'])} | {f(vals['wall'])} |")
    for k in ('valid','red','cov','mut'):
        if vals[k] is not None and o.get(k) is not None:
            D[k].append(vals[k]-o[k])
        if 'O2' in R and o.get(k) is not None and R['O2'].get(k) is not None: N[k].append(R['O2'][k]-o[k])
    if vals['cost'] is not None: D['cost'].append(vals['cost']-R['cost_O'])
out+=['','| metric | n | mean delta S-O | 95% CI (bootstrap over units) | Opus-vs-Opus mean abs diff (n) | S1-vs-S2 mean abs diff |','|---|---|---|---|---|---|']
for k in D:
    d=D[k]
    if not d: continue
    lo,hi=boot(d)
    nz=N.get(k,[])
    ss=[abs(R['S1'][k]-R['S2'][k]) for R in rows.values() if 'S1' in R and 'S2' in R and k in R['S1'] and k in R['S2']]
    out.append(f"| {k} | {len(d)} | {sum(d)/len(d):+.3f} | [{lo:+.3f}, {hi:+.3f}] | {('%.3f (%d)'%(sum(map(abs,nz))/len(nz),len(nz))) if nz else '-'} | {('%.3f'%(sum(ss)/len(ss))) if ss else '-'} |")
open(f"{OUT}/results_table.md",'w',encoding='utf-8').write('\n'.join(out))
json.dump(rows,open(f"{OUT}/results.json",'w'),indent=1)
print('\n'.join(out))
