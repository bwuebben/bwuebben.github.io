#!/usr/bin/env python3
"""Build the editorial website from released paper metadata. No network or publication."""
from pathlib import Path
import html
import json
import math
import re
import subprocess
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from email.utils import format_datetime

ROOT = Path(__file__).resolve().parents[1]
BASE = "https://bwuebben.github.io"
papers = json.loads((ROOT / "data/papers.json").read_text())["papers"]
by_slug = {p["slug"]: p for p in papers}
E = html.escape
# Version the editorial stylesheet by content so browsers fetch changes immediately.
EDITORIAL_CSS_VERSION = __import__("hashlib").sha256((ROOT / "assets/editorial.css").read_bytes()).hexdigest()[:12]

def write(path, text):
    p = ROOT / path
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text.strip() + "\n")

def link(url, text, cls="quiet-link"):
    return f'<a class="{cls}" href="{url}">{text}<span class="arrow" aria-hidden="true">↗</span></a>'

def art(name, content, caption, *, dark_css="", defs="", transparent=False):
    # An external SVG cannot inherit the page's palette. Match the dark explorer plates.
    backdrop = '' if transparent else '<rect width="800" height="500" fill="#f3f1ec"/>'
    if dark_css:
        if not transparent:
            dark_css = "svg > rect { fill: #181e24; } " + dark_css.strip()
        backdrop = f'{defs}<style>@media (prefers-color-scheme: dark) {{ {dark_css} }}</style>' + backdrop
    write(f"assets/illustrations/{name}.svg", f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 500">
<title>{E(caption)}</title>{backdrop}
<g fill="none" stroke="#7a2e2e" stroke-width="1.6">{content}</g>
</svg>''')

def artworks():
    s=(ROOT/"not-enough.html").read_text()
    polys=[json.loads(re.search(r'"poly'+n+r'":(\[\[.*?\]\])',s).group(1)) for n in "AB"]
    shapes=""
    for i,poly in enumerate(polys):
        pts=" ".join(f"{x*65+130+i*350},{320-y*65}" for x,y in poly)
        shapes+=f'<polygon points="{pts}" fill="#7a2e2e" fill-opacity=".07" stroke-width="2.5"/>'
        for k in range(19):
            x=110+i*350+k*13
            shapes+=f'<path d="M{x} 410 v{-12-35*abs(math.sin(k*1.73)):.2f}" opacity=".55"/>'
    art("drums",shapes,"Two different Gordon–Webb–Wolpert drum boundaries and decorative frequency marks")
    pts=[]
    for i in range(701):
        t=i*2*math.pi/700
        pts.append((400+72*(math.sin(t)+2*math.sin(2*t)),250+72*(math.cos(t)-2*math.cos(2*t))))
    path="M"+" L".join(f"{x:.2f},{y:.2f}" for x,y in pts)
    knot=f'<path class="trefoil" d="{path}" stroke="#40685b" stroke-width="5"/><ellipse cx="400" cy="245" rx="240" ry="175" stroke="#a17b44" stroke-dasharray="4 8"/><path d="M100 245H700" opacity=".15"/>'
    art("knot",knot,"Schematic planar projection of a trefoil",
        defs="""<defs><linearGradient id="thread" x2="0.8" y2="1">
          <stop stop-color="#bfe9db"/><stop offset="1" stop-color="#79c5d6"/>
        </linearGradient></defs>""",
        dark_css="""
          g { stroke: #c8d6da; }
          .trefoil { stroke: url(#thread); stroke-width: 6; }
          ellipse { stroke: #ebca87; stroke-width: 2; }
        """)
    geom=""
    for j in range(-11,12):
        y=250+j*16
        rx=12+abs(j)*16
        geom+=f'<ellipse cx="400" cy="{y}" rx="{rx}" ry="{rx*.22}" opacity=".65"/>'
    for a in range(0,360,30):
        x=math.cos(math.radians(a))*188
        geom+=f'<path d="M{400+x} 74 Q400 240 400 250 Q400 260 {400+x} 426" opacity=".3"/>'
    art("conifold",geom,'A schematic pinched surface, a lower-dimensional analogy for a singularity',
        dark_css="g { stroke: #eaa3a3; stroke-width: 2; }", transparent=True)
    flow=""
    def torus(u,v):
        return 400+(180+65*math.cos(v))*math.cos(u),250+(180+65*math.cos(v))*math.sin(u)*.52+65*math.sin(v)*.85
    for axis, direction in enumerate(("parallels", "meridians")):
        flow += f'<g class="{direction}">'
        for j in range(24):
            fixed=2*math.pi*j/24
            pts=[torus(2*math.pi*i/160,fixed) if axis==0 else torus(fixed,2*math.pi*i/160) for i in range(161)]
            path="M"+" L".join(f"{x:.2f},{y:.2f}" for x,y in pts)
            flow+=f'<path d="{path}" opacity=".38" stroke-width="1.1"/>'
        flow += "</g>"
    art("cobordism",flow,"A wireframe torus, a lower-dimensional illustration of a handle",
        dark_css="""
          path { stroke: #ffbc9d; stroke-width: 1.85; opacity: .72; }
          .meridians path { stroke: #99d9db; opacity: .58; }
        """)
    tree='<path d="M400 100V180H200V260H100V350 M200 260H300V350 M400 180H600V260H500V350 M600 260H700V350" stroke="#86827a" stroke-width="2"/>'
    for x,y,r in [(400,100,18),(200,180,13),(600,180,13),(100,350,10),(300,350,10),(500,350,10),(700,350,10)]:
        tree+=f'<circle cx="{x}" cy="{y}" r="{r}" fill="#f3f1ec" stroke-width="2"/>'
    # Give the signed bars a common zero line and clearance below the leaves in dark mode.
    signals = '<path d="M60 426H740" stroke="#a8c0c7" stroke-opacity=".52" stroke-width="1.8"/>'
    for x,h in [(100,45),(300,25),(500,-25),(700,65)]:
        tree+=f'<path d="M{x} 420v{-h}" stroke="#40685b" stroke-width="8"/>'
        color = '#8edbd2' if h > 0 else '#f7a6a9'
        signals += f'<path d="M{x} 426v{-h}" stroke="{color}" stroke-width="14"/>'
    branches = """<g stroke="#9bc2ce" stroke-width="3">
      <path d="M400 80V162H200V244H100V306 M200 244H300V306 M400 162H600V244H500V306 M600 244H700V306"/>
      <circle cx="400" cy="80" r="36" fill="url(#halo)" stroke="none"/>
      <circle cx="400" cy="80" r="17" fill="#ebc981" stroke="#ffeac1"/>
      <g stroke="#ebc981" fill="#3b3530">
        <circle cx="200" cy="162" r="14"/><circle cx="600" cy="162" r="14"/>
      </g>
    </g>"""
    leaves = ''.join(f'<circle cx="{x}" cy="306" r="10" fill="#19333c" stroke="#9bd3dc" stroke-width="3"/>'
                     for x in (100,300,500,700))
    art("portfolio", f'<g class="day">{tree}</g><g class="night" display="none">{branches}{leaves}{signals}</g>',
        "A schematic allocation tree with positive and negative signals",
        defs="""<defs><radialGradient id="halo">
          <stop stop-color="#ebc981" stop-opacity=".5"/><stop offset="1" stop-color="#ebc981" stop-opacity="0"/>
        </radialGradient></defs>""",
        dark_css=".day { display: none; } .night { display: inline; }")
    nodes=[(140,130),(140,250),(140,370),(360,160),(360,340),(600,250)]
    lines=""
    for i,j in [(0,3),(1,3),(1,4),(2,4),(3,5),(4,5)]:
        x,y=nodes[i]; xx,yy=nodes[j]
        lines+=f'<path d="M{x} {y}C{x+90} {y} {xx-90} {yy} {xx} {yy}" opacity=".45"/>'
    for i,(x,y) in enumerate(nodes):
        lines+=f'<circle cx="{x}" cy="{y}" r="{12+i*3}" fill="#f3f1ec" stroke-width="2"/>'
    art("institution",lines,"Evidence flows through people and processes into a decision")
    energy=""
    for j in range(3):
        for i in range(6):
            x=270+i*57; y=140+j*76
            energy+=f'<rect x="{x}" y="{y}" width="35" height="50" fill="#7a2e2e" fill-opacity="{.07+.025*i}"/><path d="M{x+8} {y+12}h19m-19 8h19m-19 8h19" opacity=".5"/>'
    energy+='<path class="bolt" d="M180 110L120 260H175L145 390L240 215H185Z" fill="#a17b44" fill-opacity=".12" stroke="#a17b44" stroke-width="2"/><path class="feed" d="M235 250H260M640 250H700" stroke-width="2"/>'
    art("energy",energy,"Electricity feeds an array of computing machines",
        defs="""<defs><linearGradient id="charge" x2=".25" y2="1">
          <stop stop-color="#ffb658"/><stop offset=".55" stop-color="#ffe5a2"/>
          <stop offset="1" stop-color="#ff9365"/>
        </linearGradient></defs>""",
        dark_css="""
          g rect { fill: #74d7ce; stroke: #a0eee4; stroke-width: 2.8; }
          path { stroke: #a5e3e2; stroke-width: 2.3; opacity: .94; }
          .bolt, .feed { stroke: #ffd18a; stroke-width: 3; opacity: 1; }
          .bolt { fill: url(#charge); fill-opacity: .88; }
        """)
    circles=""
    for k in range(17):
        circles+=f'<ellipse cx="400" cy="250" rx="{35+k*10}" ry="{35+k*6}" transform="rotate({k*11} 400 250)" opacity=".45"/>'
    art("geometry",circles,"Intersecting families of curves, a schematic image of a space of possibilities",
        defs="""<defs><linearGradient id="orbit" x2="1" y2="1">
          <stop stop-color="#ffda9d"/><stop offset=".44" stop-color="#ffaca4"/>
          <stop offset="1" stop-color="#86e4de"/>
        </linearGradient></defs>""",
        dark_css="ellipse { stroke: url(#orbit); stroke-width: 2.6; opacity: .98; }")

def page(path, title, desc, body, extra="", image="drums", cls="", social_image=None):
    route="/"+path.removesuffix("index.html")
    browser_title=title if title=="Bernd Johannes Wuebben" else title+" — Bernd Johannes Wuebben"
    social_image=social_image or (f"/assets/share/{image}.png" if path.startswith("writing/") and path!="writing/index.html" else "/assets/social-card.jpg")
    footer='''<footer class="edition-footer"><span>Bernd Johannes Wuebben<br>Finance · Mathematics · Theoretical Physics</span><nav aria-label="Footer"><a href="/about/">About &amp; contact</a><a href="/updates/">Updates</a><a href="/feed.xml">RSS</a><a href="/privacy/">Privacy</a><a href="https://scholar.google.com/citations?user=uCkoy4IAAAAJ">Google Scholar ↗</a></nav></footer>'''
    write(path,f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(browser_title)}</title><meta name="description" content="{E(desc,quote=True)}">
<meta name="author" content="Bernd Johannes Wuebben"><link rel="canonical" href="{BASE}{route}">
<meta property="og:title" content="{E(title,quote=True)}"><meta property="og:description" content="{E(desc,quote=True)}">
<meta property="og:type" content="website"><meta property="og:url" content="{BASE}{route}">
<meta property="og:image" content="{BASE}{social_image}"><meta name="twitter:card" content="summary_large_image">
<link rel="alternate" type="application/rss+xml" title="Bernd Wuebben — Updates" href="/feed.xml">
<!-- site:styles --><!-- /site:styles -->
<link rel="stylesheet" href="/assets/editorial.css?v={EDITORIAL_CSS_VERSION}">
{extra}</head><body class="editorial {cls}">
<!-- site:navigation --><!-- /site:navigation -->
<main id="main" class="edition" tabindex="-1">{body}{footer}</main></body></html>''')

explorers=[
 ("pillowcase-explorer","knot","01 · Topology","From a knot to a complex.","Cut a knot along a sphere and a three-dimensional problem becomes a count of intersecting curves.","Five guided moves · Worked trefoil example"),
 ("conifold-lab","conifold","02 · Algebraic geometry","A sphere disappears. Another takes its place.","Pass through a singularity, then see why the global relations decide what can happen.","Three experiments · Local geometry and global topology"),
 ("cobordism-explorer","cobordism","03 · Gauge theory","Four dimensions. Two languages.","A space changes. Two mathematical languages describe the change, and the question is whether they agree.","Seven guided moves · Geometry, maps, comparison and signs"),
 ("beyond-hrp-lab","portfolio","04 · Quantitative finance","Give the hierarchy an expected return.","Change the forecast. Watch four portfolio rules decide what to hold.","Four experiments · Weights computed in your browser"),
 ("at-the-wall","stability-wall","05 · Geometric analysis","A small change. An enormous response.","Approach a stability wall and watch a chamber, a network, and three small eigenvalues reveal how geometry loses rigidity.","Four experiments · Chambers, spectra, and flow"),
 ("when-walls-collide","colliding-walls","06 · Enumerative geometry","Take two paths. Find the missing wall.","Cross two walls in a different order. Repair the disagreement, follow a frame around an annulus, and discover the distinction that periods miss.","Four experiments · Paths, holonomy, and a hidden discrepancy"),
 ("singularity-microscope","singularity-microscope","07 · Geometric analysis","Something is shrinking to a point. Keep looking.","Turn the magnification up, recover a concentrating curvature profile, and discover how singular limits find a place in a completed space.","Three experiments · Scale, charge, and completion"),
 ("geometry-particles","geometry-particles","08 · Geometry & physics","When geometry makes particles light.","Change two bundle deformations, separate three masses, and explore how a light vector changes the description of an interaction.","Three experiments · Masses, scattering, and cancellation"),
 ("numerical-count","numerical-count","09 · Curve counting","What a numerical count forgets.","Move a line bundle through a point where a section appears. Change a circle action, then rotate a spectral cover to discover which sheet stays fixed.","Three experiments · Families, fractions and spectral curves"),
 ("research/geometry/quantitative-moduli/atlas","stability-wall","10 · Research atlas","Read the series. See the connections.","Explore what each result establishes, the ideas it depends on, and its place in an editorial importance ranking.","Paper explanations · Dependency graph · Reading paths")
]

