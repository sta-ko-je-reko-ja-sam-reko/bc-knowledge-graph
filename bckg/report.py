"""bckg report: one self-contained HTML page that answers every question without parameters."""
import html
import re
from datetime import datetime, timezone

from .questions import QUESTIONS, overview

ROW_LIMIT = 100
LIST_LIMIT = 5  # items shown in a list cell before the rest folds away

CSS = """
:root { --bg:#f7f7f5; --card:#fff; --text:#1d1d1f; --muted:#62636a; --line:#e3e3e0; --accent:#2856c8;
        --ok:#1f7a45; --ok-bg:#e6f4ec; --warn:#a4400f; --warn-bg:#fbeee6; --info:#3c4a6b; --info-bg:#eaeef7;
        --code:#f0f0ed; }
@media (prefers-color-scheme: dark) { :root:not([data-theme="light"]) {
        --bg:#141416; --card:#1d1d20; --text:#ececef; --muted:#a2a3ab; --line:#2f2f34; --accent:#8aa8ff;
        --ok:#7fd3a0; --ok-bg:#1b3326; --warn:#ffb08a; --warn-bg:#3a2419; --info:#b9c6e6; --info-bg:#232a3a;
        --code:#26262a; } }
* { box-sizing: border-box; }
html { -webkit-text-size-adjust:100%; }
body { margin:0; overflow-wrap:break-word; background:var(--bg); color:var(--text); font:15px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif; }
main { max-width:1180px; margin:0 auto; padding:32px 16px 64px; }
.totals { display:grid; grid-template-columns:repeat(auto-fit,minmax(min(140px,100%),1fr)); gap:12px; margin:24px 0; }
.total { background:var(--card); border:1px solid var(--line); border-radius:10px; padding:12px 14px; }
.total b { display:block; font-size:22px; }
.total span { color:var(--muted); font-size:13px; }
nav { background:var(--card); border:1px solid var(--line); border-radius:10px; padding:14px 18px; margin-bottom:24px; }
nav ul { margin:0; padding:0; list-style:none; display:grid; grid-template-columns:repeat(auto-fit,minmax(min(300px,100%),1fr)); gap:6px 18px; }
nav a { color:var(--text); text-decoration:none; } nav a:hover { color:var(--accent); }
a { color:var(--accent); }
section { background:var(--card); border:1px solid var(--line); border-radius:12px; padding:20px 22px; margin-bottom:18px; }
section h2 { font-size:19px; margin:0 0 4px; display:flex; gap:10px; align-items:center; flex-wrap:wrap; }
.ask { margin:0 0 4px; font-weight:500; }
.explain { margin:0 0 14px; color:var(--muted); }
.badge { font-size:12px; font-weight:600; padding:2px 9px; border-radius:999px; white-space:nowrap; }
.ok { color:var(--ok); background:var(--ok-bg); } .warn { color:var(--warn); background:var(--warn-bg); }
.info { color:var(--info); background:var(--info-bg); }
.scroll { overflow-x:auto; }
table { border-collapse:collapse; width:100%; font-size:13.5px; }
th, td { text-align:left; vertical-align:top; padding:7px 10px; border-bottom:1px solid var(--line); }
th { color:var(--muted); font-weight:600; font-size:12px; text-transform:uppercase; letter-spacing:.03em; }
td code, .chip { font-family:ui-monospace,"Cascadia Code",Consolas,monospace; font-size:12.5px; }
.chip { display:inline-block; background:var(--code); border-radius:5px; padding:0 6px; margin:1px 3px 1px 0; }
.empty { color:var(--ok); margin:4px 0 0; }
details summary { cursor:pointer; color:var(--accent); margin-top:10px; }
details.more summary { margin-top:2px; font-size:12px; }
td .chip { overflow-wrap:anywhere; }
.hero { padding:8px 0 4px; }
.eyebrow { text-transform:uppercase; letter-spacing:.08em; font-size:12px; font-weight:600; color:var(--accent); margin:0 0 6px; }
.hero h1, .hero h2.title { font-size:34px; line-height:1.15; margin:0 0 14px; letter-spacing:-0.02em; }
.lead { font-size:17px; line-height:1.6; max-width:820px; margin:0 0 18px; }
.intro-grid { display:grid; grid-template-columns:repeat(auto-fit,minmax(min(260px,100%),1fr)); gap:14px; margin:6px 0 18px; }
.intro-grid > div { background:var(--card); border:1px solid var(--line); border-radius:12px; padding:16px 18px; }
.intro-grid h3 { margin:0 0 6px; font-size:15px; }
.intro-grid p { margin:0; color:var(--muted); font-size:14px; }
.meta { color:var(--muted); font-size:13px; margin:0; }
.legend h2, nav h2 { font-size:13px; text-transform:uppercase; letter-spacing:.05em; color:var(--muted); margin:0 0 10px; }
.legend ul { margin:0; padding:0; list-style:none; display:grid; gap:8px; }
.legend li { display:flex; gap:10px; align-items:baseline; flex-wrap:wrap; }
.products { display:grid; grid-template-columns:repeat(auto-fit,minmax(min(330px,100%),1fr)); gap:14px; }
.product { border:1px solid var(--line); border-radius:10px; padding:16px; }
.product h3 { margin:0 0 6px; font-size:16px; }
.desc { margin:0 0 8px; color:var(--muted); font-size:14px; }
.repos { margin:0 0 10px; display:flex; gap:6px 12px; flex-wrap:wrap; font-size:13px; }
.contracts { margin:10px 0 0; font-size:13px; color:var(--muted); }
section.legend, nav { margin-bottom:18px; }
@media (max-width: 600px) { .hero h1 { font-size:27px; } .lead { font-size:16px; } .products { grid-template-columns:1fr; } }
.product { display:flex; flex-direction:column; gap:10px; }
.product .desc, .product .repos, .product h3 { margin:0; }
.app-card { background:var(--bg); border-radius:8px; padding:12px; }
.app-head { display:flex; justify-content:space-between; gap:8px; align-items:baseline; }
.version { color:var(--muted); font-size:12px; font-family:ui-monospace,Consolas,monospace; }
.ranges { margin:6px 0 8px; }
.stats { display:grid; grid-template-columns:repeat(3,auto); justify-content:start; gap:4px 22px; margin:0; }
.stats dt { color:var(--muted); font-size:11px; text-transform:uppercase; letter-spacing:.04em; }
.stats dd { margin:0; font-weight:600; font-size:15px; }
.pill { font-size:11px; font-weight:600; padding:1px 7px; border-radius:999px; margin-left:4px; white-space:nowrap; }
.pill.muted { color:var(--muted); background:var(--code); }
.test-app { margin:8px 0 0; font-size:12px; color:var(--muted); }
.matrix { width:auto; border-collapse:separate; border-spacing:4px; }
.matrix th, .matrix td { border:0; padding:8px 10px; text-align:center; font-size:13px; }
.matrix thead th { vertical-align:bottom; text-transform:none; letter-spacing:0; font-size:12px; max-width:110px; }
.matrix tbody th { text-align:right; color:var(--text); font-weight:500; text-transform:none; letter-spacing:0; white-space:nowrap; }
.matrix td { min-width:54px; border-radius:6px; font-weight:600; background:color-mix(in srgb, var(--accent) var(--w, 0%), transparent); }
.matrix td.self { background:repeating-linear-gradient(45deg, var(--line) 0 2px, transparent 2px 7px); }
.outro { background:var(--info-bg); border-color:transparent; }
.outro h2 { margin-bottom:8px; }
.outro p { margin:0 0 10px; max-width:760px; }
.button { display:inline-block; background:var(--accent); color:var(--card); text-decoration:none; font-weight:600; padding:9px 16px; border-radius:8px; margin:4px 8px 0 0; }
.button.secondary { background:transparent; color:var(--accent); border:1px solid var(--accent); }
.product.private { border-style:dashed; grid-column:1 / -1; }
.product.private .feature-list { columns:2 340px; column-gap:28px; display:block; }
.product.private .feature-list li { break-inside:avoid; margin-bottom:4px; }
.product.private .app-card { max-width:520px; }
.product h3 .pill { vertical-align:middle; }
.feature-list { margin:0; padding-left:18px; font-size:13.5px; display:grid; gap:4px; }
.highlights { list-style:none; margin:0; padding:0; display:grid; gap:6px; font-size:13.5px; }
.highlights .pill { margin:0 6px 0 0; }
.private-note { margin:0; font-size:13px; color:var(--muted); }
.skills { display:grid; grid-template-columns:repeat(auto-fit,minmax(min(260px,100%),1fr)); gap:8px; margin:14px 0 4px; }
.skills div { background:var(--bg); border-radius:8px; padding:8px 12px; display:flex; justify-content:space-between; gap:8px; align-items:baseline; }
.skills b { font-weight:600; } .skills span { color:var(--muted); font-size:13px; white-space:nowrap; }
.projects { display:grid; grid-template-columns:repeat(auto-fit,minmax(min(260px,100%),1fr)); gap:12px; }
.project { border:1px solid var(--line); border-radius:10px; padding:14px 16px; display:flex; flex-direction:column; gap:6px; }
.project h4 { margin:0; font-size:15px; display:flex; gap:8px; align-items:center; flex-wrap:wrap; }
.project p { margin:0; color:var(--muted); font-size:13.5px; flex:1; }
.project a.repo { font-size:13px; }
.project.featured { grid-column:1 / -1; border-style:dashed; }
.project.featured .feature-list { color:var(--text); margin:2px 0 4px; }
.project-group { margin:14px 0 0; }
.project-group > summary { cursor:pointer; list-style:none; display:flex; align-items:center; gap:8px; }
.project-group > summary::-webkit-details-marker, .project-item > summary::-webkit-details-marker { display:none; }
.project-group > summary::before, .project-item > summary::before { content:'▸'; color:var(--muted); font-size:15px; width:12px; display:inline-block; transition:transform .15s; }
.project-group[open] > summary::before, .project-item[open] > summary::before { transform:rotate(90deg); }
.project-group > summary h3 { margin:0; display:inline; }
.count { font-size:12px; font-weight:600; color:var(--muted); background:var(--code); border-radius:999px; padding:1px 8px; margin-left:4px; }
.project-list { border:1px solid var(--line); border-radius:10px; margin-top:10px; overflow:hidden; }
.project-item { border-top:1px solid var(--line); }
.project-item:first-child { border-top:0; }
.project-group > summary, .project-item > summary { color:var(--text); margin-top:0; }
.project-item > summary { cursor:pointer; list-style:none; display:flex; align-items:baseline; gap:8px; flex-wrap:wrap; padding:11px 16px; }
.project-item > summary:hover { background:var(--bg); }
.project-item .tagline { color:var(--muted); font-size:13.5px; flex-basis:100%; padding-left:18px; }
@media (min-width: 720px) { .project-item .tagline { flex-basis:auto; padding-left:0; } .project-item .tagline::before { content:'— '; } }
.project-item[open] { background:var(--bg); }
.project-item > p, .project-item > ul, .project-item > a { margin:0 16px 10px 34px; }
.project-item > a { display:inline-block; margin-bottom:14px; font-size:13.5px; }
.project-item .feature-list { padding-left:18px; }
.byline { margin:-6px 0 18px; font-size:14px; color:var(--muted); }
section h3 { font-size:15px; margin:18px 0 6px; }
#help > p:last-child, #about .lead { max-width:880px; }
.contact { display:grid; grid-template-columns:repeat(auto-fit,minmax(min(220px,100%),1fr)); gap:10px; margin:0; }
.contact div { background:var(--bg); border-radius:8px; padding:10px 14px; }
.contact dt { color:var(--muted); font-size:11px; text-transform:uppercase; letter-spacing:.04em; }
.contact dd { margin:2px 0 0; font-weight:600; overflow-wrap:anywhere; }
"""


