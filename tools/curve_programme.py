"""Build the cross-programme guide without changing papers' existing subject homes."""
from hashlib import sha256
from html import escape
from math import atan2, cos, sin, sqrt, tan, tau
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
SLUG = "curves-particles-and-symmetry"
INTRODUCTIONS = (SLUG, "what-belongs-to-a-curve")
FEATURED = [
    ("genus-two-double", "Ten geometric classes on a double curve"),
    ("dirac-hilbert-schemes", "Normalizable states on the resolved space"),
    ("witten-genus-two-double", "Why spin raising needs a filtration"),
    ("framed-wall-scattering", "What a disappearing particle leaves behind"),
    ("integral-generators-threefold-curves", "Why the elementary contributions are integral"),
    ("all-orders-circle-exchange", "The identity a mirror duality must explain"),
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


def collision():
    """Project a real plane and the sphere of complex lines at the origin."""
    # Tilt the sphere so the real projective line is an ellipse in the drawing.
    tilt, height = .75, sqrt(1 - .75**2)
    mesh = []
    for i in range(25):
        lon = i * tau / 25
        # The visible part of each meridian starts at the limb.
        start = atan2(height * sin(lon), tilt)
        points = []
        for j in range(21):
            lat = start + (tau/4 - start) * j / 20
            x = 75 * cos(lon) * cos(lat)
            y = -75 * (tilt * sin(lon) * cos(lat) + height * sin(lat))
            points.append(f"{x:.2f},{y:.2f}")
        mesh.append('M' + ' '.join(points))
    for j in range(-8, 9):
        lat = j * tau / 38
        edge = tilt * tan(lat) / height
        if edge <= -1 or j == 0:
            continue
        # Visible latitudes are elliptical arcs, or full ellipses near the pole.
        r, y = 75 * cos(lat), -75 * height * sin(lat)
        if edge >= 1:
            mesh.append(f'M{-r:.2f},{y:.2f}a{r:.2f},{tilt*r:.2f} 0 1 0 {2*r:.2f},0a{r:.2f},{tilt*r:.2f} 0 1 0 {-2*r:.2f},0')
        else:
            x, vy = r * sqrt(1 - edge**2), y - tilt * r * edge
            mesh.append(f'M{-x:.2f},{vy:.2f}A{r:.2f},{tilt*r:.2f} 0 {int(edge>0)} 0 {x:.2f},{vy:.2f}')
    rings = ''.join(f'<ellipse rx="{i*25}" ry="{i*100/11:.2f}"/>' for i in range(1, 8))
    rays = []
    for i in range(20):
        angle = i * tau / 40
        x, y = 175 * cos(angle), 175 * 4/11 * sin(angle)
        rays.append(f'M{-x:.2f},{-y:.2f}L{x:.2f},{y:.2f}')
    # The initial picture also serves readers without JavaScript.
    theta = 26 * tau / 360
    dx, dy = 165 * cos(theta), -60 * sin(theta)
    mx, my = 75 * cos(2 * theta), -75 * tilt * sin(2 * theta)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 420 308" role="img" aria-labelledby="pair-title pair-desc">
  <title id="pair-title">The line along which two points meet</title>
  <desc id="pair-desc">Two red points in the plane lie on a line through the centre. The gold mark on the sphere represents that line, even when the points coincide.</desc>
  <defs>
    <radialGradient id="line-sphere" cx="50%" cy="50%" r="53%" fx="33%" fy="24%">
      <stop stop-color="var(--sphere-light)"/><stop offset="72%" stop-color="var(--sphere-mid)"/><stop offset="100%" stop-color="var(--sphere-edge)"/>
    </radialGradient>
  </defs>
  <g transform="translate(210 240)">
    <ellipse rx="175" ry="63.64" fill="var(--disc)" stroke="var(--rule)"/>
    <g fill="none" stroke="var(--ink-soft)" stroke-width=".7" opacity=".45">
      {rings}
      <path d="{''.join(rays)}"/>
    </g>
    <path d="M0 -77V0" stroke="var(--ink-soft)" stroke-width="1.2" stroke-dasharray="3 4"/>
    <g class="point-pair" fill="var(--accent)" stroke="var(--bg-panel)" stroke-width="2.2">
      <line x1="{-dx:.3f}" y1="{-dy:.3f}" x2="{dx:.3f}" y2="{dy:.3f}" stroke="var(--accent)"/>
      <circle cx="{-dx*.79:.3f}" cy="{-dy*.79:.3f}" r="7.7"/>
      <circle cx="{dx*.79:.3f}" cy="{dy*.79:.3f}" r="7.7"/>
    </g>
    <circle r="3.5" fill="var(--ink)" stroke="var(--bg-panel)" stroke-width="1.6"/>
  </g>
  <g transform="translate(210 86)">
    <circle r="75" fill="url(#line-sphere)" stroke="var(--sea)" stroke-width="1.3"/>
    <path d="{''.join(mesh)}" fill="none" stroke="var(--sea)" stroke-width=".84" opacity=".72"/>
    <path d="M-75 0A75 56.25 0 0 1 75 0" stroke="var(--gold)" stroke-width="2" stroke-dasharray="3 3" fill="none"/>
    <path d="M-75 0A75 56.25 0 0 0 75 0" stroke="var(--gold)" stroke-width="2.5" fill="none"/>
    <circle class="line-mark" cx="{mx:.3f}" cy="{my:.3f}" r="8" fill="var(--gold)" stroke="var(--bg-panel)" stroke-width="2.3"/>
  </g>
</svg>"""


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
    assert [anchor for anchor, _ in questions] == ["integers", "circles", "states", "spin", "membranes"]
    contents = "".join(f'<li><a href="#{anchor}">{title}</a></li>' for anchor, title in questions)
    studies = "".join(
        f'<li><a href="/papers/{slug}/"><span>{escape(role)}</span>'
        f'{escape(papers[slug]["title"])}&nbsp;<span aria-hidden="true">↗</span></a></li>'
        for slug, role in FEATURED
    )
    body = source.replace("{{RIBBON}}", art).replace("{{QUESTIONS}}", contents).replace("{{STUDIES}}", studies)
    body = body.replace("{{COLLISION}}", collision())
    body = body.replace("{{PAPER_GROUPS}}", paper_groups(papers, subject_groups))

    def asset(ext):
        name = f"assets/{SLUG}.{ext}"
        return f'/{name}?v={sha256((ROOT / name).read_bytes()).hexdigest()[:12]}'

    page(f"research/{SLUG}/index.html", "Curves, Particles and Symmetry",
         "How are new particles born? A genus-two curve taken twice gives ten geometric classes and a Dirac equation gives ten states. Have we been following the same ten states all along?",
         body, extra=f'<link rel="stylesheet" href="{asset("css")}">\n<script defer src="{asset("js")}"></script>',
         cls="curve-programme")
