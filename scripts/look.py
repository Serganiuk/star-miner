import json,sys;sys.path.insert(0,'scripts')
import update as u
def walk(o,p=''):
    if isinstance(o,dict):
        for k,v in o.items(): yield from walk(v,p+'.'+k)
    elif isinstance(o,list):
        for i,v in enumerate(o): yield from walk(v,f'{p}[{i}]')
    else: yield p,o
for s in('argo-raft','argo-moth','drak-ironclad','misc-starlancer-max'):
    try:
        d=u.get(f'https://api.star-citizen.wiki/api/vehicles/{s}') if hasattr(u,'get') else u.fetch(f'https://api.star-citizen.wiki/api/vehicles/{s}')
        d=d.get('data',d);print('SHIP',s,d.get('version'),d.get('name'))
        for p,v in walk(d):
            if any(w in p.lower() for w in('cargo','scu')) or 'cargogrid' in str(v).lower(): print('F',p,str(v)[:160])
    except Exception as e: print('ERR',s,repr(e))
for v in u.uex('vehicles',u.fetch):
    if v.get('name') in('RAFT','MOTH','Ironclad','Starlancer MAX') or 'RAFT' in (v.get('name') or ''): print('UEX',json.dumps({k:x for k,x in v.items() if k in('name','scu','container_sizes','game_version','date_modified')}))
