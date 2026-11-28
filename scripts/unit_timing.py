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
    s=json.load(open(os.path.join(r,'summary.json'),encoding='utf-8'))
    us=s['units'];wall.append((os.path.basename(r),s.get('elapsed_min'),len(us),round(sum(u.get('minutes') or 0 for u in us)),s['cost'].get('total_usd')))
print('logs',n)
for k,v in sorted(tot.items(),key=lambda x:-x[1])[:14]: print(f'{v/60/n:6.1f} min/unit  {v/sum(tot.values())*100:4.0f}%  {k}')
for w in wall: print(w)
