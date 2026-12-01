"""Block API for the project documentation.

doc_content.py calls these helpers to fill the list B. build_project_documentation.py
renders B as a PDF (HTML to Chrome) and as a Word file. Tables and figures are numbered
by chapter, for example Table 4.1 and Figure A.2, and every caption lands in LOT or LOF.
"""
import re

B = []      # blocks, in reading order
LOT = []    # (label, caption, anchor)
LOF = []
TOC = []    # (level, text, anchor)
_state = {'chapter': '', 'table': 0, 'figure': 0, 'anchor': 0}


def _anchor(prefix):
    _state['anchor'] += 1
    return f'{prefix}{_state["anchor"]}'


def h1(text):
    m = re.match(r'Appendix ([A-Z])\.', text)
    _state['chapter'] = m.group(1) if m else text.split('.')[0]
    _state['table'] = 0
    _state['figure'] = 0
    _state['listing'] = 0
    a = _anchor('h')
    TOC.append((1, text, a))
    B.append(('h1', text, a))


def h2(text):
    a = _anchor('h')
    TOC.append((2, text, a))
    B.append(('h2', text, a))


def h3(text): B.append(('h3', text))
def p(text): B.append(('p', text))
def ul(items): B.append(('ul', items))
def ol(items): B.append(('ol', items))
def quote(text): B.append(('quote', text))
def pb(): B.append(('pb',))
def refs(items): B.append(('refs', items))


def code(text, caption):
    _state['listing'] = _state.get('listing', 0) + 1
    B.append(('code', text, (f'Listing {_state["chapter"]}.{_state["listing"]}', caption, None)))


def _caption(kind, text, listed=True):
    _state[kind] += 1
    word = 'Table' if kind == 'table' else 'Figure'
    label = f'{word} {_state["chapter"]}.{_state[kind]}'
    a = _anchor('c')
    (LOT if kind == 'table' else LOF).append((label, text, a))
    return (label, text, a)


def table(caption, head, rows, w=None, small=False):
    B.append(('table', _caption('table', caption), dict(head=head, rows=rows, w=w, small=small)))


def img(f, cm, caption):
    B.append(('img', f, cm, _caption('figure', caption)))


def grid(caption, items, cm=8.0):
    """items: list of (file, subcaption). One figure caption for the whole grid."""
    B.append(('grid', _caption('figure', caption), items, cm))
