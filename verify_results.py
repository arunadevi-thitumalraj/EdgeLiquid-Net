"""Read-only checks for the public aggregate release. Python standard library."""
import csv,statistics as stats,math
from pathlib import Path
from collections import defaultdict
base=Path(__file__).resolve().parent
def load(k):
 with (base/'reference'/(k+'.csv')).open(encoding='utf8') as f:return list(csv.DictReader(f))
def table(i):
 with (base/'tables'/f'table_{i:02}.csv').open(encoding='utf8') as f:return list(csv.reader(f))[1:]
def dataset(n):return n.replace('Wrist study','Exercise').replace('Wrist','Exercise')
def check(x,v,eps=.00501):
 assert abs(float(x)-v)<=eps,(x,v)
def seedcheck(x,rows,key='F1',scale=100):
 assert sorted(int(r['seed']) for r in rows)==[11,23,42,67,89]
 v=[float(r[key])*scale for r in rows if r[key]]
 if not v:assert x=='—';return
 mean,sd=x.split(' ± ')
 for a,b in zip([mean,sd],[stats.mean(v),stats.stdev(v)]):check(a,b,.00051 if scale==1 else .00501)
runs=load('runs');assert len(runs)==6480
g=defaultdict(dict)
for r in runs:
 assert r['calls']=='3200'
 g[r['problem'],r['method']][r['seed']]=float(r['IGDplus'])
assert len(g)==216 and all(len(x)==30 for x in g.values())
names={k[1] for k in g}-{'Edge-III original'}
rank=defaultdict(list)
for n in sorted({k[0] for k in g if '_' not in k[0]}):
 order=sorted(names,key=lambda k:stats.mean(g[n,k].values()))
 for i,k in enumerate(order,1):rank[k].append(i)
for k,r,*_ in table(2):check(r,stats.mean(rank[k.replace('4B','adaptive')]),.00051)
for k,w,r,*_ in table(3):
 k='Edge-III original' if k=='Original Edge-III' else k
 z=next(a for a in load('paired') if a['baseline']==k)
 check(r.rstrip('%'),float(z['reduction']))
for panel,*values in table(4):
 for name,x in zip(['liquid','correction','hybrid','probability'],values):
  z=next(r for r in load('branches') if r['variant']==name and r['dataset']==dataset(panel.split(' → ')[-1]) and r['panel']==('transfer' if '→' in panel else 'main'))
  check(x,100*float(z['F1']))
for i,tag,sets in [(5,'main',['WESAD','Exercise','QoL']),(6,'transfer',['Exercise','QoL'])]:
 rows=load(tag+'_seeds');assert len(rows)==len(sets)*65
 for k,*scores in table(i):
  for n,x in zip(sets,scores):seedcheck(x,[r for r in rows if r['dataset']==n and r['method']==k])
for panel,k,v,ci,p,e in table(7):
 mode,n=panel.split(' · ')
 r=next(x for x in load(('main' if mode=='Local' else 'transfer')+'_tests') if x['dataset']==dataset(n) and x['method']==k)
 check(v,100*float(r['diff']));assert math.isclose(float(p),float(r['holm']),rel_tol=.0006)
a=load('metrics')
def group(n,c,k):return [r for r in a if r['dataset']==dataset(n) and r['condition']==c and r['model']==k]
for k,*xs in table(8):
 for key,x in zip(['F1','accuracy','recall','specificity','coverage','AUROC','Brier'],xs):seedcheck(x,group('EEGMAT','Clean',k),key,1 if key in ('AUROC','Brier') else 100)
for c,*xs in table(9):
 for k,x in zip(['Fusion','EdgeLiquid-Net','WaveCNN'],xs):seedcheck(x,group('EEGMAT',c,k))
 seedcheck(xs[3],group('EEGMAT',c,'EdgeLiquid-Net'),'coverage')
for n,k,x,*_ in table(10):seedcheck(x,group(n,'Clean',k))
for n,c,x,*_ in table(11):seedcheck(x,group(n,c,'hybrid'))
for k,params,size,*xs in table(12):
 rows=[r for r in load('efficiency') if r['model']==dataset(k.replace('Local / ','local_'))]
 for key,x in zip(['mean','median','p95','cpu'],xs):seedcheck(x,rows,key,1)
print('PASS | 6480 benchmark runs, 325 model/seed panels, selected paired tests, ECG, robustness, ablations and timing.')
