"""Compare every gallery plate to the numbered figure and its destination in the combined book."""
from pathlib import Path
import fitz, csv, re
base=Path(__file__).resolve().parents[1]
guide=list(csv.DictReader(open(base/'figure/guide.csv',encoding='utf-8-sig')))
d=fitz.open(base/'build/gallery.pdf')
h=fitz.open(base/'build/hsf_hd.pdf')
shift=next(k for level,n,k in h.get_toc() if n.startswith('第一卷'))-1
assert len(d)==72 and len(d.get_toc())==len(guide)==71
log=(base/'build/gallery.log').read_text(errors='replace')
assert not re.search(r'Overfull|Missing character|undefined|multiply defined|LaTeX Error|Rerun to get',log)
for i,r in enumerate(guide,1):
 t=''.join(d[i].get_text().split())
 num=r['图号'];pg=int(r['合订版正文页码']);n=pg+shift
 assert '图'+num in t and r['导读问题'] in t and ('正文第%d页'%pg) in t and d.get_toc()[i-1][2]==i+1,(i,num)
 assert re.search(r'(?:^|\n)图\s*'+re.escape(num)+r'(?!\d)',h[n-1].get_text()),(num,n)
 assert len(d[i].get_drawings())>3 and '??' not in t
 print('图册第 %d 页　图 %s　正文第 %d 页　PDF 第 %d 页　%s'%(i+1,num,pg,n,r['导读问题']))
print('已核对全部 71 幅图册选图的图题、书签和合订版页码。')