class Link(str):
    """A table value rendered as a link."""

    def __new__(cls, text, href):
        value = super().__new__(cls, text)
        value.href = href
        return value


def esc(value):
    return html.escape('' if value is None else str(value))


def cell(value):
    if value is None:
        return ''
    if isinstance(value, Link):
        return '<a href="%s">%s</a>' % (esc(value.href), esc(value))
    if isinstance(value, bool):
        return 'yes' if value else 'no'
    if isinstance(value, list):
        parts = []
        for item in value:
            if isinstance(item, dict) and 'owner' in item:
                parts.append('<span class="chip">%s</span> %s' % (esc(item['owner']), esc(', '.join(item['how']))))
            elif isinstance(item, dict) and 'object' in item:
                parts.append('<span class="chip">%s</span> %s' % (esc(item['object']), esc(', '.join(item.get('via') or []))))
            else:
                parts.append('<span class="chip">%s</span>' % esc(item))
        joiner = '<br>' if any(isinstance(i, dict) for i in value) or len(value) > 3 else ' '
        if len(parts) > LIST_LIMIT + 1:
            return '%s<details class="more"><summary>%d more</summary>%s</details>' % (
                joiner.join(parts[:LIST_LIMIT]), len(parts) - LIST_LIMIT, joiner.join(parts[LIST_LIMIT:]))
        return joiner.join(parts)
    return esc(value)


