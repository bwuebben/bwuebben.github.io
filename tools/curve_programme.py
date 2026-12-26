"""Build the cross-programme guide without changing papers' existing subject homes."""
from hashlib import sha256
from html import escape
from math import cos, sin, tau
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
SLUG = "curves-particles-and-symmetry"
INTRODUCTIONS = (SLUG, "what-belongs-to-a-curve")
FEATURED = [
    ("integral-generators-threefold-curves", "The algebraic foundation"),
    ("all-orders-circle-exchange", "The all-orders theorem"),
    ("circle-exchange-before-index", "The underlying geometric object in degree one"),
    ("fan-symmetries-exceptional-collections", "The equivariant quantum geometry foundation"),
    ("genus-two-double", "The geometric origin of the two gradings"),
    ("integral-local-series", "The balance question"),
    ("prescribed-cycles", "Interacting and moving curves"),
    ("dirac-hilbert-schemes", "The all-charge construction in the resolved model"),
]

# Reading order across subject guides. Keep the lecture and survey at the top of the page.
PAPER_GROUPS = [
    ("Universal counting and the search for integers", [
        "universal-integrality-counterexample",
        "triple-curves-unbounded-denominators",
        "antidiagonal-universal-curve-counting",
        "geometric-universal-curve-product",
        "integral-generators-threefold-curves",
        "universal-conifold-counting",
    ]),
    ("Circle exchange and its geometric origin", [
        "circle-exchange-local-curves",
        "refined-circle-exchange-local-curves",
        "quadratic-cubic-circle-exchange",
        "all-orders-circle-exchange",
        "circle-exchange-before-index",
        "framed-vertex-exchange",
        "hilbert-vertex-mirror",
    ]),
    ("Fan symmetries and mirror periods", [
        "fan-symmetries-exceptional-collections",
        "del-pezzo-periods",
    ]),
    ("Elementary states, gradings and spectral covers", [
        "elementary-characters",
        "genus-two-double",
        "dirac-hilbert-schemes",
        "framed-wall-scattering",
        "threshold-matrix-elements",
        "two-quaternionic-branches",
        "hitchin-dirac-three-points",
        "witten-genus-two-double",
        "balanced-genus-two-triple",
        "ordinary-classes-hilbert-schemes",
        "hilbert-chow-hooks",
        "spectral-cover-poles",
        "spectral-cubic-crossing-formula",
    ]),
    ("Balance, rigidity and the two normal directions", [
        "integral-local-series",
        "area-recovery-normal-bundles",
        "homology-super-rigid-operators",
        "normal-degrees-area",
        "isolated-curves-normal-degrees",
        "least-second-variation-covers",
    ]),
    ("Hilbert schemes, singular curves and specialization", [
        "derived-indecomposables-planar-curves",
        "proper-subcurves-plane-curve",
        "integral-hilbert-chow-multiple-curves",
        "length-exterior-degree-plane-curves",
        "one-mark-specialization",
        "integral-relations-nodal-curves",
        "stable-pairs-triple-curve",
    ]),
    ("Moving curves, compact threefolds and wall crossing", [
        "prescribed-cycles",
        "rigid-elliptic-node",
        "quintic-double-covers",
        "behrend-four-quintics",
        "branch-zero-cycles",
        "unramified-local-gw-wall-crossing",
        "branched-triples-local-wall-crossing",
        "spin-local-gw-of-curves",
    ]),
]


def ribbon():
    """Project a Möbius strip. The two edge polylines use the same angular samples."""
    def point(t, s):
        twist = t / 2 + .95
        radius = 169 + s * cos(twist)
        x = radius * sin(t)
        y = .53 * radius * cos(t) - .848 * s * sin(twist)
        return f"{262 + .965*x + .26*y:.1f},{171 - .26*x + .965*y:.1f}"

    def rail(s, n):
        return " ".join(point(tau*i/n, s) for i in range(n+1))

    # The ruled cross-sections end at the two lifts of a point on the core circle.
    ribs = " ".join(f"M{point(tau*i/112,-72)}L{point(tau*i/112,72)}" for i in range(112))
    mesh = " ".join("M" + rail(j*6, 96) for j in range(-11, 12) if j)
    a, b = rail(72, 192), rail(-72, 192)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 524 342" role="img" aria-label="A Möbius strip with two marked points at the ends of one cross-section">
