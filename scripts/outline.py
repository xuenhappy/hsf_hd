"""Read the editorial tables without editing TeX manuscript files."""
import re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def parse():
 md=(ROOT/'outline.md').read_text(encoding='utf-8')
 plan,index=md.split('<a id="equations">')
 parts={};vols={};chapters={}
 for h,t,content in re.findall(r'^<a id="(vol\d+|part\d+|ch\d+|appendices|app[A-F])"></a>\s*#+ (.*?)\n(.*?)(?=^<a id=|\Z)',plan,re.M|re.S):
  info=dict(re.findall(r'^\*\*(.*?)\*\*　(.+)$',content,re.M))
  if h.startswith('vol'):
   vol=int(h[3:]);vols[vol]=dict(title=t,info=info,parts=[])
  elif h.startswith('part'):
   part=int(h[4:]);parts[part]=dict(title=t,info=info,volume=vol,chapters=[]);vols[vol]['parts'].append(part)
  elif h=='appendices':vol=part=0
  else:
   key=int(h[2:]) if h.startswith('ch') else h[3:]
   path='chp/%02d.tex'%key if part else 'appendices/%s.tex'%key
   if part:parts[part]['chapters'].append(key)
   sec=[]
   for line in content.splitlines():
    if not re.match(r'^\| (?:\d+|[A-F])\.\d+ ',line):continue
    sid,title,scope,method,goal=[x.strip() for x in line.strip('|').split('|')]
    assert sid==str(key)+'.'+str(len(sec)+1)
    sec.append(dict(sid=sid,title=title,scope=scope,method=method,goal=goal,label=h+'-s%02d'%(len(sec)+1)))
   chapters[key]=dict(id=h,title=t.split('　',1)[1],volume=vol,part=part,file=path,info=info,sections=sec,source=[],deps=[])
 assert list(chapters)==list(range(1,66))+list('ABCDEF')
 assert [sum(len(chapters[i]['sections'])for i in p['chapters'])for p in parts.values()]==[23,34,29,34,37,44,28,34,26,42,33]
 assert sum(len(c['sections'])for c in chapters.values())==394
 byid={c['id']:c for c in chapters.values()}
 bk=(ROOT/'hsf_hd.tex.bak').read_text(encoding='utf-8').splitlines()
 for n,start,cell in re.findall(r'^\| (O\d{3}) \| .*?#L(\d+)\) \| (.*?) \|$',index,re.M):
  assert bk[int(start)-1].startswith('\\chapter{')
  refs=re.findall(r'\(#(ch\d+|app[A-F])\)',cell)
  if '至' in cell and len(refs)==2 and all(x.startswith('ch') for x in refs):refs=['ch%02d'%k for k in range(int(refs[0][2:]),int(refs[1][2:])+1)]
  for j,ref in enumerate(refs):byid[ref]['source'].append((n,start,'补充' if j else '主讲'))
 guide=(ROOT/'HSF_HD重构指导文件.md').read_text(encoding='utf-8')
 for label,dep in re.findall(r'^\| \[.*?\]\(outline.md#(ch\d+|app[A-F])\) · \d+ 节 \| (.*?) \|',guide,re.M):
  if dep!='卷首':byid[label]['deps']=['ch%02d'%int(k) if k.isdigit() else 'app'+k for k in dep.split('、')]
 return vols,parts,chapters,index
if __name__=='__main__':
 v,p,c,_=parse()
 print(len(v),len(p),len(c),sum(len(x['deps']) for x in c.values()))