def table(columns, rows, labels=None, limit=ROW_LIMIT):
    labels = labels or {}
    head = ''.join('<th>%s</th>' % esc(labels.get(c) or re.sub(r'(?<=[a-z])(?=[A-Z])', ' ', c).lower())
                   for c in columns)

    def body(chunk):
        return ''.join('<tr>%s</tr>' % ''.join('<td>%s</td>' % cell(r.get(c)) for c in columns) for r in chunk)
    out = '<div class="scroll"><table><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>' % (
        head, body(rows[:limit]))
    if len(rows) > limit:
        out += ('<details><summary>Show the other %d rows</summary><div class="scroll"><table><thead><tr>%s</tr>'
                '</thead><tbody>%s</tbody></table></div></details>' % (len(rows) - limit, head, body(rows[limit:])))
    return out


def anchor(question_id):
    return 'q-' + question_id.replace('_', '-')


DEFAULT_INTRO = """<p class="lead">This page is built from the AL source of the apps below: their objects, the standard
objects and events they touch, their features and tests, and the API contracts around them. It answers, for all of
the apps at once, the questions that are hard to answer one repository at a time.</p>"""

DEFAULT_DESCRIPTION = ('Business Central apps mapped from their AL source: install-together checks, shared standard '
                       'objects and events, test coverage and API contracts.')


