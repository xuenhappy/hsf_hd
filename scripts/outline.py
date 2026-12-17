"""Read the three-volume editorial plan. Never write manuscript files."""
import re
from xml.etree import ElementTree as ET

FRONT = {
    'preface': ('为什么从有限介质重新追问智能', '合并底本序言与前言，说明形质构成论、目的交互主义与证据标准。'),
    'notation': ('符号与阅读说明', '区分物理、功能和观察三个层次的量度。'),
}

def anchor(n):
    return f'ch{n:02}' if isinstance(n, int) else 'app' + n


def field(text, key):
    return re.search(r'^\*\*' + key + r'\*\*　(.+)$', text, re.M)[1]


def targets(cell):
    ids = re.findall(r'#(ch\d+|app[A-F])\)', cell)
    if '至' in cell and len(ids) == 2 and all(i.startswith('ch') for i in ids):
        return [anchor(n) for n in range(int(ids[0][2:]), int(ids[1][2:])+1)]
    return ids


def parse(md, original):
    book = ET.Element('book', title=md.splitlines()[0][2:], goal=field(md,'全书问题'),
                      source='hsf_hd.tex.bak', outline='OUTLINE.md')
    front = ET.SubElement(book, 'frontmatter')
    for key, (title, goal) in FRONT.items():
        ET.SubElement(front, 'item', id=key, title=title, goal=goal,
                      file=f'frontmatter/{key}.tex')
    chapters = {}
    main, indexes = md.split('<a id="equations">')
    questions = re.findall(r'^\| [一二三] \|.*? \| (\d+) \| (\d+) \| (.*?) \|$', main, re.M)
    parts = []
    for block in re.split(r'(?=^#{2,4} )', main, flags=re.M):
        title = block.splitlines()[0].split('　',1)[-1]
        if block.startswith('## 第'):
            volume = ET.SubElement(book, 'volume', name=block.split('　')[0][3:],
                                   title=title, goal=block.splitlines()[2])
        elif block.startswith('## 附录'):
            group = ET.SubElement(book, 'appendices', title=title, goal=field(block,'编排目标'))
        elif block.startswith('### 第'):
            pid = f'part{len(parts)+1}'
            group = ET.SubElement(volume, 'part', id=pid, title=title,
                                  question=questions[len(parts)][2], scope=field(block,'本篇内容'),
                                  goal=field(block,'本篇目标'), transition=field(block,'与后文的衔接'))
            parts.append(group)
        elif block.startswith('#### '):
            match = re.match(r'#### (?:第(\d+)章|附录 ([A-F]))　', block)
            n = int(match[1]) if match[1] else match[2]
            key = anchor(n)
            path = f'chp/{n:02}.tex' if match[1] else f'appendices/{n}.tex'
            node = ET.SubElement(group, 'chapter', id=key, number=str(n), title=title,
                                 file=path, scope=field(block,'内容'), goal=field(block,'目标'))
            nav = re.search(r'^\[打开章文件\]\(([^)]+)\) · 建议前置 (.+?) · 底本', block, re.M)
            if not nav or nav[1] != path:
                raise ValueError(f'{key} 文件链接与目录不一致')
            deps = targets(nav[2])
            if not deps and nav[2] != '卷首':
                raise ValueError(f'{key} 未列明前置章')
            for dep in deps:
                if dep not in chapters:
                    raise ValueError(f'{key} 无效前置章节 {dep}')
                ET.SubElement(node, 'requires', ref=dep, kind='editorial')
            for i,(sid,name) in enumerate(re.findall(r'^- \*\*(.*?)\*\*　(.+)$',block,re.M),1):
                if sid != f'{n}.{i}':
                    raise ValueError(sid)
                ET.SubElement(node,'section',number=sid,title=name,id=f'{key}-s{i:02}')
            chapters[key] = node
    if (len(book.findall('volume')),len(parts),len(chapters),len(group.findall('chapter')),
        len(group.findall('.//section'))) != (3,10,66,6,28):
        raise ValueError('卷篇章或附录数量不符')
    for p,(nc,ns,_) in zip(parts,questions):
        if (len(p),len(p.findall('.//section'))) != (int(nc),int(ns)):
            raise ValueError(p.get('title'))
    index = ET.SubElement(book,'indexes')
    lines = original.splitlines()
    for line in indexes.splitlines():
        if not line.startswith('| '):
            continue
        cells = [s.strip() for s in line.strip('|').split('|')]
        code = cells[0].split()[0]
        if code.startswith('（'):
            entry = ET.SubElement(index,'equations',numbers=cells[0],test=cells[2])
            refs = targets(cells[1])
        elif code in ('TDE','CEFE','CYME','TCE'):
            entry = ET.SubElement(index,'comparison',name=cells[0],baseline=cells[1],test=cells[2])
            refs = [anchor(38+['TDE','CEFE','CYME','TCE'].index(code))]
        elif re.fullmatch(r'P\d+',code):
            entry = ET.SubElement(index,'prediction',id=code,hypothesis=cells[1],
                                  control=cells[2],revision=cells[3],status='待检验')
            refs = list(dict.fromkeys(targets(cells[0])+['ch54','appD']))
        elif re.fullmatch(r'O\d+',code):
            start = int(re.search(r'#L(\d+)',cells[1])[1])
            if not lines[start-1].startswith(r'\chapter{'):
                raise ValueError(f'{code} 底本行号 {start}')
            entry = ET.SubElement(index,'original',id=code,line=str(start),
                                  title=cells[1][1:].split('](')[0])
            refs = targets(cells[2])
        else:
            continue
        if not refs:
            raise ValueError(line)
        for i,key in enumerate(refs):
            ET.SubElement(entry,'target',ref=key)
            if entry.tag == 'original':
                ET.SubElement(chapters[key],'source',ref=code,line=str(start),
                              role='主讲' if i==0 else '补充')
    for kind,size in [('original',117),('prediction',10),('equations',14),('comparison',4)]:
        if len(index.findall(kind)) != size:
            raise ValueError(kind)
    return book


def structure(book):
    # Volume markers are unnumbered. Only parts and chapters advance counters.
    for item in book.find('frontmatter'):
        yield 'input', item.get('file')[:-4]
    for vol in book.findall('volume'):
        yield 'volume', vol.get('name')+'　'+vol.get('title')
        for part in vol:
            yield 'part', part.get('title')
            for chapter in part:
                yield 'include', chapter.get('file')[:-4]
    yield 'appendix', ''
    for chapter in book.find('appendices'):
        yield 'include', chapter.get('file')[:-4]
