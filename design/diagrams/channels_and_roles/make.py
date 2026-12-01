import html, sys
W,H=1920,960
nodes=[]  # id,kind,x,y,w,h,label,fill,stroke,extra
def box(i,x,y,w,h,label,fill,stroke,kind='rect',dash=False,bold=False,fs=24):
    nodes.append(dict(id=i,kind=kind,x=x,y=y,w=w,h=h,label=label,fill=fill,stroke=stroke,dash=dash,bold=bold,fs=fs))
# groups
box('gp',40,220,300,560,'People',"none",'#666','group',True)
box('gc',470,220,260,560,'Chat apps',"none",'#666','group',True)
# people
box('stu',70,270,240,90,'Student','#dae8fc','#6c8ebf')
box('ins',70,390,240,90,'Instructor','#d5e8d4','#82b366')
box('sta',70,510,240,90,'Staff','#d5e8d4','#82b366')
box('adm',70,630,240,90,'Administrator','#d5e8d4','#82b366')
# channels
box('line',500,325,200,90,'LINE','#c9f1d6','#06C755')
box('tg',500,455,200,90,'Telegram','#d3ecfb','#2AABEE')
box('web',500,585,200,90,'Web chat','#f5f5f5','#666666')
# chatwoot
box('cw',860,390,200,220,'Chatwoot\nself-hosted\nchannels, inbox,\nhuman handoff','#fff2cc','#d6b656')
# backend circle
box('be',1190,360,280,280,'Agentic backend\nsupervisor and\nfour agents','#f8cecc','#b85450','circle')
# keycloak
box('kc',1230,60,200,90,'Keycloak\nlogin, roles,\npermissions','#e1d5e7','#9673a6')
# db, model
box('db',1600,341,220,120,'PostgreSQL\nrecords, documents,\naudit log','#f5f5f5','#666666','cyl',fs=20)
box('or',1600,549,220,100,'OpenRouter\nhosted model','#f5f5f5','#666666','rect',True,fs=20)
# edges: points list, double flag, label, label pos
edges=[
 dict(id='e1',pts=[(340,500),(470,500)],label='type a\nmessage',lp=(405,500)),
 dict(id='e2',pts=[(730,500),(860,500)],label='channel\nAPI',lp=(795,500)),
 dict(id='e3',pts=[(1060,470),(1193,470)],label='webhook',lp=(1126,446)),
 dict(id='e4',pts=[(1193,530),(1060,530)],label='reply',lp=(1126,556)),
 dict(id='e5',pts=[(1330,150),(1330,360)],label='role and permissions',lp=(1450,255)),
 dict(id='e6',pts=[(190,220),(190,105),(1230,105)],label='users sign in once and link LINE or Telegram',lp=(700,80)),
 dict(id='e7',pts=[(1429,401),(1600,401)],dbl=True,label='read and write',lp=(1514,378)),
 dict(id='e8',pts=[(1429,599),(1600,599)],dbl=True,label='model calls',lp=(1514,626)),
]
notes=[(40,'Guests use the public website only. They never use the assistant.'),
       (700,'A staff member can take over a chat in the staff console through the Chatwoot API. The assistant then stops replying.'),
       (1360,'Every message reaches the backend with the role of the user. The backend checks the role before any tool runs.')]
def esc(s):return html.escape(s)
# ---------- SVG
svg=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Helvetica, Arial, sans-serif"><rect width="{W}" height="{H}" fill="#fff"/>',
'<defs><marker id="a" markerWidth="12" markerHeight="12" refX="10" refY="6" orient="auto-start-reverse" markerUnits="userSpaceOnUse"><path d="M0,0 L12,6 L0,12 z" fill="#000"/></marker></defs>']
def text(x,y,label,fs=24,anchor='middle',weight='400',fill='#000'):
    lines=label.split('\n');n=len(lines);out=[]
    for k,l in enumerate(lines):
        dy=(k-(n-1)/2)*fs*1.22
        out.append(f'<text x="{x}" y="{y+dy+fs*0.35}" font-size="{fs}" text-anchor="{anchor}" font-weight="{weight}" fill="{fill}">{esc(l)}</text>')
    return ''.join(out)
