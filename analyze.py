"""Python 3.10+; use --refresh to download the inputs."""
import csv, html, re, sys, os, subprocess
from pathlib import Path
from collections import defaultdict
os.chdir(Path(__file__).resolve().parent)
def save(name, cols, rows):
    with open(name,'w',encoding='utf8',newline='') as f:
        w=csv.writer(f)
        w.writerow(cols.split())
        w.writerows(rows)

def fetch():
    rows=[]
    for c in ['FRA','DEU','ITA']:
        for y in range(2019,2025):
            url=f'https://wits.worldbank.org/trade/comtrade/en/country/{c}/year/{y}/tradeflow/Imports/partner/ALL/product/854211'
            page=subprocess.check_output(['curl','-fsSL','--max-time','45','--retry','2',url]).decode()
            for tr in re.findall(r'<tr\b[^>]*>(.*?)</tr>',page,re.S|re.I):
                t=[html.unescape(re.sub('<[^>]+>','',a)).strip() for a in re.findall(r'<td\b[^>]*>(.*?)</td>',tr,re.S|re.I)]
                if len(t)>=7 and t[1:3]==['Import','854211'] and t[4]==str(y):
                    rows.append((c,y,t[5],t[6].replace(',',''),url))
    return rows

Path("data").mkdir(exist_ok=True)
fresh='--refresh' in sys.argv
if fresh:
    data=fetch()
elif not Path('data/imports.csv').exists():
    sys.exit('Run python analyze.py --refresh first.')
else:
    with open('data/imports.csv',encoding='utf8') as f:
        data=list(csv.reader(f))[1:]
groups=defaultdict(dict)
for c,y,p,v,url in data:
    g=groups[c,int(y)]
    if not p or p in g or not 0 <= float(v) < float('inf'): raise ValueError((c,y,p))
    g[p]=float(v)
if set(groups)!={(c,y) for c in ('FRA','DEU','ITA') for y in range(2019,2025)}: raise ValueError('Incomplete panel')
out=[]
for (c,y),g in sorted(groups.items()):
    world=g.pop('World')
    ranked=sorted(g,key=g.get,reverse=True)
    total=sum(g.values())
    if world<=0 or len(g)<4 or abs(total-world)>(len(g)+1)*.005+1e-8:
        raise ValueError((c,y,total,world))
    named=[k for k in ranked if k not in ("Other Asia, nes","Unspecified")]
    for case,partners,den in [('world',ranked,world),('filtered',named,sum(g[k] for k in named)),('normalized',ranked,total),('omit_leader',ranked[1:],total-g[ranked[0]])]:
        s=[100*g[p]/den for p in partners]
        out.append([c,y,case,len(partners),world,round(total/world*100,5),*partners[:3],round(s[0],4),round(sum(s[:3]),4),round(sum(x*x for x in s),4)])
        if case=='world': print(c,y,*out[-1][5:])
if fresh: save('data/imports.csv','country year partner thousand_usd source',data)
save('metrics.csv','country year case n world_thousand_usd coverage_pct first second third cr1_pct cr3_pct hhi',out)
# Compare adjacent years within each reporter, using unrounded shares.
changes=[]
for mode in ['world','normalized','filtered','omit_leader']:
    last={}
    for c,y,m,n,world,*rest in out:
        if m!=mode: continue
        vals=groups[c,y].copy()
        if m=='filtered':
            for key in ('Other Asia, nes','Unspecified'): vals.pop(key,None)
        if m=='omit_leader': vals.pop(max(vals,key=vals.get))
        den=world if m=='world' else sum(vals.values())
        shares=sorted([100*v/den for v in vals.values()],reverse=True)
        now=(shares[0],sum(shares[:3]),sum(v*v for v in shares))
        if c in last:
            diff=[a-b for a,b in zip(now,last[c])]
            changes.append([c,y,m,*[round(d,5) for d in diff],int(min(diff)<0<max(diff))])
        last[c]=now
    print(mode,sum(r[-1] for r in changes if r[2]==mode),'of 15')
save('changes.csv','country end_year case delta_cr1_pp delta_cr3_pp delta_hhi mixed_signs',changes)

svg=['<svg xmlns="http://www.w3.org/2000/svg" width="840" height="420" viewBox="0 0 840 420"><rect width="840" height="420" fill="#fafafa"/><g font-family="Arial,sans-serif" fill="#152f45"><text x="34" y="40" font-size="24" font-weight="bold">Digital integrated circuit imports by partner</text><text x="34" y="68">Herfindahl–Hirschman Index (HHI) · Higher values indicate greater concentration</text>']
def ypos(v): return 350-(v-900)*.44
for v in range(900,1500,100):
    y=ypos(v)
    svg.append(f'<path d="M92 {y}H657" stroke="#d7dce0"/><text x="35" y="{y+5}">{v}</text>')
for i in range(6): svg.append(f'<text x="{75+i*112}" y="376">{2019+i}</text>')
for c,name,color,dy in [('FRA','France','#1265b5',0),('ITA','Italy','#a24e0b',-5),('DEU','Germany','#007568',8)]:
    series=[r[-1] for r in out if r[0]==c and r[2]=='world']
    pts=' '.join(f'{92+112*i},{ypos(v)}' for i,v in enumerate(series))
    svg.append(f'<polyline points="{pts}" stroke="{color}" stroke-width="3" fill="none"/>')
    for i,v in enumerate(series): svg.append(f'<circle cx="{92+112*i}" cy="{ypos(v)}" r="4" fill="{color}"/>')
    svg.append(f'<text x="668" y="{ypos(v)+dy+5}" fill="{color}" font-weight="bold">{name}  {v:,.0f}</text>')
svg.append('<text x="34" y="405" font-size="13">Source: World Bank WITS / UN Comtrade, H0 854211. All reported partner categories included.</text></g></svg>')
Path('trend.svg').write_text(''.join(svg),encoding='utf8')