def legend(any_found):
    found = ('<li><span class="badge warn">3 found</span> A check found something to fix or review; the rows below '
             'say what.</li>\n' if any_found else '')
    return ("""<section class="legend" aria-label="How to read this page">
<h2>How to read this page</h2>
<ul>
<li><span class="badge ok">✓ none found</span> A check passed: nothing that would stop the apps from working together.</li>
%s<li><span class="badge info">12</span> Not a problem in itself: places where products meet, worth testing together.</li>
</ul>
</section>""" % found)


def plural(count, noun):
    return '%s %s%s' % (f'{count:,}', noun, '' if count == 1 else 's')


def ranges(values, label=''):
    return ''.join('<span class="chip">%s%s</span>' % (esc(label), esc(r)) for r in values or [])


def product_cards(info, extra=None, hide_coverage=False):
    """One card per product. With hide_coverage the cards show what exists (objects, features, tests where there are
    some) and leave out test coverage and missing test apps."""
    cards = []
    for product in info['products']:
        repos = ' '.join('<a class="repo" href="https://github.com/%s">%s</a>' % (esc(r['github']), esc(r['repo']))
                         if r.get('github') else '<span class="repo">%s</span>' % esc(r['repo'])
                         for r in product['repos'])
        apps = []
        for a in product['apps']:
            test_app = a.get('testApp')
            stats = ['<div><dt>Objects</dt><dd>%s</dd></div>' % f"{a['objects']:,}"]
            if a['tests'] or not hide_coverage:
                stats.append('<div><dt>Tests</dt><dd>%s</dd></div>' % f"{a['tests']:,}")
            if hide_coverage:
                if a['features']:
                    stats.append('<div><dt>Features</dt><dd>%s</dd></div>' % a['features'])
            else:
                coverage = ('%d of %d tested' % (a['featuresTested'], a['features']) if a['features']
                            else 'none documented')
                if a['features'] and a['featuresTested'] == a['features']:
                    state = 'ok'
                elif a['features'] and a['featuresTested'] == 0:
                    state = 'warn'
                else:
                    state = 'info' if a['features'] else 'muted'
                stats.append('<div><dt>Features</dt><dd>%s <span class="pill %s">%s</span></dd></div>'
                             % (a['features'], state, coverage))
            if test_app:
                note = '<p class="test-app">Tests in <i>%s</i> (%s)</p>' % (
                    esc(test_app['app']), plural(test_app['objects'], 'codeunit'))
            else:
                note = '' if hide_coverage else '<p class="test-app">No test app</p>'
            apps.append(
                '<div class="app-card"><div class="app-head"><b>%s</b><span class="version">%s</span></div>'
                '<div class="ranges">%s%s</div><dl class="stats">%s</dl>%s</div>' % (
                    esc(a['app']), esc('v' + a['version'] if a.get('version') else ''),
                    ranges(a['idRanges'], 'app '), ranges(test_app['idRanges'], 'tests ') if test_app else '',
                    ''.join(stats), note))
        contracts = ''.join('<span class="chip">%s</span>' % esc(c) for c in product['contracts'])
        cards.append('<article class="product"><h3>%s</h3>%s<p class="repos">%s</p>%s%s</article>' % (
            esc(product['product']),
            '<p class="desc">%s</p>' % esc(product['description']) if product.get('description') else '',
            repos, ''.join(apps), '<p class="contracts">API contracts: %s</p>' % contracts if contracts else ''))
    return ('<section id="products"><h2>The products</h2><p class="explain">What the graph was built from. Each app '
            'owns its own object ID range; its tests are counted with it.</p><div class="products">%s%s</div></section>'
            % (''.join(cards), extra or ''))


