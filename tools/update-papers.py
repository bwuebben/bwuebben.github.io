#!/usr/bin/env python3
"""Generate individual paper pages from verified public-manuscript metadata.

No third-party Python dependencies. PDF retrieval is explicit and only accepts
the checksum recorded in the reviewed catalogue; it never imports a new revision
or changes archive/ORCID records automatically.
"""
import argparse
import datetime as dt
import hashlib
import html
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import string
import subprocess
import sys
import urllib.request
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
BASE = 'https://bwuebben.github.io'
SHARED = re.compile(r'<!-- site:(navigation|styles) -->.*?<!-- /site:\1 -->', re.S)
ENTRY = re.compile(r'(<li(?:\s+id="([^"]+)")?>)(\s*<span class="entry-title"><a href=")([^\"]+)(">(.*?)</a></span>)(.*?</li>)', re.S)
ZENODO_LINK = re.compile(r'<a href="https://(?:zenodo\.org/records/\d+|(?:doi\.org/|zenodo\.org/doi/)10\.5281/zenodo\.\d+)">Zenodo:\d+</a>')
SITEMAP = 'http://www.sitemaps.org/schemas/sitemap/0.9'


class PlainText(HTMLParser):
    def __init__(self, source):
        super().__init__()
        self.parts = []
        self.feed(source)

    def handle_data(self, value):
        self.parts.append(value)


def text(source):
    return ' '.join(''.join(PlainText(source).parts).split())


def esc(value):
    return html.escape(str(value), quote=True)


def pretty_date(value):
    if len(value) == 4:
        return value
    if len(value) == 7:
        return dt.date.fromisoformat(value + '-01').strftime('%B %Y')
    date = dt.date.fromisoformat(value)
    return f'{date.day} {date:%B %Y}'


def shared_blank(source):
    return SHARED.sub(lambda m: f'<!-- site:{m[1]} -->\n<!-- /site:{m[1]} -->', source)


def validate(papers):
    for field in ('slug', 'catalogue_title', 'catalogue_anchor'):
        values = [p[field] for p in papers]
        if len(values) != len(set(values)):
            raise ValueError(f'Duplicate {field}')
    for p in papers:
        if not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', p['slug']):
            raise ValueError(f'Invalid slug: {p["slug"]}')
        for field in ('title', 'authors', 'abstract_html', 'abstract_source', 'publication_date'):
            if not p.get(field):
                raise ValueError(f'{p["slug"]}: missing {field}')
        if '<p>' not in p['abstract_html'] or re.search(r'<(?:script|iframe)|\bon\w+\s*=', p['abstract_html'], re.I):
            raise ValueError(f'{p["slug"]}: invalid abstract markup')
        pretty_date(p['publication_date'])
        if p.get('revision_date'):
            pretty_date(p['revision_date'])
            if p['revision_date'] < p['publication_date']:
                raise ValueError(f'{p["slug"]}: revision predates publication')
        if p.get('citation_doi') and p['citation_doi'] != (p.get('archive') or {}).get('doi'):
            raise ValueError(f'{p["slug"]}: unexpected citation DOI')
        archive = p.get('archive') or {}
        if archive.get('name') == 'Zenodo':
            concept = archive.get('doi', '')
            edition = archive.get('version_doi', '')
            if not all(re.fullmatch(r'10\.5281/zenodo\.\d+', value) for value in (concept, edition)) or concept == edition:
                raise ValueError(f'{p["slug"]}: provide distinct Zenodo concept and edition DOIs')
            resolver = 'https://zenodo.org/doi/' if p.get('citation_doi_pending') else 'https://doi.org/'
            if p.get('citation_doi') != concept or archive.get('url') != resolver + concept:
                raise ValueError(f'{p["slug"]}: Zenodo citations and reading links must use the concept DOI')
        if p.get('citation_doi_pending') and (not p.get('citation_doi') or (p.get('archive') or {}).get('name') not in ('arXiv', 'Zenodo')):
            raise ValueError(f'{p["slug"]}: pending DOI requires an arXiv or Zenodo citation')
        if not p.get('pdf') and not p.get('pdf_pending_reason'):
            raise ValueError(f'{p["slug"]}: missing PDF or explicit archive-only reason')
        if not p.get('pdf') and not p.get('archive'):
            raise ValueError(f'{p["slug"]}: a paper needs a PDF or a public archive reading link')
        if p.get('pdf'):
            pdf = p['pdf']
            if not re.fullmatch(r'[a-f0-9]{64}', pdf['sha256']):
                raise ValueError(f'{p["slug"]}: invalid PDF checksum')
            if pdf['size_bytes'] > 5_000_000:
                raise ValueError(f'{p["slug"]}: PDF exceeds Scholar size limit')
            if not pdf['download_url'].startswith('https://'):
                raise ValueError(f'{p["slug"]}: PDF source must use HTTPS')