# The original two-circle calculation has its primary entry in Physics.
CIRCLE_MATH=["refined-circle-exchange-local-curves","quadratic-cubic-circle-exchange","all-orders-circle-exchange","framed-vertex-exchange","hilbert-vertex-mirror","adhm-abjm-bethe-vacua","stable-pair-bethe-families","jacobian-stable-pair-zero","exterior-sphere-correlators","circle-exchange-before-index","spectral-cover-poles","spectral-cubic-crossing-formula","transverse-spectral-pairs"]

HILBERT_CURVES=["derived-indecomposables-planar-curves", "proper-subcurves-plane-curve", "integral-hilbert-chow-multiple-curves", "length-exterior-degree-plane-curves", "integral-relations-nodal-curves", "stable-pairs-triple-curve"]
NORMAL_GEOMETRY=["isolated-curves-normal-degrees", "homology-super-rigid-operators", "normal-degrees-area", "area-recovery-normal-bundles", "least-second-variation-covers"]

FJRW_GROUPS=[
    ("Boundary conditions and ordered homotopies","threshold",["fjrw-central-charge-threshold","fjrw-slope-ordered-factorization"]),
    ("The quartic annulus","annulus",["fjrw-annular-scattering"]),
    ("Residue equations and graded spin disks","residues",["fjrw-simultaneous-residues","fjrw-graded-spin-disks","fjrw-signed-residues","fjrw-residue-periods"]),
    ("Theta bases on the sextic surface","theta-bases",["fjrw-theta-bases"]),
]
FJRW_PAPERS=[slug for _,_,group in FJRW_GROUPS for slug in group]

