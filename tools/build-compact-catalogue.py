#!/usr/bin/env python3
"""Build or check the compact Papers catalogue after generating paper pages."""
from collections import Counter
from pathlib import Path
import argparse
import hashlib
import html
import json
import re
import runpy
import subprocess
import sys

from catalogue_subjects import SERIES_GUIDES, catalogue_subjects, curve_counting_subjects

ROOT = Path(__file__).resolve().parents[1]
E = html.escape
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--check', action='store_true', help='Verify the catalogue and shared navigation without writing')
args = parser.parse_args()
original = (ROOT / 'papers/index.html').read_text()
source = original
editorial = runpy.run_path(str(ROOT / 'tools/build-editorial.py'))
papers = editorial['by_slug']
programs = editorial['programs']
entries = {m[1]: m[0] for m in re.finditer(r'<li id="([^"]+)">\s*<span class="entry-title">.*?</li>', source, re.S)}
assert set(entries) == {p['catalogue_anchor'] for p in papers.values()}

curve_guide = next(g for g in editorial['SUBGUIDES']['calabi-yau'] if g['slug'] == 'universal-curve-counting')
curve_subjects = curve_counting_subjects(curve_guide['groups'])
subjects = catalogue_subjects(programs, editorial['GROUPS'], curve_subjects)
home_program = {slug: p['slug'] for p in programs for slug in p['slugs']}
legacy_fields = {'calabi-yau': 'Calabi–Yau geometry', 'geometry': 'Geometry & moduli', 'physics': 'Theoretical physics',
                 'curve-counting': 'Curves, Particles and Symmetry'}
metadata = {'fields': [], 'papers': [], 'legacyFields': legacy_fields, 'curveSubjects': [s.key for s in curve_subjects]}
nav = [f'<a href="#catalogue-results" data-field="all" aria-current="true"><span>All papers</span><span>{len(papers)}</span></a>']
options = [f'<option value="all">All papers ({len(papers)})</option>']
sections = []


def search_dois(paper):
    """Include historical editions for lookup without changing the preferred citation."""
    archives = [paper.get('archive') or {}, *paper.get('archive_history', [])]
    return sorted({a[k] for a in archives for k in ('doi', 'version_doi') if a.get(k)})


def abstract_topics(paper):
    """Include key terms omitted by the short summaries without embedding full abstracts."""
    # Flattening a subscript such as a_i into "ai" would introduce a false match.
    prose = re.sub(r'<math\b.*?</math>', ' ', paper['abstract_html'], flags=re.S)
    text = html.unescape(re.sub(r'<[^>]+>', ' ', prose))
    topics = []
    if re.search(r'\b(?:LLMs?|large language models?)\b', text, re.I):
        topics.extend(['AI', 'LLM'])
    elif re.search(r'\b(?:AI|artificial intelligence)\b', text, re.I):
        topics.append('AI')
    if re.search(r'\b(?:ML|machine learning)\b', text, re.I):
        topics.append('ML')
    if re.search(r'\bM[-‐‑– ]theory\b', text, re.I):
        topics.append('M-theory')
    return ' '.join(topics)


for subject in subjects:
    key = subject.key
    label = E(subject.label)
    count = sum(len(slugs) for _, _, slugs in subject.groups)
    metadata['fields'].append({'id': key, 'label': subject.label})
    nav.append(f'<a href="#field-{key}" data-field="{key}"><span>{label}</span><span>{count}</span></a>')
    options.append(f'<option value="{key}">{label} ({count})</option>')
    parts = []
    for group_name, anchor, group_slugs in subject.groups:
        if group_name:
            anchor_attr = f' id="{anchor}"' if anchor else ''
            heading = E(group_name)
            if anchor in SERIES_GUIDES:
                heading = f'<a href="../research/{E(SERIES_GUIDES[anchor])}">{heading} <span aria-hidden="true">↗</span></a>'
            parts.append(f'<h3 class="series-heading"{anchor_attr}>{heading}</h3>')
        parts.append('<ul class="entries">')
        for slug in group_slugs:
            p = papers[slug]
            parts.append(entries[p['catalogue_anchor']])
            # Match the primary reading button on the individual paper page.
            archive = p.get('archive')
            if archive and (not p.get('pdf') or archive['name'] in ('arXiv', 'SSRN')):
                read_url, read_label = archive['url'], archive['name']
            else:
                read_url, read_label = slug + '/paper.pdf', 'PDF'
            topics = abstract_topics(p)
            metadata['papers'].append({
                'anchor': p['catalogue_anchor'], 'slug': slug, 'field': key, 'program': home_program[slug],
                'title': p['catalogue_title'], 'series': group_name or subject.label,
                'dois': search_dois(p),
                **({'topics': topics} if topics else {}),
                **({'full_title': p['title']} if p['title'] != p['catalogue_title'] else {}),
                'archive': archive['name'] if archive else 'No archive listed',
                'publication_date': p['publication_date'],
                'date': p.get('revision_date') or p['publication_date'],
                'revised': bool(p.get('revision_date')), 'status': p['status'],
                'read_url': read_url, 'read_label': read_label,
            })
        parts.append('</ul>')
    preserved = ''.join(f'<span id="{a}" class="catalogue-anchor"></span>' for a in subject.aliases)
    sections.append(f'''<section class="catalogue-field" id="field-{key}" data-field-section="{key}">
{preserved}<header class="field-heading"><div><h2>{label}</h2><p>{E(subject.description)}</p></div>
<a href="../research/{E(subject.guide)}">Reading guide <span aria-hidden="true">↗</span></a></header>
{''.join(parts)}</section>''')

