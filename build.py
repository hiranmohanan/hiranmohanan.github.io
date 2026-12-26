"""Render the single-page portfolio. Only dist is published."""
import base64
import hashlib
from html import escape
import json
from pathlib import Path
import re
from shutil import copy2
from string import Template


# Original line icons for each engineering discipline.
icons = {
    'Communication': 'M3 10v4m4-8v12m5-15v18m5-15v12m4-8v4',
    'Mobility': 'M20 10c0 5-8 12-8 12S4 15 4 10a8 8 0 1 1 16 0ZM15 10a3 3 0 1 1-6 0 3 3 0 1 1 6 0Z',
    'Sports & events': 'M9 2h6m-3 0v3m6 2 2-2m-8 5v4l3 1m5 0a8 8 0 1 1-16-3 8 8 0 0 1 16 3Z',
    'Commerce': 'M4 8h16l1 11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2ZM8 11V7a4 4 0 1 1 8 0v4',
    'Warranty': 'M12 2 4 5v6q0 7 8 11 8-4 8-11V5ZM8 12l3 3 5-6',
}


store_urls = {
    'play': re.compile(r'https://play\.google\.com/store/apps/details\?id=[\w.]+(?:&hl=[\w-]+)?', re.ASCII),
    'apple': re.compile(r'https://apps\.apple\.com/[a-z]{2}/app/[\w-]+/id[0-9]+', re.ASCII),
}


def app_links(app):
    name = escape(app['name'])
    links = []
    for key, label in [('play', 'Google Play'), ('apple', 'App Store')]:
        if app.get(key):
            if not store_urls[key].fullmatch(app[key]):
                raise ValueError(f'Expected a direct HTTPS {label} listing for {name}')
            links.append(f'<a href="{escape(app[key])}" aria-label="{label} — {name}">'
                         f'{label} <span aria-hidden="true">↗</span></a>')
    return f'<li><span>{name}</span><div>{"".join(links)}</div></li>'


def card(group):
    apps = group['apps']
    label = group['filter']
    feature = '<span class="eyebrow">Featured work</span>' if group.get('featured') else ''
    tags = dict.fromkeys(group['contributions'] + [tag for app in apps for tag in app['contributions']])
    contribution = ''
    if tags:
        items = ''.join(f'<li>{escape(tag)}</li>' for tag in tags)
        contribution = f'<div class="role-tags"><ul aria-label="My contributions">{items}</ul></div>'
    related = 'Related app' if len(apps) == 1 else 'Related apps'
    return f"""
<article class="project" data-category="{escape(label)}">
<div class="discipline">
<svg aria-hidden="true" viewBox="0 0 24 24"><path d="{icons[label]}"/></svg>
{feature}
<h3>{escape(group['title'])}</h3>
</div>
<div class="challenge">
<p class="work-story">{escape(group['work'])}</p>
<p>{escape(group['challenge'])}</p>
{contribution}
<details>
<summary>{related} ({len(apps)})<span class="sr-only"> for {escape(group['title'])}</span></summary>
<ul class="stores">{''.join(map(app_links, apps))}</ul>
</details>
</div>
</article>"""


def check_theme_policy(layout):
    # Keep the pre-paint theme script compatible with Firebase's CSP.
    script, = re.findall(r'<script>(.*?)</script>', layout, re.S)
    digest = base64.b64encode(hashlib.sha256(script.encode()).digest()).decode()
    hosting = json.loads(Path('firebase.json').read_text())['hosting']
    policy = next(h['value'] for rule in hosting['headers'] if rule['source'] == '**'
                  for h in rule['headers'] if h['key'] == 'Content-Security-Policy')
    if f"'sha256-{digest}'" not in policy:
        raise ValueError(f"Review the theme script before updating firebase.json to 'sha256-{digest}'")


groups = json.loads(Path('projects.json').read_text())
for group in groups:
    if any(type(app['hidden']) is not bool for app in group['apps']):
        raise ValueError('Use true or false for each app visibility flag')
    group['apps'] = [app for app in group['apps'] if not app['hidden']]
groups = [group for group in groups if group['apps']]
categories = ['All', *(escape(group['filter']) for group in groups)]
filters = ''.join(f'<button aria-pressed="{str(c == "All").lower()}">{c}</button>' for c in categories)
home = Template(Path('source/home.html').read_text()).substitute(
    phone=Path('source/phone.html').read_text(),
    filters=filters, cards=''.join(map(card, groups)),
    profile=Path('source/profile.html').read_text())
layout = Template(Path('source/layout.html').read_text())
check_theme_policy(layout.template)
page = layout.substitute(
    title='Hiran M — Flutter &amp; Mobile Engineer',
    description='Hiran M is a Flutter engineer in India with experience across 20+ Android and iOS apps, including real-time calling, location tracking and live sports.',
    content=home, base='', home='')

output = Path('dist')
assets = ['index.html', 'style.css', 'app.js', 'favicon.svg']
if output.is_symlink() or any(Path(asset).is_symlink() for asset in assets):
    raise ValueError('The hosting directory and public assets must not be symbolic links.')
output.mkdir(exist_ok=True)
if any(item.name not in assets or item.is_symlink() or not item.is_file() for item in output.iterdir()):
    raise ValueError('Unexpected files in dist. Move them outside the hosting directory before publishing.')
Path('index.html').write_text(page)
for asset in assets:
    copy2(asset, output)