programs=[
 dict(slug="markets", name="Markets & inference", image="portfolio", question="What can a successful model actually tell us?", intro="A return is observable. Its explanation is not, and a model that earns has not thereby explained anything. These papers carry the distinction into portfolio construction, into the testing of ideas that now cost nothing to produce, and into the design of a firm that has to decide what to believe.", start="beyond-de-prado-and-cotton", start_text="Start with a portfolio you can change", explorer="/beyond-hrp-lab/", themes=[("Construction","How should a hierarchy of assets respond to an expected-return forecast?"),("Validation","What happens to discovery when generating hypotheses becomes cheap?"),("Organization","How does a firm turn analysis into beliefs, decisions, and learning?")], scope="The portfolio lab is an illustration, not a backtest. The three papers are of three kinds, an allocation method, a study of validation with pre-registered experiments, and an organizational argument, and each should be judged by the standards of its kind.", slugs=[p["slug"] for p in papers[:3]]),
 dict(slug="topology",name="Knots, four-manifolds & Floer theory",image="knot",question="What survives when we cut a space apart?",intro="Cut a space apart and a geometric question becomes a comparison between algebraic objects, one for each piece. The art lies in keeping the information needed to glue the pieces back together, which is exactly what the pieces, examined one at a time, forget.",start="traceless-characters-instanton-gradings",start_text="Start with a trefoil",explorer="/pillowcase-explorer/",themes=[("Knots","Compare instanton invariants with immersed curves in the pillowcase."),("Cobordisms","Ask how comparisons behave when the spaces themselves change."),("Four-manifolds","Separate the structure of a construction from its unresolved filling question.")],scope="These manuscripts do not share a proof status, and the differences matter. The Maurer–Cartan paper makes comparisons that are conditional on a conjecture. The exotic four-manifold manuscript, a working revision, withdraws an earlier claim and leaves its final filling question open. Each paper’s page states its own qualifications.",slugs=["traceless-characters-instanton-gradings","s-complex-torus-knots","pillowcase-torus-knots","pretzel-instanton-pillowcase","pretzel-maurer-cartan","af-cobordism-i","af-cobordism-ii","af-cobordism-iii","af-point-operations","one-bubble-neighborhoods","exotic-four-manifolds"]),
 dict(slug="calabi-yau",name="Calabi–Yau transitions",image="conifold",question="When can a singular space become smooth, and how do its curve counts change?",intro="A singularity may admit a smoothing on its own while the compact threefold admits none. In the families studied here, homological relations constrain the local equations and determine which smoothings coexist. Mirror symmetry exchanges relations among curves and vanishing spheres on the specified components. How do curve counts change in a transition? A rotation that restores integer exponents in the count also appears in the topological string. Following the two lines it rotates leads back to the geometry of a single curve.",start="cy-non-smoothable",start_text="Start by watching the transition",explorer="/conifold-lab/",themes=[("Local possibilities","Which singularities admit smoothings, and which already obstruct the whole space?"),("Global compatibility","What relations must the local smoothing parameters satisfy?"),("Mirror geometry and curve counting","How do counts combine across a transition? Why does the model for a single curve use two lines of equal degree?")],scope="Paper 5 concerns nodes and specified del Pezzo and quadric cone points. A Fano comparison shows how one node can persist even over a smooth deformation space. Paper 6 treats specified Batyrev families and the connected nodal components meeting its construction near the maximally degenerate limit. For projective conifold transitions the universal count specializes after removing the exceptional factors. Circle exchange is proved for balanced local curves. Isolation along a specified deformation forces equal normal degrees and can leave the original bundle nonsplit. On smooth quintics the contribution of double covers can vary even with the second infinitesimal neighbourhood fixed. A refined compact product remains open. The curve-counting section gives the endpoint and evaluation hypotheses and explains why the integrality statement depends on the choice of local factors.",slugs=["cy-non-smoothable","cy-toric-pairs","cy-mirror-pairs","cy-vanishing-cycle","cy-mixed-smoothing","partial-smoothings-degree-six","stratified-cy-deformation-germs","toric-link-periods","persistent-fano-node","cy-conifold-relations"]+["curves-particles-and-symmetry","what-belongs-to-a-curve","universal-conifold-counting","universal-integrality-counterexample","antidiagonal-universal-curve-counting","geometric-universal-curve-product","integral-generators-threefold-curves","triple-curves-unbounded-denominators","integral-local-series","elementary-characters","genus-two-double","dirac-hilbert-schemes","framed-wall-scattering","four-bound-states-fi-wall","threshold-matrix-elements","two-quaternionic-branches","bagger-lambert-stability","hitchin-dirac-three-points","witten-genus-two-double","balanced-genus-two-triple","opposite-flags-genus-two","compact-lifts-genus-two","ordinary-classes-hilbert-schemes","small-eigenvalues-hilbert-schemes","hilbert-chow-hooks","rigid-elliptic-node","quintic-double-covers","behrend-four-quintics","branch-zero-cycles","prescribed-cycles","unramified-local-gw-wall-crossing","branched-triples-local-wall-crossing","spin-local-gw-of-curves","one-mark-specialization"]+CIRCLE_MATH+["ceresa-five-fixed-points"]+HILBERT_CURVES+NORMAL_GEOMETRY),
 {'slug': 'geometry', 'name': 'Geometry & moduli', 'image': 'geometry', 'question': 'How does geometry organize its possibilities?', 'intro': 'Degenerations of holomorphic vector bundles reveal the geometry of their moduli spaces. The stability programme connects algebraic chambers, small spectra, canonical metrics and geometric flows; compact K3 applications also calculate integral attachments, control global metric collapse and identify canonical metrics on singular bundle moduli. Calabi–Yau conifold transitions connect exceptional cycles and global intersections to the small spectrum of genuine Ricci-flat smoothings. Component intersections also determine small scalar spectra on degenerating curves; finite matrix flows describe actual HYM dynamics on compact degenerating curves with nontrivial unitary gluing, and on a specified compact type-K threefold family. Minimizing flows on quiver representations recover their stability filtrations. On toric Fano varieties, quantum multiplication identifies exceptional objects permuted by fan symmetries. In open FJRW theory, signed gluings of marked disks and residues of rational differentials explain the effect of exchanging two wall crossings. Inverse moduli theory asks which prescribed structures can arise geometrically.', 'start': 'toric-tangent-stability', 'start_text': 'Start with the stability of a tangent bundle', 'explorer': '/at-the-wall/', 'themes': [('Stability and Geometric Degeneration', 'Use stability walls to recover nearby geometry, integral topology in compact K3 families, and quantitative descriptions of metric flow.'), ('Categorical Kähler geometry', 'Recover filtrations and harmonic metrics from the minimizing flow on quivers.'), ('Equivariant quantum geometry', 'Identify exceptional objects on a toric Fano variety through symmetry and quantum multiplication.'), ('Enumerative wall crossing', 'Follow a change of boundary conditions from ordered rays to residues and graded spin disks.'), ('Realization of moduli structures', 'Ask which prescribed degeneration data and algebraic structures compactified moduli spaces can realize.')], 'scope': 'The minimizing flow recovers the Harder–Narasimhan filtration for finite acyclic quiver representations and on cohomology for the specified complexes. General bounded complexes carry a primitive, with monotonicity only under additional hypotheses. Every smooth projective complex toric Fano variety admits a fan-invariant semisimple quantum parameter and a full exceptional collection realizing its integral Gamma labels at admissible lifted phases. The general local stationary theorem reconstructs Hermitian–Einstein metrics, resolves every small endomorphism eigenvalue and compares harmonic quotient metrics near any fixed locally free polystable bundle on a compact Kähler manifold. It retains arbitrary multiplicities and the full convergent obstruction; a compact bicubic example has essential cubic deformation equations. K3 wall-crossing applications identify local chamber geometry, contraction scales and complete rescaled limits under explicit convergence conditions. Compact K3 fourfolds and a rank-seven eightfold connect primitive exceptional cycles and integral attachments modulo three, eight and six to actual harmonic metric collapse. A global comparison theorem identifies the central harmonic completion and bounds contraction-graph distortion for the stated compact class without an ideal boundary and with full convergent quiver charts whose complex zero fibres contain module-simple representations. Additive cohomology reconstruction uses all geometric overlap cochains and their monodromy. In the marked six-chamber rank-three K3 family, an explicit Hilbert-square transport calculates the complement rings, boundary restrictions, determinant-normalized universal indices and adjacent wall actions. For a specified twice-primitive K3 family with all slope-graded factors locally free, the harmonic metric equals the canonical singular Ricci-flat metric in an ample determinant class; holomorphic tangent-cone charts have quadratic relative error within each fixed background. For primitive positive-square Mukai vectors with nonempty stable bundle locus on a generically polarized K3 surface with its Ricci-flat metric, continuous ideal-connection potentials identify the L² metric with the canonical singular Ricci-flat metric, giving Uhlenbeck completion and exact volume. Stable-residual rank-two simple-bubble strata are totally geodesic orbifolds; full ADHM tangent metrics remain conditional beyond this locus. For fixed polarized Calabi–Yau conifold smoothings, exceptional periods and global intersections determine the complete leading small positive two-form spectrum of the Ricci-flat metrics. The theorem assumes a simply connected projective small resolution, first-order smoothing at every node and approach along a fixed ray; its coefficients use the full quotient harmonic norm. On an explicit eight-node family, a relative theorem now allows arbitrary nonzero period ratios over a six-dimensional base. Nonflat rank-four bundles on the same Ricci-flat fibres admit complete weak spectra, all-time C¹ phase tracking from an open spatial basin and harmonic moduli comparisons. Certified period observations recover the vanishing-cycle coordinates and monodromy matrices in an independently constructed marking. Topology separately determines the primitive lattice and its symplectic normal form; one reference-fibre recovery suffices in the transported marking; the analytic neighbourhood may be ineffective and the full integer matrix is not numerically executed. For reduced curve degenerations, component intersections and areas determine the small scalar spectrum. For nodal threefolds with induced Kähler metrics, a small resolution with vanishing first Betti number and divisor-generated second cohomology gives the small two-form spectrum. Compact curve families admit actual HYM tracking with nontrivial unitary gluing, independently separating neck scales and weak component holonomy. A fixed-constraint small-basin theorem gives absolute tracking for all time without a lower bound on the weakest decay rate. A compact type-K threefold family carries nonflat rank-four bundles with relative weak spectra and actual HYM tracking for prescribed product-induced metrics; its all-time theorem retains a positive rate bound. Marked curve observations recover projective transport and, on a separate finite class, unknown incidence and integral monodromy. For HYM dynamics, coefficient confinement and small initial normal displacement give exact finite-dimensional reduction, C¹ initial phase and exponentially decaying relative tracking error near an arbitrary fixed locally free polystable bundle. Earlier toric and extension families retain their chamber realizations, spectral estimates and additional entry, confinement and asymptotic results. A rank-two surface theorem obstructs two bounded-remainder flow asymptotics for singular graded sheaves. Reduced point defects with distinct line factors now have an explicit inverse-time inclusion law and shrinking charge-one profile for every smooth fixed-determinant initial metric; nonreduced defects satisfy a strict little-o improvement over the general inverse-time bound. Separate categorical results concern large-scale acyclic cancellation with finite-infimum cohomology relaxation, and harmonic paths for full split boundary triples in the specified A₂ setting with first-order matching for uniqueness. Reconstruction beyond the marked examples without the stated global data, general cup-product reconstruction, bubbling beyond the primitive polarized K3 setting, general HYM entry and confinement, corrected-flow asymptotics and sharp singular growth profiles for nonreduced defects or repeated factors remain open. For two-variable Fermat polynomials, a compatible homotopy realizes the wall crossings in any prescribed ray order. On graded spin disks the comparison with individual residue solutions uses choices on the normalized boundary. Realization through one degeneration with the extremal ends fixed remains open.', 'slugs': ['toric-tangent-stability', 'toric-tangent-blowups-bundles', 'toric-local-stability-chambers', 'small-dolbeault-stability-walls', 'small-dolbeault-eigenvalues', 'uniform-hermitian-einstein-spectra', 'repeated-factor-he-spectra', 'nonsimplicial-toric-stability-chambers', 'metric-response-hym-flow', 'three-step-he-metrics', 'relative-metrics-reducible-yang-mills', 'wall-moduli-metrics', 'repeated-factor-moduli', 'k3-metric-wall-crossing', 'quiver-metric-wall-crossing', 'exceptional-cycles', 'integral-reconstruction', 'integral-attachments', 'canonical-metrics-singular-k3-moduli','l2-hodge-llv','l2-metric-uhlenbeck-boundary', 'cy-conifold-hodge-spectrum', 'curve-intersection-spectrum', 'nodal-threefold-spectrum', 'effective-hym-nodal-curves', 'global-gluing-hym-curves', 'type-k-hym-dynamics', 'all-time-hym-curves', 'relative-hodge-conifold-smoothings', 'conifold-hym-dynamics', 'conifold-integral-reconstruction', 'point-defects-hym-flow', 'local-hym-reduction', 'hym-initial-condition-phase', 'hym-wall-unstable-flow', 'uniform-hym-phase', 'singular-hym-metric-growth', 'mass-increase-acyclic-cancellation', 'phase-flow-convergence-kronecker', 'kempf-ness-function-quiver-complexes', 'phase-flow-acyclic-quivers', 'harmonic-paths-and-honeycombs', 'fan-symmetries-exceptional-collections', 'del-pezzo-periods', *FJRW_PAPERS, 'inverse-moduli-theory'], 'hero_fragment': 'geometry-overview-hero', 'reading_fragment': 'geometry-reading-guide', 'stylesheet': 'assets/geometry-overview.css', 'scripts': ['assets/geometry-overview-model.js', 'assets/geometry-overview.js']},
 dict(slug="physics",name="Geometry, gravity & information",image="geometry",question="Which information does a physical description retain?",intro="Every physical description keeps some information and discards the rest. In compact Calabi–Yau models of M-theory, geometry specifies which local sectors share a photon and how the surviving charges can be measured. In black-hole physics, an entropy curve records far less than the quantum channel behind it. Heterotic K3 compactification adds a quantitative link from bundle geometry to light masses and scalar scattering across separated Higgs scales. For the topological string on a local curve, exchanging two circles turns a counting variable into a rotation weight. The family index detects a divisor that numerical counts on individual fibres miss. These papers ask what each description captures and what a complete account would need beyond it.",start="hawking-to-marchenko-pastur",start_text="Start with the Page curve",explorer="/not-enough.html",themes=[("Compact transitions","Track global constraints, the gravitational setting of Higgs transitions, and quantitative masses and interactions near heterotic gauge enhancement."),("Topological strings","Exchange two circle actions on a fivefold to recover a curve partition function from plane rotations."),("Black hole information","Distinguish an entropy curve from the full structure of a quantum channel."),("Spectra","Study transition laws, random matrices, and higher-dimensional models.")],scope="Each conclusion holds in the physical and mathematical model its paper specifies. The heterotic K3 results distinguish a uniform leading Yang–Mills scattering theorem, a defined first-order vector equation, a leading physical curvature coefficient and partial next-tree calculations. An entropy curve or a spectral law, however well illustrated, does not by itself establish a microscopic theory of black-hole evaporation.",slugs=["compact-higgs-global-constraints","compact-higgs-quantum-transition","compact-higgs-magnetic-sheaves","compact-higgs-finite-planck","heterotic-k3-enhancement","circle-exchange-local-curves","page-curve-transition","page-curve-higher-dimensions","page-curve-not-enough","hawking-to-marchenko-pastur","informational-singularities"]),
 dict(slug="ai-institutions",name="AI, institutions & power",image="energy",question="What changes when intelligence becomes abundant?",intro="Abundant analysis does not abolish the need for institutions, for physical infrastructure or for someone who answers for a decision. It moves the scarcity onto them. This work follows AI from the decisions inside a firm to the markets between machines and the relations between states.",start="material-deployment-power",start_text="Start with the physical constraints",explorer="/writing/physical-limits/",themes=[("Markets","Consider prediction markets and the institutional infrastructure of a machine economy."),("Material capacity","Examine the physical systems needed to turn technical capability into sustained deployment."),("Responsibility","Ask what algorithmic delegation does to attribution, intent, and deterrence.")],scope="These papers make institutional and political arguments. The accompanying essays isolate mechanisms in illustrative models, and their numbers are not forecasts or estimates for any firm or country.",slugs=["prediction-markets-machine-economy","institutional-plumbing-machine-economy","material-deployment-power","algorithmic-plausible-deniability"])
]
roles={
 'phase-flow-convergence-kronecker': 'Exponential cancellation for a surjective source differential in a two-term Kronecker complex, a sharp trace bound and harmonic convergence for polystable cohomology in the ordered chamber.',
 'kempf-ness-function-quiver-complexes': 'A primitive for bounded quiver complexes, conditions for monotonicity, a three-term counterexample and a superconnection construction on curves.',
 'phase-flow-acyclic-quivers': 'The Harder–Narasimhan filtration from metric decay rates on acyclic quivers, with corresponding cohomology results for specified complexes.',
 'fan-symmetries-exceptional-collections': 'Fan symmetries permute the exceptional objects and each stabilizer acts on its object. For finite groups normalizing the torus, the criterion tests invariant line bundles for every subgroup.',

 "circle-exchange-local-curves":"Two external circles on a fivefold identify the integral stable-pair indices of a balanced local curve and of the curve times a plane in every positive degree.",
 "heterotic-k3-enhancement":"Uniform scalar scattering across separated Higgs scales, relative vector corrections and a selected curvature asymptotic on an actual heterotic K3 family.",
 'three-step-he-metrics':'Three-step extensions: actual metrics, every small spectral scale and intrinsic polarization response.',
 'local-hym-reduction':'Full convergent local HYM reduction, uniform relative small spectra and harmonic quotient metrics, with an essential cubic stable-bundle example.',
 'quiver-metric-wall-crossing':'Uniform harmonic/quiver metric comparison on projective K3 surfaces, singular-parameter intrinsic limits, and a rank-five example with five interacting walls.',
 'k3-metric-wall-crossing':'Actual harmonic metrics, collapse scales, complete rescaled limits and intrinsic distances in a local rank-three K3 moduli wall crossing.',
 'wall-moduli-metrics':'Full local moduli near a wall: uniform relative harmonic L² metrics, chart transitions and intrinsic distance.',
 'repeated-factor-moduli':'Repeated factors in three steps: actual rank-five metrics, six matrix modes and local quotient geometry.',
 'hym-initial-condition-phase':'Stable dynamics: differentiable initial-condition selection and uniform exponential tracking of a finite flow.',
 'exceptional-cycles':'Compact K3 fourfolds with interacting exceptional cycles, integral attachments and actual harmonic metric collapse.',
 'cy-conifold-hodge-spectrum':'Small Hodge eigenvalues of Ricci-flat conifold smoothings from exceptional periods and global quotient harmonic norms, with explicit compact integral topology.',
 'curve-intersection-spectrum':'Small scalar eigenvalues from component intersections and areas, with a direct proof for reduced central curves with arbitrary singularities.',
 'nodal-threefold-spectrum':'Small Hodge two-form eigenvalues from exceptional periods and quotient harmonic norms for nodal threefolds with induced Kähler metrics.',
 'effective-hym-nodal-curves':'Actual noncommuting HYM flow on degenerating curves follows a matrix graph flow for trivial determinant-one bundles on bounded logarithmic time intervals.',
 'global-gluing-hym-curves':'Actual HYM flow with noncommuting gluing and independent neck scales on compact curves, with Hodge-metric and marked inverse results.',
 'type-k-hym-dynamics':'Nonflat rank-four HYM dynamics and five weak modes on compact type-K threefolds with prescribed product-induced metrics.',
 'all-time-hym-curves':'All-time coupled HYM tracking at independent component and neck scales, for fixed constraints and small finite initial data.',
 'relative-hodge-conifold-smoothings':'Relative Ricci-flat two-form spectra over the full conifold period base, with independent node scales and controlled eigenlines.',
 'conifold-hym-dynamics':'Nonflat conifold bundles: complete weak spectra, all-time HYM phase tracking and actual harmonic moduli metrics.',
 'conifold-integral-reconstruction':'Terminating recovery of integral vanishing cycles from certified marked periods, joined to spectra and flow on the same family.',
 'point-defects-hym-flow':'Inverse-time singular HYM metric growth and charge-one concentration profiles for reduced point defects with distinct factors.',
 'l2-metric-uhlenbeck-boundary':'Continuous potentials at bubbling boundaries, canonical Ricci-flat K3 metrics, Uhlenbeck completion and exact volume; full ADHM cone metrics remain conditional.',
 'l2-hodge-llv':'Harmonic Lefschetz operators and the intersection-cohomology LLV algebra on twice-primitive locally free K3 moduli; the complete dimension-18 representation is conditional.',
 'canonical-metrics-singular-k3-moduli':'Canonical singular Ricci-flat metrics, regular-locus completion and holomorphic quadratic tangent-cone approximation for compact twice-primitive K3 bundle moduli.',
 'integral-attachments':'Explicit integral complement rings, boundary restrictions, universal classes and wall correspondences in the marked six-chamber K3 family.',
 'integral-reconstruction':'Integral cochain reconstruction and quantitative global metric degeneration, with a compact Grassmannian eightfold.',
 'uniform-hym-phase':'Exact confined HYM reduction with C¹ initial phase and exponential relative tracking, retaining full obstruction and arbitrary multiplicities.',
 'hym-wall-unstable-flow':'Wall and unstable dynamics: all-time coefficient confinement, decay and a limiting residual of initial conditions.',
 'harmonic-paths-and-honeycombs':'Harmonic norm paths from all full split boundary triples in every finite rank, with finite labelled honeycombs and uniqueness under first-order matching.',
 'mass-increase-acyclic-cancellation':'Categorical phase flows: mass increase, general large-scale acyclic cancellation and relaxation under a finite cohomology-energy infimum.',
 'singular-hym-metric-growth':'Singular graded sheaves: a general rank-two surface obstruction, with toric and K3 examples.',

 'repeated-factor-he-spectra':'Repeated stable factors: actual HE metric comparison and every small matrix mode, uniformly at arbitrarily separated positive scales.',
 "curves-particles-and-symmetry":"The lecture asks how much of the identity of a geometric object survives its passage into physics. It follows a line, a class on a double curve and a wave after binding ends.",
 "what-belongs-to-a-curve":"Can a bound state and a continuum give the same protected count? The survey follows two spin-one triplets from a moving double to the threshold of binding.",
 "universal-conifold-counting":"Specialization: a rational universal transition formula and a complete compact source calculation with 37 candidates.",
 "integral-generators-threefold-curves":"Opposite circle weights give explicit integral polynomial generators and a unique product on the zero-Chern face of a compact Kähler threefold with nonnegative first Chern class on curves.",
 "triple-curves-unbounded-denominators":"Scalar exponents have unbounded denominators on one smooth projective Calabi–Yau threefold, even in classes of divisibility three.",
 "unramified-local-gw-wall-crossing":"At two independent double-cover walls the alternating change in all source genera is the local invariant of their common fourfold cover.",
 "branched-triples-local-wall-crossing":"A branched cubic crossing changes the genus-five multiplicity while all unramified determinant signs through degree seven agree.",
 "spin-local-gw-of-curves":"For positive maximal flat symplectic normal holonomy, a spin gluing sign determines the partition sum in every degree and source genus.",
 "refined-circle-exchange-local-curves":"For balanced local curves of positive genus, the two stable-pair indices agree to first order in the volume character in every curve degree. At unrestricted volume, their first exchanged coefficient agrees for each Young diagram.",
 "quadratic-cubic-circle-exchange":"At exchanged gradings two and three, the two stable-pair indices agree over the Picard variety of a balanced local curve for arbitrary volume character and every Euler characteristic.",
 "derived-indecomposables-planar-curves":"For a reduced locally planar curve, the product of derived forms extends across collisions. In exterior degree one the resulting singularity complex splits in all sufficiently large lengths precisely at quasihomogeneous singularities.",
 "proper-subcurves-plane-curve":"A union of smooth plane branches can change analytic type while all its proper subunions, their inclusions and their projections stay fixed up to isomorphism near the zero section. The full restriction diagram recovers the analytic type at sufficiently large length.",
 "integral-hilbert-chow-multiple-curves":"The integral cohomology of Hilbert schemes of points on a thickened smooth curve separates according to partitions. In a smoothing of a node, the partition sizes determine which prime powers occur as orders of monodromy coinvariants.",
 "length-exterior-degree-plane-curves":"A single incidence complex interchanges the length of a subscheme of a plane curve and the exterior degree of a derived differential form. For curves of degree D the two projections respect multiplication through degree D + 1 in each variable.",
 "circle-exchange-before-index":"In curve degree one, the two stable-pair complexes for circle exchange arise by projection from one complex. The cohomological shift depends on the volume weight. In genus and curve degree two, a marked example shows that forgetting a determinant erases two nonzero extension classes.",
 "one-mark-specialization":"A rational pairing on the cohomology of one moving point detects whether specialization kills all contributions supported on the nodal boundary. For the specified smooth configurations with integral unipotent monodromy, the criterion recovers the balanced local curve series.",
 "area-recovery-normal-bundles":"A local rotation separates two area tests for splitting. For acyclic bundles the same question has an answer in stable pairs on twice the curve.",
 "homology-super-rigid-operators":"Letting two branch values collide detects loops of equations that are injective on every cover. Reciprocal flat twists give higher cycles.",
 "normal-degrees-area":"The gap between two eigenvalues of the area potential measures a difference of degrees when the full second variation is complex linear.",
 "framed-vertex-exchange":"The partition quotient identifies the normalized formal vertices of framed instantons and cyclic quivers in arbitrary framing rank.",
 "exterior-sphere-correlators":"Magnetic flux in k colours corresponds to the kth exterior power of a winding matrix. For a single link the two sphere calculations agree even when the answer depends on the order of insertion.",
 "jacobian-stable-pair-zero":"One zero and inversion recover the pointed tautological ring. The pointed Ceresa cycle decides whether a marked intersection weight comes from a torsion-free sheaf.",
 "ceresa-five-fixed-points":"Five fixed points force integral nonvanishing. On Picard quartics we find the exact order of the Ceresa cycle based at infinity.",
 "stable-pair-bethe-families":"Derivatives of the flux and handle weight recover the family class. In every degree at least two, its sum over diagrams can detect a zero-cycle invisible in cohomology.",
 "adhm-abjm-bethe-vacua":"One list of holonomies determines two. The map pairs every regular Bethe vacuum of the two theories at generic parameters and preserves its contribution to the twisted index on the common flux lattice.",
 "hilbert-vertex-mirror":"The meromorphic mirror identity for Hilbert schemes mixes partitions through elliptic stable envelopes, starting with two points.",
 "integral-local-series":"Integral local factors detect opposite circle weights. Reflection of the refined weights detects equality of the normal degrees.",
 "elementary-characters":"A single Laurent polynomial relates nilpotent Higgs fields in large degree to refined stable pairs for every twist.",
 "genus-two-double":"The perverse filtration separates the two gradings on a genus-two double, and the answer depends on the orientation.",
 "prescribed-cycles":"A normalized two-leg vertex at each node gives the stable pair count over a prescribed cycle on a local surface.",
 "del-pezzo-periods":"The difference of two pullback divisors distinguishes equal scalar periods on the degree-six del Pezzo mirror.",
 "ordinary-classes-hilbert-schemes":"With three points and two exterior factors, periods at infinity detect 48 of the 59 middle-weight harmonic forms. The ordinary class map has rank eleven.",
 "hilbert-chow-hooks":"A failure of extension across the diagonal contributes positively to the logarithm of the hook series.",
 "rigid-elliptic-node":"Two embedded points give an elliptic family of stable pairs a weighted count of four.",
 "witten-genus-two-double":"A third multiplication detects the difference between vanishing cohomology and its perverse graded space. Harmonic norms recover the filtration in a cylindrical model.",
 "balanced-genus-two-triple":"Restriction across the common origin separates 59 middle classes from the two groups of 57 on a genus-two triple.",
 "hitchin-dirac-three-points":"In rank three, the perverse grading and relative Lefschetz action on Hitchin cohomology have a realization on square-integrable Dirac kernels at positive level.",
 "threshold-matrix-elements":"How long must one wait to see only the ground states? On Eguchi–Hanson space doubling the detector range quadruples the time scale.",
 "two-quaternionic-branches":"Does a transverse vacuum on each branch bind a state where the branches meet? The full flat two-quaternion model has no square-integrable zero mode.",
 "four-bound-states-fi-wall":"Four neutral states stay bound at the wall. In the framed U(2) model even a detector confined to a small ball can distinguish survival from escape.",
 "framed-wall-scattering":"When binding is lost, two triplets have the same energy law. Near threshold the sign of one scalar reveals which triplet was prepared.",
 "dirac-hilbert-schemes":"The square-integrable Dirac character on a centred Hilbert scheme gives positivity of unpunctured hook polynomials.",
 "branch-zero-cycles":"The signature and the deck trace give the same normalized zero-cycle in rational Chow on the space of double covers.",
 "behrend-four-quintics":"The Behrend weights of two stable bundles distinguish four quintics with the same second neighbourhood along a genus-two curve.",
 "quintic-double-covers":"Cubic terms along a fixed genus-two curve on a quintic determine how much each of two exceptional double covers contributes.",
 "isolated-curves-normal-degrees":"A curve that stays isolated on the way to a positively coupled model forces equal normal degrees. A quintic shows how one line can lack a complement.",
 "least-second-variation-covers":"The best uniform lower bound on covers decays quadratically for a sum of lines and quartically for a nonsplit self-extension of a square root of the canonical bundle.",
 "stable-pairs-triple-curve":"One-point enlargements and divisors with a moving pole give complementary Euler integrals over a triple curve. A boundary of order three obstructs an integral splitting.",
 "integral-relations-nodal-curves":"An integral splitting on a transverse slice can fail when monodromy permutes the components of a nodal curve. In a compact stable-pair example the obstruction at the node count is measured by a squared factorial. Counting identical factors without order changes which relations survive.",
 "small-eigenvalues-hilbert-schemes":"At the first weight where the ordinary class map loses injectivity, the kernel gives precisely the eigenvalues of order t² under weak confinement.",
 "bagger-lambert-stability":"The one-site matter Hamiltonian has a sharp stability threshold. Below it, one vertex can force normalized transfer powers on a fixed finite graph to vanish strongly.",
 "opposite-flags-genus-two":"Exchanging the two normal lines preserves a 48-dimensional space on the genus-two triple. The two parametrizations differ by a sign on 19 dimensions.",
 "compact-lifts-genus-two":"Vanishing at the central cycle suffices for compact extension in multiplicity three. In multiplicity four each branch has at least eighteen independent obstructions.",
 "transverse-spectral-pairs":"For a general balanced splitting, twenty cyclic cubics up to scale admit a transverse field at the first length in genus six. The projected cycle records the pole divisor of its coefficient.",
 "spectral-cubic-crossing-formula":"After division by the smooth Hodge series, the first three logarithmic coefficients come from the crossings of a spectral cubic. In genus four the application at the involution covers Euler characteristics −18 through −15.",
 "spectral-cover-poles":"For a general balanced splitting in genus at least two, smooth covers give the coefficient of the highest possible pole at roots of unity whose order divides the curve degree. This coefficient can vanish.",
 "all-orders-circle-exchange":"The normalized stable-pair indices agree in integral K-theory over the Picard variety in every positive degree. A degree-one coefficient detects the theta divisor.",
 "geometric-universal-curve-product":"A geometric proof of the antidiagonal product identifies its integer exponents with signed elementary-cluster multiplicities.",
 "antidiagonal-universal-curve-counting":"Integral exponents: opposite circle weights realize the elementary-cluster factors under the universal Gromov–Witten evaluation.",
 "universal-integrality-counterexample":"Arithmetic boundary: a compact scalar exponent with fractional part 2/3, alongside integrality through divisibility two.",
 'uniform-hermitian-einstein-spectra':'The spectral mechanism: relative estimates for every small eigenvalue on connected bipartite supports, uniformly through arbitrarily separated positive scales.',
 'nonsimplicial-toric-stability-chambers':'Geometric realization: nonsimplicial tangent chambers, positive-spanning slope access without local freeness, and an explicit Calabi–Yau conifold transition.',
 'metric-response-hym-flow':'Metrics and flows: intrinsic response, singular inverses and actual HYM comparisons, culminating in the integrated theorem on the same tangent family.',

 "validation-bottleneck":"Discovery under multiple testing: why producing more hypotheses does not produce more independent evidence.",
 "ai-native-asset-manager":"An organizational argument about generating, challenging, sizing, and learning from investment beliefs.",
 "beyond-de-prado-and-cotton":"Three methods that bring expected-return forecasts into hierarchical and regularized portfolio construction.",
 "traceless-characters-instanton-gradings":"The instanton side: generators, gradings, and differential ranks for torus and two-bridge knots, with results credited to their sources.",
 "s-complex-torus-knots":"The torus-knot differential: floor-sum formulas, rank bounds, and a classification of when it vanishes.",
 "pillowcase-torus-knots":"The pillowcase side: a graded computation for the T(3,n) family and comparison with instanton homology.",
 "pretzel-instanton-pillowcase":"A suitable tangle decomposition of hyperbolic P(−2,3,q) pretzel knots and the resulting Floer comparison.",
 "pretzel-maurer-cartan":"A different decomposition needs bounding cochains; explicit algebraic deformations lead to conditional comparisons.",
 "af-point-operations":"Point operations in the Atiyah–Floer comparison, including genus-dependent correction terms.",
 "af-cobordism-i":"Compatibility with four-dimensional cobordism maps over the field of two elements.",
 "af-cobordism-ii":"The integral comparison: orientations, signed counts, and the remaining overall sign for each cobordism.",
 "af-cobordism-iii":"Usual singular gauge maps, the signed DFL count, and normalization by geometric count expressions for every closed connected three-manifold.",
 "one-bubble-neighborhoods":"An oriented neighborhood model at the first Uhlenbeck level of SO(3)-monopole moduli spaces under regularity hypotheses.",
 "exotic-four-manifolds":"A working revision deriving the full group presentation; the final filling question remains open.",
 "toric-tangent-stability":"Constructions of toric Fano varieties with stable tangent bundles, compared with Kähler–Einstein conditions.",
 "toric-tangent-blowups-bundles":"Stability criteria for specified Fano blowups and bundles, with a complete exact census of Picard-number-ten eightfolds.",
 "toric-local-stability-chambers":"Varying the polarization: an all-dimensional projective-bundle classification with arbitrarily many chamber boundaries, a geometric criterion, and local chambers for the 31 indecomposable semistable census cases.",
 "fjrw-central-charge-threshold":"One equation for the disk counts explains the primary threshold. Reciprocal rescalings account for every primary change at central charge one.",
 "fjrw-slope-ordered-factorization":"Extending from a chosen incoming family realizes an arbitrary ray order while preserving the data on earlier disks.",
 "fjrw-annular-scattering":"A real arc detects the chamber orbit. The inward crossings recover its differential, and one ordered homotopy works on every finite set of labels.",
 "fjrw-simultaneous-residues":"The number of configurations with two prescribed residue lists determines the coefficients produced by reordering two Hamiltonian flows.",
 "fjrw-theta-bases":"Follow an orbit sum around a circuit of the sextic surface. A single constant coefficient can prevent the whole basis from returning.",
 "fjrw-residue-periods":"Compare 144 generic solutions with the least positive degree of a cycle over their five phases. The latter is 36.",
 "fjrw-signed-residues":"Follow the three solutions around a loop. The two rooted disk spaces detect opposite intersection numbers even when each solution returns.",
 "fjrw-graded-spin-disks":"Cutting a homotopy computes the critical counts. On the normalized boundary, gluing signs can be summed over each residue solution.",
 "small-dolbeault-stability-walls":"From stability chambers to the equilibrium spectrum: every small Hermitian–Einstein eigenvalue is determined to uniform relative error by ranks and slope gaps, even at arbitrarily separated scales.",
 "small-dolbeault-eigenvalues":"Small spectral modes along Hermitian Yang–Mills flow, described by evolving weighted graph Laplacians in specified bundle classes.",
 "relative-metrics-reducible-yang-mills":"Relative surface gauge quotient-metric and small-spectrum estimates, uniform across changing stabilizers and arbitrarily separated scales.",
 "inverse-moduli-theory":"The inverse problem for moduli-space structures, including an obstruction to extending stabilizing bundles.",
 "compact-higgs-global-constraints":"Which local Higgs flows remain available when several singularities share one compact Calabi–Yau threefold?",
 "compact-higgs-quantum-transition":"An explicit coupled transition, its integral charge lattice, and its quantum thresholds.",
 "compact-higgs-magnetic-sheaves":"Magnetic sheaves, stability, and numerical contributions on the two sides of a specified compact transition.",
 "compact-higgs-finite-planck":"A local normal form for quaternionic Kähler quotients under a freeness hypothesis.",
 "page-curve-transition":"An order-one correction to the diagonal entropy approximation in the west-coast evaporation model.",
 "page-curve-higher-dimensions":"Critical fluctuations and finite-size Page transitions in a specified canonical random-state model.",
 "page-curve-not-enough":"Explicit examples separating entropy curves and spectral averages from finer ensemble and channel information.",
 "hawking-to-marchenko-pastur":"A tutorial from entanglement and Hawking radiation to random matrices, fluctuation laws, and the limits of entropy data.",
 "informational-singularities":"A conceptual distinction between informational completion and geometric completion in quantum gravity.",
 "prediction-markets-machine-economy":"An argument for market-generated risk signals in the institutional infrastructure of autonomous commerce.",
 "institutional-plumbing-machine-economy":"The identity, settlement, reputation, and liability systems that machine commerce would require.",
 "material-deployment-power":"How physical systems constrain the conversion of AI capability into sustained deployment and political power.",
 "algorithmic-plausible-deniability":"How algorithmic delegation can complicate attribution, intent, and deterrence.",
 "cy-non-smoothable":"Local obstructions: construct nonsmoothable examples from reflexive polytopes.",
 "cy-toric-pairs":"Ambient constructions: identify when toric deformations produce smoothings.",
 "cy-mirror-pairs":"A classification: study mirror pairs whose singularities are isolated on both sides.",
 "cy-vanishing-cycle":"A global obstruction: locally smoothable singularities need not smooth together.",
 "persistent-fano-node":"Follow the moving node on a Fano fivefold and see why varying both equations captures every small deformation.",
 "toric-link-periods":"Read the homological relations in marked link periods and follow a cubic obstruction from a toric cone to a projective threefold.",
 "stratified-cy-deformation-germs":"Recover the full marked analytic deformation space and distinguish two compact examples by multiplication in the nilradical.",
 "partial-smoothings-degree-six":"Determine which singularities persist on a partial smoothing and how integral divisor classes restrict at each one.",
 "cy-mixed-smoothing":"A criterion: combine the relation space with the allowed local smoothing components.",
 "cy-conifold-relations":"Mirror relations: compare integral relation lattices in specified Batyrev families."
}

