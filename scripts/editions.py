"""Assemble the TeX entries. Does not generate any chapter prose."""
from outline import parse,ROOT
import re,sys
v,p,c,_=parse()
def head():return [r'\input{frontmatter/preamble}',r'\begin{document}']
def bottom():return [r'\lastcover',r'\end{document}']
def make_full():
 b=head()+[r'\frontmatter',r'\bookcover{三卷合订插图版}{物理有限性、网络演化与广义智能}{第一卷至第三卷}{第 1–65 章　·　附录 A–F}',r'\input{frontmatter/preface}',r'\input{frontmatter/notation}',r'\tableofcontents',r'\mainmatter',r'\input{frontmatter/collected}']
 for i,vol in v.items():
  b+=[r'\volumestart{'+vol['title']+'}{'+str(i)+'}']
  for part in vol['parts']:
   b+=[r'\part{'+p[part]['title'].split('　',1)[1]+'}']
   for n in p[part]['chapters']:b+=[r'\include{'+c[n]['file'][:-4]+'}']
 b+=[r'\appendixopening',r'\appendix',r'\titleformat{\chapter}[display]{\sffamily\bfseries\color{ink}}{\large\color{accent}附录\quad\thechapter}{7pt}{\huge}']
 for n in 'ABCDEF':b+=[r'\include{'+c[n]['file'][:-4]+'}']
 (ROOT/'hsf_hd.tex').write_text('\n'.join(b+bottom())+'\n',encoding='utf8')
def make_part(i):
 if not i:
  x={'chapters':list('ABCDEF')}
  b=head()+[r'\frontmatter',r'\bookcover{附录 A–F}{证明、复算与实验记录}{全书附录}{插图版}',r'\renewcommand{\reportline}{附录\quad 插图版}',r'\tableofcontents',r'\mainmatter',r'\appendix',r'\titleformat{\chapter}[display]{\sffamily\bfseries\color{ink}}{\large\color{accent}附录\quad\thechapter}{7pt}{\huge}']
 else:
  x=p[i];start=x['chapters'][0];end=x['chapters'][-1]
  vn=x['volume'];pt,title=x['title'].split('　',1)
  b=head()+[r'\frontmatter',r'\bookcover{'+v[vn]['title'].split('　')[0]+r'\quad / \quad '+pt+'}{'+title+'}{第 '+str(start)+'–'+str(end)+' 章}{插图版}',r'\renewcommand{\reportline}{'+pt+r'\quad 插图版}']
  if i==1:b+=[r'\input{frontmatter/preface}',r'\input{frontmatter/notation}']
  if i==v[vn]['parts'][0]:b+=[r'\volumestart{'+v[vn]['title']+'}{'+str(vn)+'}']
  b+=[r'\tableofcontents',r'\mainmatter',r'\setcounter{chapter}{%d}'%(start-1),r'\setcounter{part}{%d}'%(i-1)]
  if i in (4,7,8):b+=[r'\partleaf{'+str(i)+'}{'+pt+'}{'+title+'}']
 # Resolve external numbers from a combined run or a previously built part.
 labels={}
 for n,z in c.items():
  if n in x['chapters']:continue
  labels[z['id']]=str(n)
  for y in z['sections']:labels[y['label']]=y['sid']
  aux=ROOT/'build'/(z['file'][:-4]+'.aux')
  if not aux.exists() or aux.stat().st_mtime < (ROOT/z['file']).stat().st_mtime:
   other=ROOT/'build'/('part%02d.aux'%z['part'] if z['part'] else 'appendices.aux')
   if other.exists():aux=other
  if aux.is_file():
   for lab,val in re.findall(r'^\\newlabel\{([^}]+)\}\{\{([^}]*)\}',aux.read_text(),re.M):labels[lab]=val
 actual=set()
 for n in x['chapters']:
  path=ROOT/c[n]['file']
  if path.exists():actual.update(re.findall(r'\\(?:eqref|ref)\{([^}]+)\}',path.read_text()))
 b+=[r'\makeatletter']
 for k in sorted(set(labels)&actual):b+=[r'\expandafter\def\csname r@'+k+r'\endcsname{{'+labels[k]+r'}{}{}{}{}}']
 b+=[r'\makeatother']+[r'\input{'+c[n]['file'][:-4]+'}' for n in x['chapters']]
 (ROOT/('part%02d.tex'%i if i else 'appendices.tex')).write_text('\n'.join(b+bottom())+'\n',encoding='utf8')
if __name__=='__main__':
 make_full()
 for i in range(12):make_part(i)
