"""Lists every dialog check on FULL_CEREMORPH, the MINDFLAYER tag and the END_General_State_*MindFlayer flags.

Usage: python scan_mindflayer.py <unpacked Mods folder with .lsj dialogs> <names.tsv> <out.tsv>
names.tsv is "uuid<TAB>name" lines, made with StoryDump names.
"""
import json,sys,os,re,collections
if len(sys.argv) != 4:
    print(__doc__); sys.exit(1)
root,names,out=sys.argv[1],sys.argv[2],sys.argv[3]
nm={}
for line in open(names,encoding='utf-8-sig'):
    p=line.rstrip('\n').split('\t')
    if len(p)>=2: nm[p[0].lower()]=p[1]
want={u for u,n in nm.items() if n in ('FULL_CEREMORPH','MINDFLAYER') or re.match(r'END_General_State_\w*MindFlayer',n)}
def v(x): return x.get('value') if isinstance(x,dict) else x
rows=[]
for dp,_,fs in os.walk(root):
    for f in fs:
        if not f.endswith('.lsj'): continue
        p=os.path.join(dp,f)
        try: d=json.load(open(p,encoding='utf-8-sig'))
        except Exception: continue
        try: nodes=d['save']['regions']['dialog']['nodes'][0]['node']
        except Exception: continue
        hits=collections.Counter()
        for n in nodes:
            for key in ('checkflags',):
                for g in (n.get(key) or [{}])[0].get('flaggroup',[]):
                    for fl in g.get('flag',[]):
                        u=v(fl['UUID']).lower()
                        if u in want:
                            pv=v(fl.get('paramval',{'value':None}))
                            who='party' if pv is None else f'speaker{pv}'
                            hits[(nm[u],str(v(fl['value'])),who)]+=1
        rel=os.path.relpath(p,root).replace('\\','/')
        for (fn,val,who),c in hits.items(): rows.append((rel,fn,val,who,c))
with open(out,'w',encoding='utf-8') as o:
    o.write('dialog\tflag_or_tag\tvalue\tchecked_on\tnodes\n')
    for r in sorted(rows): o.write('\t'.join(map(str,r))+'\n')
print(len(rows),'rows', len({r[0] for r in rows}),'dialogs')
