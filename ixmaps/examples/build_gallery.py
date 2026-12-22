#!/usr/bin/env python3
"""Build reference/chart-type-examples.html from examples/tokens.json.

One card per token of the Chart Type Grammar page, in the same sections and order.
A card with a "page" has a live example map (examples/flat/<name>.html) and a thumbnail
(examples/thumbs/<name>.webp, made by capture.mjs); a card without one shows
"example in preparation". The output is a static page, so it also works from file://.

    python3 examples/build_gallery.py
"""
import html, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'reference', 'chart-type-examples.html')
SECTIONS = json.load(open(os.path.join(HERE, 'tokens.json'), encoding='utf-8'))

# design tokens copied from reference/chart-type-grammar.html so the two pages read as one family
CSS = """
  :root{
    --paper: #f4f5f6; --paper-raised: #fbfcfc; --ink: #1c2521; --muted: #5b6862;
    --line: #c9d3cb; --line-soft: #dde3de;
    --choropleth: #2f6f74; --chart: #b5622b; --feature: #3f5d78; --dominant: #6a4c93; --compose: #a13d63;
    --waffle: #c9b25a; --buffer: #a98a6b; --dot: #8f8f7a; --blank: #6b6b6b;
    --code-bg: #e4e9e3;
    --shadow: 0 1px 2px rgba(28,37,33,.06), 0 6px 20px -8px rgba(28,37,33,.12);
  }
  @media (prefers-color-scheme: dark){
    :root{
      --paper: #000000; --paper-raised: #111111; --ink: #e5ece7; --muted: #92a099;
      --line: #2a3436; --line-soft: #202a2c;
      --choropleth: #6bbabf; --chart: #e2905a; --feature: #7fa3c4; --dominant: #ab8ad4; --compose: #dd85a8;
      --code-bg: #1c2426;
      --shadow: 0 1px 2px rgba(0,0,0,.3), 0 10px 30px -10px rgba(0,0,0,.5);
    }
  }
  :root[data-theme="dark"]{
    --paper: #000000; --paper-raised: #111111; --ink: #e5ece7; --muted: #92a099;
    --line: #2a3436; --line-soft: #202a2c; --choropleth: #6bbabf; --chart: #e2905a;
    --feature: #7fa3c4; --dominant: #ab8ad4; --compose: #dd85a8; --code-bg: #1c2426;
    --shadow: 0 1px 2px rgba(0,0,0,.3), 0 10px 30px -10px rgba(0,0,0,.5);
  }
  :root[data-theme="light"]{
    --paper: #f4f5f6; --paper-raised: #fbfcfc; --ink: #1c2521; --muted: #5b6862;
    --line: #c9d3cb; --line-soft: #dde3de; --choropleth: #2f6f74; --chart: #b5622b;
    --feature: #3f5d78; --dominant: #6a4c93; --compose: #a13d63; --code-bg: #e4e9e3;
    --shadow: 0 1px 2px rgba(28,37,33,.06), 0 6px 20px -8px rgba(28,37,33,.12);
  }
  *{ box-sizing:border-box; }
  html,body{ margin:0; padding:0; }
  body{
    background: var(--paper); color: var(--ink);
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
    font-size: 16px; line-height: 1.55; -webkit-font-smoothing: antialiased; overflow-x: hidden;
  }
  h1,h2,h3{ font-family: Georgia, "Iowan Old Style", "Palatino Linotype", "Book Antiqua", serif; text-wrap: balance; margin: 0; }
  code, .mono{ font-family: ui-monospace, "SF Mono", Menlo, Consolas, "Liberation Mono", monospace; }
  a{ color: inherit; }
  .wrap{ max-width: 1180px; margin: 0 auto; padding: 0 clamp(16px, 4vw, 48px) 80px; }

  header.masthead{ padding: clamp(24px,5vw,48px) 0 20px; border-bottom: 1px solid var(--line); }
  .eyebrow{ display:flex; align-items:center; gap:.6em; font-size:.78rem; letter-spacing:.09em; text-transform:uppercase; color:var(--muted); margin-bottom:14px; }
  .eyebrow .dot{ width:6px; height:6px; border-radius:50%; background:var(--chart); flex:none; }
  h1.title{ font-size: clamp(1.9rem, 3.4vw, 2.7rem); font-weight:600; letter-spacing:-.01em; }
  h1.title em{ font-style:normal; background:linear-gradient(110deg, var(--feature), var(--choropleth)); -webkit-background-clip:text; background-clip:text; color:transparent; }
  p.thesis{ max-width:64ch; color:var(--muted); font-size:1.05rem; margin-top:14px; }

  nav.jump{ display:flex; flex-wrap:wrap; gap:8px 10px; padding:14px 0; border-bottom:1px solid var(--line-soft); font-size:.88rem; }
  nav.jump a{ text-decoration:none; color:var(--muted); padding:3px 10px; border:1px solid var(--line-soft); border-radius:999px; }
  nav.jump a:hover{ color:var(--ink); border-color:var(--line); }

  section{ padding-top: 44px; }
  .section-kicker{ font-size:.74rem; letter-spacing:.09em; text-transform:uppercase; color:var(--muted); margin-bottom:6px; }
  section h2{ font-size:1.6rem; font-weight:600; }
  .section-dek{ max-width:64ch; color:var(--muted); margin:8px 0 22px; }

  .kw{ font-family: ui-monospace, "SF Mono", Menlo, Consolas, monospace; font-weight:600; padding:3px 10px; border-radius:6px;
       background: color-mix(in srgb, var(--key) 16%, var(--paper-raised)); color:var(--key); display:inline-block; }

  .grid{ display:grid; grid-template-columns: repeat(auto-fill, minmax(260px, 1fr)); gap:20px; }
  .card{ display:flex; flex-direction:column; background:var(--paper-raised); border:1px solid var(--line); border-radius:10px;
         box-shadow:var(--shadow); overflow:hidden; }
  .card .thumb{ display:block; aspect-ratio:4/3; background:var(--line-soft); border-bottom:1px solid var(--line); }
  .card .thumb img{ display:block; width:100%; height:100%; object-fit:cover; }
  .card .thumb.empty{ display:flex; align-items:center; justify-content:center; color:var(--muted); font-size:.82rem;
                      letter-spacing:.04em; text-transform:uppercase;
                      background-image:repeating-linear-gradient(135deg, transparent 0 10px, var(--line-soft) 10px 11px); }
  .card.todo{ border-style:dashed; box-shadow:none; background:transparent; }
  .card .body{ padding:14px 16px 16px; display:flex; flex-direction:column; gap:8px; flex:1; }
  .card .flags{ font-size:.76rem; color:var(--muted); word-break:break-word; }
  .card p{ margin:0; font-size:.92rem; }
  .card .links{ margin-top:auto; padding-top:6px; display:flex; gap:14px; font-size:.86rem; }
  .card .links a{ color:var(--key); text-decoration:none; font-weight:600; }
  .card .links a:hover{ text-decoration:underline; }
  .card .links a.quiet{ color:var(--muted); font-weight:500; }

  footer{ margin-top:56px; padding-top:18px; border-top:1px solid var(--line); color:var(--muted); font-size:.86rem; max-width:80ch; }
"""

