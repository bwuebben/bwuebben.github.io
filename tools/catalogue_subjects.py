"""Paper subjects and reading groups for the public catalogue."""
from typing import NamedTuple


class Subject(NamedTuple):
    key: str
    label: str
    description: str
    guide: str
    groups: list  # (optional heading, optional anchor, ordered paper slugs)
    aliases: tuple = ()


# Reading destinations for series that need a more specific route than their subject.
SERIES_GUIDES = {
    'equivariant-quantum-geometry': 'geometry/#equivariant-quantum-geometry',
    'topological-strings': 'calabi-yau/universal-curve-counting/#circle-exchange',
    'spectral-covers': 'calabi-yau/universal-curve-counting/#spectral-covers',
    'harmonic-forms': 'geometry/from-curve-counts-to-harmonic-forms/',
    'binding': 'theoretical-physics/#threshold',
}


def curve_counting_subjects(guide_groups):
    """Reuse the focused guide's reading lists, keeping a single home for each paper."""
    groups = {anchor: slugs for _, anchor, slugs in guide_groups}
    guide = 'calabi-yau/universal-curve-counting/'
    # The guide introduces both examples with the general integrality question.
    normal = 'integral-local-series'
    specialization = 'one-mark-specialization'
    generators = [s for s in groups['integral-generators'] if s not in (normal, specialization)]
    exchange = ['circle-exchange-local-curves', 'refined-circle-exchange-local-curves',
                'quadratic-cubic-circle-exchange', 'all-orders-circle-exchange', 'circle-exchange-before-index']
    mirrors = [s for s in groups['circle-exchange'] if s not in exchange]
    walls = ['unramified-local-gw-wall-crossing', 'branched-triples-local-wall-crossing', 'spin-local-gw-of-curves']
    covers = [s for s in groups['local-walls'] if s not in walls]
    return [
        Subject('universal-curve-counting', 'Universal curve counting & integrality',
                'Which local factors give integral exponents in threefold curve counting?',
                guide + '#the-fraction', [
                    ('Lecture & mathematical survey', 'universal-curve-counting', groups['the-fraction']),
                    ('Jacobians & the Ceresa cycle', None, groups['ceresa-five-fixed-points']),
                    ('Integral generators, products & transitions', None, generators + groups['conifold-specialization']),
                ], ('field-curve-counting',)),
        Subject('circle-exchange', 'Circle exchange & topological strings',
                'Why does exchanging two circles preserve the index?',
                guide + '#circle-exchange', [
                    ('Circle exchange on balanced local curves', 'topological-strings', exchange),
                    ('Vertex functions, Bethe vacua & mirror symmetry', None, mirrors),
                    ('Spectral covers & crossings', 'spectral-covers', groups['spectral-covers']),
                ]),
        Subject('bps-states', 'BPS states & supersymmetric quantum mechanics',
                'Which geometric classes correspond to normalizable states, and what happens when binding disappears?',
                'curves-particles-and-symmetry/#states', [
                    ('Vanishing cycles & Higgs fields', None, groups['elementary-characters']),
                    ('Hitchin systems, harmonic forms & hook polynomials', 'harmonic-forms', groups['hitchin-dirac-three-points']),
                    ('Binding, scattering & the continuum', 'binding', groups['framed-wall-scattering']),
                ]),
        Subject('normal-bundles', 'Normal bundles & rigidity',
                'What selects opposite weights and equal normal degrees?',
                guide + '#normal-geometry', [
                    ('Normal weights, degrees & rigidity', None, [normal] + groups['normal-geometry']),
                    ('Splitting & area on covers', None, groups['splitting']),
                ]),
        Subject('singular-curves', 'Hilbert schemes & singular curves',
                'What does the Hilbert scheme remember when branches meet?',
                guide + '#hilbert-curves', [
                    ('Hilbert schemes & specialization', None, groups['hilbert-curves'] + [specialization]),
                ]),
        Subject('multiple-covers', 'Multiple covers & wall crossing',
                'How do moving covers and intersecting curves contribute to a global count?',
                guide + '#local-walls', [
                    ('Prescribed cycles, quintics & double covers', None, covers),
                    ('Local Gromov–Witten invariants, wall crossing & spin', None, walls),
                ]),
    ]


