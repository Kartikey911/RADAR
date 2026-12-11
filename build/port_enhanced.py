"""Port the enhanced RADAR page into the dashboard's page format (files/index.html).

- CSS: every rule scoped under .rd, so nothing restyles the dashboard around the page.
- Markup: every element the script fills is a drawing (data-draw), registered as a no-op;
  one last drawing, "boot", starts the app once the tenders, awards and world data are in.
- Script: reads rows from dash.data() instead of embedded JSON; routing by buttons +
  dash.setLink instead of hash changes; the details drawer, its scrim and the toast are placed
  over the visible part of the page (position: fixed scrolls with the page here).
"""
import re, sys

SRC = '/mnt/user-data/uploads/fe2a635d-RADAR_Tender_Dashboard_enhanced.html'
OUT = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/radar/build/page.html'
s = open(SRC).read()

FONTS = {400: 'e6710e924c49eae05e6f687a84f3949f', 500: 'f08ea9d5a76b12736422329ae579fe7a', 600: 'e97a5e5bfaae1e036def5984a7ebc762',
         700: '3f0c024dc20459cf32c4fdd6601f9ee7', 800: '1bed29f5ec07aea29ad6ddf97b7ec981'}
LOGO = '/_blob/6db8fc5e41bb85a222da93e41849203f'

# ---------------------------------------------------------------- CSS
styles = re.findall(r'<style>(.*?)</style>', s, re.S)
css = '\n'.join(styles)
css = re.sub(r'/\*.*?\*/', '', css, flags=re.S)


def scope_sel(sel):
    sel = sel.strip()
    if not sel:
        return sel
    if sel in (':root', 'body', 'html'):
        return '.radarooh'
    if sel.startswith('*'):
        return '.radarooh ' + sel
    return '.radarooh ' + sel


def scope(block):
    out, i, n = [], 0, len(block)
    while i < n:
        j = block.find('{', i)
        if j < 0:
            out.append(block[i:]); break
        head = block[i:j].strip()
        # find matching brace
        depth, k = 1, j + 1
        while depth and k < n:
            if block[k] == '{': depth += 1
            elif block[k] == '}': depth -= 1
            k += 1
        body = block[j + 1:k - 1]
        if head.startswith('@keyframes'):
            out.append(f'{head}{{{body}}}')
        elif head.startswith('@media') or head.startswith('@supports'):
            out.append(f'{head}{{{scope(body)}}}')
        elif head == 'html,body':
            pass
        else:
            sels = [scope_sel(x) for x in head.split(',')]
            out.append(','.join(sels) + '{' + body + '}')
        i = k
    return '\n'.join(out)


css = scope(css)
# the page background that sat on body goes on the root
css = css.replace('.radarooh{margin:0;background:', '.radarooh{background:')
font_faces = '\n'.join(f'@font-face{{font-family:"Plus Jakarta Sans";font-style:normal;font-weight:{w};font-display:swap;src:url(/_blob/{i}) format("woff2")}}'
                       for w, i in FONTS.items())
extra = r"""
#dash-root{--dash-gutter:0}
.radarooh{position:relative;min-height:100vh}
.radarooh .app{min-height:100vh}
/* the drawer, its scrim and the toast are placed by script over the part of the page in view */
.radarooh .scrim,.radarooh .drawer{position:absolute;top:0;bottom:auto;height:100vh}
.radarooh .toast{position:absolute;bottom:auto;top:0;transform:translate(-50%,24px)}
.radarooh .toast.on{transform:translate(-50%,0)}
/* Times OOH logo, right of the header, on a white chip */
.radarooh .scope .logo{flex:none;height:42px;width:auto;background:#fff;border-radius:10px;padding:5px 10px;box-shadow:0 2px 10px rgba(0,0,0,.18)}
@media (max-width:820px){.radarooh .scope>*{order:2}.radarooh .scope h1{order:0}.radarooh .scope .logo{order:1;margin-left:auto;height:32px;padding:4px 8px}}
/* spin button: a globe with turning arrows */
.radarooh .gctl .spin{padding:4px 8px;line-height:0}
.radarooh .gctl .spin svg{width:22px;height:22px;fill:none;stroke:currentColor;stroke-width:1.6;stroke-linecap:round;stroke-linejoin:round}
.radarooh .gctl .spin[aria-pressed=true] .arr{transform-box:view-box;transform-origin:12px 12px;animation:spin 1.6s linear infinite}
"""
css = font_faces + '\n' + css + '\n' + extra