# Focus sections are kept in content/<stem>.html. Each is a <section> with an id, an h2,
# an optional data-question and an optional status badge, which the research index collects.
FOCUS={
 "markets":["markets-evidence-allocation"],
 "topology":["topology-knots","topology-atiyah-floer","topology-wider-problems"],
 "calabi-yau":["calabi-yau-reading-guide","calabi-yau-universal-counting","calabi-yau-physics-companions"],
 "geometry":["geometry-stability-degeneration","geometry-categorical-kahler","geometry-harmonic-forms","geometry-equivariant-quantum","geometry-fjrw-scattering","geometry-inverse-moduli"],
 "physics":["physics-compact-higgs","physics-heterotic-k3","physics-topological-strings","physics-black-hole-information"],
}
STATUS_ORDER=[
 ("Integrated programme","Results proved apart have been joined by a theorem."),
 ("Developing programme","Established results, and a precisely identified missing bridge."),
 ("Exploratory frontier","First results, and a problem much larger than anything yet proved."),
 ("Proposed agenda","A question connecting existing work that no paper has yet answered."),
]
# The research index pairs each guide with an illustration; physics uses the essay art for its spectral law.
INDEX_ART={"physics":"one-law"}
# Manuscript groups: (label, focus-section id, slugs). Together they must list a guide's slugs in order.
GROUPS={
 "calabi-yau":[("Smoothability and mirror relations","six-paper-guide",["cy-non-smoothable","cy-toric-pairs","cy-mirror-pairs","cy-vanishing-cycle","cy-mixed-smoothing","partial-smoothings-degree-six","stratified-cy-deformation-germs","toric-link-periods","persistent-fano-node","cy-conifold-relations"]),
                ("Universal curve counting","universal-curve-counting",["curves-particles-and-symmetry","what-belongs-to-a-curve","universal-conifold-counting","universal-integrality-counterexample","antidiagonal-universal-curve-counting","geometric-universal-curve-product","integral-generators-threefold-curves","triple-curves-unbounded-denominators","integral-local-series","elementary-characters","genus-two-double","dirac-hilbert-schemes","framed-wall-scattering","four-bound-states-fi-wall","threshold-matrix-elements","two-quaternionic-branches","bagger-lambert-stability","hitchin-dirac-three-points","witten-genus-two-double","balanced-genus-two-triple","opposite-flags-genus-two","compact-lifts-genus-two","ordinary-classes-hilbert-schemes","small-eigenvalues-hilbert-schemes","hilbert-chow-hooks","rigid-elliptic-node","quintic-double-covers","behrend-four-quintics","branch-zero-cycles","prescribed-cycles","unramified-local-gw-wall-crossing","branched-triples-local-wall-crossing","spin-local-gw-of-curves","one-mark-specialization"]+CIRCLE_MATH+["ceresa-five-fixed-points"]+HILBERT_CURVES+NORMAL_GEOMETRY)],
 "topology":[("Knots and the pillowcase","knots",["traceless-characters-instanton-gradings","s-complex-torus-knots","pillowcase-torus-knots","pretzel-instanton-pillowcase","pretzel-maurer-cartan"]),
             ("Atiyah–Floer functoriality","atiyah-floer",["af-cobordism-i","af-cobordism-ii","af-cobordism-iii","af-point-operations"]),
             ("Four-manifolds","wider-problems",["one-bubble-neighborhoods","exotic-four-manifolds"])],
 "geometry":[("Stability and Geometric Degeneration","stability-degeneration",["toric-tangent-stability","toric-tangent-blowups-bundles","toric-local-stability-chambers","small-dolbeault-stability-walls","small-dolbeault-eigenvalues","uniform-hermitian-einstein-spectra","repeated-factor-he-spectra","nonsimplicial-toric-stability-chambers","metric-response-hym-flow","three-step-he-metrics","relative-metrics-reducible-yang-mills","wall-moduli-metrics","repeated-factor-moduli","k3-metric-wall-crossing","quiver-metric-wall-crossing","exceptional-cycles","integral-reconstruction","integral-attachments","canonical-metrics-singular-k3-moduli","l2-hodge-llv","l2-metric-uhlenbeck-boundary","cy-conifold-hodge-spectrum","curve-intersection-spectrum","nodal-threefold-spectrum","effective-hym-nodal-curves","global-gluing-hym-curves","type-k-hym-dynamics","all-time-hym-curves","relative-hodge-conifold-smoothings","conifold-hym-dynamics","conifold-integral-reconstruction","point-defects-hym-flow","local-hym-reduction","hym-initial-condition-phase","hym-wall-unstable-flow","uniform-hym-phase","singular-hym-metric-growth","mass-increase-acyclic-cancellation"]),
             ("Categorical Kähler Geometry","categorical-kahler-geometry",['phase-flow-convergence-kronecker', 'kempf-ness-function-quiver-complexes', 'phase-flow-acyclic-quivers', 'harmonic-paths-and-honeycombs']),
             ("Equivariant Quantum Geometry","equivariant-quantum-geometry",['fan-symmetries-exceptional-collections', 'del-pezzo-periods']),
             ("Open FJRW theory","fjrw-scattering",FJRW_PAPERS),
             ("Realization of moduli structures","inverse-moduli",["inverse-moduli-theory"])],
 "physics":[("Compact Higgs transitions","compact-higgs",["compact-higgs-global-constraints","compact-higgs-quantum-transition","compact-higgs-magnetic-sheaves","compact-higgs-finite-planck"]),
            ("Heterotic K3 compactification","heterotic-k3",["heterotic-k3-enhancement"]),
            ("Topological strings and curve counting","topological-strings",["circle-exchange-local-curves"]),
            ("Black-hole information","black-hole-information",["page-curve-transition","page-curve-higher-dimensions","page-curve-not-enough","hawking-to-marchenko-pastur","informational-singularities"])],
}
# Papers whose full entry lives in another guide, listed briefly under a guide's own manuscripts:
# (label, local section id, destination name, destination URL, slugs).
COMPANIONS={
 "physics":("Circle exchange and spectral curves","topological-strings","Universal curve counting","/research/calabi-yau/universal-curve-counting/#circle-exchange",CIRCLE_MATH+["framed-wall-scattering","four-bound-states-fi-wall","threshold-matrix-elements","two-quaternionic-branches","bagger-lambert-stability"]),
 "geometry":("Heterotic compactification","heterotic-companions","physics","/research/physics/#heterotic-k3",["heterotic-k3-enhancement"]),
 "calabi-yau":("Physics companions","physics-companions","physics","/research/physics/#manuscripts",["compact-higgs-global-constraints","compact-higgs-quantum-transition","compact-higgs-magnetic-sheaves","compact-higgs-finite-planck","circle-exchange-local-curves"]),
}

