"""Read the three-volume editorial plan. Never write manuscript files."""
import re
from xml.etree import ElementTree as ET

FRONT = {
    'preface': ('为什么从有限介质重新追问智能', '合并底本序言与前言，说明形质构成论、目的交互主义与证据标准。'),
    'notation': ('符号与阅读说明', '区分物理、功能和观察三个层次的量度。'),
}

# Editorial prerequisites, separate from the source migration and reading order.
PREREQUISITES = {
    1: (), 2: (1,), 3: (2,), 4: (2,3),
    5: (1,4), 6: (4,5), 7: (5,6), 8: (6,7), 9: (4,8), 10: (2,5,9),
    11: (3,6), 12: (5,11), 13: (11,), 14: (8,12), 15: (10,11,13),
    16: (12,15), 17: (3,12,16), 18: (16,17), 19: (4,9,18),
    20: (6,11,19), 21: (16,20),
    22: (2,10,18), 23: (11,22), 24: (8,22,23), 25: (11,24),
    26: (14,25), 27: (16,26), 28: (23,25,27),
    29: (1,23,28), 30: (12,29), 31: (22,30), 32: (2,21,31),
    33: (20,30,32), 34: (27,33), 35: (18,32,34), 36: (10,19,29,34),
    37: (12,14,30), 38: (8,37), 39: (9,14,37), 40: (8,30,37),
    41: (33,34,37), 42: (38,39,40,41),
    43: (10,29,36,42), 44: (21,43), 45: (31,32,43), 46: (24,25,43),
    47: (26,28,46), 48: (10,43), 49: (17,19,48), 50: (33,49),
    51: (19,27,48), 52: (18,49,50), 53: (23,28,51), 54: (49,50,51,52,53),
    55: (14,17,26,27), 56: (48,55), 57: (23,53,55), 58: (27,53,56),
    59: (21,46,47,58), 60: (35,36,42,43,54,57,59),
    'A': (5,8,9,11), 'B': (4,11,13,15,42), 'C': (13,14,17,27,29),
    'D': (48,54), 'E': (55,56,58), 'F': (43,60),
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
                      source='hsf_hd.tex.bak', outline='new_outline.md')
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
            for dep in PREREQUISITES[n]:
                if anchor(dep) not in chapters:
                    raise ValueError(f'{key} 无效前置章节 {dep}')
                ET.SubElement(node, 'requires', ref=anchor(dep), kind='editorial')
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
