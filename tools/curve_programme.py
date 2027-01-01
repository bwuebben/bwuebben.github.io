"""Build the cross-programme guide without changing papers' existing subject homes."""
from hashlib import sha256
from html import escape
from math import atan2, cos, erfc, exp, pi, sin, sqrt, tan, tau
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
SLUG = "curves-particles-and-symmetry"
INTRODUCTIONS = (SLUG, "what-belongs-to-a-curve")
READING_PAIRS = [
    ("Why are there integers, and where does symmetry enter?",
     ("integral-generators-threefold-curves", "Why the exponents are integers"),
     ("all-orders-circle-exchange", "When a counting variable becomes a rotation weight")),
    ("What do the integers count?",
     ("genus-two-double", "Ten classes on a curve counted twice"),
     ("dirac-hilbert-schemes", "Ten normalizable solutions with the same weights")),
    ("What does the agreement conceal?",
     ("witten-genus-two-double", "Why spin raising needs a filtration"),
     ("threshold-matrix-elements", "How the continuum changes a measurement between bound states")),
    ("What becomes of the particles?",
     ("framed-wall-scattering", "The six that escape and what their waves remember"),
     ("four-bound-states-fi-wall", "The four that stay bound and how to tell them apart")),
]
FEATURED = [paper for _, *pair in READING_PAIRS for paper in pair]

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
        "adhm-abjm-bethe-vacua",
        "stable-pair-bethe-families",
        "jacobian-stable-pair-zero",
        "ceresa-five-fixed-points",
        "exterior-sphere-correlators",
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
        "four-bound-states-fi-wall",
        "threshold-matrix-elements",
        "two-quaternionic-branches",
        "bagger-lambert-stability",
        "hitchin-dirac-three-points",
        "witten-genus-two-double",
        "balanced-genus-two-triple",
        "opposite-flags-genus-two",
        "compact-lifts-genus-two",
        "ordinary-classes-hilbert-schemes",
        "small-eigenvalues-hilbert-schemes",
        "hilbert-chow-hooks",
        "spectral-cover-poles",
        "spectral-cubic-crossing-formula",
        "transverse-spectral-pairs",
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


def torus():
    """Project the two circle parameters, keeping the visible half of each meridian."""
    R, r, tilt, height = 123, 44, .6, .8

    def point(t, p):
        radius = R + r*cos(p)
        return f'{radius*cos(t):.2f},{tilt*radius*sin(t)-height*r*sin(p):.2f}'

    def meridian(t, back=False, steps=16):
        # The outward normal faces us when height sin(t) cos(p) + tilt sin(p) > 0.
        start = atan2(-height*sin(t), tilt) + (tau/2 if back else 0)
        return 'M' + ' '.join(point(t, start + tau*i/(2*steps)) for i in range(steps+1))

    def latitude(p):
        radius, y = R + r*cos(p), -height*r*sin(p)
        a = f'{radius:.2f},{tilt*radius:.2f}'
        threshold = -tilt*sin(p)/height
        if threshold >= abs(cos(p)):
            return ''
        if threshold <= -abs(cos(p)):
            return f'M{-radius:.2f},{y:.2f}a{a} 0 1 0 {2*radius:.2f},0a{a} 0 1 0 {-2*radius:.2f},0'
        s = threshold / cos(p)
        x, v = radius*sqrt(1-s*s), y + radius*tilt*s
        return f'M{-x:.2f},{v:.2f}A{a} 0 {int(threshold<0)} {int(cos(p)<0)} {x:.2f},{v:.2f}'

    def rim(sign):
        # The two silhouettes are offsets of the projected central ellipse.
        points = []
        for i in range(96):
            t = tau*i/96
            d = sign*r / sqrt((tilt*cos(t))**2 + sin(t)**2)
            points.append(f'{(R+tilt*d)*cos(t):.2f},{(tilt*R+d)*sin(t):.2f}')
        return 'M' + ' '.join(points) + 'Z'

    mesh = ''.join(meridian(tau*i/64) for i in range(64))
    mesh += ''.join(latitude(tau*i/24) for i in range(24))
    # Place the marked meridian between two mesh lines.
    t = tau*9.5/64
    x, y = point(t, 0).split(',')
    return f"""<svg viewBox="0 0 420 260" role="img" aria-label="Two angles on a torus. The x circle goes around the hole and the y circle around the tube.">
        <defs>
          <linearGradient id="torus-light" x2="85%" y2="45%">
            <stop stop-color="var(--sea)" stop-opacity=".04"/>
            <stop offset="1" stop-color="var(--sea)" stop-opacity=".22"/>
          </linearGradient>
        </defs>
        <g transform="translate(210 127) rotate(-12.6)" fill="none" stroke-linejoin="round">
          <path d="{rim(1)}{rim(-1)}" fill-rule="evenodd" fill="url(#torus-light)" stroke="var(--grid)"/>
          <path d="{mesh}" stroke="var(--grid)" stroke-width=".7" opacity=".82"/>
          <g stroke-dasharray="6 6" stroke-width="1.5">
            <path d="M-167,0A167,100.2 0 0 1 167,0" stroke="var(--accent)"/>
            <path d="{meridian(t, True, 32)}" stroke="var(--sea)"/>
          </g>
          <path class="x-circle" d="{latitude(0)}" stroke="var(--accent)"/>
          <path class="y-circle" d="{meridian(t, steps=32)}" stroke="var(--sea)"/>
          <circle cx="{x}" cy="{y}" r="6" fill="var(--gold)" stroke="var(--bg)" stroke-width="2"/>
        </g>
        <text x="32" y="214" fill="var(--accent)">x</text>
        <text x="316" y="235" fill="var(--sea)">y</text>
      </svg>"""


