"""Derive the handoff reports from the outline and chapter sources."""
from outline import parse, structure
from prose import audit, SECTION_MIN, PARAGRAPH_MIN
import argparse
import csv
import hashlib
import io
import re
from pathlib import Path
from xml.etree import ElementTree as ET

args = argparse.ArgumentParser()
args.add_argument('--write', action='store_true')
args.add_argument('--strict', action='store_true')
args.add_argument('--part', type=int, choices=range(1,11))
opts = args.parse_args()
root = Path(__file__).resolve().parents[1]


def read(path):
    return (root / path).read_text(encoding='utf-8')


def require(ok, message):
    if not ok:
        raise SystemExit(message)


def manuscript(path):
    tex = read(path)
    for number, line in enumerate(tex.splitlines(), 1):
        visible = re.split(r'(?<!\\)%', line, maxsplit=1)[0]
        reference = re.search(
            r'hsf(?:\\)?_hd\.tex\.bak|《形质构成论》|原书|原序言|'
            r'底本|旧稿|原稿|前稿|初稿中|上一版中|历史草稿|此前的书稿', visible)
        if reference:
            raise SystemExit(f'{path}:{number} 请检查历史稿件引用「{reference.group()}」')
    return tex


backup = (root / 'hsf_hd.tex.bak').read_bytes()
require(hashlib.sha256(backup).hexdigest() == '9caa19c1a1c37b78a86cafed17fd9ede85ffd9ef8dc2fb082fdf6ae4a2d1abc5',
        '底本备份与原稿不符')
md = read('OUTLINE.md')
book = parse(md, backup.decode())
reviews = set(re.findall(r'^- 已审查 (\d+|[A-F]) ([a-f0-9]{64}) ', read('golas.md'), re.M))
entry = read('hsf_hd.tex').split(r'\frontmatter',1)[1]
commands = re.findall(r'^\\(volume|part|include|input|appendix)(?:\{([^}]+)\})?$', entry, re.M)
require(commands == list(structure(book)), '总入口的卷、篇、章、附录或卷首与目录不符')
files = {c.get('file') for c in book.findall('.//chapter')}
require(files == {str(p.relative_to(root)) for d in ('chp','appendices')
                  for p in (root/d).glob('*.tex')}, '章文件清单不符')
book.attrib.update(minSection=str(SECTION_MIN),minParagraph=str(PARAGRAPH_MIN))
empty_front = []
errors = []
for item in book.find('frontmatter'):
    tex = manuscript(item.get('file'))
    title = item.get('title')
    require(tex.startswith(r'\opening{' + title + '}'), title + ' 卷首标题不符')
    n, minimum, size = audit(tex)
    item.attrib.update(minParagraph=str(minimum),paragraphs=str(size))
    if minimum < PARAGRAPH_MIN:
        errors.append(title+' 卷首段落不足')
    item.set('characters',str(n))
    item.set('status','待起草' if n == 0 else '待审查')
    if not n:
        empty_front.append(title)
    require(f'[《{title}》]({item.get("file")})' in md, title+' 目录链接不符')

report = io.StringIO()
writer = csv.writer(report, lineterminator='\n')
writer.writerow(['卷','篇','章号','章名','文件','章正文汉字','节号','节名','节正文汉字',
                 f'距{SECTION_MIN}字','段数','最短段汉字','章插图数','节进度','人工审查','章SHA256'])
short, missing = [], []
total = sections = 0
for group in book.findall('volume') + [book.find('appendices')]:
    volume = group.get('name','附录')
    for part in (group.findall('part') or [group]):
        for node in part.findall('chapter'):
            key, num, title, path = (node.get(k) for k in ('id','number','title','file'))
            tex = manuscript(path)
            require(re.findall(r'^\\chapter\{([^}]+)\}',tex,re.M)==[title],path+' 章名不符')
            chunks = re.split(r'^\\section\{([^}]+)\}',tex,flags=re.M)
            subs = node.findall('section')
            require(chunks[1::2]==[s.get('title') for s in subs],path+' 节名不符')
            for block, target in zip(chunks[::2], [node]+subs):
                require(r'\label{'+target.get('id')+'}' in block, path+' 标签不符 '+target.get('id'))
            stats = [audit(t) for t in chunks[2::2]]
            counts = [v[0] for v in stats]
            selected = opts.part is None or part.get('id') == f'part{opts.part}'
            figures = len(re.findall(r'^\s*\\begin\{(?:diagram|figure\*?)\}',tex,re.M))
            if selected and not figures:
                missing.append(num)
            digest = hashlib.sha256(tex.encode()).hexdigest()
            review = '已人工审查' if (num,digest) in reviews else '待人工审查'
            node.attrib.update(sha256=digest,characters=str(sum(counts)),figures=str(figures),review=review)
            for sub,(count,minimum,size) in zip(subs,stats):
                sid = sub.get('number')
                sub.attrib.update(minParagraph=str(minimum),paragraphs=str(size))
                if selected and (count < SECTION_MIN or minimum < PARAGRAPH_MIN):
                    short.append(sid)
                status = '字数达标' if count >= SECTION_MIN else ('待补写' if count else '待起草')
                if count and minimum < PARAGRAPH_MIN:
                    status = '段落不足'
                    if selected:
                        errors.append(f'{sid} 最短段 {minimum} 字')
                sub.attrib.update(characters=str(count),status=status)
                writer.writerow([volume,part.get('title'),num,title,path,sum(counts),sid,sub.get('title'),
                                 count,max(SECTION_MIN-count,0),size,minimum,figures,status,review,digest])
                if selected:
                    total += count
                    sections += 1
ET.indent(book)
for name,data in {'progress.csv':report.getvalue(),
                  'dependencies.xml':ET.tostring(book,encoding='unicode')+'\n'}.items():
    if opts.write:
        (root/name).write_text(data,encoding='utf-8')
    else:
        require((root/name).exists() and read(name)==data, name+' 需运行 make progress')
print(f'{total} 正文汉字，{sections-len(short)}/{sections} 节达标，'
      f'{len(missing)} 章缺图，{len(empty_front)} 项卷首待写')
if opts.strict:
    require(not short and not missing and not errors and not empty_front,
            f'未达到出书要求。短节 {short}，缺图 {missing}，段落 {errors}')