# Focused guides nested under a subject guide, at research/<guide>/<slug>/. Each renders the
# sections of content/<stem>.html, then a manuscripts list in reading order. A list may name a
# manuscript from FORTHCOMING, which has no catalogue record, page or link yet. The parent guide's
# manuscripts list keeps every catalogue paper, so the six guides still cover the catalogue exactly once.
FORTHCOMING={}
SUBGUIDES={
 "calabi-yau":[dict(slug="smoothability",name="Smoothability and deformation spaces",short="Smoothability and deformation spaces",
   question="When do local smoothings fit together?",
   intro="Conifold transitions connect Calabi–Yau families through singular spaces. Which local smoothings fit together, and when does the transition run in reverse on the mirror as Morrison predicted?",
   intro_fragment="smoothability-intro",hero_fragment="smoothability-cycles",image="conifold",
   stylesheet="assets/smoothability.css",stem="calabi-yau-smoothability-guide",section="six-paper-guide",
   overview="For the connection with curve counting and compact M-theory, see the",
   groups=[("Local models and constructions","local-models",["cy-non-smoothable","cy-toric-pairs"]),
           ("The thirty-point example","global-relations",["cy-mirror-pairs","cy-vanishing-cycle"]),
           ("Full and partial smoothings","deformation-space",["cy-mixed-smoothing","partial-smoothings-degree-six"]),
           ("Equations and higher obstructions","infinitesimal",["stratified-cy-deformation-germs","toric-link-periods","persistent-fano-node"]),
           ("Relations on the mirror","mirror-relations",["cy-conifold-relations"])]),
 dict(slug="universal-curve-counting",name="Universal curve counting",short="Universal curve counting",
   question="The hunt for the integers",
   intro="Which contributions belong to one curve? How two thirds led to integer multiplicities, a symmetry of the topological string and a missing line on a quintic.",
   intro_paragraphs=["To disprove a conjecture about counting curves, I needed only the fractional part of one number. It was two thirds.",
                     "The fraction came from a choice of how to rotate two lines. Keep the same threefold, the same curves and all their multiples. Reverse the rotation of the second line, and every exponent in the new product is an integer.",
                     "Why should that work? What is the very same rotation doing in the topological string? And where, on an actual curve, do we find the two lines we want to rotate?"],
   entry_links=[("#what-counts-as-one","Start with one curve"),("#experiment","Try the experiment"),("#further","Topic guides"),("#manuscripts","Find a paper")],
   image="conifold",hero_fragment="universal-curve-weights",illustrated=True,stylesheet="assets/universal-curve-counting.css",script="assets/universal-curve-counting.js",
   stem="universal-curve-counting-guide",section="universal-curve-counting",
   inline_archives=True,
   companion_slugs={"circle-exchange-local-curves"},
   paper_anchors={"derived-indecomposables-planar-curves":"singularities",
                  "proper-subcurves-plane-curve":"three-branches",
                  "area-recovery-normal-bundles":"area-recovery",
                  "homology-super-rigid-operators":"moving-covers",
                  "normal-degrees-area":"area-gap",
                  "isolated-curves-normal-degrees":"nearby-images",
                  "quintic-double-covers":"quintic-double-covers",
                  "behrend-four-quintics":"behrend-four-quintics",
                  "framed-vertex-exchange":"framed-vertex-exchange",
                  "hilbert-vertex-mirror":"hilbert-vertex-mirror",
                  "adhm-abjm-bethe-vacua":"adhm-abjm-bethe-vacua",
                  "exterior-sphere-correlators":"exterior-sphere-correlators",
                  "stable-pair-bethe-families":"stable-pair-bethe-families",
                  "jacobian-stable-pair-zero":"jacobian-stable-pair-zero",
                  "ceresa-five-fixed-points":"ceresa-five-fixed-points",
                  "integral-local-series":"integral-local-series",
                  "elementary-characters":"elementary-characters",
                  "genus-two-double":"genus-two-double",
                  "prescribed-cycles":"prescribed-cycles",
                  "dirac-hilbert-schemes":"dirac-hilbert-schemes",
                  "framed-wall-scattering":"framed-wall-scattering",
                  "four-bound-states-fi-wall":"four-bound-states-fi-wall",
                  "threshold-matrix-elements":"threshold-matrix-elements",
                  "two-quaternionic-branches":"two-quaternionic-branches",
                  "ordinary-classes-hilbert-schemes":"ordinary-classes-hilbert-schemes",
                  "hilbert-chow-hooks":"hilbert-chow-hooks",
                  "rigid-elliptic-node":"rigid-elliptic-node",
                  "witten-genus-two-double":"witten-genus-two-double",
                  "balanced-genus-two-triple":"balanced-genus-two-triple",
                  "hitchin-dirac-three-points":"hitchin-dirac-three-points",
                  "branch-zero-cycles":"branch-zero-cycles",
                  "least-second-variation-covers":"least-variation",
                  "circle-exchange-before-index":"circle-complexes","one-mark-specialization":"one-mark","integral-relations-nodal-curves":"nodal-relations","stable-pairs-triple-curve":"triple-curve","length-exterior-degree-plane-curves":"two-lengths",
                  "spectral-cover-poles":"spectral-covers",
                  "spectral-cubic-crossing-formula":"spectral-cubics",
                  "small-eigenvalues-hilbert-schemes":"small-eigenvalues-hilbert-schemes",
                  "bagger-lambert-stability":"bagger-lambert-stability",
                  "opposite-flags-genus-two":"opposite-flags-genus-two",
                  "compact-lifts-genus-two":"compact-lifts-genus-two",
                  "transverse-spectral-pairs":"transverse-spectral-pairs"},
   overview="For smoothability, mirror relations and the geometry of the transition, see the",
   groups=[("Lecture and mathematical physics survey","the-fraction",["curves-particles-and-symmetry","what-belongs-to-a-curve"]),
           ("Integral generators and local factors","integral-generators",["integral-generators-threefold-curves","universal-integrality-counterexample","antidiagonal-universal-curve-counting","geometric-universal-curve-product","one-mark-specialization","triple-curves-unbounded-denominators","integral-local-series"]),
           ("Circle exchange and mirror symmetry","circle-exchange",["circle-exchange-local-curves"]+[s for s in CIRCLE_MATH[:10] if s!="jacobian-stable-pair-zero"]),
           ("Jacobians and the Ceresa cycle","ceresa-five-fixed-points",["jacobian-stable-pair-zero","ceresa-five-fixed-points"]),
           ("Hitchin systems and harmonic forms","hitchin-dirac-three-points",["hitchin-dirac-three-points","dirac-hilbert-schemes","ordinary-classes-hilbert-schemes","small-eigenvalues-hilbert-schemes","hilbert-chow-hooks"]),
           ("Nilpotent fields and multiple curves","elementary-characters",["elementary-characters","genus-two-double","witten-genus-two-double","balanced-genus-two-triple","opposite-flags-genus-two","compact-lifts-genus-two"]),
           ("Binding and the continuum","framed-wall-scattering",["framed-wall-scattering","four-bound-states-fi-wall","threshold-matrix-elements","two-quaternionic-branches","bagger-lambert-stability"]),
           ("Spectral covers and crossings","spectral-covers",CIRCLE_MATH[10:]),
           ("Hilbert schemes of curves","hilbert-curves",HILBERT_CURVES),
           ("Super-rigidity and the two normal degrees","normal-geometry",NORMAL_GEOMETRY[:3]),
           ("Splitting and area","splitting",NORMAL_GEOMETRY[3:]),
           ("Specialization across a conifold","conifold-specialization",["universal-conifold-counting"]),
           ("Prescribed cycles and local wall crossing","local-walls",["prescribed-cycles","quintic-double-covers","behrend-four-quintics","branch-zero-cycles","rigid-elliptic-node","unramified-local-gw-wall-crossing","branched-triples-local-wall-crossing","spin-local-gw-of-curves"])])],
 "geometry":[dict(slug="from-curve-counts-to-harmonic-forms",name="From Curve Counts to Harmonic Forms",short="Hitchin systems",
   question="From Curve Counts <br>to <em>Harmonic Forms</em>",
   intro="Can we follow a geometric class into quantum theory? From the two thirds in a curve count to a harmonic form on the space of three points in a plane.",
   image="harmonic-contours",hero_fragment="harmonic-forms-hero",intro_fragment="harmonic-forms-intro",
   stem="harmonic-forms-guide",section="harmonic-forms",illustrated=True,stylesheet="assets/harmonic-forms.css",script="assets/harmonic-forms.js",
   overview="For more on bundles, metrics and moduli spaces, see the",
   shared_papers=True,
   groups=[("Hitchin systems and the seven copies","seven-copies",["hitchin-dirac-three-points"]),
           ("Circle exchange and mirror symmetry","circle-exchange",["all-orders-circle-exchange","circle-exchange-before-index","hilbert-vertex-mirror"]),
           ("Dirac kernels and positivity","clusters",["dirac-hilbert-schemes"]),
           ("Nilpotent fields and local curves","higgs-fields",["elementary-characters","genus-two-double"]),
           ("Ordinary classes and periods","periods",["ordinary-classes-hilbert-schemes","balanced-genus-two-triple","hilbert-chow-hooks","what-belongs-to-a-curve"])]),
  dict(slug="quantitative-moduli",name="Stability and Geometric Degeneration",short="Stability & Degeneration",
   question="How does geometry change near a singular limit?",
   subtitle="Canonical metrics, weak directions and slow motion",
   intro="Near a stability wall, a bundle can split, a canonical metric can lose rigidity, and motion towards equilibrium can become very slow. This programme studies those changes through finite models, then follows their consequences for moduli spaces and for bundles on degenerating curves and threefolds.",
   intro_paragraphs=['We study holomorphic vector bundles on compact Kähler manifolds: families of complex vector spaces varying holomorphically over a curved complex base. A bundle is slope-stable when every proper holomorphic subsheaf of smaller positive rank has smaller degree per rank. Degree depends on the chosen Kähler class, or polarization; as that class varies, equal slopes define stability walls.', 'One question is how canonical Hermitian–Einstein metrics on these bundles behave near a wall. Another concerns their moduli space, which parametrizes bundles of fixed rank and Chern classes up to isomorphism. Its harmonic L² metric measures the size of bundle deformations. Small eigenvalues, slow Hermitian–Yang–Mills flow and collapsing distances connect these two levels of geometry.', 'The local theory starts near a fixed polystable bundle—a direct sum of stable bundles of equal slope. Compact K3 surfaces provide concrete bases where exceptional cycles in moduli space collapse and their integral topology can be followed through wall crossing. Other parts of the programme let the underlying curve or Calabi–Yau threefold degenerate too, creating additional small modes that require separate estimates.'],
   image="stability-wall",stem="quantitative-moduli-guide",section="stability-degeneration",stylesheet="assets/quantitative-moduli.css",hero_fragment="quantitative-moduli-figure",lead_section="question",
   overview="The broader subject overview, including open FJRW theory and inverse moduli, is the",
   groups=[("The general local theorem","local-theorem",["local-hym-reduction"]),
           ("K3 metric wall crossing","k3-wall-crossing",["k3-metric-wall-crossing","quiver-metric-wall-crossing"]),
           ("Compact K3 topology and global metrics","global-geometry",["exceptional-cycles","integral-reconstruction","integral-attachments","canonical-metrics-singular-k3-moduli","l2-hodge-llv","l2-metric-uhlenbeck-boundary"]),
           ("Calabi–Yau smoothing geometry","conifold-smoothing",["cy-conifold-hodge-spectrum","relative-hodge-conifold-smoothings","conifold-hym-dynamics","conifold-integral-reconstruction"]),
           ("Spectra and flow on degenerating spaces","degenerating-spaces",["curve-intersection-spectrum","nodal-threefold-spectrum","effective-hym-nodal-curves","global-gluing-hym-curves","type-k-hym-dynamics","all-time-hym-curves"]),
           ("Chambers and geometric realizability","chambers",["toric-tangent-stability","toric-tangent-blowups-bundles","toric-local-stability-chambers","nonsimplicial-toric-stability-chambers"]),
           ("Stationary metrics and small spectra","spectra",["small-dolbeault-stability-walls","uniform-hermitian-einstein-spectra","repeated-factor-he-spectra","three-step-he-metrics"]),
           ("Quotient metrics and repeated-factor moduli","singular-quotient-metrics",["relative-metrics-reducible-yang-mills","wall-moduli-metrics","repeated-factor-moduli"]),
           ("Metric response and dynamics","dynamics",["small-dolbeault-eigenvalues","metric-response-hym-flow","hym-initial-condition-phase","hym-wall-unstable-flow","uniform-hym-phase"]),
           ("Singular graded limits","singular-graded-limits",["singular-hym-metric-growth","point-defects-hym-flow"]),
           ("Categorical phase flows","categorical-phase-flows",["mass-increase-acyclic-cancellation"])]),
   dict(slug="categorical-kahler-geometry",name="Categorical Kähler Geometry",short="Categorical Kähler Geometry",
        question="Categorical Kähler geometry on quivers",
        intro="The minimizing flow on a finite acyclic quiver recovers the Harder–Narasimhan filtration. Over a Novikov field, harmonic paths realize prescribed boundary norms in the A₂ honeycomb case.",
        intro_paragraphs=["Haiden, Katzarkov, Kontsevich and Pandit proposed studying stability by evolving Hermitian metrics. I study their flow on quiver representations, diagrams of vector spaces and linear maps, and on complexes of these diagrams.",
                          "For every nonzero representation of a finite acyclic quiver, the rates at which vectors shrink recover its Harder–Narasimhan filtration. On certain complexes mass can rise while the acyclic part decays. Over a Novikov field, I construct harmonic paths from boundary norms in the A₂ honeycomb case."],
        entry_links=[("phase-flow-acyclic-quivers","Read the filtration theorem"),
                     ("harmonic-paths-and-honeycombs","Read the honeycomb theorem")],
        image="geometry",hero_fragment="categorical-kahler-figure",stem="categorical-kahler-guide",
        section="categorical-kahler-geometry",overview="For stability walls, equivariant quantum geometry and related research, see the",
        companion_slugs={"mass-increase-acyclic-cancellation"},
        paper_anchors={"phase-flow-convergence-kronecker":"cancellation",
                       "kempf-ness-function-quiver-complexes":"potential"},
        series_starts={"related-work":11,"filtration":1,"harmonic-paths":12},
        groups=[("Precursor · Stability & Degeneration","related-work",["mass-increase-acyclic-cancellation"]),
                ("Quiver-flow trilogy","filtration",["phase-flow-convergence-kronecker","kempf-ness-function-quiver-complexes","phase-flow-acyclic-quivers"]),
                ("Harmonic paths · Paper 12 in the degeneration atlas","harmonic-paths",["harmonic-paths-and-honeycombs"])]),
   dict(slug="open-fjrw",name="Wall crossing in open FJRW theory",short="Open FJRW theory",
        question="Five ways to join two disks",
        intro="A guide to wall crossing in open FJRW theory, from the central-charge threshold to annular scattering, simultaneous residues, graded spin disks and theta bases on the sextic surface.",
        intro_paragraphs=["Pick a marked point on the rim of each disk. You can join the disks there if the marks have opposite types. In the picture there are five choices. Four carry one sign and the fifth carries the other.",
                          "In the open FJRW theory of x⁴ + y⁴, these five choices explain a change of −¾ when two walls trade places. The disk counts call for a coefficient of ¼. Where does the extra one come from?"],
        entry_links=[("#mixed-coefficient","Follow the calculation"),("#threshold","Start with the theory"),("#manuscripts","Find a paper")],
        image="colliding-walls",hero_fragment="open-fjrw-disks",stylesheet="assets/open-fjrw.css",
        stem="open-fjrw-guide",section="fjrw-scattering",groups=FJRW_GROUPS,
        paper_anchors={"fjrw-slope-ordered-factorization":"ray-order","fjrw-graded-spin-disks":"spin-disks","fjrw-signed-residues":"fixed-ends","fjrw-residue-periods":"integral-periods","fjrw-theta-bases":"theta-bases"},
        overview="For stability walls, quiver representations and other questions about moduli spaces, see the")],
 "topology":[dict(slug="atiyah-floer",name="Atiyah–Floer theory: from isomorphisms to functoriality",short="Atiyah–Floer theory",
   question="When two theories share their invariants, do they share their maps?",
   intro="The Atiyah–Floer conjecture predicts that two Floer theories of a three-manifold agree: one counts instantons on a four-dimensional cylinder, the other counts holomorphic curves in a moduli space of flat connections on a splitting surface. Daemi, Fukaya and Lipyanskiy proved an isomorphism of this kind for framed instanton homology. The papers collected here ask what lies beyond the isomorphism of groups: whether the comparison respects the maps that four-dimensional cobordisms induce, with which signs, and in which orientation conventions.",
   image="cobordism",stem="atiyah-floer-guide",section="atiyah-floer",
   groups=[("The cobordism series","progression",["af-cobordism-i","af-cobordism-ii","af-cobordism-iii"]),("Operations","operations",["af-point-operations"])])],
}

