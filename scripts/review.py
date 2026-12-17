"""Derive the handoff reports from the outline and chapter sources."""
from outline import parse, structure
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
opts = args.parse_args()
root = Path(__file__).resolve().parents[1]


def read(path):
    return (root / path).read_text(encoding='utf-8')


def prose_count(body):
    # Current manuscript uses inline math and standalone table/figure blocks.
    body = re.sub(r'(?<!\\)%[^\n]*', '', body)
    body = re.sub(r'\\begin\{(diagram|figure|table|center|tabularx?|equation|align|gather|verbatim|lstlisting)\*?\}.*?\\end\{\1\*?\}', '', body, flags=re.S)
    body = re.sub(r'\\\[.*?\\\]|\\\(.*?\\\)|\$\$.*?\$\$|\$.*?\$', '', body, flags=re.S)
    body = re.sub(r'\\(?:label|caption|paragraph|subsection|subsubsection)\*?\{[^}]*\}', '', body)
    return len(re.findall(r'[\u3400-\u4dbf\u4e00-\u9fff]', body))


def require(ok, message):
    if not ok:
        raise SystemExit(message)


backup = (root / 'hsf_hd.tex.bak').read_bytes()
require(hashlib.sha256(backup).hexdigest() == '9caa19c1a1c37b78a86cafed17fd9ede85ffd9ef8dc2fb082fdf6ae4a2d1abc5',
        '底本备份与原稿不符')
md = read('new_outline.md')
book = parse(md, backup.decode())
reviews = set(re.findall(r'^- 已审查 (\d+|[A-F]) ([a-f0-9]{64}) ', read('golas.md'), re.M))
entry = read('hsf_hd.tex').split(r'\frontmatter',1)[1]
commands = re.findall(r'^\\(volume|part|include|input|appendix)(?:\{([^}]+)\})?$', entry, re.M)
require(commands == list(structure(book)), '总入口的卷、篇、章、附录或卷首与目录不符')
files = {c.get('file') for c in book.findall('.//chapter')}
require(files == {str(p.relative_to(root)) for d in ('chp','appendices')
                  for p in (root/d).glob('*.tex')}, '章文件清单不符')
outline = md.replace('## 全息语义场与层级化动力学（HSF-HD）重构目录',
    '## 全息语义场与层级化动力学（HSF-HD）写作目录\n\n'
    '> 由 [new_outline.md](new_outline.md) 和章文件清单生成。修改后运行 make progress。'
    '参阅 [交接说明](golas.md)、[底本](hsf_hd.tex.bak)、[进度](progress.csv) 和 [依赖](dependencies.xml)。')
empty_front = []
for item in book.find('frontmatter'):
    tex = read(item.get('file'))
    title = item.get('title')
    require(tex.startswith(r'\opening{' + title + '}'), title + ' 卷首标题不符')
    n = prose_count(tex.split('\n',1)[1])
    item.set('characters',str(n))
    item.set('status','待起草' if n == 0 else '待审查')
    if not n:
        empty_front.append(title)
    outline = outline.replace(f'《{title}》', f'[《{title}》]({item.get("file")})')

report = io.StringIO()
writer = csv.writer(report, lineterminator='\n')
writer.writerow(['卷','篇','章号','章名','文件','章正文汉字','节号','节名','节正文汉字',
                 '距500字','章插图数','节进度','人工审查','章SHA256'])
short, missing = [], []
total = sections = 0
for group in book.findall('volume') + [book.find('appendices')]:
    volume = group.get('name','附录')
    for part in (group.findall('part') or [group]):
        for node in part.findall('chapter'):
            key, num, title, path = (node.get(k) for k in ('id','number','title','file'))
            tex = read(path)
            require(re.findall(r'^\\chapter\{([^}]+)\}',tex,re.M)==[title],path+' 章名不符')
            chunks = re.split(r'^\\section\{([^}]+)\}',tex,flags=re.M)
            subs = node.findall('section')
            require(chunks[1::2]==[s.get('title') for s in subs],path+' 节名不符')
            for block, target in zip(chunks[::2], [node]+subs):
                require(r'\label{'+target.get('id')+'}' in block, path+' 标签不符 '+target.get('id'))
            counts = [prose_count(t) for t in chunks[2::2]]
            figures = len(re.findall(r'^\s*\\begin\{(?:diagram|figure\*?)\}',tex,re.M))
            if not figures:
                missing.append(num)
            digest = hashlib.sha256(tex.encode()).hexdigest()
            review = '已人工审查' if (num,digest) in reviews else '待人工审查'
            node.attrib.update(sha256=digest,characters=str(sum(counts)),figures=str(figures),review=review)
            deps = '、'.join(f'[{d.get("ref")}](#{d.get("ref")})' for d in node.findall('requires'))
            sources = '、'.join(f'{s.get("ref")}（L{s.get("line")}，{s.get("role")}）' for s in node.findall('source'))
            heading = ('第'+num+'章' if num.isdigit() else '附录 '+num)+'　'+title
            marker = '#### '+heading+'\n'
            require(outline.count(marker)==1, heading)
            outline = outline.replace(marker, marker + f'\n[打开章文件]({path}) · 建议前置 {deps or "卷首"}'
                                      f' · 底本 {sources or "结合本篇问题查阅底本与纲要"}\n')
            for sub,count in zip(subs,counts):
                sid = sub.get('number')
                if count < 500:
                    short.append(sid)
                status = '字数达标' if count >= 500 else ('待补写' if count else '待起草')
                sub.attrib.update(characters=str(count),status=status)
                writer.writerow([volume,part.get('title'),num,title,path,sum(counts),sid,sub.get('title'),
                                 count,max(500-count,0),figures,status,review,digest])
                total += count
                sections += 1
ET.indent(book)
for name,data in {'OUTLINE.md':outline, 'progress.csv':report.getvalue(),
                  'dependencies.xml':ET.tostring(book,encoding='unicode')+'\n'}.items():
    if opts.write:
        (root/name).write_text(data,encoding='utf-8')
    else:
        require((root/name).exists() and read(name)==data, name+' 需运行 make progress')
print(f'{total} 正文汉字，{sections-len(short)}/{sections} 节达标，'
      f'{len(missing)} 章缺图，{len(empty_front)} 项卷首待写')
if opts.strict:
    require(not short and not missing and not empty_front, '全书尚未完成，请使用 make draft 预览')
