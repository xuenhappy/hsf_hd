"""Structural audit and manuscript-derived reports. Never writes manuscript text."""
import argparse,csv,hashlib,sys,re,io
import xml.etree.ElementTree as ET
from collections import Counter
from outline import ROOT,parse
from prose import audit,SECTION_MIN,PARAGRAPH_MIN
def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def put(parent,tag,**attrs):
    return ET.SubElement(parent,tag,{k:str(v)for k,v in attrs.items()})
def meta(node,q):
    for k,v in q['info'].items():put(node,'description',type=k).text=v
def targets(s):
    r=re.findall(r'\(#(ch\d+|app[A-F])\)',s)
    if '至' in s and len(r)==2 and all(x.startswith('ch') for x in r):
        r=['ch%02d'%k for k in range(int(r[0][2:]),int(r[-1][2:])+1)]
    return r
def buildindex(xml,idx,ids):
    f=put(xml,'index')
    nums=[];pred=[];rows=0
    for s,t in re.findall(r'^\| (N\d+[^|]*|（\d+）[^|]*) \| (.*?) \|',idx,re.M):
        rows+=1
        refs=targets(t);assert refs and set(refs)<=ids
        for block in s.strip().split('、'):
            ns=list(map(int,re.findall(r'\d+',block)))
            for i in range(ns[0],ns[-1]+1):
                name=('N' if block.startswith('N')else '')+str(i)
                nums.append(name)
                put(f,'formula',number=name,targets=' '.join(refs))
    assert rows==25 and sorted(nums)==sorted([str(i) for i in range(1,44)]+['N'+str(i) for i in range(1,20)])
    for n,row in re.findall(r'^\| P(\d+)　(.*)$',idx,re.M):
        pred.append(int(n));refs=targets(row.split('|')[0])
        assert refs and set(refs)<=ids
        put(f,'prediction',number='P'+n,targets=' '.join(dict.fromkeys(refs+['ch59','appD']))).text=row
    assert pred==list(range(1,11)),pred
    for n,e in enumerate(('TDE','CEFE','CYME','TCE'),43):
        put(f,'equation',name=e,targets='ch%d ch47'%n)
