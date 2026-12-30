"""Four themes with subject-specific links back from the paper catalogue."""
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


class Theme(NamedTuple):
    anchor: str
    title: str
    question: str
    topics: tuple


TOPICS = (
    Topic("threshold", "Supersymmetric quantum mechanics", (
        "four-bound-states-fi-wall",
        "framed-wall-scattering",
        "threshold-matrix-elements",
        "two-quaternionic-branches",
        "bagger-lambert-stability",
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
        "opposite-flags-genus-two",
        "compact-lifts-genus-two",
        "ordinary-classes-hilbert-schemes",
        "small-eigenvalues-hilbert-schemes",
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


THEMES = (
    Theme("geometry", "The geometric origin of particles and forces",
          "Can a particle’s charge depend on the shape of space far away?",
          ("photons", "scattering")),
    Theme("curves", "From curves to quantum states",
          "When do two membranes make one particle?",
          ("particles", "circles", "threshold")),
    Theme("duality", "Different theories, the same physics",
          "Can we follow a single quantum vacuum from one theory to the other?",
          ("vacua",)),
    Theme("black-holes", "Black holes and the fate of information",
          "Could we reconstruct what fell in from the radiation that comes out?",
          ("radiation",)),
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

    def reading_group(topic):
        subject = escape(topic.subject)
        group = (f'<div class="physics-reading" data-subject="{topic.anchor}">'
                 f'<h4>{subject}</h4>{readings(topic.papers)}')
        if topic.further:
            group += f'<details><summary>Further reading</summary>{readings(topic.further)}</details>'
        return group + '</div>'

    body = (ROOT / "content/theoretical-physics.html").read_text()
    topics = {topic.anchor: topic for topic in TOPICS}
    nav = []
    for number, theme in enumerate(THEMES, 1):
        title = escape(theme.title)
        nav.append(f'<li><a href="#{theme.anchor}"><span class="physics-numeral">{number:02}</span>'
                   f'<span>{title}<small>{escape(theme.question)}</small></span></a></li>')
        header = f'''<section class="physics-topic" id="{theme.anchor}" aria-labelledby="{theme.anchor}-title">
  <h2 id="{theme.anchor}-title"><span class="physics-numeral">{number:02}</span>{title}</h2>
  <div class="physics-text">'''
        reading = f'''</div>
  <aside aria-label="{title} papers">
    <h3 class="kicker">Papers in reading order</h3>'''
        for anchor in theme.topics:
            if body.count(f'id="{anchor}"') != 1:
                raise ValueError(f"Expected one reading destination for {anchor}")
            reading += reading_group(topics.pop(anchor))
        reading += '</aside>\n</section>'
        opening = '{{' + theme.anchor + '}}'
        closing = '{{/' + theme.anchor + '}}'
        if body.count(opening) != 1 or body.count(closing) != 1:
            raise ValueError(f"Expected one section on {theme.anchor}")
        body = body.replace(opening, header).replace(closing, reading)
    if topics:
        raise ValueError(f"Ungrouped physics topics: {sorted(topics)}")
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
         "Particles and forces in string theory and M-theory, the quantum states behind curve counts, duality in quantum field theory and the black hole information problem.",
         body, extra=extra, cls="physics-guide")