<style>
.twist {{ --wine:#82302f; --ochre:#996223; --grid:#513125; --dot:#fbfaf8; --sea:#1a615f; }}
@media (prefers-color-scheme:dark) {{ .twist {{ --wine:#eda09a; --ochre:#edc183; --grid:#ece0c5; --dot:#16161a; --sea:#7fd1c2; }} }}
</style>
<g class="twist" fill="none" stroke-linejoin="round">
  <path d="M{a} {b}Z" fill="var(--ochre)" fill-opacity=".085" fill-rule="evenodd"/>
  <path d="{ribs}" stroke="var(--grid)" stroke-width=".68" opacity=".52"/>
  <path d="{mesh}" stroke="var(--wine)" stroke-width=".73" opacity=".77"/>
  <path d="M{rail(0, 144)}" stroke="var(--ochre)" stroke-width="1.7" stroke-dasharray="3 4"/>
  <g stroke-width="2.5">
    <polyline class="edge" points="{a}" stroke="var(--wine)"/>
    <polyline class="edge" points="{b}" stroke="var(--sea)"/>
  </g>
  <path class="cross-section" d="M{point(0,72)}L{point(0,-72)}" stroke="var(--ochre)" stroke-width="2.6"/>
  <g stroke="var(--dot)" stroke-width="2.5">
    <circle class="traveller" transform="translate({point(0,72)})" r="8.5" fill="var(--wine)"/>
    <path class="traveller" transform="translate({point(0,-72)})" d="M0 -11L11 0 0 11 -11 0Z" fill="var(--sea)"/>
  </g>
</g>
</svg>"""


def paper_groups(papers, subject_groups):
    """Check the reading list against the subject guides as the catalogue grows."""
    sections = {"universal-curve-counting", "equivariant-quantum-geometry", "topological-strings"}
    expected = {slug for groups in subject_groups.values() for _, section, members in groups
                if section in sections for slug in members} - set(INTRODUCTIONS)
    ordered = [slug for _, members in PAPER_GROUPS for slug in members]
    assert len(ordered) == len(set(ordered)), "Duplicate paper in the programme reading list"
    assert set(ordered) == expected, f"Check programme membership: {set(ordered) ^ expected}"
    assert {slug for slug, _ in FEATURED} <= expected
    sections_html = []
    for subject, members in PAPER_GROUPS:
        links = "".join(
            f'<li><a href="/papers/{slug}/">{escape(papers[slug]["title"])}</a></li>'
            for slug in members
        )
        sections_html.append(
            f'<section class="curve-biblio-section"><h3>{escape(subject)}</h3><ul>{links}</ul></section>'
        )
    return "".join(sections_html)


def build(page, papers, write, subject_groups):
    art = ribbon()
    write("assets/illustrations/twisted-ribbon.svg", art)
    source = (ROOT / f"content/{SLUG}.html").read_text()
    questions = re.findall(r'<section class="question" id="([^"]+)">.*?<h2>(.*?)</h2>', source, re.S)
    assert len(questions) == 7 and len(set(anchor for anchor, _ in questions)) == 7
    contents = "".join(f'<li><a href="#{anchor}">{title}</a></li>' for anchor, title in questions)
    studies = "".join(
        f'<li><a href="/papers/{slug}/"><span>{escape(role)}</span>'
        f'{escape(papers[slug]["title"])}&nbsp;<span aria-hidden="true">↗</span></a></li>'
        for slug, role in FEATURED
    )
    body = source.replace("{{RIBBON}}", art).replace("{{QUESTIONS}}", contents).replace("{{STUDIES}}", studies)
    body = body.replace("{{PAPER_GROUPS}}", paper_groups(papers, subject_groups))

    def asset(ext):
        name = f"assets/{SLUG}.{ext}"
        return f'/{name}?v={sha256((ROOT / name).read_bytes()).hexdigest()[:12]}'

    page(f"research/{SLUG}/index.html", "Curves, Particles and Symmetry",
         "Can we count particles by counting curves? A lecture, a mathematical survey and an animated film explore how string theory and M-theory connect the geometry of curves to particle physics.",
         body, extra=f'<link rel="stylesheet" href="{asset("css")}">\n<script defer src="{asset("js")}"></script>',
         cls="curve-programme")