# ---------------------------------------------------------------- markup
a = s.index('<div class="app">')
b = s.index('<script type="application/json"')
html = s[a:b]
html = re.sub(r'<style>.*?</style>', '', html, flags=re.S)
html = re.sub(r'<!-- =+ [A-Z ]+ =+ -->\n?', '', html)


def rep(old, new, count=1):
    global html
    n = html.count(old)
    assert n == count, (n, old[:80])
    html = html.replace(old, new)


DRAW = {  # element id -> drawing name
    'segchips': 'segchips', 'snap': 'snap', 'nb-radar': 'nbradar', 'brief': 'brief', 'story': 'story', 'gtip': 'gtip',
    'result': 'result', 'tiles': 'tiles', 'stage': 'stage', 'rtip': 'rtip', 'act': 'act', 'f-count': 'fcount',
    'tbody': 'tbody', 'board': 'board', 'cal': 'cal', 'nodate': 'nodate', 'winbars': 'winbars', 'awlist': 'awlist',
    'awwatch': 'awwatch', 'wires': 'wires', 'nodes': 'nodes', 'packets': 'packets', 'srcnote': 'srcnote',
    'srcbars': 'srcbars', 'rubric': 'rubric', 'dhead': 'dhead', 'dbody': 'dbody', 'toast': 'toast'}
for i, name in DRAW.items():
    n = len(re.findall(rf'id="{re.escape(i)}"', html))
    assert n == 1, (i, n)
    html = html.replace(f'id="{i}"', f'id="{i}" data-draw="{name}"', 1)

rep('<button class="btn pri" id="scan">Start scan</button>',
    '<button class="btn pri" id="scan"><span>Start scan</span><span hidden>Scan again</span></button>')
rep('<button class="btn pri" id="runflow">Run the flow</button>',
    '<button class="btn pri" id="runflow"><span>Run the flow</span><span hidden>Run it again</span></button>')
rep('<button class="btn" id="m-spin" aria-pressed="true">Spin</button>',
    '<button class="btn spin" id="m-spin" aria-pressed="true" aria-label="Spin the globe" title="Spin the globe"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="6"/><path d="M6 12h12M12 6c1.7 1.7 2.5 3.7 2.5 6s-.8 4.3-2.5 6M12 6c-1.7 1.7-2.5 3.7-2.5 6s.8 4.3 2.5 6"/><g class="arr"><path d="M20.6 9.4A9 9 0 0 0 6.6 4.8"/><path d="M21 5.6l-.4 3.8-3.7-.7"/><path d="M3.4 14.6a9 9 0 0 0 14 4.6"/><path d="M3 18.4l.4-3.8 3.7.7"/></g></svg></button>')
rep('<div class="snap" id="snap" data-draw="snap"></div>',
    f'<div class="snap" id="snap" data-draw="snap"></div>\n  <img class="logo" src="{LOGO}" alt="Times OOH, a Times Group company" width="640" height="153">')
# the snapshot line is filled by script; the dashboard's own heading stays in the HTML

# ---------------------------------------------------------------- script
m = re.search(r"<script>\s*\(\(\) => \{\s*'use strict';(.*)\}\)\(\);\s*</script>", s, re.S)
js = m.group(1)


def jrep(old, new, count=1):
    global js
    n = js.count(old)
    assert n == count, (n, old[:80])
    js = js.replace(old, new)


jrep("const J = (id) => JSON.parse($('#' + id).textContent);\n", '')
jrep("J('d-tenders')", 'RAW.t')
jrep("J('d-awards')", 'RAW.a')
jrep("J('d-world')", 'RAW.w')
jrep("const css = (n) => getComputedStyle(document.documentElement).getPropertyValue(n).trim();",
     "const ROOT = document.querySelector('.radarooh');\nconst css = (n) => getComputedStyle(ROOT).getPropertyValue(n).trim();")
# routing: buttons and dash.setLink, not hash changes
jrep("if (F.q && ['globe','radar','sources'].includes(view)) location.hash = 'feed';",
     "if (F.q && ['globe','radar','sources'].includes(view)) go('feed');")
jrep("location.hash = 'feed'; });", "go('feed'); });")
jrep("function route() { const v = location.hash.slice(1);", "let want = (location.hash || '').slice(1);\nfunction route() { const v = want;")
jrep("addEventListener('hashchange', route);",
     "function go(v) { want = v; route(); try { dash.setLink(v); } catch (e) {} placeOverlay(); }\n"
     "$$('.rail a').forEach((a) => a.addEventListener('click', (e) => { e.preventDefault(); go(a.dataset.v); }));")
