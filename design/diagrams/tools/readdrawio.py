import sys,re,html
import xml.etree.ElementTree as ET
def clean(s):
    s=html.unescape(s or '')
    s=re.sub(r'<br\s*/?>','\n',s);s=re.sub(r'<[^>]+>','',s);s=html.unescape(s)
    return re.sub(r'[ \t]+',' ',s).strip()
t=ET.parse(sys.argv[1]);root=t.getroot()
for d in root.iter('diagram'):
    cells=list(d.iter('mxCell'))
    v=[c for c in cells if c.get('vertex')=='1'];e=[c for c in cells if c.get('edge')=='1']
    print('PAGE',d.get('name'),'vertices',len(v),'edges',len(e))
    if len(sys.argv)>2 and sys.argv[2]=='labels':
        for c in v:
            l=clean(c.get('value'))
            if l:print('  -',l.replace('\n',' | ')[:160])