def pdf_bytes(p, fetch):
    target = ROOT / 'papers' / p['slug'] / 'paper.pdf'
    expected = p['pdf']
    if not target.exists() and fetch:
        request = urllib.request.Request(expected['download_url'], headers={'User-Agent': 'Wuebben-paper-pages/1.0'})
        with urllib.request.urlopen(request, timeout=60) as response:
            data = response.read(5_000_001)
    elif target.exists():
        data = target.read_bytes()
    else:
        raise ValueError(f'{target.relative_to(ROOT)} missing; use --fetch-pdfs to retrieve the verified version')
    if not data.startswith(b'%PDF-') or hashlib.sha256(data).hexdigest() != expected['sha256'] or len(data) != expected['size_bytes']:
        raise ValueError(f'{p["slug"]}: PDF does not match reviewed metadata; refusing to overwrite or publish it')
    return target, data


def research_contexts():
    """Each paper's home guide and programme section, taken from the guide builder itself."""
    import importlib.util
    spec = importlib.util.spec_from_file_location('build_editorial', ROOT / 'tools/build-editorial.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    contexts = module.paper_contexts()
    from physics_guide import destinations
    for slug, url in destinations().items():
        contexts[slug]['physics_guide'] = url
    from curve_programme import FEATURED, INTRODUCTIONS, SLUG
    # Preserve the original reading routes when the featured selection changes.
    linked = {slug for slug, _ in FEATURED} | set(INTRODUCTIONS)
    for slug in linked | {'circle-exchange-before-index', 'fan-symmetries-exceptional-collections', 'integral-local-series', 'prescribed-cycles', 'elementary-characters', 'del-pezzo-periods', 'hitchin-dirac-three-points', 'hilbert-chow-hooks', 'rigid-elliptic-node', 'witten-genus-two-double', 'balanced-genus-two-triple', 'ordinary-classes-hilbert-schemes', 'adhm-abjm-bethe-vacua', 'stable-pair-bethe-families', 'jacobian-stable-pair-zero', 'transverse-spectral-pairs', 'small-eigenvalues-hilbert-schemes', 'bagger-lambert-stability', 'opposite-flags-genus-two', 'compact-lifts-genus-two', 'exterior-sphere-correlators', 'two-quaternionic-branches'}:
        contexts[slug]['curve_guide'] = f'/research/{SLUG}/'
    # Use the series number, independent of reading order or editorial rank.
    atlas = json.loads((ROOT / 'data/stability-degeneration-atlas.json').read_text())
    for item in atlas['papers']:
        contexts[item['slug']]['atlas_id'] = item['id']
    for anchor, title, slugs in [
        ('family', 'The hidden point', ['all-orders-circle-exchange']),
        ('weights', 'Two circle actions', ['geometric-universal-curve-product',
            'integral-generators-threefold-curves', 'triple-curves-unbounded-denominators']),
        ('fraction', 'The compact fraction', ['universal-integrality-counterexample']),
        ('sheets', 'The fixed sheet', ['spectral-cover-poles', 'spectral-cubic-crossing-formula']),
    ]:
        for slug in slugs:
            contexts[slug]['count_experiment'] = (anchor, title)
    return contexts


def context_line(c):
    link = f'<a href="../..{esc(c["url"])}">{esc(c["section"] or c["guide"])}</a>'
    detail = esc(c['guide']) if c['section'] else ''
    if c['status']:
        detail += f' · <span class="paper-context-status">{esc(c["status"])}</span>'
    if 'atlas_id' in c:
        number = c['atlas_id']
        link += (f' · <a href="../../research/geometry/quantitative-moduli/atlas/#paper-guide-{number:02}">'
                 f'Paper {number} in the Stability &amp; Degeneration atlas</a>')
    if 'companion_guide' in c:
        url, title = c['companion_guide']
        link += f' · <a href="../..{esc(url)}">{esc(title)}</a>'
    if 'curve_guide' in c:
        link += f' · <a href="../..{esc(c["curve_guide"])}">Curves, Particles and Symmetry</a>'
    if 'physics_guide' in c:
        link += f' · <a href="../..{esc(c["physics_guide"])}">Theoretical physics</a>'
    if 'count_experiment' in c:
        anchor, title = c['count_experiment']
        link += f' · <a href="../../numerical-count/#{anchor}">{esc(title)} (interactive)</a>'
    return f'    <p class="paper-context">In the research guides: {link}' + (f'<span class="paper-context-detail">{detail}</span>' if detail else '') + '</p>'


def reading_section(paper, choices, by_slug, context):
    """Write recommendations using the displayed manuscript titles, retaining all other links."""
    seen = {context['url']}
    rows = []
    for choice in choices:
        target = choice['paper']
        url = f'/papers/{target}/'
        reason = choice['reason'].strip()
        if target not in by_slug or target == paper['slug'] or url in seen or not reason:
            raise ValueError(f'{paper["slug"]}: invalid reading suggestion for {target}')
        seen.add(url)
        rows.append(f'        <li><a href="{url}">{esc(by_slug[target]["title"])}</a>\n'
                    f'          <p>{esc(reason)}</p></li>')
    extra = []
    for item in paper['related']:
        url = item['url']
        href = url[len(BASE):] if url.startswith(BASE + '/') else url
        if href not in seen:
            extra.append(f'          <li><a href="{esc(href)}">{esc(item["label"])}</a></li>')
            seen.add(href)
    if not rows and not extra:
        return ''
    lines = ['    <section class="paper-reading" aria-labelledby="where-next">',
             '      <h2 id="where-next">Where to go next</h2>']
    if rows:
        lines.extend(['      <ul class="paper-suggestions">', *rows, '      </ul>'])
    if extra:
        if rows:
            lines.extend(['      <details>', '        <summary>More related reading</summary>'])
        lines.extend(['        <ul class="paper-related">', *extra, '        </ul>'])
        if rows:
            lines.append('      </details>')
    return '\n'.join([*lines, '    </section>'])


def render(p, template, css_version, context, reading):
    canonical = f'{BASE}/papers/{p["slug"]}/'
    author_names = ', '.join(a['name'] for a in p['authors'])
    metas = [('citation_title', p['title'])]
    metas += [('citation_author', a['name']) for a in p['authors']]
    date = p['publication_date']
    metas.append(('citation_publication_date', date.replace('-', '/') if len(date) == 10 else date[:4]))
    if p.get('pdf'):
        metas.append(('citation_pdf_url', canonical + 'paper.pdf'))
    if p.get('citation_doi'):
        metas.append(('citation_doi', p['citation_doi']))
    metas.append(('citation_language', 'en'))
    citation_meta = '\n'.join(f'<meta name="{name}" content="{esc(value)}">' for name, value in metas)
    authors = ', '.join(f'<a href="{esc(a["orcid"])}" rel="author"><span class="citation_author">{esc(a["name"])}</span> <span class="paper-orcid">ORCID ↗</span></a>' if a.get('orcid') else f'<span class="citation_author">{esc(a["name"])}</span>' for a in p['authors'])
    dates = f'<span>{esc(p["status"])} · <time datetime="{date}">{pretty_date(date)}</time></span>'
    if p.get('revision_date') and p['revision_date'] != date:
        revised = p['revision_date']
        dates += f'<span class="date-separator" aria-hidden="true"> · </span><span>Revised <time datetime="{revised}">{pretty_date(revised)}</time></span>'
    pdf = p.get('pdf')
    archive = p.get('archive')
    archive_link = f'<a class="paper-download" href="{esc(archive["url"])}">Read on {esc(archive["name"])} <span aria-hidden="true">&nbsp;↗</span></a>' if archive else ''
    earlier = p.get('archive_is_earlier_version', False)
    if earlier and not (pdf and archive and p.get('revision_date')):
        raise ValueError(f'{p["slug"]}: an earlier archive requires a dated revision and a local PDF')
    if pdf and archive and not earlier and archive['name'] in ('arXiv', 'SSRN'):
        # Lead with the archive, but keep the hosted copy linked so crawlers find the PDF.
        read_link = archive_link + f'\n        <span class="paper-file-detail"><a href="paper.pdf">PDF on this site</a> · {pdf["pages"]} pages · {round(pdf["size_bytes"] / 1000):,} KB</span>'
    elif pdf:
        read_link = f'<a class="paper-download" href="paper.pdf">Read paper (PDF) <span aria-hidden="true">&nbsp;↗</span></a>\n        <span class="paper-file-detail">{pdf["pages"]} pages · {round(pdf["size_bytes"] / 1000):,} KB</span>'
    else:
        read_link = archive_link
    resources = list(p['resources'])
    if archive:
        identifier = archive['doi'].split('/')[-1].split('.', 1)[1] if archive['name'] in ('SSRN', 'arXiv', 'Zenodo') else archive['url'].rstrip('/').split('/')[-1]
        label = archive['name'] + ':' + identifier
        resources.append({'label': label + (' (earlier version)' if earlier else ''), 'url': archive['url']})
    links = '\n'.join(f'        <li><a href="{esc(r["url"])}">{esc(r["label"])}</a></li>' for r in resources)
    year = (p.get('revision_date') or date)[:4]
    citation_url = 'https://doi.org/' + p['citation_doi'] if p.get('citation_doi') else canonical
    citation_label = 'doi:' + p['citation_doi'] if p.get('citation_doi') else 'Current manuscript'
    if p.get('citation_doi_pending'):
        citation_url = archive['url']
        citation_label = archive['name'] + ':' + identifier
    citation_link = f'<a href="{esc(citation_url)}">{esc(citation_label)}</a>'
    if p.get('citation_doi_pending'):
        citation_link += f' · doi:{esc(p["citation_doi"])} (registration pending)'
    citation_status = p['status']
    if p.get('revision_date'):
        citation_status += ', revised ' + pretty_date(p['revision_date'])
    structured = {'@context': 'https://schema.org', '@type': 'ScholarlyArticle', 'headline': p['title'], 'url': canonical, 'author': [{'@type': 'Person', 'name': a['name'], 'sameAs': a['orcid']} for a in p['authors']], 'datePublished': date, 'inLanguage': 'en', 'isAccessibleForFree': True}
    if p.get('revision_date'):
        structured['dateModified'] = p['revision_date']
    if pdf:
        structured['encoding'] = {'@type': 'MediaObject', 'contentUrl': canonical + 'paper.pdf', 'encodingFormat': 'application/pdf'}
    if p.get('citation_doi'):
        structured['identifier'] = p['citation_doi']
    series_line = f'      <p class="paper-series-label">{esc(p["label"])}</p>\n' if p["label"] else ''
    page = template.substitute(
        title=esc(p['title']), author_names=esc(author_names), canonical=canonical,
        favicon=(ROOT / 'templates/favicon.html').read_text().strip(),
        description=esc(f'{p["title"]}. Research by {author_names}. Full abstract, manuscript, and citation.'),
        citation_meta=citation_meta, structured_data=json.dumps(structured, ensure_ascii=False).replace('</', '<\\/'),
        paper_css_version=css_version, catalogue_anchor=esc(p['catalogue_anchor']), series_line=series_line,
        authors=authors, dates=dates, read_link=read_link, abstract_html=p['abstract_html'],
        status_note=f'\n      <p class="paper-status-note">{esc(p["status_note"])}</p>' if p.get('status_note') else '',
        resources=links, citation_status=esc(p['status']), year=year,
        citation_link=citation_link, reading=reading,
        context=context_line(context))
    bib_title = p.get('bibtex_title', p['title'])
    for char in ('&', '%', '#', '_'):
        bib_title = bib_title.replace(char, '\\' + char)
    bib = '@misc{Wuebben' + year + '-' + p['slug'] + ',\n'
    bib += '  author = {' + ' and '.join(a['name'] for a in p['authors']) + '},\n'
    bib += '  title = {{' + bib_title + '}},\n  year = {' + year + '},\n'
    if p.get('citation_doi'):
        bib += '  doi = {' + p['citation_doi'] + '},\n'
    bib += '  url = {' + citation_url + '},\n  note = {' + citation_status + '}\n}\n'
    return page, bib


def catalogue(source, papers):
    by_title = {p['catalogue_title']: p for p in papers}
    seen = []
    def entry(m):
        name = text(m[6])
        if name not in by_title:
            raise ValueError(f'Unregistered catalogue entry: {name}')
        p = by_title[name]
        if m[2] and m[2] != p['catalogue_anchor']:
            raise ValueError(f'{p["slug"]}: existing catalogue anchor changed')
        seen.append(p['slug'])
        detail = m[7]
        archive = p.get('archive') or {}
        if archive.get('name') == 'Zenodo':
            number = archive['doi'].rsplit('.', 1)[1]
            link = f'<a href="{esc(archive["url"])}">Zenodo:{number}</a>'
            detail, count = ZENODO_LINK.subn(link, detail)
            if count != 1:
                raise ValueError(f'{p["slug"]}: expected one Zenodo catalogue link')
        return f'<li id="{esc(p["catalogue_anchor"])}">' + m[3] + p['slug'] + '/' + m[5] + detail
    result = ENTRY.sub(entry, source)
    if len(seen) != len(papers) or len(set(seen)) != len(seen):
        raise ValueError('Catalogue and paper manifest do not match one to one')
    return result


def sitemap(source, papers):
    ET.register_namespace('', SITEMAP)
    ET.register_namespace('image', 'http://www.google.com/schemas/sitemap-image/1.1')
    tree = ET.fromstring(source)
    for entry in list(tree):
        loc = entry.find(f'{{{SITEMAP}}}loc')
        if loc is not None and loc.text.startswith(BASE + '/papers/') and loc.text != BASE + '/papers/':
            tree.remove(entry)
    for slug in ['mathematics-ranking', 'physics-ranking', *(p['slug'] for p in papers)]:
        entry = ET.SubElement(tree, f'{{{SITEMAP}}}url')
        ET.SubElement(entry, f'{{{SITEMAP}}}loc').text = f'{BASE}/papers/{slug}/'
    ET.indent(tree, space='  ')
    return '<?xml version="1.0" encoding="UTF-8"?>\n' + ET.tostring(tree, encoding='unicode') + '\n'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='Verify pages, metadata, PDF hashes, catalogue, and sitemap without writing')
    parser.add_argument('--fetch-pdfs', action='store_true', help='Retrieve missing PDFs using reviewed URLs and checksums')
    args = parser.parse_args()
    if args.check and args.fetch_pdfs:
        parser.error('--check and --fetch-pdfs cannot be combined')
    data = json.loads((ROOT / 'data/papers.json').read_text())
    if data['schema_version'] != 1:
        raise ValueError('Unsupported paper manifest schema')
    papers = data['papers']
    validate(papers)
    template = string.Template((ROOT / 'templates/paper.html').read_text())
    css_version = hashlib.sha256((ROOT / 'assets/paper.css').read_bytes()).hexdigest()[:12]
    contexts = research_contexts()
    by_slug = {p['slug']: p for p in papers}
    suggestions = json.loads((ROOT / 'data/paper-reading.json').read_text())
    for slug, choices in suggestions.items():
        if slug not in by_slug or not 1 <= len(choices) <= 2:
            raise ValueError(f'{slug}: expected a known paper and one or two reading suggestions')
    pending = []
    for p in papers:
        directory = ROOT / 'papers' / p['slug']
        if p.get('pdf'):
            target, pdf = pdf_bytes(p, args.fetch_pdfs)
            if not target.exists():
                pending.append((target, pdf))
        context = contexts[p['slug']]
        reading = reading_section(p, suggestions.get(p['slug'], []), by_slug, context)
        page, bib = render(p, template, css_version, context, reading)
        existing = directory / 'index.html'
        if existing.exists():
            shared = {m[1]: m[0] for m in SHARED.finditer(existing.read_text())}
            page = SHARED.sub(lambda m: shared.get(m[1], m[0]), page)
        outputs = {'index.html': page, 'citation.bib': bib, 'record.json': json.dumps(p, ensure_ascii=False, indent=2) + '\n'}
        for name, content in outputs.items():
            target = directory / name
            if not target.exists() or target.read_text() != content:
                pending.append((target, content.encode()))
    index = ROOT / 'papers/index.html'
    updated = catalogue(index.read_text(), papers)
    if updated != index.read_text():
        pending.append((index, updated.encode()))
    sm = ROOT / 'sitemap.xml'
    updated = sitemap(sm.read_text(), papers)
    if updated != sm.read_text():
        pending.append((sm, updated.encode()))
    if args.check:
        if pending:
            for path, _ in pending:
                print('Stale:', path.relative_to(ROOT))
            return 1
    else:
        for path, content in pending:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(content)
    pdf_count = sum(bool(p.get('pdf')) for p in papers)
    print(f'{len(papers)} paper pages; {pdf_count} verified local PDFs; {len(papers) - pdf_count} archive-only reading links.')
    print(f'{len(pending)} generated files {"need updating" if args.check else "updated"}.')
    subprocess.run([sys.executable, str(ROOT / 'tools/build-compact-catalogue.py')] + (['--check'] if args.check else []), check=True)
    return 0


if __name__ == '__main__':
    try:
        raise SystemExit(main())
    except (ValueError, KeyError, OSError) as error:
        print(f'Paper page check failed: {error}', file=sys.stderr)
        raise SystemExit(1)
