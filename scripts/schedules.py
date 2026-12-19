"""Check the event schedules in Chapter 59 and Appendix D. No model outputs."""
from collections import Counter
from pathlib import Path
from itertools import combinations
import json,re
def check(ok,why):
    if not ok:raise ValueError(why)
def stats(E,n):
    check(sorted(x for edge in E for x in edge)==list(range(1,n+1)),'endpoints')
    check(all(b<d for b,d in E),'order')
    load=[sum(b<=k<d for b,d in E)for k in range(n+1)]
    A=sum(d-b for b,d in E)
    P=sum(max(0,min(c,d)-max(a,b))for (a,c),(b,d) in combinations(E,2))
    check(A==sum(load),'A')
    check(P==sum(w*(w-1)//2 for w in load),'P')
    return [A,P,max(load)]
def block(L,H):return [(1,16)]+[(b+1,d+1)for b,d in L]+[(b+16,d+16)for b,d in H]
s=(Path(__file__).resolve().parents[1]/'chp/59.tex').read_text()
s=s[:s.index(r'\label{eq:ch59-schedules}')].split(r'\begin{aligned}')[-1]
data={key:[(1,14)]+[(int(i),int(j))for i,j in re.findall(r'\((\d+),(\d+)\)',line)] for key,line in re.findall(r'^\s*([LH]_\d)&(.*)$',s,re.M)}
check(len(data)==4,'schedules')
records={}
for n in (14,30):
    d=data if n==14 else {a+'_'+i:block(data[a+'_'+i],data[b+'_'+i]) for a,b in ('LH','HL')for i in '12'}
    check(Counter(d['L_1']+d['L_2'])==Counter(d['H_1']+d['H_2']),'position matching')
    for k,E in d.items():
        result=stats(E,n)
        high=int(k.startswith('H'))
        check(result==([31,28+4*high,4+high] if n==14 else [77,91,5+high]),k)
        records[str(n)+'/'+k]=result
print(json.dumps(records,ensure_ascii=False,indent=2))