def overlap_matrix(rows, owners):
    """Product x product grid; each cell is the number of standard objects both touch."""
    shared = {}
    for r in rows:
        shared[(r['first'], r['second'])] = shared[(r['second'], r['first'])] = r['shared']
    top = max(shared.values(), default=0) or 1
    head = ''.join('<th scope="col"><span>%s</span></th>' % esc(o) for o in owners)
    body = []
    for a in owners:
        cells = []
        for b in owners:
            if a == b:
                cells.append('<td class="self"></td>')
            else:
                n = shared.get((a, b), 0)
                cells.append('<td style="--w:%d%%" title="%s and %s: %d standard objects">%s</td>' % (
                    round(15 + 55 * n / top) if n else 0, esc(a), esc(b), n, n or '·'))
        body.append('<tr><th scope="row">%s</th>%s</tr>' % (esc(a), ''.join(cells)))
    return '<div class="scroll"><table class="matrix"><thead><tr><th></th>%s</tr></thead><tbody>%s</tbody></table></div>' % (
        head, ''.join(body))


PLACEHOLDER = re.compile(r'\{\{([a-z]+):([^}]*)\}\}')


def fill(fragment, info, found, today):
    """Replace the {{...}} placeholders of a hand-written fragment with figures from the graph, so they stay current.
    {{total:<key>}} is a total (objects, testProcedures, ...); {{product:<name>:<objects|tests|features>}} is summed
    over the product's apps; {{found:<question>[,<question>...]}} counts the rows those questions find; {{today:year}}
    is the current year with its fraction, for placing things on a time axis. An unknown placeholder is an error, so a
    renamed product cannot leave stale text on the page."""
    if not fragment:
        return fragment
    products = {p['product']: p for p in info['products']}

    def value(match):
        kind, arg = match.groups()
        if kind == 'total' and arg in info['totals']:
            return f"{info['totals'][arg]:,}"
        if kind == 'product':
            name, _, key = arg.rpartition(':')
            if name in products and key in ('objects', 'tests', 'features'):
                return f"{sum(a[key] for a in products[name]['apps']):,}"
        if kind == 'found':
            counts = [found(q) for q in arg.split(',')]
            if None not in counts:
                return f'{sum(counts):,}'
        if kind == 'today' and arg == 'year':
            return '%.2f' % (today.year + (today.timetuple().tm_yday - 1) / 366)
        raise ValueError('unknown placeholder %s in a page fragment' % match.group(0))
    return PLACEHOLDER.sub(value, fragment)


