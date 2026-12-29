"""Reading routes across the existing subject guides."""
from hashlib import sha256
from html import escape
from pathlib import Path
from typing import NamedTuple

ROOT = Path(__file__).resolve().parents[1]
ROUTE = "/research/theoretical-physics/"


class Topic(NamedTuple):
    anchor: str
    subject: str
    papers: tuple
    further: tuple = ()


TOPICS = (
    Topic("threshold", "Supersymmetric quantum mechanics", (
        "four-bound-states-fi-wall",
        "framed-wall-scattering",
        "threshold-matrix-elements",
        "two-quaternionic-branches",
    )),
    Topic("particles", "Wrapped membranes and spin", (
        "curves-particles-and-symmetry",
        "dirac-hilbert-schemes",
        "witten-genus-two-double",
    ), (
        "what-belongs-to-a-curve",
        "genus-two-double",
        "hitchin-dirac-three-points",
        "balanced-genus-two-triple",
        "ordinary-classes-hilbert-schemes",
    )),
    Topic("circles", "Topological strings", (
        "circle-exchange-local-curves",
        "all-orders-circle-exchange",
        "circle-exchange-before-index",
    ), (
        "refined-circle-exchange-local-curves",
        "quadratic-cubic-circle-exchange",
        "jacobian-stable-pair-zero",
        "spectral-cover-poles",
        "spectral-cubic-crossing-formula",
        "transverse-spectral-pairs",
    )),
    Topic("vacua", "Gauge duality and mirror symmetry", (
        "adhm-abjm-bethe-vacua",
        "stable-pair-bethe-families",
        "exterior-sphere-correlators",
        "framed-vertex-exchange",
        "hilbert-vertex-mirror",
    )),
    Topic("photons", "M-theory on compact threefolds", (
        "compact-higgs-global-constraints",
        "compact-higgs-quantum-transition",
        "compact-higgs-finite-planck",
        "compact-higgs-magnetic-sheaves",
    ), (
        "cy-mixed-smoothing",
        "partial-smoothings-degree-six",
    )),
    Topic("scattering", "Heterotic strings on K3", (
        "heterotic-k3-enhancement",
    ), (
        "local-hym-reduction",
        "relative-metrics-reducible-yang-mills",
    )),
    Topic("radiation", "Black holes and quantum information", (
        "page-curve-not-enough",
        "page-curve-transition",
        "page-curve-higher-dimensions",
    ), (
        "hawking-to-marchenko-pastur",
        "informational-singularities",
    )),
)


def destinations():
    links = {}
    for topic in TOPICS:
        for slug in topic.papers + topic.further:
            if slug in links:
                raise ValueError(f"Repeated paper in theoretical physics guide: {slug}")
            links[slug] = ROUTE + "#" + topic.anchor
    return links


def build(page, by_slug, required):
    links = destinations()
    if missing := set(required) - links.keys():
        raise ValueError(f"Missing from theoretical physics guide: {sorted(missing)}")

    def readings(slugs):
        rows = []
        for slug in slugs:
            title = escape(by_slug[slug]["title"])
            rows.append(f'<li><a href="/papers/{slug}/">{title}</a></li>')
        return '<ul>' + '\n'.join(rows) + '</ul>'

    body = (ROOT / "content/theoretical-physics.html").read_text()
    nav = []
    for number, topic in enumerate(TOPICS, 1):
        subject = escape(topic.subject)
        nav.append(f'<li><a href="#{topic.anchor}"><span>{number:02}</span>{subject}</a></li>')
        header = f'''<section class="physics-topic" id="{topic.anchor}">
  <div class="physics-text">
    <p class="kicker"><span>{number:02}</span> {subject}</p>'''
        reading = f'''</div>
  <aside aria-label="{subject} papers">
    <h3>Papers in reading order</h3>{readings(topic.papers)}'''
        if topic.further:
            reading += f'<details><summary>Further reading</summary>{readings(topic.further)}</details>'
        reading += '</aside>\n</section>'
        opening = '{{' + topic.anchor + '}}'
        closing = '{{/' + topic.anchor + '}}'
        if body.count(opening) != 1 or body.count(closing) != 1:
            raise ValueError(f"Expected one section on {topic.anchor}")
        body = body.replace(opening, header).replace(closing, reading)
    body = body.replace("{{contents}}", "\n".join(nav))
    if "{{" in body:
        raise ValueError("Unresolved theoretical physics guide fragment")

    css = "assets/theoretical-physics.css"
    script = "assets/theoretical-physics.js"
    def version(asset):
        return sha256((ROOT / asset).read_bytes()).hexdigest()[:12]
    extra = (f'<link rel="stylesheet" href="/{css}?v={version(css)}">'
             f'<script src="/{script}?v={version(script)}" defer></script>')
    page(ROUTE.lstrip("/") + "index.html", "Theoretical physics",
         "A guide to my work on supersymmetric bound states, wrapped membranes, topological strings, gauge duality, compactification and black-hole information.",
         body, extra=extra, cls="physics-guide")