def catalogue_subjects(programs, guide_groups, curve_subjects):
    program = {p['slug']: p['slugs'] for p in programs}
    series = {anchor: slugs for groups in guide_groups.values() for _, anchor, slugs in groups}
    return [
        Subject('markets', 'Markets & inference',
                'Evidence, investment models and portfolio construction.', 'markets/',
                [(None, None, program['markets'])], ('markets',)),
        Subject('topology', 'Knots, four-manifolds & Floer theory',
                'Knot homology, cobordism maps and the smooth topology of four-manifolds.', 'topology/', [
                    ('Knot homology & the pillowcase', 'knot-instanton-homology', series['knots']),
                    ('Atiyah–Floer theory', 'atiyah-floer', series['atiyah-floer']),
                    ('Four-manifold topology', 'exotic-four-manifolds-series', series['wider-problems']),
                ], ('mathematics',)),
        Subject('smoothability', 'Calabi–Yau smoothability & mirror symmetry',
                'Local deformations, global smoothing obstructions and mirror conifold relations.',
                'calabi-yau/smoothability/', [(None, None, series['six-paper-guide'])],
                ('field-calabi-yau', 'calabi-yau-smoothability')),
        *curve_subjects,
        Subject('bundle-stability', 'Bundle stability & Hermitian–Yang–Mills flow',
                'Hermitian–Einstein metrics, small eigenvalues and the evolution of bundle metrics near stability walls.',
                'geometry/quantitative-moduli/', [(None, None, [
                    'small-dolbeault-stability-walls', 'small-dolbeault-eigenvalues',
                    'uniform-hermitian-einstein-spectra', 'repeated-factor-he-spectra',
                    'metric-response-hym-flow', 'three-step-he-metrics', 'local-hym-reduction',
                    'hym-initial-condition-phase', 'hym-wall-unstable-flow', 'uniform-hym-phase',
                    'singular-hym-metric-growth', 'point-defects-hym-flow',
                ])], ('field-geometry', 'stability-degeneration')),
        Subject('moduli-spaces', 'Moduli spaces, metrics & compactifications',
                'Metrics near reducible connections, wall crossing for K3 bundles and the geometry of compactified moduli spaces.',
                'geometry/quantitative-moduli/#k3-wall-crossing', [(None, None, [
                    'relative-metrics-reducible-yang-mills', 'wall-moduli-metrics', 'repeated-factor-moduli',
                    'k3-metric-wall-crossing', 'quiver-metric-wall-crossing', 'exceptional-cycles',
                    'integral-reconstruction', 'integral-attachments', 'canonical-metrics-singular-k3-moduli',
                    'l2-hodge-llv', 'l2-metric-uhlenbeck-boundary',
                ] + series['inverse-moduli'])]),
        Subject('degenerating-spaces', 'Degenerating curves & threefolds',
                'How nodes and vanishing cycles govern small eigenvalues and the flow of bundle metrics.',
                'geometry/quantitative-moduli/#degenerating-spaces', [
                    ('Spectra & vanishing cycles in degenerations', None, [
                        'curve-intersection-spectrum', 'cy-conifold-hodge-spectrum', 'nodal-threefold-spectrum',
                        'relative-hodge-conifold-smoothings', 'conifold-integral-reconstruction',
                    ]),
                    ('Hermitian–Yang–Mills flow on degenerating spaces', None, [
                        'effective-hym-nodal-curves', 'global-gluing-hym-curves', 'type-k-hym-dynamics',
                        'all-time-hym-curves', 'conifold-hym-dynamics',
                    ]),
                ]),
        Subject('toric-geometry', 'Toric geometry',
                'Tangent-bundle stability, fan symmetries and exceptional collections on toric Fano varieties.',
                'geometry/quantitative-moduli/#chambers', [
                    ('Tangent-bundle stability', 'toric-tangent-stability-series', [
                        'toric-tangent-stability', 'toric-tangent-blowups-bundles',
                        'toric-local-stability-chambers', 'nonsimplicial-toric-stability-chambers',
                    ]),
                    ('Equivariant quantum geometry', 'equivariant-quantum-geometry', series['equivariant-quantum-geometry']),
                ]),
        Subject('categorical-kahler', 'Categorical Kähler geometry',
                'Minimizing flows on quiver complexes, acyclic cancellation and harmonic paths.',
                'geometry/categorical-kahler-geometry/', [(None, None,
                    series['categorical-kahler-geometry'] + ['mass-increase-acyclic-cancellation'])],
                ('categorical-kahler-geometry',)),
        Subject('open-fjrw', 'Open FJRW theory & wall crossing',
                'Wall crossing in open Fan–Jarvis–Ruan–Witten theory, annular scattering, simultaneous residues and graded spin disks.',
                'geometry/open-fjrw/', [(None, None, series['fjrw-scattering'])], ('open-fjrw',)),
        Subject('string-compactifications', 'String compactifications & gauge enhancement',
                'Higgs transitions in compact M-theory vacua and light gauge fields in heterotic K3 compactifications.',
                'physics/#compact-higgs', [
                    ('Compact Higgs transitions', 'compact-higgs-transitions', series['compact-higgs']),
                    ('Heterotic K3 compactification', 'heterotic-k3', series['heterotic-k3']),
                ], ('field-physics', 'physics')),
        Subject('black-holes', 'Black holes & quantum information',
                'Page curves, replica wormholes and the recovery of information from Hawking radiation.',
                'physics/#black-hole-information', [(None, None, series['black-hole-information'])], ('black-hole-information',)),
        Subject('ai-institutions', 'AI, institutions & power',
                'Machine economies, institutional design and international order.', 'ai-institutions/',
                [(None, None, program['ai-institutions'])], ('ai', 'politics')),
    ]
