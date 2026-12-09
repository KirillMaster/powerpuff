import json,glob,os,subprocess,sys
def g(repo,*a):
    r=subprocess.run(['git','-C',repo,*a],capture_output=True,text=True)
    return r.stdout.strip()
out=[]
for sj in glob.glob('D:/Pet/*/.powerpuff/runs/*/state.json')+glob.glob('D:/Pet/trador_git/trador/.powerpuff/runs/*/state.json')+glob.glob('D:/work/repos/*/.powerpuff/runs/*/state.json'):
    if 'ppar-' in sj: continue
    sj=sj.replace(chr(92),'/')
    repo=sj.split('/.powerpuff')[0]
    run=os.path.dirname(sj)
    try: st=json.load(open(sj,encoding='utf-8'))
    except Exception: continue
    base=st.get('base')
    for u,d in st.get('units',{}).items():
        if d.get('status')!='merged': continue
        fd=f"{run}/forge/{u}"
        af=f"{fd}/acceptance-files.txt"
        if not os.path.exists(af): continue
        br=d.get('branch'); tip=g(repo,'rev-parse','--verify','-q',br) if br else ''
        if not tip: continue
        mc=g(repo,'log',base,'--ancestry-path','--merges','--format=%H',f'{tip}..{base}').split('\n')[-1] if base else ''
        if not mc: continue
        p=g(repo,'rev-list','--parents','-n1',mc).split()
        files=[l.strip() for l in open(af,encoding='utf-8') if l.strip()]
        cf=g(repo,'diff','--name-only',p[1],tip).split('\n')
        out.append(dict(repo=repo,run=os.path.basename(run),unit=u,base=p[1],tip=tip,merge=mc,cost=(d.get('cost') or {}).get('total_usd'),secs=d.get('seconds'),spec=f"{fd}/spec.md",req=os.path.exists(f"{fd}/requirements.md"),acc=files,changed=len(cf),nloc=g(repo,'diff','--shortstat',p[1],tip),finished=d.get('finished') or ''))
json.dump(out,open('D:/Pet/powerpuff/bench-ab/inventory.json','w'),indent=1)
for o in out: print(o['repo'].split('/')[-1],o['run'][:30],o['unit'],o['finished'][:10],o['cost'],len(o['acc']),o['acc'][:2],o['nloc'])