def esc(s):
    return html.escape(s, quote=True)

def card(c):
    key = 'var(%s)' % c['key']
    kw = '<span class="kw">%s</span>' % esc(c['token'])
    flags = '<div class="flags mono">%s</div>' % esc(c['flags'])
    grammar = '<a class="quiet" href="chart-type-grammar.html#%s" target="_blank" rel="noopener">Grammar</a>' % esc(c['anchor'])
    if c.get('page'):
        page = '../' + c['page']
        thumb = ('<a class="thumb" href="%s" target="_blank" rel="noopener"><img loading="lazy" src="../%s" '
                 'alt="Example map for %s" width="640" height="480"></a>') % (esc(page), esc(c['thumb']), esc(c['token']))
        links = '<div class="links"><a href="%s" target="_blank" rel="noopener">Open map &#8599;</a>%s</div>' % (esc(page), grammar)
        return '<article class="card" style="--key:%s">%s<div class="body">%s%s<p>%s</p>%s</div></article>' % (
            key, thumb, kw, flags, esc(c['desc']), links)
    thumb = '<div class="thumb empty">example in preparation</div>'
    links = '<div class="links">%s</div>' % grammar
    return '<article class="card todo" style="--key:%s">%s<div class="body">%s%s<p>%s</p>%s</div></article>' % (
        key, thumb, kw, flags, esc(c['desc']), links)

def section(s, n):
    cards = '\n      '.join(card(c) for c in s['cards'])
    return ('  <section id="%s">\n    <div class="section-kicker">%d &middot; <a href="chart-type-grammar.html#%s" target="_blank" rel="noopener" '
            'style="text-decoration:none">same section in the grammar</a></div>\n    <h2>%s</h2>\n    <p class="section-dek">%s</p>\n'
            '    <div class="grid">\n      %s\n    </div>\n  </section>') % (
        esc(s['id']), n, esc(s['anchor']), esc(s['title']), esc(s['dek']), cards)

total = sum(len(s['cards']) for s in SECTIONS)
live = sum(1 for s in SECTIONS for c in s['cards'] if c.get('page'))
PENDING_NOTE = '' if live == total else ' Cards marked &ldquo;example in preparation&rdquo; are types the grammar describes that do not have a map here yet.'
nav = '\n    '.join('<a href="#%s">%s</a>' % (esc(s['id']), esc(s['title'])) for s in SECTIONS)
body = '\n\n'.join(section(s, i + 1) for i, s in enumerate(SECTIONS))

PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Chart Type Examples &mdash; ixmaps</title>
<style>%s</style>
</head>
<body>
<div class="wrap">

  <header class="masthead">
    <div class="eyebrow"><span class="dot"></span> ixmaps-flat &nbsp;&middot;&nbsp; live examples &nbsp;&middot;&nbsp; %d of %d types</div>
    <h1 class="title">Every type in the grammar, <em>one live map</em> each.</h1>
    <p class="thesis">This page follows the Chart Type Grammar section by section. Each card shows a small map built with that type: click the thumbnail to open it, and view the page source to see the complete theme definition. The flag string under the name is the <code>type()</code> the example uses.</p>
  </header>

  <nav class="jump">
    %s
  </nav>

%s

  <footer>
    Each example is a single self-contained page using public data (Eurostat GISCO NUTS regions and LAU municipalities, Eurostat regional statistics on population, GDP and employment, ISTAT regional migration flows, and UK road-collision records hosted on the ixmaps-data repository) and the ixmaps-flat engine from the CDN. Thumbnails are captured automatically from the live pages.%s
  </footer>

</div>
</body>
</html>
""" % (CSS, live, total, nav, body, PENDING_NOTE)

open(OUT, 'w', encoding='utf-8').write(PAGE)
print('wrote', os.path.relpath(OUT), '-', live, 'live examples,', total - live, 'in preparation')