def heat_plot(bound):
    """Finite-window heat difference on two rays, initially beta=16, R=1.

    Provide a complete static plate with no script. Each time slice uses a
    local origin so the script changes only the profile and detector position.
    See What belongs to a curve?, 5th edition, section 2.
    """
    tag, title = ("bound", "One bound state") if bound else ("free", "Continuum alone")
    beta, reach = 16, 1

    def tail(r, b, m):
        return exp(-2*m*r) * erfc(2*r/sqrt(b) - m*sqrt(b)/2) / 2

    def density(r, b):
        if not bound:
            return 4 * exp(-4*r*r/b) / sqrt(pi*b)
        return (4 * exp(-4*r*r/b-b/4) / sqrt(pi*b)
                + 2 * (tail(r, b, 1) - tail(r, b, -1)))

    captured = 1 - sum(tail(reach, beta, m) for m in ((1,-1) if bound else (0,0)))
    percent = f"{100*captured:.1f}%"
    rows = []
    for i in range(21):
        b = beta**(i/20)
        points = ' '.join(f'{j*4.5:g},{-44*density(j/20, b):.2f}' for j in range(81))
        profile = f"M{points}V0H0Z"
        rows.append(f'<path class="heat-slice" transform="translate({90-i*4.5:g} {3.6*i-72:.1f})" '
                    f'd="{profile}"/>')
    ticks = ''.join(f'<path d="M{90*i},0v6"/><text x="{90*i}" y="23">{i}</text>' for i in range(5))
    grid = ''.join(f'M{i*22.5:g} 0l90 -72' for i in range(17))
    return f"""<figure class="heat-plot heat-{tag}" data-model="{tag}">
      <figcaption>
        <h3>{title}</h3>
        <div class="heat-reading"><span>In range</span> <b>{percent}</b></div>
      </figcaption>
      <svg viewBox="0 0 490 249" role="img" aria-labelledby="{tag}-title {tag}-desc">
        <title id="{tag}-title">Heat density with {'one bound state' if bound else 'only scattering states'}</title>
        <desc id="{tag}-desc">At time 16, the detector covers one unit and sees {percent} of a total of one.</desc>
        <defs>
          <path id="{tag}-now" class="heat-profile" d="{profile}"/>
          <clipPath id="{tag}-window"><rect class="heat-window" x="0" y="-140" width="90" height="142"/></clipPath>
          <linearGradient id="{tag}-tint" x2="0" y2="1">
            <stop stop-color="currentColor" stop-opacity=".65"/>
            <stop offset="1" stop-color="currentColor" stop-opacity=".18"/>
          </linearGradient>
          <pattern id="{tag}-hatch" width="5" height="5" patternUnits="userSpaceOnUse" patternTransform="rotate(28)">
            <path d="M0 0V5" stroke="currentColor" stroke-width="1.2" opacity=".65"/>
          </pattern>
        </defs>
        <g transform="translate(19 211)">
          <path d="M0 0l90 -72h360l-90 72Z" class="heat-bed"/>
          <path d="{grid}" class="heat-grid"/>
          <g class="heat-history">{''.join(rows[:-1])}</g>
          <use href="#{tag}-now" class="heat-ghost"/>
          <g clip-path="url(#{tag}-window)">
            <use href="#{tag}-now" fill="url(#{tag}-tint)"/>
            <use href="#{tag}-now" fill="url(#{tag}-hatch)"/>
          </g>
          <use href="#{tag}-now" class="heat-outline"/>
          <text class="heat-note" x="450" y="-158" text-anchor="end" aria-hidden="true"></text>
          <g class="heat-axis">
            <path d="M0 0H452m-6 -4l6 4 -6 4"/>{ticks}
            <text x="428" y="23">Distance</text>
          </g>
          <g class="heat-gate" transform="translate(90 0)">
            <path d="M0 0V-130M-8 -130H8"/>
            <circle class="heat-bead" cy="{-44*density(reach, beta):.2f}" r="5"/>
            <path class="heat-grip" d="M-6 0L0 6 6 0 0 -6Z"/>
          </g>
        </g>
      </svg>
      <div class="heat-meter" aria-hidden="true"><span style="width:{percent}"></span></div>
      <div class="heat-total">All space at any finite time <b>1</b></div>
    </figure>"""


