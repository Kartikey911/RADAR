"""Build the self-contained RADAR site (index.html) from the dashboard page and today's data.

Usage: python3 build/build_site.py TENDERS_JSON AWARDS_JSON [OUT_HTML]
  build/page.html  the dashboard page (design and code), kept in this repo
  build/world.json coastlines for the globe; build/d3.min.js d3 v7
"""
import json, re, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
TENDERS, AWARDS = sys.argv[1], sys.argv[2]
OUT = sys.argv[3] if len(sys.argv) > 3 else os.path.join(HERE, '..', 'index.html')
page = open(os.path.join(HERE, 'page.html')).read()
# the dashboard loads its logo from its own asset store; the site carries it inside the file
import base64
_logo = os.path.join(HERE, 'logo.png')
if os.path.exists(_logo):
    page = re.sub(r'src="/_blob/[0-9a-f]+"', 'src="data:image/png;base64,' + base64.b64encode(open(_logo, 'rb').read()).decode() + '"', page)
style = re.search(r'<style>(.*?)</style>', page, re.S).group(1)
body = page[page.index('</style>') + len('</style>'):]
body = body.replace('<meta name="dash-one-writer">', '')
tenders = json.load(open(TENDERS)); awards = json.load(open(AWARDS)); world = json.load(open(os.path.join(HERE, 'world.json')))
as_of = tenders[0].get('as_of', '') if tenders else ''
def j(x): return json.dumps(x, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
d3 = open(os.path.join(HERE, 'd3.min.js')).read()

TOKENS = r"""
  :root {
    color-scheme: light;
    --color-bg: #f1fafa; --color-panel: #ffffff; --color-fg: #0c2a31; --color-fg-muted: #4e6b71; --color-border-line: #cde7e8;
    --color-ok: #0a7a55; --color-warn: #8a5300; --color-bad: #c2412b;
    --chart-1: #1aa6a6; --chart-2: #f26b4f; --chart-3: #0e5f6e; --chart-4: #e9a93a; --chart-5: #6fcfca; --chart-6: #7a5cb8; --chart-7: #7a8b94; --chart-8: #c94f6d;
    --cds-chart-muted: color-mix(in srgb, var(--color-fg-muted) 35%, var(--color-panel));
    --cds-chart-grid: color-mix(in srgb, var(--color-fg) 9%, var(--color-panel));
    --cds-chart-axis: color-mix(in srgb, var(--color-fg) 30%, var(--color-panel));
    --cds-text-secondary: var(--color-fg-muted);
    --cds-surface-popover: var(--color-panel); --cds-border: var(--color-border-line);
    --cds-shadow-popover: 0 4px 16px rgba(12, 42, 49, .14);
    --font-anthropic-sans: ui-monospace, SFMono-Regular, Menlo, Consolas, "Liberation Mono", monospace;
    --font-anthropic-serif: ui-monospace, SFMono-Regular, Menlo, Consolas, "Liberation Mono", monospace;
    --cds-font-size-caption: 12px; --cds-font-size-body: 14px; --cds-font-size-heading: 16px; --cds-font-size-title: 26px;
    --cds-font-weight-medium: 500;
    --cds-gap-xs: 4px; --cds-gap-sm: 8px; --cds-gap-md: 12px; --cds-gap-lg: 20px; --cds-gap-xl: 28px;
    --cds-pad-xs: 4px; --cds-pad-sm: 8px; --cds-pad-md: 12px; --cds-pad-lg: 16px; --cds-pad-xl: 24px;
    --cds-radius: 8px; --cds-dur-slow: 300ms; --cds-ease-out: cubic-bezier(.2, .8, .2, 1);
  }
  @media (prefers-color-scheme: dark) {
    :root {
      color-scheme: dark;
      --color-bg: #061a1e; --color-panel: #0e262b; --color-fg: #eef7f7; --color-fg-muted: #8fabaf; --color-border-line: #1d3a40;
      --color-ok: #3ccf9a; --color-warn: #f2b84b; --color-bad: #ff8a6b;
      --chart-1: #3fcfcc; --chart-2: #ff8a6b; --chart-3: #2a9db0; --chart-4: #f6c766; --chart-5: #a6ece8; --chart-6: #b08ae0; --chart-7: #9aaab2; --chart-8: #e77b95;
      --cds-shadow-popover: 0 4px 16px rgba(0, 0, 0, .5);
    }
  }
  *, *::before, *::after { box-sizing: border-box; }
  html { -webkit-text-size-adjust: 100%; text-size-adjust: 100%; }
  body { margin: 0; background: var(--color-bg); color: var(--color-fg); font-family: var(--font-anthropic-sans); font-size: var(--cds-font-size-body); line-height: 1.45; }
  #dash-root { max-width: 1440px; margin: 0 auto; padding: 24px; padding-left: max(24px, env(safe-area-inset-left)); padding-right: max(24px, env(safe-area-inset-right)); }
  @media (max-width: 640px) { #dash-root { padding: 12px; padding-left: max(12px, env(safe-area-inset-left)); padding-right: max(12px, env(safe-area-inset-right)); } }
  .dash-select { font: inherit; font-size: var(--cds-font-size-caption); color: var(--color-fg); background-color: var(--color-bg); border: 1px solid var(--color-border-line); border-radius: var(--cds-radius);
    padding: var(--cds-pad-xs) 28px var(--cds-pad-xs) var(--cds-pad-sm); -webkit-appearance: none; appearance: none; cursor: pointer;
    background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='10' height='6' viewBox='0 0 10 6'%3E%3Cpath d='M1 1l4 4 4-4' fill='none' stroke='%237a8b94' stroke-width='1.5' stroke-linecap='round' stroke-linejoin='round'/%3E%3C/svg%3E");
    background-repeat: no-repeat; background-position: right 10px center; }
  .tr-snap { margin: 0; color: var(--color-fg-muted); font-size: var(--cds-font-size-caption); }
"""

SHIM = r"""
(() => {
  const read = (id) => JSON.parse(document.getElementById('data-' + id).textContent);
  const DATA = { tenders: read('tenders'), awards: read('awards'), world: read('world') };
  const calcs = {}, draws = {}, order = [], hooks = [], made = new WeakMap();
  let started = false;
  const runOne = (name, el) => {
    const spec = draws[name]; if (!spec) return;
    try {
      if (typeof spec === 'function') { spec(el); return; }
      let m = made.get(el);
      if (m === undefined) { m = spec.mount ? spec.mount(el) : null; made.set(el, m); }
      if (spec.update) spec.update(el, m);
    } catch (e) { console.error('[' + name + ']', e); }
  };
  const run = (name) => document.querySelectorAll('[data-draw="' + name + '"]').forEach((el) => runOne(name, el));
  window.dash = {
    colors: ['var(--chart-1)', 'var(--chart-2)', 'var(--chart-3)', 'var(--chart-4)', 'var(--chart-5)', 'var(--chart-6)', 'var(--chart-7)', 'var(--chart-8)'],
    data(id) {
      if (id in DATA) { const d = DATA[id]; return { status: 'ok', data: d, columns: d.length ? Object.keys(d[0]) : [], refreshing: false, truncated: false }; }
      const c = calcs[id];
      if (c) { if (!('value' in c)) c.value = c.fn(...c.inputs.map((i) => window.dash.data(i).data)); return { status: 'ok', data: c.value, refreshing: false, truncated: false }; }
      return { status: 'missing', data: [] };
    },
    calc(id, spec) { calcs[id] = spec; },
    loader() {},
    draw(name, spec) {
      if (spec === undefined) { if (started) run(name); return; }
      draws[name] = spec; if (!order.includes(name)) order.push(name);
      if (started) run(name);
    },
    onData(fn) { hooks.push(fn); if (started) fn(); },
    params() { return {}; }, setParams() {}, resetParams() {}, setLink() {}, refresh() {},
  };
  window.dashStart = () => {
    started = true;
    hooks.forEach((f) => f());
    const names = [];
    document.querySelectorAll('[data-draw]').forEach((el) => { const n = el.getAttribute('data-draw'); if (!names.includes(n)) names.push(n); });
    names.forEach(run);
    let w = document.documentElement.clientWidth, t = 0;
    window.addEventListener('resize', () => {
      clearTimeout(t);
      t = setTimeout(() => { const nw = document.documentElement.clientWidth; if (nw === w) return; w = nw; hooks.forEach((f) => f()); names.forEach(run); }, 120);
    });
  };
})();
"""

html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="color-scheme" content="light dark">
<title>Ad-rights tender radar · Times OOH</title>
<style>{TOKENS}
{style}</style>
<script>{d3}</script>
<script type="application/json" id="data-tenders">{j(tenders)}</script>
<script type="application/json" id="data-awards">{j(awards)}</script>
<script type="application/json" id="data-world">{j(world)}</script>
<script>{SHIM}</script>
</head>
<body>
<div id="dash-root">
{body.strip()}
<p class="tr-snap">Snapshot of the RADAR dashboard with data as of {as_of}. Check dates on the official portal before bidding.</p>
</div>
<script>dashStart();</script>
</body>
</html>
"""
open(OUT, 'w').write(html)
print(len(html))