def titled_sections(fragment):
    """Contents entries for the <section id="..."><h2>Title</h2> parts of an HTML fragment."""
    return ['<li><a href="#%s">%s</a></li>' % (esc(section_id), heading)
            for section_id, heading in re.findall(r'<section[^>]*\bid="([^"]+)"[^>]*>\s*<h2>(.*?)</h2>', fragment, re.S)]


def render(view, title='Business Central knowledge graph', group_by='product', source=None, graph_url=None,
           intro=None, outro=None, extra_products=None, skip=(), hide_coverage=False, prelude=None, hero=None,
           css=None, page_title=None, description=None, image=None):
    """The whole page. `intro` is an HTML fragment shown under the title instead of the default lead; `outro` an
    HTML fragment shown as the last section (for example a call to action); `extra_products` HTML cards added after
    the product cards (for example a private product that is not in the graph); `skip` question ids to leave out; `hide_coverage` leaves test coverage off the product cards and totals; `prelude` HTML sections shown
    right after the introduction, before the graph (for example a profile).
    `hero` is an HTML fragment that opens the page above the graph's own title (for example a personal profile);
    with it the prelude follows the hero and the contents list only the graph. `css` is added after the page's own
    styles; `page_title` and `description` set the browser title and the link preview, which default to `title`;
    `image` is the absolute URL of the link preview image (1200x627 suits LinkedIn and X).
    Every fragment may use the placeholders of `fill`."""
    info = overview(view)
    counts = {}

    def found(question_id):
        if question_id not in counts:
            q = next((q for q in QUESTIONS if q.id == question_id and not [p for p in q.params if p != 'group_by']), None)
            counts[question_id] = None if q is None else len(
                q.run(view, group_by=group_by) if 'group_by' in q.params else q.run(view))
        return counts[question_id]
    today = datetime.now(timezone.utc)
    intro, outro, extra_products, prelude, hero = (fill(f, info, found, today)
                                                   for f in (intro, outro, extra_products, prelude, hero))
    owner_label = {'owners': 'products' if group_by == 'product' else 'apps',
                   'touches': 'by ' + ('product' if group_by == 'product' else 'app')}
    sections = [product_cards(info, extra_products, hide_coverage)]
    any_found = False
    nav = ['<li><a href="#products">The products</a></li>']

    has_contracts = info['totals']['contracts'] > 0
    for q in QUESTIONS:
        required = [p for p in q.params if p != 'group_by']
        if required or q.id in skip or (q.id.startswith('contract') and not has_contracts):
            continue
        rows = q.run(view, group_by=group_by) if 'group_by' in q.params else q.run(view)
        if q.kind == 'check':
            badge = ('<span class="badge ok">✓ none found</span>' if not rows else
                     '<span class="badge warn">%d found</span>' % len(rows))
            any_found = any_found or bool(rows)
        else:
            badge = '<span class="badge info">%d</span>' % len(rows)
        if q.id == 'product_overlap' and rows:
            owners = sorted({p['product'] for p in info['products']} if group_by == 'product'
                            else {a['app'] for p in info['products'] for a in p['apps']})
            body = overlap_matrix(rows, owners) + (
                '<details><summary>Show which objects each pair shares</summary>%s</details>'
                % table(q.columns, rows, owner_label))
            badge = '<span class="badge info">%d pairs</span>' % len(rows)
        else:
            body = (table(q.columns, rows, owner_label, limit=10 if q.kind == 'insight' else ROW_LIMIT) if rows
                    else '<p class="empty">Nothing found.</p>')
        sections.append('<section id="%s"><h2>%s %s</h2><p class="ask">%s</p><p class="explain">%s</p>%s</section>' % (
            anchor(q.id), esc(q.title), badge, esc(q.ask), esc(q.explain), body))
        nav.append('<li><a href="#%s">%s</a> %s</li>' % (anchor(q.id), esc(q.title), badge))

    asked = [q for q in QUESTIONS if [p for p in q.params if p != 'group_by']]
    sections.append('<section id="more"><h2>Questions with a parameter</h2><p class="explain">These need an input, so '
                    'they are not on this page. Ask them with <code>bckg ask</code> or through the MCP server.</p>%s'
                    '</section>' % table(['question', 'ask', 'parameter'],
                                         [{'question': q.id, 'ask': q.ask,
                                           'parameter': ', '.join('%s: %s' % kv for kv in q.params.items())}
                                          for q in asked]))
    nav.append('<li><a href="#more">Questions with a parameter</a></li>')
    if outro and outro.lstrip().startswith('<section'):
        # the fragment brings its own sections; list the titled ones in the contents
        sections.append(outro)
        nav.extend(titled_sections(outro))
    elif outro:
        sections.append('<section id="next" class="outro">%s</section>' % outro)

    totals = info['totals']
    cards = ''.join('<div class="total"><b>%s</b><span>%s</span></div>' % (
        f'{v:,}' if isinstance(v, int) else esc(v), esc(k)) for k, v in (
        ('products', len(info['products'])), ('apps', totals['apps']), ('own objects', totals['objects']),
        ('standard objects touched', totals['standardObjectsTouched']),
        ('features', totals['features']) if hide_coverage else
        ('features tested', '%d / %d' % (totals['featuresTested'], totals['features'])),
        ('test procedures', totals['testProcedures'])))
    stamp = today.strftime('%Y-%m-%d %H:%M UTC')
    meta = 'Updated %s%s. Overlap is counted between %ss.' % (
        stamp, (' from ' + esc(source)) if source else '', group_by)
    if graph_url:
        meta += (' <a href="%s">Download the graph</a> (JSON, for <code>bckg ask</code> and <code>bckg mcp</code>).'
                 % esc(graph_url))
    return """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>%s</title>
<meta name="description" content="%s">
<meta property="og:type" content="website">
<meta property="og:title" content="%s">
<meta property="og:description" content="%s">
%s<style>%s%s</style>
</head>
<body>
<main>
%s<header class="hero">
<p class="eyebrow">Business Central knowledge graph</p>
<%s>%s</%s>
%s
<p class="meta">%s</p>
</header>
<nav aria-label="Contents"><h2>On this page</h2><ul>%s</ul></nav>
%s
<div class="totals">%s</div>
%s
%s
</main>
</body>
</html>
""" % (esc(page_title or title), esc(description or DEFAULT_DESCRIPTION), esc(page_title or title),
       esc(description or DEFAULT_DESCRIPTION),
       ('<meta property="og:image" content="%s">\n<meta property="og:image:width" content="1200">\n'
        '<meta property="og:image:height" content="627">\n<meta name="twitter:card" content="summary_large_image">\n'
        % esc(image)) if image else '',
       CSS, css or '',
       (hero + '\n' + (prelude or '') + '\n') if hero else '',
       'h2 class="title"' if hero else 'h1', esc(title), 'h2' if hero else 'h1',
       intro or DEFAULT_INTRO, meta,
       ''.join((titled_sections(prelude) if prelude and not hero else []) + nav),
       '' if hero else (prelude or ''), cards, legend(any_found), '\n'.join(sections))