def horn():
    """Sections of the probability horn at initial stretch L=4, with 48 units per axial step."""
    def rings(start, length, count):
        parts = []
        for i in range(count+1):
            x = start + length*i/count
            radius = 107/2 * exp(-x/2)
            parts.append(f'<ellipse cx="{48*x:.2f}" rx="{.39*radius:.3f}" ry="{radius:.3f}"/>')
        return ''.join(parts)

    spokes = ''.join(f'M0 0L{cos(tau*i/24):.4f},{sin(tau*i/24):.4f}' for i in range(24))
    grid = ''.join(f'<circle r="{i/9:.4f}"/>' for i in range(1,9))
    return f"""<svg viewBox="0 0 420 260" role="img" aria-label="A horn extends indefinitely to the right. The gold ring is one unit from its mouth. Volume up to the ring measures the probability of being within that distance.">
        <g transform="translate(65 143) rotate(-15.66)" fill="none">
          <g class="horn-sections" stroke="var(--sea)">{rings(1, 5.5, 40)}<path/></g>
          <g class="horn-sections" stroke="var(--accent)">{rings(0, 1, 10)}<path/></g>
          <g class="mouth" transform="scale(20.865 53.5)" stroke="var(--accent)">
            <circle r="1" fill="var(--bg)" stroke-width=".04"/>
            <circle r="1" fill="var(--accent)" fill-opacity=".14" stroke="none"/>
            <g stroke-width=".016">{grid}<path d="{spokes}"/></g>
          </g>
          <ellipse class="gold-ring" cx="48" rx="12.655" ry="32.450" stroke="var(--gold)" stroke-width="3"/>
          <path class="leader" d="M48 -32.45L44 -61L64 -73" stroke="var(--gold)" stroke-width="1.4"/>
        </g>
        <text x="115" y="58" fill="var(--ink-soft)">Fixed distance</text>
        <text x="381" y="62" fill="var(--sea)" font-size="22">⋯</text>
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
    def reading_pair(i, question, pair):
        items = "".join(
            f'<li><a href="/papers/{slug}/"><span>{escape(role)}</span>'
            f'{escape(papers[slug]["title"])}&nbsp;<span aria-hidden="true">↗</span></a></li>'
            for slug, role in pair
        )
        return (f'<div class="reading-pair"><h3 id="pair-{i}">{escape(question)}</h3>'
                f'<ol aria-labelledby="pair-{i}" start="{2*i-1}">{items}</ol></div>')

    studies = "\n".join(reading_pair(i, question, pair)
                         for i, (question, *pair) in enumerate(READING_PAIRS, 1))
    body = source.replace("{{RIBBON}}", art).replace("{{QUESTIONS}}", contents).replace("{{STUDIES}}", studies)
    body = body.replace("{{BOUND}}", heat_plot(True)).replace("{{CONTINUUM}}", heat_plot(False))
    body = body.replace("{{COLLISION}}", collision())
    body = body.replace("{{TORUS}}", torus()).replace("{{HORN}}", horn())
    body = body.replace("{{PAPER_GROUPS}}", paper_groups(papers, subject_groups))

    def asset(ext):
        name = f"assets/{SLUG}.{ext}"
        return f'/{name}?v={sha256((ROOT / name).read_bytes()).hexdigest()[:12]}'

    page(f"research/{SLUG}/index.html", "Curves, Particles and Symmetry",
         "Can a bound state and a continuum give the same count? Try a detector on two half-lines, then ask what could tell us whether two wrapped membranes bind.",
         body, extra=f'<link rel="stylesheet" href="{asset("css")}">\n<script defer src="{asset("js")}"></script>',
         cls="curve-programme")
