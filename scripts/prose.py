"""Audit manuscript prose, excluding metadata, illustrations, tables and math."""
import re

SECTION_MIN = 3500
PARAGRAPH_MIN = 300


def paragraphs(body):
    body = re.sub(r'(?<!\\)%[^\n]*', '', body)
    body = re.sub(r'\\begin\{(diagram|figure|table|center|tabularx?|verbatim|lstlisting|tikzpicture)\*?\}.*?\\end\{\1\*?\}', '\n\n', body, flags=re.S)
    body = re.sub(r'\\begin\{(equation|align|gather)\*?\}.*?\\end\{\1\*?\}', 'MATH', body, flags=re.S)
    body = re.sub(r'\\\[.*?\\\]|\\\(.*?\\\)|\$\$.*?\$\$|\$.*?\$', 'MATH', body, flags=re.S)
    body = re.sub(r'\\(?:opening|chapter|section|label|caption|paragraph|subsection|subsubsection|ref|eqref|cite)\*?\{[^}]*\}', '', body)
    for part in re.split(r'\n\s*\n|\\par\b',body):
        count = len(re.findall(r'[\u3400-\u4dbf\u4e00-\u9fff]', part))
        if count:
            yield count


def audit(body):
    lengths = list(paragraphs(body))
    return sum(lengths), min(lengths,default=0), len(lengths)