def main():
    opt=argparse.ArgumentParser(description='目录、依赖、字数、插图及标题检查。严格模式另查所选范围的量化要求。')
    sel=opt.add_mutually_exclusive_group()
    sel.add_argument('--part',type=int,choices=range(1,12))
    sel.add_argument('--chapter',type=lambda s:s.upper().lstrip('0'))
    opt.add_argument('--write',action='store_true',help='写出全书 CSV/XML')
    opt.add_argument('--strict',action='store_true',help='选区内的标题预留和字数不足均视为未通过')
    a=opt.parse_args()
    vs,ps,cs,idx=parse()
    assert len(vs)==3 and len(ps)==11
    if a.chapter and a.chapter not in map(str,cs):opt.error('章号 1 至 65 或附录字母 A 至 F')
    selected=lambda n:a.chapter==str(n)if a.chapter else (a.part is None or cs[n]['part']==a.part)
    h=digest(ROOT/'hsf_hd.tex.bak')
    assert h=='9caa19c1a1c37b78a86cafed17fd9ede85ffd9ef8dc2fb082fdf6ae4a2d1abc5',h
    files=[c['file'][:-4] for c in cs.values()]
    top=(ROOT/'hsf_hd.tex').read_text()
    assert re.findall(r'\\include\{([^}]+)\}',top)==files and top.count('\\appendix\n')==1
    assert top.count('\\hsfpart{')+top.count('\\part{')==11
    assert {r for q in cs.values()for r,_,_ in q['source']}=={'O%03d'%n for n in range(1,118)}
    assert audit(r'\subsection*{题目}甲\(中文\)乙'+'\n% 注\n\n'+r'\begin{diagram}{图注}图片\end{diagram}丙')==(3,1,2)
    xml=ET.Element('manuscript',{'original':h,'outline':digest(ROOT/'outline.md'),'guide':digest(ROOT/'HSF_HD重构指导文件.md'),'manualReview':'pending'})
    err=[];fail=[];labels=[];refs=[];seen=set()
    for name in ('preface','notation','volume1','volume2','volume3'):
        path=ROOT/'frontmatter'/(name+'.tex')
        m,l,b=audit(path.read_text())
        put(xml,'frontmatter',path=path.relative_to(ROOT),han=m,shortest=l,paragraphs=b,sha256=digest(path))
        if l<PARAGRAPH_MIN:err.append(name+' 导读短段')
    parts={};rows=[];total=passed=chars=short=0
    for i,v in vs.items():
        vn=put(xml,'volume',number=i,title=v['title']);meta(vn,v)
        for j in v['parts']:
            pn=parts[j]=put(vn,'part',number=j,title=ps[j]['title']);meta(pn,ps[j])
    parts[0]=put(xml,'appendices')
    for n,q in cs.items():
        path=ROOT/q['file'];who=q['id'];active=selected(n)
        assert set(q['deps'])<=seen,(who,q['deps'])
        seen.add(who)
        if not path.exists():
            err.append('缺文件 '+str(path));continue
        text=path.read_text()
        s=re.sub(r'(?<!\\)%[^\n]*','',text)
        labels+=re.findall(r'\\label\{([^{}]+)\}',s)
        refs+=re.findall(r'\\(?:eqref|ref)\*?\{([^{}]+)\}',s)
        hp=re.split(r'\\section\{([^}]+)\}',s)
        if hp[1::2]!=[u['title'] for u in q['sections']]:err.append(who+' 节标题/顺序');continue
        if not hp[0].strip().startswith('\\chapter{'+q['title']+'}') or not re.search(r'^\\chapter\{[^}]+\}\s*\\label\{'+who+r'\}',hp[0].strip()):err.append(who+' 章名/标签')
        fign=len(re.findall(r'\\begin\{(?:diagram|figure\*?)\}',s))
        intro=audit(hp[0]);stamp=digest(path)
        if active and ('章首语' not in hp[0] or intro[0]==0 or fign<2):err.append(who+' 章首语缺失或插图少于两幅')
        if active and (intro[1]<300 or fign<2):fail.append(who+' 章首语不足或插图少于两幅')
        data=[audit(z) for z in hp[2::2]];ct=sum(x[0] for x in data)
        node=put(parts[q['part']],'chapter',id=who,title=q['title'],file=q['file'],sha256=stamp,intro= intro[0],figures=fign,sectionHan=ct,manualReview='pending')
        meta(node,q)
        for d in q['deps']:put(node,'requires',id=d)
        for o,line,role in q['source']:put(node,'source',id=o,line=line,role=role)
        for u,z,(han,low,num) in zip(q['sections'],hp[2::2],data):
            tag=u['label']
            if not z.lstrip().startswith('\\label{'+tag+'}'):err.append(tag+' 节标签')
            subs=re.split(r'\\subsection\*\{[^}]+\}',z)[1:];count=len(subs)
            if active and (count<2 or min(audit(w)[0] for w in subs)==0):err.append(tag+' 空小节或不足两小节')
            ok=han>=SECTION_MIN and low>=PARAGRAPH_MIN and count>=2
            status=('节量化达标' if ok else '正文待扩充')
            if active:
                total+=1;passed+=int(ok);chars+=han;short+=max(0,3500-han)
                if not ok:fail.append('%s 字%d 最短段%d 小节%d'%(u['sid'],han,low,count))
            rows.append([q['volume']or'附录',q['part']or'',n,q['title'],u['sid'],u['title'],tag,q['file'],han,num,low,count,status,ct,intro[0],fign,stamp,'待人工审查'])
            put(node,'section',**u,han=han,paragraphs=num,shortest=low,subsections=count,status=status)
    buildindex(xml,idx,seen)
    err+=['重复 '+k for k,v in Counter(labels).items() if v>1]+['未定义 '+k for k in sorted(set(refs)-set(labels))]
    if err:
        print('结构未通过',len(err));print('\n'.join(err[:50]));return 1
    assert len(rows)==394
    out=io.StringIO()
    wr=csv.writer(out,lineterminator='\n')
    wr.writerow('卷 篇 章 章题 节号 节题 节标签 章文件 节正文汉字 自然段 最短段 实质小节数 节状态 章各节汉字合计 章首汉字 章图数 章SHA256 人工签审'.split())
    wr.writerows(rows)
    ET.indent(xml)
    files={'progress.csv':out.getvalue().encode('utf-8-sig'),'dependencies.xml':ET.tostring(xml,encoding='utf-8',xml_declaration=True)+b'\n'}
    for name,buf in files.items():
        if a.write:(ROOT/name).write_bytes(buf)
        elif not (ROOT/name).is_file() or (ROOT/name).read_bytes()!=buf:err.append(name+' 已过期，运行 make progress')
    print('结构 3卷 11篇 65章 6附录 394节；式号62组，预测10项，原章117项。')
    print('选区 %d 节，量化达标 %d 节，节正文 %d 汉字，逐节尚缺 %d 汉字。人工签审另计。'%(total,passed,chars,short))
    if a.strict and fail:print('严格检查未通过：\n'+'\n'.join(fail))
    if err:print('\n'.join(err))
    return int(bool(err or (a.strict and fail)))
if __name__=='__main__':sys.exit(main())