def focus_sections(stems):
    out=[]
    for stem in stems:
        text=(ROOT/f"content/{stem}.html").read_text()
        if "<!-- geometry-cycle-experiment -->" in text:
            text=text.replace("<!-- geometry-cycle-experiment -->",(ROOT/"content/geometry-cycle-experiment.html").read_text())
        status=re.search(r'<span class="status[^"]*">([^<]+)</span>',text)
        question=re.search(r'data-question="([^"]+)"',text)
        remains=re.search(r'data-remains="([^"]+)"',text)
        out.append(dict(id=re.search(r'<section\b[^>]*\bid="([^"]+)"',text)[1],
                        title=re.sub(r"<[^>]+>","",re.search(r"<h2[^>]*>(.*?)</h2>",text,re.S)[1]).strip(),
                        status=status[1] if status else None,
                        question=html.unescape(question[1]) if question else "",
                        remains=html.unescape(remains[1]) if remains else "",
                        text=text))
    assert all(s["status"] in (None,*[x for x,_ in STATUS_ORDER]) for s in out),"Unknown focus status"
    return out

def paper_contexts():
    """Map each paper to its home guide and programme section; tools/update-papers.py links paper pages to it."""
    result={}
    companions={}
    for p in programs:
        sections={s["id"]:s for s in focus_sections(FOCUS.get(p["slug"],[]))}
        default=next((s["id"] for s in sections.values() if s["status"]),None)
        for _,anchor,slugs in GROUPS.get(p["slug"],[(None,default,p["slugs"])]):
            s=sections.get(anchor)
            for slug in slugs:
                result[slug]=dict(guide=p["name"],url=f'/research/{p["slug"]}/'+(f'#{anchor}' if s else ''),
                                  section=s["title"].rstrip(".") if s else None,status=s["status"] if s else None)
        # A paper treated in a focused guide points there; the stage is that of the programme the guide presents.
        for sg in SUBGUIDES.get(p["slug"],[]):
            for _,anchor,slugs in sg["groups"]:
                for slug in slugs:
                    if slug in by_slug and slug not in sg.get("companion_slugs", ()):
                        target=sg.get("paper_anchors",{}).get(slug,anchor)
                        url=f'/research/{p["slug"]}/{sg["slug"]}/#{target}'
                        if sg.get("shared_papers"):
                            # Keep the existing subject home and add the new reading route.
                            companions[slug]=(url,sg["name"])
                        else:
                            result[slug]=dict(guide=p["name"],url=url,section=sg["name"],status=sections[sg["section"]]["status"])
    assert set(result)=={x["slug"] for x in papers},"Every paper needs one home guide"
    for slug,companion in companions.items():
        result[slug]["companion_guide"]=companion
    return result

def status_badge(status):
    return f'<span class="status {status.split()[0].lower()}">{status}</span>'

def illustration_url(img):
    asset = f"assets/illustrations/{img}.svg"
    version = __import__("hashlib").sha256((ROOT / asset).read_bytes()).hexdigest()[:12]
    return f"/{asset}?v={version}"

def explorer_card(x):
    route,img,kicker,title,desc,meta=x
    return f'''<a class="visual-link" href="/{route}/"><div class="art-panel"><img src="{illustration_url(img)}" alt="" width="800" height="500" loading="lazy"></div><p class="kicker">{kicker}</p><h3>{title} <span class="arrow" aria-hidden="true">↗</span></h3><p>{desc}</p><p class="small">{meta}</p></a>'''

# The homepage offers short entry points; full scope lives in the research guides.
HOME_SUBJECTS = {
    "markets": ("Markets & inference", "What does a good track record prove?", "Returns are evidence that a strategy worked in particular conditions. The finance research asks how to test explanations, use forecasts and build institutions that learn."),
    "topology": ("Topology & Floer theory", "What survives when we cut a space apart?", "Cutting a manifold turns a global question into a problem about pieces and their boundaries. The work studies knots, four-manifolds and the maps relating Floer theories."),
    "calabi-yau": ("Calabi–Yau geometry", "When can a singular space become smooth?", "Follow relations among cycles through mirror symmetry and curve counts through a transition. A fractional exponent leads back to the geometry of a single curve."),
    "geometry": ("Geometry & moduli", "What can a metric or a symmetry reveal?", "Stability walls govern metrics on bundles. Metric flows recover filtrations on quivers, and fan symmetries permute exceptional objects on toric Fano varieties."),
    "physics": ("Theoretical physics", "How much of physics can we recover from geometry?", "How does the shape of the extra dimensions determine a particle’s mass and charge? My work also explores duality in quantum field theory and the fate of information in black holes."),
    "ai-institutions": ("AI, institutions & power", "What changes when intelligence becomes abundant?", "Evidence, institutions and physical infrastructure still limit what can be done. The work follows those constraints through firms, machine economies and relations between states."),
}

def research_cards():
    assert set(HOME_SUBJECTS) == {p["slug"] for p in programs}
    cards = []
    for p in programs:
        label, question, summary = HOME_SUBJECTS[p["slug"]]
        route = "/research/theoretical-physics/" if p["slug"] == "physics" else f'/research/{p["slug"]}/'
        cards.append(f'<article class="front-subject"><p class="kicker">{E(label)}</p><h3><a href="{route}">{E(question)} <span class="arrow" aria-hidden="true">↗</span></a></h3><p>{E(summary)}</p></article>')
    return ''.join(cards)

def curve_programme_feature(*, homepage=False):
    template = "home-curve-programme.html" if homepage else "curve-programme-feature.html"
    feature = (ROOT/"content"/template).read_text()
    links = link("/research/curves-particles-and-symmetry/", "Explore the programme ")
    if homepage:
        film = link("https://www.youtube.com/watch?v=dx637lcOiAw", "Watch on YouTube ")
        links = f'<div class="entry-links">{links}{film}</div>'
    return feature.replace("{{PROGRAMME_LINKS}}", links)

