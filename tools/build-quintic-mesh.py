"""Draw the homepage wireframe of a plane section of the Fermat quintic."""
import cmath
from collections import defaultdict
from itertools import groupby, pairwise
from math import cos, floor, hypot, pi, radians, sin, sqrt
from pathlib import Path

OUTPUT = Path(__file__).resolve().parents[1] / "assets/illustrations/quintic-mesh.svg"
WIRES = 14  # intervals per patch, even to include the real axis
STEPS = 8   # finer sampling for curvature and hidden-line removal
N = WIRES * STEPS


def section(i, j):
    """One branch of u^5 + v^5 = 1, as in gallery/metal_quintic.py."""
    w = complex(pi / 2 * (i / N), .83 * (2 * j / N - 1))
    # Sample more densely near the two branch points of the fractional powers.
    center = 0 if i < N / 2 else pi / 2
    radius = abs(w - center)
    if radius < .62:
        w = center + (w - center) * sin(pi / 2 * radius / .62)
    if w == pi / 2:
        return 0j, 1 + 0j
    return cmath.cos(w) ** .4, cmath.sin(w) ** .4


def patches():
    base = [[section(i, j) for j in range(N + 1)] for i in range(N + 1)]
    roots = [cmath.rect(1, k * 2 * pi / 5) for k in range(5)]
    # Rotate the camera in each complex plane, combine the imaginary axes,
    # then set azimuth, elevation and roll for the orthographic view.
    phase_u, phase_v = (cmath.rect(1, radians(a)) for a in (15, 16))
    az, el, roll = map(radians, (34, 24, 18))

    def project(u, v):
        assert abs(u**5 + v**5 - 1) < 1e-12
        u, v = phase_u * u, phase_v * v
        x, y, z = u.real, v.real, (u.imag + v.imag) / sqrt(2)
        x, z = cos(az)*x - sin(az)*z, sin(az)*x + cos(az)*z
        y, z = cos(el)*y - sin(el)*z, sin(el)*y + cos(el)*z
        return cos(roll)*x - sin(roll)*y, -sin(roll)*x - cos(roll)*y, z

    for a in roots:
        for b in roots:
            yield [[project(a*u, b*v) for u, v in row] for row in base]


def wires(grid):
    for i in range(0, N + 1, STEPS):
        # The other half of each seam is already drawn by the adjoining patch.
        yield (grid[i][N//2:] if i in (0, N) else grid[i]), False
        yield [row[i] for row in grid], i in (0, N)


def occluded(grids, lines):
    """Compare wire samples with the depth of triangles above them."""
    bins = defaultdict(list)
    density = 70
    for p in {p for line, _ in lines for p in line}:
        bins[floor(p[0]*density), floor(p[1]*density)].append(p)
    hidden = set()

    def triangle(a, b, c):
        x, y, z = a
        ux, uy = b[0] - x, b[1] - y
        vx, vy = c[0] - x, c[1] - y
        det = ux*vy - uy*vx
        if abs(det) < 1e-14:
            return
        for i in range(floor(min(x,b[0],c[0])*density), floor(max(x,b[0],c[0])*density) + 1):
            for j in range(floor(min(y,b[1],c[1])*density), floor(max(y,b[1],c[1])*density) + 1):
                for p in bins.get((i, j), ()):
                    dx, dy = p[0] - x, p[1] - y
                    u = (dx*vy - dy*vx) / det
                    v = (dy*ux - dx*uy) / det
                    if u >= 0 and v >= 0 and u + v <= 1:
                        if p[2] + 1e-5 < z + (b[2] - z)*u + (c[2] - z)*v:
                            hidden.add(p)

    for grid in grids:
        for top, bottom in pairwise(grid):
            for (a, b), (d, c) in zip(pairwise(top), pairwise(bottom)):
                triangle(a, b, c)
                triangle(a, c, d)
    return hidden


def simplify(points):
    """Discard intermediate points within a tenth of an SVG unit of a chord."""
    x, y = points[0]
    dx, dy = points[-1][0] - x, points[-1][1] - y
    errors = [abs(dx*(b-y) - dy*(a-x)) for a, b in points]
    if len(points) > 2 and max(errors) > .1 * hypot(dx, dy):
        k = errors.index(max(errors))
        return simplify(points[:k+1])[:-1] + simplify(points[k:])
    return [points[0], points[-1]]


def draw():
    grids = list(patches())
    lines = [wire for grid in grids for wire in wires(grid)]
    hidden = occluded(grids, lines)
    xs = [x for line, _ in lines for x, y, z in line]
    ys = [y for line, _ in lines for x, y, z in line]
    scale = 428 / (max(ys) - min(ys))
    x0 = 270 - scale * (min(xs) + max(xs)) / 2
    y0 = 250 - scale * (min(ys) + max(ys)) / 2
    paths = defaultdict(list)
    for line, rim in lines:
        for behind, run in groupby(line, key=hidden.__contains__):
            if behind:
                continue
            points = list(run)
            if len(points) < 2:
                continue
            depth = sum(z for x, y, z in points) / len(points)
            tone = max(0, min(5, round(2*depth + 2)))
            xy = simplify([(scale*x + x0, scale*y + y0) for x, y, z in points])
            paths[rim, tone].append('M' + ' '.join(f'{x:.1f},{y:.1f}' for x, y in xy))

    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 540 500">',
           '<title>Projected mesh of a plane section of the Fermat quintic</title>',
           '<style>svg{color:#7a2e2e}@media(prefers-color-scheme:dark){svg{color:#d98a8a}}</style>',
           '<g fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round">']
    for (rim, tone), strokes in sorted(paths.items()):
        width = 1.95 if rim else 1.24
        opacity = .40 + .11*tone if rim else .26 + .12*tone
        svg.append(f'<path stroke-width="{width}" opacity="{opacity:.2f}" d="')
        svg.extend(strokes)
        svg.append('"/>')
    return '\n'.join([*svg, '</g></svg>', ''])


if __name__ == '__main__':
    OUTPUT.write_text(draw())
