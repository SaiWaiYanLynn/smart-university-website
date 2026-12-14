"""Builds the animated final deck. Run: python3 build.py   (needs Google Chrome for the PDF)
Output: out/deck.html (present this one, press N for notes, F for full screen) and out/deck.pdf (static, every slide in its final state)."""
import pathlib, shutil, subprocess, re
H = pathlib.Path(__file__).parent
S = H / 'src'
OUT = H / 'out'
OUT.mkdir(exist_ok=True)

# ---- the data model graph, drawn from the real tables ----
C = {'people': '#27272A', 'rooms': '#0F766E', 'req': '#2563EB', 'lib': '#B45309', 'money': '#16A34A', 'chat': '#7C3AED', 'teach': '#DB2777', 'trace': '#71717A'}
N = {  # name: (cx, cy, domain)
 'users': (850, 330, 'people'),
 'rooms': (120, 70, 'rooms'), 'slots': (370, 70, 'rooms'), 'bookings': (620, 170, 'rooms'),
 'requests': (1090, 170, 'req'), 'request_events': (1380, 70, 'req'),
 'books': (1590, 330, 'lib'), 'loans': (1340, 330, 'lib'),
 'charges': (120, 600, 'money'), 'payments': (370, 520, 'money'),
 'messages': (500, 610, 'chat'), 'conversations': (820, 600, 'chat'), 'pending_actions': (1140, 610, 'chat'),
 'notifications': (130, 250, 'people'), 'channel_links': (130, 330, 'people'), 'link_codes': (130, 410, 'people'), 'files': (380, 330, 'people'),
 'attendance': (1350, 520, 'teach'), 'advisees': (1590, 520, 'teach'),
 'audit': (850, 60, 'trace'),
}
E = [('slots', 'rooms'), ('bookings', 'slots'), ('bookings', 'users'), ('requests', 'users'), ('request_events', 'requests'), ('loans', 'users'), ('loans', 'books'),
     ('charges', 'users'), ('payments', 'charges'), ('payments', 'users'), ('notifications', 'users'), ('channel_links', 'users'), ('link_codes', 'users'), ('files', 'users'),
     ('conversations', 'users'), ('messages', 'conversations'), ('pending_actions', 'conversations'), ('attendance', 'users'), ('advisees', 'users')]
assert len(N) == 20
svg = ['<svg viewBox="0 0 1700 680" width="1700" height="680" style="margin-top:6px">']
for i, (a, b) in enumerate(E):
    (x1, y1, _), (x2, y2, _) = N[a], N[b]
    svg.append(f'<line class="fade" style="--d:{0.4 + i * 0.06:.2f}s" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#A1A1AA" stroke-width="3"/>')
for i, (name, (x, y, dom)) in enumerate(N.items()):
    w, h = (250, 96) if name == 'users' else (max(200, len(name) * 15 + 40), 60)
    col = C[dom]
    fill = col if name == 'users' else '#fff'
    txt = '#fff' if name == 'users' else '#18181B'
    fs = 32 if name == 'users' else 24
    svg.append(f'<g class="pop" style="--d:{0.3 + i * 0.07:.2f}s"><rect x="{x - w / 2}" y="{y - h / 2}" width="{w}" height="{h}" rx="16" fill="{fill}" stroke="{col}" stroke-width="4"/>'
               f'<text x="{x}" y="{y + fs / 3}" text-anchor="middle" font-size="{fs}" font-weight="700" fill="{txt}">{name}</text></g>')
leg = [('people', 'people and links'), ('rooms', 'rooms'), ('req', 'requests'), ('lib', 'library'), ('money', 'money'), ('chat', 'chat'), ('teach', 'teaching'), ('trace', 'audit, no links')]
lx = 0
for k, t in leg:
    svg.append(f'<g class="a" style="--d:2.4s"><rect x="{lx}" y="655" width="22" height="22" rx="6" fill="{C[k]}"/><text x="{lx + 32}" y="674" font-size="24" fill="#52525B">{t}</text></g>')
    lx += 40 + len(t) * 13 + 30
svg.append('</svg>')

body = (S / 'slides1.html').read_text() + (S / 'slides2.html').read_text().replace('{{ER}}', '\n'.join(svg))
parts = body.split('<section class="slide')
body = parts[0] + ''.join('<section class="slide' + s.replace('<span class="no"></span>', f'<span>{k}</span>', 1) for k, s in enumerate(parts[1:], 1))
css = (S / 'deck.css').read_text()
body = re.sub(r'font-size="(\d+)"', lambda m: 'font-size="%d"' % max(int(m.group(1)), 24), body)
js = (S / 'deck.js').read_text()
html = f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Thales University: A university you can talk to</title><meta name="viewport" content="width=device-width,initial-scale=1"><style>{css}</style></head><body><div id="bar"></div><div id="stage">{body}</div><div id="notes"></div><div class="nav">arrows: move · N: notes · F: full screen</div><script>{js}</script></body></html>'
(OUT / 'deck.html').write_text(html)

# fonts and images
(OUT / 'fonts').mkdir(exist_ok=True)
for f in (H.parent / 'fonts').glob('Inter-*.ttf'):
    shutil.copy(f, OUT / 'fonts' / f.name)
(OUT / 'img').mkdir(exist_ok=True)
for f in (H.parent / 'img' / 'final').glob('*.png'):
    shutil.copy(f, OUT / 'img' / f.name)

n = len(re.findall(r'<section class="slide', body))
chrome = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
subprocess.run([chrome, '--headless=new', '--disable-gpu', '--no-pdf-header-footer', f'--print-to-pdf={OUT / "deck.pdf"}', '--virtual-time-budget=4000', f'file://{OUT / "deck.html"}'], check=True, capture_output=True)
print('slides:', n, 'pdf:', (OUT / 'deck.pdf').stat().st_size // 1024, 'KB')
