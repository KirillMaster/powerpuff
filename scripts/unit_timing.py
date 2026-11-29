import re,sys,glob,os,json
from datetime import datetime
runs=sys.argv[1:]
tot={};n=0;wall=[]
for r in runs:
    for f in glob.glob(os.path.join(r,'U*.log')):
        ev=[]
        for line in open(f,encoding='utf-8',errors='replace'):
            m=re.match(r'(\d\d:\d\d:\d\d) (.*)',line)
            if m: ev.append((datetime.strptime(m[1],'%H:%M:%S'),m[2][:60]))
        if len(ev)<3: continue
        n+=1
        prev=ev[0][0]; label='pre-tests(base check)'
        for t,msg in ev[1:]:
            d=(t-prev).total_seconds()
            if d<0: d+=86400
            tot[label]=tot.get(label,0)+d
            prev=t
            if 'session start' in msg: label=msg.split(':')[0]+' session'
            elif 'session end' in msg: label='after '+msg.split(':')[0]+' (gates)'
            elif msg.startswith('tests: red'): label='red->build start'
            elif msg.startswith('check:'): label='after check'
            else: label='misc:'+msg[:25]
    idle=0.0;since={}
    ev_path=os.path.join(r,'devpool-events.jsonl')
    if os.path.exists(ev_path):
        for line in open(ev_path,encoding='utf-8'):
            try: e=json.loads(line)
            except ValueError: continue
            t=datetime.fromisoformat(e['at'])
            if e.get('kind')=='waiting': since.setdefault(e.get('job'),t)
            elif e.get('kind')=='placed' and e.get('job') in since: idle+=(t-since.pop(e['job'])).total_seconds()
    sp=os.path.join(r,'summary.json')
    if os.path.exists(sp):
        s=json.load(open(sp,encoding='utf-8'))
        us=s['units'];el=s.get('elapsed_min');busy=sum(u.get('minutes') or 0 for u in us);usd=s['cost'].get('total_usd')
    else:
        s=json.load(open(os.path.join(r,'state.json'),encoding='utf-8'))
        us=[v for v in s['units'].values() if v.get('finished')]
        el=round(s.get('elapsed_s',0)/60,1);busy=sum(v.get('seconds',0) for v in us)/60
        usd=round(sum((v.get('cost') or {}).get('total_usd',0) for v in us),2)
    wall.append((os.path.basename(r),el,len(us),round(busy),usd,round(idle/60)))
print('logs',n)
for k,v in sorted(tot.items(),key=lambda x:-x[1])[:14]: print(f'{v/60/n:6.1f} min/unit  {v/sum(tot.values())*100:4.0f}%  {k}')
for name,el,cnt,busy,usd,idle in wall:
    par=busy/el if el else 0;par2=busy/(el-idle) if el and el>idle else 0
    print(f'{name}: elapsed {el} min, units {cnt}, {busy/max(cnt,1):.1f} min/unit, parallelism {par:.2f} '
          f'(without {idle} min host wait {par2:.2f}), ${usd}')