assigned = Counter(p['slug'] for p in metadata['papers'])
missing = set(papers).difference(assigned)
duplicates = sorted(slug for slug, count in assigned.items() if count > 1)
if missing or duplicates:
    raise ValueError(f'Catalogue subject assignments: missing {sorted(missing)}, duplicated {duplicates}')
archive_names = sorted({p['archive'] for p in metadata['papers']}, key=str.casefold)
archive_sections = ''.join(f'''<section class="catalogue-field" data-archive="{E(name)}" hidden>
<header class="field-heading"><h2>{E(name)}</h2></header><ul class="entries"></ul></section>''' for name in archive_names)
subject_options = ''.join(options)
highlights = [
    f'<a class="catalogue-ranking-link" href="{subject}-ranking/">{title}&nbsp;<span aria-hidden="true">↗</span></a>'
    for subject, title in editorial['RANKING_LINKS']
]
body = f'''<main id="main" class="wrap paper-browser" tabindex="-1">
  <header class="masthead"><div class="catalogue-intro"><div><p class="catalogue-kicker">The research collection</p><h1>Papers.</h1></div>
<p>Open a title for its full abstract and manuscript.<br>{'<br>'.join(highlights)}</p></div></header>
<div class="catalogue-layout"><aside class="catalogue-sidebar"><nav aria-label="Browse papers by subject">
<p class="catalogue-kicker">Browse by subject</p>{''.join(nav)}</nav>
<label class="catalogue-mobile-field" for="catalogue-subject"><span class="catalogue-kicker">Browse by subject</span>
<span id="catalogue-selection" aria-hidden="true"></span><select id="catalogue-subject">{subject_options}</select></label>
<div class="catalogue-aside-note"><p>Looking for a way in?</p><a href="../research/">Read the research guides <span aria-hidden="true">↗</span></a>
<p class="aside-detail">The questions, connections and suggested reading orders behind the collection.</p></div>
<div class="catalogue-aside-note">{''.join(f'<p>{item}</p>' for item in highlights)}
<p class="aside-detail">These are the papers I consider among my most significant, with a brief account of each result.</p>
<a href="../research/theoretical-physics/">Theoretical physics by subject <span aria-hidden="true">↗</span></a></div></aside>
<div class="catalogue-content"><div class="catalogue-tools" hidden>
<div class="catalogue-search"><svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><circle cx="10.5" cy="10.5" r="6.5"/><path d="m16 16 5 5"/></svg>
<label class="visually-hidden" for="paper-search">Search titles, subjects, summaries, DOIs or archive numbers</label><input id="paper-search" type="search" placeholder="Search titles, topics or DOIs" autocomplete="off"><button type="button" id="clear-search" hidden aria-label="Clear search">×</button></div>
<div class="catalogue-toolbar"><p id="catalogue-count" role="status" aria-live="polite">All subjects · {len(papers)} papers</p>
<div class="catalogue-options"><label class="catalogue-summary-toggle"><input type="checkbox" id="show-summaries"> Show summaries</label>
<label class="visually-hidden" for="catalogue-sort">Sort papers</label><select id="catalogue-sort"><option value="programme">By subject</option><option value="original">Original publication date</option><option value="archive">By archive</option><option value="newest">Newest version</option><option value="title">Title A–Z</option></select></div></div></div>
<nav id="curve-reading" aria-label="Curves, Particles and Symmetry" hidden>
<a href="?subject=curve-counting" data-field="curve-counting">All six subjects</a>
<a href="../research/curves-particles-and-symmetry/">Programme guide <span aria-hidden="true">↗</span></a>
<a href="../research/curves-particles-and-symmetry/#conjectures">Three conjectures <span aria-hidden="true">↗</span></a>
</nav>
<div id="catalogue-results">{''.join(sections)}{archive_sections}</div>
<div id="catalogue-empty" hidden><h2>No papers found.</h2><p>Try a broader term or search across all subjects.</p><button type="button" id="reset-catalogue">Reset search and subjects</button></div>
</div></div><footer class="catalogue-footer"><span>Bernd Johannes Wuebben</span><a href="../research/">Research programmes ↗</a><a href="../about/">About &amp; contact</a><a href="../privacy/">Privacy</a></footer>
</main>'''
source = re.sub(r'<main\b.*?</main>', lambda _: body, source, count=1, flags=re.S)
source = re.sub(r'\n<link rel="stylesheet" href="../assets/catalogue-browser\.css[^\"]*">', '', source)
source = re.sub(r'\n<script(?: type="application/json" id="catalogue-data"| defer src="../assets/catalogue-browser\.js[^\"]*").*?</script>', '', source, flags=re.S)
css = hashlib.sha256((ROOT / 'assets/catalogue-browser.css').read_bytes()).hexdigest()[:12]
js = hashlib.sha256((ROOT / 'assets/catalogue-browser.js').read_bytes()).hexdigest()[:12]
source = source.replace('</head>', f'<link rel="stylesheet" href="../assets/catalogue-browser.css?v={css}">\n</head>')
encoded = json.dumps(metadata, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
source = source.replace('</body>', f'<script type="application/json" id="catalogue-data">{encoded}</script>\n<script defer src="../assets/catalogue-browser.js?v={js}"></script>\n</body>')
if args.check:
    if source != original:
        print('Stale: papers/index.html; run python3 tools/update-papers.py')
        raise SystemExit(1)
else:
    (ROOT / 'papers/index.html').write_text(source)
subprocess.run([sys.executable, str(ROOT / 'tools/update-site.py')] + (['--check'] if args.check else []), check=True)
print(f'{"Checked" if args.check else "Built"} compact catalogue: {len(papers)} unchanged entries, {len(subjects)} subjects.')