# button labels swap by hidden spans
jrep("$('#scan').textContent = 'Scan again';", "{ const sp = $$('#scan span'); sp[0].hidden = true; sp[1].hidden = false; }")
jrep("$('#runflow').textContent = 'Run it again';", "{ const sp = $$('#runflow span'); sp[0].hidden = true; sp[1].hidden = false; }")
# colours are read once the stylesheet has applied
jrep("function paintRadar(ms) {", "function paintRadar(ms) {\n  if (!COL['--fg']) readCols();")
jrep("function paintGlobe(ms) {", "function paintGlobe(ms) {\n  if (!COL['--fg']) readCols();")
# overlays over the visible part of the page
jrep("const toast = (m) => { const e = $('#toast'); e.textContent = m; e.classList.add('on');",
     "const toast = (m) => { const e = $('#toast'); e.textContent = m; placeOverlay(); e.classList.add('on');")
jrep("$('#drawer').classList.add('on'); $('#scrim').classList.add('on');",
     "placeOverlay(); $('#drawer').classList.add('on'); $('#scrim').classList.add('on');")
jrep("/* ---------- saved state (this browser only) ---------- */", r"""/* ---------- overlays: placed over the part of the page in view ---------- */
let BOX = ROOT.parentElement;
while (BOX && BOX.parentElement && !/auto|scroll/.test(getComputedStyle(BOX).overflowY)) BOX = BOX.parentElement;
const isDoc = !BOX || BOX === document.body || BOX === document.documentElement || !BOX.parentElement;
function placeOverlay() {
  const r = ROOT.getBoundingClientRect(), b = isDoc ? { top: 0, bottom: innerHeight } : BOX.getBoundingClientRect();
  const top = Math.max(r.top, b.top, 0), bot = Math.min(r.bottom, b.bottom, innerHeight), h = Math.max(240, bot - top), y = top - r.top;
  ['#drawer', '#scrim'].forEach((q) => { const e = $(q); if (e) { e.style.top = y + 'px'; e.style.height = h + 'px'; } });
  const t = $('#toast'); if (t) t.style.top = (y + h - 70) + 'px';
}
(isDoc ? window : BOX).addEventListener('scroll', () => { if (ROOT.isConnected) placeOverlay(); }, { passive: true });
addEventListener('resize', () => { if (ROOT.isConnected) placeOverlay(); });

/* ---------- saved state (this browser only) ---------- */""")
# stop the frame loop if the page goes away
jrep("function loop(ms) { const dt = Math.min(64, ms - last); last = ms;",
     "function loop(ms) { if (!ROOT.isConnected) return; const dt = Math.min(64, ms - last); last = ms;")

script = r"""
// RADAR: the enhanced dashboard, fed by the dashboard's daily-refreshed data (tenders, awards, world).
// Every element the app fills is a drawing; the app writes into them itself, so their drawings do nothing.
['""" + "','".join(sorted(set(DRAW.values()))) + r"""'].forEach((n) => dash.draw(n, () => {}));
function radarStart(RAW) {
'use strict';""" + js + r"""
}
let radarBooted = false;
dash.draw('boot', () => {
  const t = dash.data('tenders'), a = dash.data('awards'), w = dash.data('world');
  if (radarBooted || t.status !== 'ok' || a.status !== 'ok' || w.status !== 'ok') return;
  radarBooted = true;
  const geo = (r) => ({ ...r, geometry: typeof r.geometry === 'string' ? JSON.parse(r.geometry) : r.geometry });
  radarStart({ t: t.data, a: a.data, w: w.data.map(geo) });
});
"""

page = ('<meta name="dash-one-writer">\n<meta name="dash-form" content="dashboard">\n<style>\n' + css + '\n</style>\n'
        + '<div class="radarooh" data-source="tenders awards world">\n' + html.strip() + '\n<i data-draw="boot" hidden></i>\n</div>\n'
        + '<script>' + script + '</script>\n')
# a hidden drawing never runs: keep the boot element shown but empty
page = page.replace('<i data-draw="boot" hidden></i>', '<i data-draw="boot"></i>')
open(OUT, 'w').write(page)
print('page', len(page), 'css', len(css), 'js', len(script))
