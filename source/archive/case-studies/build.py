"""Generate the deployable HTML from local, reviewed content."""
from html import escape
import json
from pathlib import Path
from string import Template
from shutil import copy2
import re

projects = json.loads(Path('projects.json').read_text())
slugs = [p['slug'] for p in projects]
if len(set(slugs)) != len(slugs) or not all(re.fullmatch(r'[a-z0-9-]+', slug) for slug in slugs):
    raise ValueError('Provide unique lowercase URL slugs')
layout = Template(Path('source/layout.html').read_text())

def icon(p, base='', lazy=True):
    loading = 'loading="lazy"' if lazy else ''
    return f'<img class="symbol" src="{base}icons/{p["slug"]}.webp" width="76" height="76" alt="" {loading}>'


marks = {
    'play': """<svg viewBox="0 0 24 24" aria-hidden="true">
<path fill="#31b8f6" d="M3 2L13 12 3 22Q2 22 2 20V4Q2 2 3 2"/>
<path fill="#18b66b" d="M3 2Q4 1 6 2L17 8 13 12Z"/>
<path fill="#ffcf42" d="M17 8L22 11Q23 12 22 13L17 16 13 12Z"/>
<path fill="#f14352" d="M17 16L6 22Q4 23 3 22L13 12Z"/></svg>""",
    'apple': """<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">
<path fill="currentColor" d="M16.9 1c.1 2.6-2 5.3-4.8 5.2C12 3.8 14.2 1.2 16.9 1ZM20.8 8.4c-4.1 2.5-3.2 7.4.7 9-1 2.7-3 5.9-5.1 5.6-1.6-.2-2.1-1-4.2-1-1.8 0-2.9 1.2-4.4.9C5.5 22.6 2 16.7 2.6 12 3 8.6 5.3 6.2 8.5 6.2c1.6 0 2.8 1.1 4 1.1 1.4 0 2.7-1.3 4.7-1.1 1.6.1 2.7.9 3.6 2.2Z"/></svg>"""
}


def stores(p):
    links = []
    for key, label in [('play', 'Google Play'), ('apple', 'App Store')]:
        if key in p:
            url = escape(p[key])
            links.append(f'<a href="{url}" aria-label="{label} — {escape(p["name"])}">{marks[key]}{label}</a>')
    return '<div class="stores">' + ''.join(links) + '</div>' if links else ''


def card(p):
    category = escape(p['category'])
    return f"""
<article class="project" data-category="{category}">
<a class="details" href="work/{p['slug']}.html">
{icon(p)}
<div><small>{category}</small><h3>{escape(p['name'])}</h3><p>{escape(p['tagline'])}</p></div>
<span aria-hidden="true">↗</span></a>
{stores(p)}
</article>"""


def gallery(shots):
    if not shots:
        return ''
    labels = {'play': 'Google Play', 'apple': 'App Store'}
    sources = list(dict.fromkeys(shot['store'] for shot in shots))
    selector = f'<p>{labels[sources[0]]}</p>'
    if len(sources) > 1:
        buttons = ''.join(
            f'<button data-source="{key}" aria-pressed="{str(i == 0).lower()}">{labels[key]}</button>'
            for i, key in enumerate(sources))
        selector = f'<div class="sources" role="group" aria-label="Screenshot source" hidden>{buttons}</div>'
    images = []
    for shot in shots:
        path = Path('screenshots') / shot['file']
        if not (re.fullmatch(r'[A-Za-z0-9_-]+\.(webp|avif)', shot['file'])
                and path.is_file() and shot['alt'].strip() and min(shot['width'], shot['height']) > 0):
            raise ValueError(f'Invalid screenshot entry for {path}')
        url = '../' + escape(str(path))
        key = shot['store']
        images.append(f"""<a href="{url}" data-store="{key}">
<img src="{url}" alt="{escape(shot['alt'])} ({labels[key]})" width="{int(shot['width'])}"
height="{int(shot['height'])}" loading="lazy" decoding="async"></a>""")
    return f"""
<div class="preview">
<h2 id="screens">App screenshots</h2>
<div class="gallery-tools">{selector}
<div class="arrows" hidden>
<button aria-label="Previous screenshot" aria-controls="gallery">←</button>
<button aria-label="Next screenshot" aria-controls="gallery">→</button>
</div></div>
<div id="gallery" class="gallery" tabindex="0" role="region" aria-labelledby="screens">
{''.join(images)}
</div></div>
<script defer src="../gallery.js"></script>"""


def study(p, following):
    name, category, tagline, description, topic, question = (
        escape(p[key]) for key in ('name','category','tagline','description','topic','question'))
    content = f"""
<section class="study">
<a href="../index.html#work">← Selected work</a>
{icon(p, '../', False)}
<div class="eyebrow">{category} / Case study</div>
<h1>{name}</h1><p class="lead">{tagline}</p>
{gallery(p['screenshots'])}
<div class="notes">
<div><h2>Project scope</h2><p>{description}</p></div>
<div><h2>Design question</h2><h3>{topic}</h3><p>{question}</p></div>
</div></section>
{stores(p)}
<a class="next" href="{following['slug']}.html">Next project <strong>{escape(following['name'])} →</strong></a>"""
    return layout.substitute(title=f'{name} — Hiran M', description=f'{name} — {tagline}. {description}',
                             content=content, base='../', home='../index.html')


categories = ['All', *dict.fromkeys(p['category'] for p in projects)]
filters = ''.join(f'<button aria-pressed="{str(c == "All").lower()}">{c}</button>' for c in categories)
home = Template(Path('source/home.html').read_text()).substitute(
    apps=''.join(icon(p, lazy=False) for p in projects[:9]),
    count=len(projects), filters=filters, cards=''.join(map(card, projects)),
    profile=Path('source/profile.html').read_text())
Path('index.html').write_text(layout.substitute(
    title='Hiran M — Flutter &amp; Mobile Engineer',
    description='Explore Hiran M’s Flutter, Android and iOS projects and mobile engineering experience.',
    content=home, base='', home=''))
Path('work').mkdir(exist_ok=True)
for i, project in enumerate(projects):
    Path('work', project['slug'] + '.html').write_text(study(project, projects[(i+1) % len(projects)]))

# Publish only the current pages and their public assets.
output = Path('dist')
(output / 'work').mkdir(parents=True, exist_ok=True)
for old in (output / 'screenshots').glob('*.*'):
    if old.suffix in ('.webp', '.avif'):
        old.unlink()
for old in (output / 'work').glob('*.html'):
    old.unlink()
(output / 'icons').mkdir(exist_ok=True)
for old in (output / 'icons').glob('*.webp'):
    old.unlink()
for asset in ['index.html', 'style.css', 'app.js', 'gallery.js', 'favicon.svg']:
    copy2(asset, output)
for project in projects:
    copy2(Path('icons', project['slug'] + '.webp'), output / 'icons')
    copy2(Path('work', project['slug'] + '.html'), output / 'work')
    for shot in project['screenshots']:
        (output / 'screenshots').mkdir(exist_ok=True)
        copy2(Path('screenshots', shot['file']), output / 'screenshots')
