"""Build a portable vector gallery from the chapter artwork and the collected edition's auxiliary files."""
import re, csv
from pathlib import Path
root=Path(__file__).resolve().parents[1]
questions=dict(s.split(' ',1) for s in (root/'figure/questions.txt').read_text().splitlines() if s)
source=list(csv.DictReader((root/'progress.csv').read_text(encoding='utf-8-sig').splitlines()))
pages=[r"""\input{frontmatter/preamble}
\geometry{paperwidth=194mm,paperheight=144mm,margin=12mm,top=10mm,bottom=10mm,noheadfoot}
\hypersetup{pdftitle={HSF-HD　图解七十一问}}
\pagestyle{empty}
\setlength{\parindent}{0pt}
\newsavebox{\onepicture}
\newcommand{\putplate}{%
\end{lrbox}
\begin{center}
\ifdim\dimexpr\ht\onepicture+\dp\onepicture\relax>69mm
\resizebox*{!}{69mm}{\usebox{\onepicture}}%
\else
\ifdim\wd\onepicture>166mm
\resizebox{166mm}{!}{\usebox{\onepicture}}%
\else
\usebox{\onepicture}%
\fi\fi
\end{center}}
\begin{document}
\sffamily
\color{ink}
\pagecolor{ink}
\null\vspace{3mm}\par
{\large\bfseries\color{aqua!45!white} HSF-HD \quad / \quad 智能的生成式动力学架构}\par
\vspace{8mm}
{\fontsize{30}{38}\selectfont\bfseries\color{white}图解七十一问}\par
\vspace{3mm}
{\large\color{white}有限约束下的状态网络演化动力学}\par
\vfill
\begin{tikzpicture}[x=.98mm,y=1mm]
\foreach \n in {0,...,15}{
\draw[white!22!aqua,opacity=.68,line width=.45pt]
 (0,{6+.88*\n}) .. controls (33,{55-1.7*\n}) and (63,{-14+1.45*\n}) .. (87,{12+.66*\n})
 .. controls (112,{39+.55*\n}) and (134,{-2+1.43*\n}) .. (168,{32+.5*\n});}
\draw[orange!60!white,line width=1.25pt] (0,10).. controls (33,42) and (63,-8).. (87,17) .. controls (112,35) and (134,11)..(168,36);
\foreach \x/\y in {0/10,87/17,168/36} \fill[orange!60!white] (\x,\y) circle (1.43);
\end{tikzpicture}\par
\vfill
{\color{white}\small XuEn \hfill 三卷十一篇与附录 \quad / \quad 页码对应合订插图版正文}\par
\clearpage\nopagecolor
"""]
out=[]
for i,(key,question) in enumerate(questions.items(),1):
 path=Path('chp' if key.isdigit() else 'appendices')/(key+'.tex')
 s=(root/path).read_text()
 fig,=[f for f in re.finditer(r'\\begin\{figure\}.*?\\end\{figure\}',s,re.S) if 'fig:plus'+key+'}' in f.group()]
 sec=s[:fig.start()].count(r'\section{')
 row,=[r for r in source if r['章文件']==str(path) and r['节号'].endswith('.'+str(sec))]
 label='fig:plus'+key
 aux=(root/'build'/path.with_suffix('.aux')).read_text()
 num,pg=re.search(r'\\newlabel\{'+label+r'\}\{\{([^}]+)\}\{(\d+)\}',aux).groups()
 f=fig.group()
 draw=re.search(r'\\begin\{tikzpicture\}.*?\\end\{tikzpicture\}',f,re.S).group()
 cap=f.split(r'\caption{',1)[1].split(r'\label')[0].strip()[:-1]
 title=row['章题'];labeltxt=('第 '+row['章']+' 章' if key.isdigit() else '附录 '+key)
 out.append([key,question,row['节号'],title,num,pg,label])
 pages.append(r"""\begingroup
\pdfbookmark[0]{"""+labeltxt+'　'+question+r"""}{plate"""+key+r"""}
{\small\bfseries\color{quiet}HSF-HD \quad / \quad """+labeltxt+r"""\quad """+title+r"""\hfill\textcolor{accent}{"""+str(i).zfill(2)+r"""\enspace / \enspace 71}}\par
\vspace{2mm}
{\LARGE\bfseries """+question+r"""}\par
\vfill
\begin{lrbox}{\onepicture}"""+draw+r"""\putplate
\vfill
{\color{aqua!70!ink}\hrule height .5pt}
\vspace{2mm}
{\small\bfseries 图 """+num+r"""\quad \textcolor{quiet}{第 """+row['节号']+r""" 节}\hfill\textcolor{accent}{合订版正文第 """+pg+r""" 页}}\par
\vspace{1mm}
{\small """+cap+r"""\par}
\clearpage
\endgroup
""")
assert len(out)==71
with (root/'figure/guide.csv').open('w',encoding='utf-8-sig') as f:
 w=csv.writer(f);w.writerow('章 导读问题 节号 章名 图号 合订版正文页码 图标签'.split());w.writerows(out)
(root/'gallery.tex').write_text(''.join(pages)+r'\end{document}'+'\n')