for n in nodes:
    x,y,w,h=n['x'],n['y'],n['w'],n['h'];st=n['stroke'];fl=n['fill'];da=' stroke-dasharray="10 6"' if n['dash'] else ''
    if n['kind']=='group':
        svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="none" stroke="{st}" stroke-width="2"{da}/>')
        svg.append(f'<text x="{x+18}" y="{y+34}" font-size="24" font-weight="700" fill="#444">{esc(n["label"])}</text>');continue
    if n['kind']=='circle':
        svg.append(f'<circle cx="{x+w/2}" cy="{y+h/2}" r="{w/2}" fill="{fl}" stroke="{st}" stroke-width="2"/>')
    elif n['kind']=='cyl':
        ry=16
        svg.append(f'<path d="M{x},{y+ry} a{w/2},{ry} 0 0 1 {w},0 v{h-2*ry} a{w/2},{ry} 0 0 1 -{w},0 z" fill="{fl}" stroke="{st}" stroke-width="2"/><path d="M{x},{y+ry} a{w/2},{ry} 0 0 0 {w},0" fill="none" stroke="{st}" stroke-width="2"/>')
    else:
        svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fl}" stroke="{st}" stroke-width="2"{da}/>')
    cy=y+h/2+(14 if n['kind']=='cyl' else 0)
    svg.append(text(x+w/2,cy,n['label'],n['fs']))
for e in edges:
    pts=' '.join(f'{a},{b}' for a,b in e['pts'])
    ms=' marker-start="url(#a)"' if e.get('dbl') else ''
    svg.append(f'<polyline points="{pts}" fill="none" stroke="#000" stroke-width="2.4" marker-end="url(#a)"{ms}/>')
for e in edges:
    lx,ly=e['lp'];lines=e['label'].split('\n');fs=20
    wd=max(len(l) for l in lines)*fs*0.52+14;ht=len(lines)*fs*1.25+6
    svg.append(f'<rect x="{lx-wd/2}" y="{ly-ht/2}" width="{wd}" height="{ht}" fill="#fff"/>')
    svg.append(text(lx,ly,e['label'],fs))
for x,t in notes:
    words=t.split();lines=[];cur=''
    for wd_ in words:
        if len(cur)+len(wd_)+1>52:lines.append(cur);cur=wd_
        else:cur=(cur+' '+wd_).strip()
    lines.append(cur)
    for k,l in enumerate(lines):
        svg.append(f'<text x="{x}" y="{850+k*28}" font-size="20" fill="#555">{esc(l)}</text>')
svg.append('</svg>')
open('dfd.svg','w').write(''.join(svg))
# ---------- drawio
cells=['<mxCell id="0"/>','<mxCell id="1" parent="0"/>']
def v(n):
    st={'rect':'rounded=0;whiteSpace=wrap;html=1;','circle':'ellipse;whiteSpace=wrap;html=1;','cyl':'shape=cylinder3;whiteSpace=wrap;html=1;boundedLbl=1;backgroundOutline=1;size=12;','group':'rounded=1;arcSize=3;whiteSpace=wrap;html=1;verticalAlign=top;align=left;spacingLeft=14;spacingTop=4;fontStyle=1;fontColor=#444444;'}[n['kind']]
    st+=f"fillColor={n['fill']};strokeColor={n['stroke']};fontSize={n['fs'] if n['kind']!='group' else 20};strokeWidth=2;"
    if n['dash']:st+='dashed=1;'
    lab=esc(n['label']).replace('\n','&lt;br&gt;')
    cells.append(f'<mxCell id="{n["id"]}" value="{lab}" style="{st}" vertex="1" parent="1"><mxGeometry x="{n["x"]}" y="{n["y"]}" width="{n["w"]}" height="{n["h"]}" as="geometry"/></mxCell>')
for n in nodes:v(n)
for e in edges:
    pts=e['pts'];sp,tp=pts[0],pts[-1];mid=pts[1:-1]
    st='endArrow=classic;html=1;strokeWidth=2.4;rounded=0;fontSize=16;labelBackgroundColor=#ffffff;'+('startArrow=classic;' if e.get('dbl') else '')
    arr=''.join(f'<mxPoint x="{a}" y="{b}"/>' for a,b in mid)
    arr=f'<Array as="points">{arr}</Array>' if mid else ''
    lab=esc(e['label']).replace('\n','&lt;br&gt;')
    cells.append(f'<mxCell id="{e["id"]}" value="{lab}" style="{st}" edge="1" parent="1"><mxGeometry relative="1" as="geometry"><mxPoint x="{sp[0]}" y="{sp[1]}" as="sourcePoint"/><mxPoint x="{tp[0]}" y="{tp[1]}" as="targetPoint"/>{arr}</mxGeometry></mxCell>')
for k,(x,t) in enumerate(notes):
    cells.append(f'<mxCell id="n{k}" value="{esc(t)}" style="text;html=1;whiteSpace=wrap;align=left;verticalAlign=top;fontSize=16;fontColor=#555555;" vertex="1" parent="1"><mxGeometry x="{x}" y="830" width="560" height="70" as="geometry"/></mxCell>')
xml=f'<mxfile host="app.diagrams.net"><diagram name="Channels and roles" id="ch1"><mxGraphModel dx="1200" dy="800" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="{W}" pageHeight="{H}" math="0" shadow="0"><root>{"".join(cells)}</root></mxGraphModel></diagram></mxfile>'
open('dfd.drawio','w').write(xml)
print('ok')