def build_home():
    selected_papers = [
        ("validation-bottleneck", "Language models have made investment hypotheses free. The evidence that can judge them still arrives one year per year, and the paper works out what that does to discovery."),
        ("cy-conifold-relations", "Mirror symmetry trades relations among exceptional curves for relations among vanishing spheres. The paper proves the trade exact, as an equality of integral lattices, for specified Batyrev families near the maximally degenerate limit."),
        ("page-curve-not-enough", "An entropy curve can agree exactly while the ensembles behind it fluctuate differently and the channels behind it differ in what they keep. The paper builds exact finite examples of both."),
        ("ai-native-asset-manager", "When analysis is cheap, the scarce resource is the architecture by which a firm generates, challenges, sizes and learns from its beliefs. The paper designs an investment firm around it."),
        ("af-cobordism-i", "Daemi, Fukaya and Lipyanskiy identified framed instanton homology with a Lagrangian Floer homology. The paper proves that such identifications also respect four-dimensional cobordism maps, over the field of two elements."),
        ("compact-higgs-finite-planck", "Without gravity, a Higgs branch comes with a dial that can smooth its singularity. With gravity the dial disappears, and the paper shows that the singularity keeps its shape, under stated freeness and regularity hypotheses."),
    ]
    paper_cards = []
    for slug,desc in selected_papers:
        p=by_slug[slug]
        paper_cards.append(f'<article><p class="kicker">{E(p["label"])}</p><h3><a href="/papers/{slug}/">{E(p["title"])}</a></h3><p class="small">{desc}</p></article>')
    # Retain the authoritative update descriptions and their first-sentence excerpts.
    latest = sorted(json.loads((ROOT/"data/updates.json").read_text()), key=lambda x:x["date"], reverse=True)[:3]
    updates = []
    for u in latest:
        summary = re.split(r'(?<=[.!?])\s+(?=[A-Z])', u["description"])[0]
        date = datetime.fromisoformat(u["date"]).strftime("%-d %B %Y")
        updates.append(f'<article class="front-update"><time datetime="{u["date"]}">{date}</time><h3><a href="{E(u["url"],quote=True)}">{E(u["title"])}</a></h3><p>{E(summary)}</p></article>')
    body = (ROOT/"content/home.html").read_text().replace("{{CURVE_PROGRAMME}}", curve_programme_feature(homepage=True)).replace("{{SELECTED_PAPERS}}", ''.join(paper_cards)).replace("{{RESEARCH_AREAS}}", research_cards()).replace("{{UPDATES}}", ''.join(updates))
    person = '<script type="application/ld+json">'+(ROOT/"data/person.json").read_text()+'</script>'
    version = __import__("hashlib").sha256((ROOT/"assets/home.css").read_bytes()).hexdigest()[:12]
    extra = f'<link rel="stylesheet" href="/assets/home.css?v={version}">'+person
    page("index.html", "Bernd Johannes Wuebben", "Research papers and essays by Bernd Wuebben in finance, mathematics, theoretical physics, AI, and international relations.", body, extra=extra, cls="front-page")


RANKING_LINKS = [
    ("mathematics", "Highlights of my mathematical work"),
    ("physics", "Highlights of my work in theoretical physics"),
]


def build_ranking(subject, title, intro, guide_link=""):
    ranking = json.loads((ROOT / f"data/{subject}-ranking.json").read_text())
    slugs = [entry["slug"] for entry in ranking["papers"]]
    if not slugs or len(set(slugs)) != len(slugs):
        raise ValueError(f"The {subject} ranking requires a nonempty list of distinct papers")
    if any(not entry["significance"].strip() for entry in ranking["papers"]):
        raise ValueError(f"Every paper in the {subject} selection needs an explanation")
    rows = []
    for position, entry in enumerate(ranking["papers"], start=1):
        paper = by_slug[entry["slug"]]
        rows.append(f'''<li>
  <span class="rank-number">{position}</span>
  <h2><a href="/papers/{E(paper["slug"])}/">{E(paper["title"])}</a></h2>
  <p>{E(entry["significance"])}</p>
</li>''')
    date = datetime.fromisoformat(ranking["as_of"]).date()
    related = "".join(link(f"/papers/{other}-ranking/", label, "ranking-link")
                      for other, label in RANKING_LINKS if other != subject)
    body = f'''<header class="ranking-heading">
  <div class="ranking-meta">
    <a href="/papers/"><span aria-hidden="true">← </span>All papers</a>
    <time datetime="{date}">{date:%-d %B %Y}</time>
    {related}
  </div>
  <div class="ranking-intro"><h1>{title}</h1>
  <p>{E(intro)}{guide_link}</p></div>
</header>
<ol class="ranked-papers" role="list" aria-label="{title}">
{chr(10).join(rows)}
</ol>
<p class="ranking-return"><a href="/papers/">Browse all papers <span aria-hidden="true">→</span></a></p>'''
    css = "assets/mathematics-ranking.css"
    version = __import__("hashlib").sha256((ROOT / css).read_bytes()).hexdigest()[:12]
    page(f"papers/{subject}-ranking/index.html", title, intro,
         body, extra=f'<link rel="stylesheet" href="/{css}?v={version}">', cls=f"{subject}-ranking")
    return slugs

def build_explorers():
    body='''<header class="page-intro"><p class="kicker">Visual companions to the papers</p><h1>Constructions,<br>made explicit.</h1><p class="intro">A picture can show a relation before anyone understands its proof, and a numerical example can expose a distinction a formula hides. Each companion makes one construction from the research explicit, with the assumptions and limits of its model stated beside it.</p><p class="small"><a href="/papers/">Research papers ↗</a> · <a href="/research/">Guides to the research ↗</a></p></header><div class="visual-grid">'''
    body+=''.join(map(explorer_card,explorers))+'</div>'
    body+='''<aside class="guide-aside"><p>A place to start.</p><p class="small">The <a href="/beyond-hrp-lab/">portfolio lab</a> starts with familiar decisions about risk and return. The <a href="/pillowcase-explorer/">pillowcase explorer</a> builds its geometry one move at a time. For a tour across the subjects, start with <a href="/not-enough.html">Not Enough</a>.</p></aside>'''
    page("explorers/index.html","Explorers","Interactive laboratories and a research atlas in geometry, topology, geometric analysis, and portfolio construction.",body,image="conifold")

def guide_rows():
    body='<section class="guide-rows" aria-label="The six guides">'
    for i,p in enumerate(programs):
        sections=[x for x in focus_sections(FOCUS.get(p["slug"],[])) if x["status"]]
        # Stages belong to programmes. A focused guide is the page of one programme and is linked beside it.
        guides={sg["section"]:sg for sg in SUBGUIDES.get(p["slug"],[])}
        def entry(x):
            guide=guides.get(x["id"])
            target=f'/research/{p["slug"]}/{guide["slug"]}/' if guide else f'/research/{p["slug"]}/#{x["id"]}'
            extra=f'<a class="guide-link" href="{target}">Focused guide ↗</a>' if guide else ''
            return f'<li><a href="{target}">{E(x["title"].rstrip("."))}</a>{extra}{status_badge(x["status"])}</li>'
        items=''.join(entry(x) for x in sections) or ''.join(f'<li><span>{E(t)}</span></li>' for t,_ in p["themes"])
        if p["slug"] == "physics":
            items += '<li><a href="/research/theoretical-physics/">Theoretical physics by subject</a><a class="guide-link" href="/research/theoretical-physics/">Focused guide ↗</a></li>'
        art=INDEX_ART.get(p["slug"],p["image"])
        body+=f'''<article class="guide-row"><a class="guide-row-art" href="/research/{p["slug"]}/" aria-label="{E(p["name"])}"><img src="{illustration_url(art)}" alt="" width="800" height="500" loading="lazy"></a><div><p class="kicker">0{i+1} · {E(p["name"])}</p><h2><a href="/research/{p["slug"]}/">{E(p["question"])}</a></h2><p class="guide-row-intro">{p["intro"]}</p><ul class="guide-programmes">{items}</ul>{link("/research/"+p["slug"]+"/","Open the guide")}</div></article>'''
    return body+'</section>'

def stage_table():
    body='<section class="section-block" id="where-the-work-stands"><p class="kicker">Programmes within the guides</p><h2>Where the work stands.</h2><p class="focus-lede">The programmes differ in how far each argument has reached.</p><table class="stage-table"><thead><tr><th scope="col">Programme</th><th scope="col">Stage</th><th scope="col">What remains</th></tr></thead><tbody>'
    sections=[(p,x) for p in programs for x in focus_sections(FOCUS.get(p["slug"],[])) if x["status"]]
    for status,definition in STATUS_ORDER:
        for p,x in sections:
            if x["status"]!=status:continue
            assert x["remains"],"Programme section needs data-remains: "+x["id"]
            guide=next((sg for sg in SUBGUIDES.get(p["slug"],[]) if sg["section"]==x["id"]),None)
            target=f'/research/{p["slug"]}/{guide["slug"]}/' if guide else f'/research/{p["slug"]}/#{x["id"]}'
            body+=f'<tr><td><a href="{target}">{E(x["title"].rstrip("."))}</a><span class="stage-guide">{E(p["name"])}</span></td><td><span title="{E(definition,quote=True)}">{status_badge(status)}</span></td><td>{E(x["remains"])}</td></tr>'
    return body+'</tbody></table></section>'

GUIDE_CONTENTS = '<nav id="contents" class="page-contents" aria-label="On this page" tabindex="-1" data-return-label="Contents"><p class="kicker">On this page</p><ol>'

def build_research():
    page("research/index.html","Research","Reading guides to six strands of research by Bernd Wuebben.",'''<header class="page-intro"><p class="kicker">Research programs</p><h1>The questions<br>behind the papers.</h1><p class="intro">A paper isolates one question, sharply enough that an argument becomes possible. The sharpening has a price: the paper stops saying which constructions it borrowed, which distinctions it exposed for its neighbours, and what it left unresolved. These guides put that context back.</p><p><a class="button" href="/papers/">Complete collection of research papers ↗</a></p></header>'''+curve_programme_feature()+guide_rows()+stage_table()+(ROOT/"content/research-connections.html").read_text(),image="geometry")
    missing=[slug for p in programs for slug in p["slugs"] if slug not in roles]
    assert not missing,"Every paper in a guide needs a one-line role in roles: "+", ".join(missing)
    for p in programs:
        focus=focus_sections(FOCUS.get(p["slug"],[]))
        hero_art=(ROOT/f'content/{p["hero_fragment"]}.html').read_text() if p.get("hero_fragment") else f'<img src="{illustration_url(p["image"])}" width="800" height="500" alt="Schematic illustration of {E(p["name"])}">'
        body=f'''<header class="program-hero"><div><p class="kicker"><a href="/research/">Research</a> / {E(p["name"])}</p><h1>{p["question"]}</h1><p class="intro">{p["intro"]}</p></div>{hero_art}</header>'''
        if focus:
            body+=GUIDE_CONTENTS
            if p["slug"] == "physics":
                body+='<li><a href="/research/theoretical-physics/">Theoretical physics by subject ↗</a></li><li><a href="/papers/physics-ranking/">Selected papers in theoretical physics ↗</a></li>'
            for s in focus+[dict(id="manuscripts",title="The manuscripts.",status=None)]:
                body+=f'<li><a href="#{s["id"]}">{E(s["title"].rstrip("."))}</a>'+(status_badge(s["status"]) if s["status"] else "")+'</li>'
            body+='</ol></nav>'
        if p.get("reading_fragment"):
            body+=(ROOT/f'content/{p["reading_fragment"]}.html').read_text().replace("{{SCOPE}}",p["scope"])
        else:
            body+=f'''<section class="section-block"><p class="kicker">A route through the subject</p><h2>{p["name"]}</h2><div class="reading-path">'''
            for i,(title,desc) in enumerate(p["themes"]):
                body+=f'<div><p class="kicker">0{i+1}</p><h3>{title}</h3><p class="small">{desc}</p></div>'
            body+='</div><div class="prose-columns"><div><h3>'+p["start_text"]+'</h3><p>'
            if p["explorer"]:
                body+=link(p["explorer"],"Open the visual introduction")+'</p><p class="small">Then continue to the manuscripts below. The illustrations offer intuition; each paper states the mathematical or empirical scope of its argument.</p>'
            else:
                body+=link('/papers/'+p["start"]+'/',E(by_slug[p["start"]]["title"]))+'</p>'
            body+='<p class="small">A manuscript to begin with: <a href="/papers/'+p["start"]+'/">'+E(by_slug[p["start"]]["title"])+'</a>.</p>'
            body+='</div><div><h3>Scope of the work</h3><p class="small">'+p["scope"]+'</p></div></div></section>'
        body+="".join(s["text"] for s in focus)
        body+=f'<section class="section-block" id="manuscripts"><p class="kicker">{len(p["slugs"])} papers · Suggested reading sequence</p><h2>The manuscripts.</h2>'
        groups=GROUPS.get(p["slug"],[(None,None,p["slugs"])])
        assert [s for g in groups for s in g[2]]==p["slugs"],"Manuscript groups must list the guide's papers in order: "+p["slug"]
        i=0
        for label,anchor,slugs in groups:
            if label:
                count=f'{len(slugs)} paper'+('s' if len(slugs)>1 else '')
                body+=f'<p class="paper-group">{E(label)} · {count}<a href="#{anchor}">The programme ↑</a></p>'
            body+=f'<ol class="program-papers" start="{i+1}">'
            for slug in slugs:
                i+=1
                body+=manuscript_item(i,slug)
            body+='</ol>'
        if p["slug"] in COMPANIONS:
            label,anchor,home_label,home,slugs=COMPANIONS[p["slug"]]
            count=f'{len(slugs)} paper'+('s' if len(slugs)>1 else '')
            body+=f'<p class="paper-group">{E(label)} · {count}<a href="#{anchor}">Reading notes ↑</a></p><ul class="companion-papers">'
            body+="".join(f'<li><a href="/papers/{slug}/">{E(by_slug[slug]["title"])}</a><span class="small">{E(roles.get(slug,""))}</span></li>' for slug in slugs)
            body+=f'</ul><p class="small">Full entries, with abstracts, are in the <a href="{home}">{E(home_label)} guide</a>.</p>'
        body+='</section>'
        extra=""
        for asset in ([p["stylesheet"]] if p.get("stylesheet") else [])+p.get("scripts",[]):
            version=__import__("hashlib").sha256((ROOT/asset).read_bytes()).hexdigest()[:12]
            extra+=f'<link rel="stylesheet" href="/{asset}?v={version}">' if asset.endswith(".css") else f'<script src="/{asset}?v={version}" defer></script>'
        page(f'research/{p["slug"]}/index.html',p["name"],p["intro"],body,image=p["image"],extra=extra)

