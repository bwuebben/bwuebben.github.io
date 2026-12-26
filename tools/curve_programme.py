"""Build the cross-programme guide without changing papers' existing subject homes."""
from hashlib import sha256
from html import escape
from math import cos, pi, sin, tau
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
SLUG = "curves-particles-and-symmetry"
INTRODUCTIONS = (SLUG, "what-belongs-to-a-curve")
FEATURED = [
    ("framed-wall-scattering", "What a disappearing particle leaves behind"),
    ("all-orders-circle-exchange", "The identity a mirror duality must explain"),
    ("integral-generators-threefold-curves", "Why the elementary contributions are integral"),
    ("genus-two-double", "Ten geometric classes on a double curve"),
    ("dirac-hilbert-schemes", "Normalizable states on the resolved space"),
    ("witten-genus-two-double", "Why spin raising needs a filtration"),
    ("ordinary-classes-hilbert-schemes", "The singlet detected at infinity"),
    ("two-quaternionic-branches", "When two transverse vacua give no bound state"),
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


def flight_plot(signed):
    """Limiting law in the long-flight experiment, in the units of section 1."""
    mode = "signed" if signed else "speed"
    title = ("The two states escape on opposite rays" if signed
             else "The two speed distributions coincide")
    desc = ("The negative half belongs to A and the positive half to B." if signed
            else "Both states have the same probability density at every speed.")
    desc += " On each occupied ray the density at speed v is 4 divided by the product of pi and the square of (1 plus v squared)."
    legend = "Signed velocity in field space" if signed else "Speed in field space"
    left, right, base = 41, 485, 172
    origin = (left + right) / 2 if signed else left
    width = (right - origin) / 3
    scale = 117
    def y(v):
        return base - scale * 4 / (pi * (1 + v*v)**2)

    drawing = [f'''<svg viewBox="0 0 512 227" role="img" aria-labelledby="{mode}-title {mode}-desc" xmlns="http://www.w3.org/2000/svg">
<title id="{mode}-title">{title}</title><desc id="{mode}-desc">{desc}</desc>
<text class="axis-label" x="8" y="13">Probability density</text>''']
    for value in (0.5, 1):
        row = base - scale * value
        drawing.append(f'<path class="grid" d="M{left} {row}H{right}"/><text x="{left-8}" y="{row+5}" text-anchor="end">{value}</text>')

    for state, sign in [('a', -1 if signed else 1), ('b', 1)]:
        pts = [(origin + sign * width * n / 60, y(n / 60)) for n in range(181)]
        curve = 'M' + ' '.join(f'{x:.2f},{v:.2f}' for x, v in pts)
        # Oppositely ruled fills keep the two distributions distinct in print.
        ident = f"{mode}-{state}"
        angle = -32 if state == 'a' else 32
        drawing.append(f'''<g class="state-{state}">
<defs><pattern id="{ident}" width="5" height="5" patternUnits="userSpaceOnUse" patternTransform="rotate({angle})"><path d="M0 0V5" stroke="currentColor" stroke-width="2.1"/></pattern></defs>
<path d="{curve}V{base}H{origin}Z" fill="currentColor" opacity=".08"/>
<path d="{curve}V{base}H{origin}Z" fill="url(#{ident})" opacity=".58"/>
<path d="{curve}" fill="none" stroke="currentColor" stroke-width="2.8" class="density"/>
</g>''')
    drawing.append(f'<path class="axis" d="M{left} {base}H{right}M{origin} {base}V{y(0):.2f}"/>')
    for index in range(-3 if signed else 0, 4):
        x = origin + width * index
        tick = str(index).replace('-', '−')
        drawing.append(f'<path class="axis" d="M{x} {base}v5"/><text x="{x}" y="{base+21}" text-anchor="middle">{tick}</text>')
    drawing.append(f'<text x="263" y="220" text-anchor="middle" class="axis-label">{legend} (scaled)</text>')
    if signed:
        drawing.append('''<g class="state-a"><text class="curve-label" x="133" y="91">A</text><path d="M184 85H160m7 -6l-7 6 7 6" class="arrow-line"/></g>
<g class="state-b"><text class="curve-label" x="378" y="91">B</text><path d="M340 85H364m-7 -6l7 6 -7 6" class="arrow-line"/></g>''')
    else:
        drawing.append('''<text class="curve-label" x="255" y="91"><tspan class="state-a">A</tspan> and <tspan class="state-b">B</tspan></text>
<path class="axis" d="M239 85H182L146 106"/>''')
    drawing.append("</svg>")
    return '\n'.join(drawing)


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
    body = body.replace("{{SPEED}}", flight_plot(False)).replace("{{DIRECTION}}", flight_plot(True))
    body = body.replace("{{PAPER_GROUPS}}", paper_groups(papers, subject_groups))

    def asset(ext):
        name = f"assets/{SLUG}.{ext}"
        return f'/{name}?v={sha256((ROOT / name).read_bytes()).hexdigest()[:12]}'

    page(f"research/{SLUG}/index.html", "Curves, Particles and Symmetry",
         "How are new particles born? A scattering experiment and three conjectures about wrapped membranes, mirror symmetry and the geometric origin of spin.",
         body, extra=f'<link rel="stylesheet" href="{asset("css")}">\n<script defer src="{asset("js")}"></script>',
         cls="curve-programme")
