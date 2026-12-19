"""Optional post-build audit. Requires PyMuPDF, not used to build the book."""
from pathlib import Path
import fitz,sys,csv,re,hashlib
from outline import ROOT,parse
def check(folder):
    v,p,c,_=parse()
    rows=list(csv.DictReader((ROOT/'progress.csv').read_text(encoding='utf-8-sig').splitlines()))
    result=[]
    for i in range(13):
        name='appendices' if i==12 else 'part%02d'%i if i else 'hsf_hd'
        pdf=folder/(name+'.pdf')
        log=(folder/(name+'.log')).read_text(errors='replace')
        d=fitz.open(pdf)
        z=[a for a in rows if int(a['篇'] or 12)==i] if i else rows
        fig=sum(int(a['章图数']) for a in z if a['节号'].endswith('.1'))
        toc=d.get_toc()
        heads=[r for r in toc if re.match(r'^(?:[0-9]+|[A-F])\.\d+\s',r[1])]
        assert [r[1].split()[0] for r in heads]==[r['节号'] for r in z],name
        print(name,len(d),'pages',len(toc),'bookmarks',len(heads),'section nodes')
        assert len(toc)==(36 if i==12 else len(z)+len(p[i]['chapters'])+{1:3,4:1,9:1}.get(i,0) if i else 482)
        bad=[r for r in toc if r[2]<1 or r[2]>len(d)]
        assert not bad,bad[:2]
        bad=[];links=0;captions=set()
        for page in d:
            t=page.get_text()
            captions.update(re.findall(r'(?:^|\n)图\s*([A-F0-9]+\.\d+)\s',t))
            if not t.strip() or '??' in t or abs(page.rect.width-595.28)>1 or abs(page.rect.height-841.89)>1:bad.append(page.number+1)
            for link in page.get_links():
                links+=1
                if link.get('kind')==1 and not 0<=link.get('page',-1)<len(d):bad.append(page.number+1)
        assert not bad,(name,bad[:10])
        figures={a['章']:int(a['章图数']) for a in z}
        expected={f'{ch}.{j}' for ch,n in figures.items() for j in range(1,n+1)}
        assert all(n>=2 for n in figures.values()) and captions==expected,(name,expected-captions,captions-expected)
        warnings=[s for s in log.splitlines()if re.search(r'Overfull|Missing character|undefined|multiply defined|LaTeX Error|Rerun to get',s)]
        if warnings:raise ValueError((name,warnings[:10]))
        print('  图题数',len(captions),'源码图数',fig,'links',links)
        result.append([name,len(d),len(toc),links,fig,len(captions),len(warnings),hashlib.sha256(pdf.read_bytes()).hexdigest()])
    with (ROOT/'pdf_checks.csv').open('w',encoding='utf-8-sig') as f:
        w=csv.writer(f);w.writerow('入口 页数 书签数 链接数 源码图数 检出图题数 排版异常数 PDF_SHA256'.split());w.writerows(result)
if __name__=='__main__':check(Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'build')