def manuscript_item(i,slug):
    """One numbered entry of a manuscripts list: a catalogue paper, or a forthcoming manuscript without a page."""
    if slug in by_slug:
        item=by_slug[slug]
        return f'''<li><span class="paper-number">{i:02}</span><div><h3><a href="/papers/{slug}/">{E(item["title"])}</a></h3><p class="small">{E(roles.get(slug,item["label"]))}</p><p class="small">{E(item["status"])} · {item["publication_date"][:4]} · <a href="/papers/{slug}/">Abstract, PDF &amp; citation ↗</a></p><details><summary>Read the abstract</summary>{item["abstract_html"]}</details></div></li>'''
    item=FORTHCOMING[slug]
    return f'''<li><span class="paper-number">{i:02}</span><div><h3>{E(item["title"])}</h3><p class="small">{E(item["role"])}</p><p class="small">{E(item["status"])} · {item["year"]}</p><details><summary>Read a summary</summary>{item["summary"]}</details></div></li>'''

def inline_archive_links(text, slugs):
    """Resolve paper links in the guide prose before adding the local reading list."""
    cited=set()
    def replace(match):
        slug=match[1]
        paper=by_slug[slug]
        archive=paper.get("archive")
        if paper.get("pdf") and (not archive or paper.get("archive_update_pending")):
            # Keep the current text accessible until its archival edition is available.
            cited.add(slug)
            return match[0]
        if archive["name"]=="arXiv" or (archive["name"]=="Zenodo" and paper.get("guide_use_concept_doi")):
            url=archive["url"]
        elif archive["name"]=="Zenodo":
            edition=archive["version_doi"].rsplit(".",1)[1]
            url=f"https://zenodo.org/records/{edition}"
        else:
            raise ValueError(f"{slug} needs an arXiv or Zenodo record")
        cited.add(slug)
        return f'href="{E(url)}" title="{E(paper["title"])} ({archive["name"]})"'
    text=re.sub(r'href="/papers/([a-z0-9-]+)/"',replace,text)
    missing=set(slugs).intersection(by_slug)-cited
    if missing:
        raise ValueError("Missing inline paper links: "+", ".join(sorted(missing)))
    return text

def build_subguides():
    for p in programs:
        for sg in SUBGUIDES.get(p["slug"],[]):
            text=(ROOT/f"content/{sg['stem']}.html").read_text()
            if sg["slug"]=="universal-curve-counting":
                experiment=(ROOT/"content/universal-curve-counting-experiment.html").read_text()
                text=text.replace("{{EXPERIMENT}}",experiment)
            sections=re.findall(r'<section\b[^>]*\bid="([^"]+)"[^>]*>.*?<h2[^>]*>(.*?)</h2>',text,re.S)
            assert sections,"A focused guide needs sections with ids and headings: "+sg["slug"]
            slugs=[s for _,_,group in sg["groups"] for s in group]
            missing=[s for s in slugs if s not in by_slug and s not in FORTHCOMING]
            assert not missing,"Unknown manuscripts in focused guide: "+", ".join(missing)
            assert all(s in roles for s in slugs if s in by_slug),"Every catalogue paper in a focused guide needs a role"
            if sg["slug"]=="universal-curve-counting":
                from curve_figures import draw_figures
                # The companion topics have their own contents inside the main route.
                topics=(ROOT/"content/universal-curve-counting-topics.html").read_text()
                text=draw_figures(text.replace("{{TOPICS}}",topics))
            if sg.get("inline_archives"):
                text=inline_archive_links(text,slugs)
            hero_art=(ROOT/f'content/{sg["hero_fragment"]}.html').read_text() if sg.get("hero_fragment") else f'<img src="/assets/illustrations/{sg["image"]}.svg" width="800" height="500" alt="Schematic illustration of {E(sg["short"])}">'
            subtitle=f'<p class="small">{E(sg["subtitle"])}</p>' if sg.get("subtitle") else ''
            if sg.get("intro_fragment"):
                intro_html=(ROOT/f'content/{sg["intro_fragment"]}.html').read_text()
            else:
                intro_html="".join(f'<p class="intro">{E(paragraph)}</p>' for paragraph in sg.get("intro_paragraphs",[sg["intro"]]))
            if sg.get("entry_links"):
                intro_html+='<div class="entry-links">'+''.join(link(target if target.startswith("#") else f"/papers/{target}/",E(label)) for target,label in sg["entry_links"])+'</div>'
            body=f'''<header class="program-hero"><div><p class="kicker"><a href="/research/">Research</a> / <a href="/research/{p["slug"]}/">{E(p["name"])}</a> / {E(sg["short"])}</p><h1>{sg["question"]}</h1>{subtitle}{intro_html}</div>{hero_art}</header>'''
            if sg.get("lead_section"):
                lead=re.match(r'\s*(<section\b[^>]*\bid="'+re.escape(sg["lead_section"])+r'"[^>]*>.*?</section>)',text,re.S)
                assert lead,"The lead section must be first: "+sg["slug"]
                body+=lead[1]
                text=text[lead.end():]
            body+=GUIDE_CONTENTS
            for anchor,title in sections+[("manuscripts","The manuscripts.")]:
                body+=f'<li><a href="#{anchor}">{E(re.sub(r"<[^>]+>","",title).strip().rstrip("."))}</a></li>'
            body+='</ol></nav>'+text
            body+=f'<section class="section-block" id="manuscripts"><p class="kicker">{len(slugs)} manuscripts · Reading order</p><h2>The manuscripts.</h2>'
            i=0
            for label,anchor,group in sg["groups"]:
                # Some reading lists bring together papers numbered in different series.
                start=sg.get("series_starts",{}).get(anchor,i+1)
                count=f'{len(group)} manuscript'+('s' if len(group)>1 else '')
                body+=f'<p class="paper-group">{E(label)} · {count}<a href="#{anchor}">The section ↑</a></p><ol class="program-papers" start="{start}">'
                for i,slug in enumerate(group,start):
                    body+=manuscript_item(i,slug)
                body+='</ol>'
            overview=sg.get("overview","The subject overview, with the knot papers and the four-manifold problems, is the")
            body+=f'<p class="small">{E(overview)} <a href="/research/{p["slug"]}/">{E(p["name"])}</a> guide.</p></section>'
            extra=""
            styles=["assets/illustrated-guide.css"] if sg.get("illustrated") else []
            if sg.get("stylesheet"):
                styles.append(sg["stylesheet"])
            for style in styles:
                version=__import__("hashlib").sha256((ROOT/style).read_bytes()).hexdigest()[:12]
                extra+=f'<link rel="stylesheet" href="/{style}?v={version}">'
            if sg.get("script"):
                script=sg["script"]
                version=__import__("hashlib").sha256((ROOT/script).read_bytes()).hexdigest()[:12]
                extra+=f'<script defer src="/{script}?v={version}"></script>'
            page(f'research/{p["slug"]}/{sg["slug"]}/index.html',sg["name"],sg["intro"],body,image=sg["image"],extra=extra)

def build_about():
    body=(ROOT/"content/about.html").read_text()
    page("about/index.html","About","Bernd Wuebben: research in mathematics, finance, and theoretical physics.",body,image="institution")

def build_writing_updates():
    essays=[("not-enough.html","drums","Interactive essay","Not Enough","Two drums, two portfolios, and the information that lives only in the whole."),
            ("writing/institutional-knowledge/","institution","Interactive essay","What does an institution know?","When ten agreeing voices are one piece of evidence, repeated ten times."),
            ("writing/physical-limits/","energy","Essay","The material conditions of intelligence","How physical constraints shape the passage from computational possibility to sustained capability."),
            ("writing/one-law/","one-law","Interactive essay","The same law in a black hole and a stock market","A few hundred stocks of pure noise and an evaporating black hole share one spectrum."),
            ("writing/one-year-per-year/","one-year-per-year","Interactive essay","One year per year","When hypotheses are free, the scarce input is the calendar."),
            ("writing/nobody-did-it/","nobody-did-it","Interactive essay","Nobody did it","Deterrence assumes an author. Delegation to machines can remove one."),
            ("writing/broken-things/","broken-things","Interactive essay","Why broken things make invariants","Modern geometry counts with the ways its solutions fall apart."),
            ("writing/who-vouches/","who-vouches","Interactive essay","Who vouches for a machine?","Machines can already pay one another. Trusting one another is harder."),
            ("writing/two-failures/","two-failures","Interactive essay","Two ways for a theory to fail","A dome, a black hole, and the difference between a broken geometry and a lost answer."),
            ("writing/balance-point/","balance-point","Interactive essay","The balance point of a hexagon","Six roots, one centre of gravity, and when a space admits its best metric."),
            ("writing/nothing-condenses-alone/","nothing-condenses-alone","Interactive essay","Nothing condenses alone","In a compact universe, gravity turns a local symmetry into a shared constraint."),
            ("math-and-ai/","institution","Essay","When Mathematics Outgrows Its Gatekeepers","How AI changes which mathematical questions we pursue, how we come to trust a proof, and who gets to contribute."),
            ("poem.html","geometry","Poem","Gradient of Mind","A reflection on awareness, energy, and the forms that intelligence takes.")]
    body='''<header class="page-intro"><p class="kicker">Essays &amp; perspectives</p><h1>On knowledge,<br>structure, and explanation.</h1><p class="intro">A description can be accurate and still leave out what matters: the shape of a drum, the risks a track record was paid for, the relation that decides whether a space can be smoothed. These essays follow that gap through markets, geometry, physics and the institutions now being rebuilt around machines. Where a model sharpens the argument, the essay builds one and states its limits beside it.</p><p class="small"><a href="/papers/">Research papers ↗</a></p></header><div class="visual-grid">'''
    for route,img,kind,title,desc in essays:
        body+=f'<a class="visual-link" href="/{route}"><div class="art-panel"><img src="/assets/illustrations/{img}.svg" width="800" height="500" alt="" loading="lazy"></div><p class="kicker">{kind}</p><h3>{title} <span class="arrow">↗</span></h3><p>{desc}</p></a>'
    page("writing/index.html","Writing","Essays and a poem about mathematics, markets, and intelligence.",body+"</div>",image="institution")
    # Keep the published RSS identifier when an update's destination changes.
    updates=[(x["date"],x["title"],x["url"],x["description"],x.get("guid_path",x["url"]))
             for x in json.loads((ROOT/"data/updates.json").read_text())]
    body='''<header class="page-intro"><p class="kicker">Updates</p><h1>The work continues.</h1><p class="intro">New papers, substantial revisions, and additions to the site.</p><a class="feed-link" href="/feed.xml">Subscribe with an RSS reader ↗</a></header>'''
    for d,t,u,x,_ in updates:
        date_label=datetime.fromisoformat(d).strftime("%-d %B %Y")
        body+=f'<article class="update-row"><time datetime="{d}">{date_label}</time><div><h3><a href="{u}">{E(t)}</a></h3><p>{E(x)}</p></div></article>'
    body+='''<aside class="guide-aside"><p class="small">RSS is a feed you can follow in a reader of your choice. Copy <a href="/feed.xml">the feed address</a> into your reader to receive additions.</p></aside>'''
    page("updates/index.html","Updates","New papers, revised manuscripts, and additions to Bernd Wuebben's website.",body)
    rss=ET.Element("rss",version="2.0")
    channel=ET.SubElement(rss,"channel")
    for k,v in [("title","Bernd Wuebben — Updates"),("link",BASE+"/updates/"),("description","New papers, revised manuscripts, and additions to the website."),("language","en")]:
        ET.SubElement(channel,k).text=v
    for d,t,u,x,guid_path in updates:
        item=ET.SubElement(channel,"item")
        date_rss=format_datetime(datetime.fromisoformat(d).replace(tzinfo=timezone.utc))
        for k,v in [("title",t),("link",BASE+u),("guid",BASE+guid_path+"#update-"+d),("description",x),("pubDate",date_rss)]:
            ET.SubElement(item,k).text=v
    ET.indent(rss)
    write("feed.xml",'<?xml version="1.0" encoding="UTF-8"?>\n'+ET.tostring(rss,encoding="unicode"))

def main():
    artworks()
    from harmonic_contours import contours
    write("assets/illustrations/harmonic-contours.svg",contours())
    build_home()
    build_ranking("mathematics", "Selected papers in mathematics",
                  "I’ve chosen these papers from my own work for the questions they address "
                  "and for what their results make it possible to prove or compute.")
    from physics_guide import ROUTE, build as build_physics_guide
    selected = build_ranking("physics", "Selected papers in theoretical physics",
                             "Can two gauge theories agree on each vacuum? Which particles stay bound "
                             "when the continuum reaches zero energy? These are some of the questions "
                             "behind this selection from my work.",
                             '<br>' + link(ROUTE, "Read the guide by subject"))
    physics = next(p for p in programs if p["slug"] == "physics")
    build_physics_guide(page, by_slug, selected + physics["slugs"] + COMPANIONS["physics"][-1])
    build_explorers()
    build_research()
    build_subguides()
    from curve_programme import build as build_curve_programme
    build_curve_programme(page, by_slug, write, GROUPS)
    from stability_atlas import build_atlas
    build_atlas(page)
    build_about()
    page("privacy/index.html", "Privacy", "How this site uses Google Analytics, how to opt out and what happens when you follow external links.",
         (ROOT / "content/privacy.html").read_text())
    build_writing_updates()
    subprocess.run(["python3",str(ROOT/"tools/update-site.py")],check=True)

if __name__=="__main__":
    main()
