"""Draw the homepage and gallery wireframes of a plane section of the Fermat quintic."""
import cmath
from collections import defaultdict
from itertools import groupby, pairwise
from math import cos, floor, hypot, pi, radians, sin, sqrt
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def section(i, j, n, extent):
    """One branch of u^5 + v^5 = 1, as in gallery/metal_quintic.py."""
    w = complex(pi / 2 * (i / n), extent * (2 * j / n - 1))
    # Sample more densely near the two branch points of the fractional powers.
    center = 0 if i < n / 2 else pi / 2
    radius = abs(w - center)
    if radius < .62:
        w = center + (w - center) * sin(pi / 2 * radius / .62)
    if w == pi / 2:
        return 0j, 1 + 0j
    return cmath.cos(w) ** .4, cmath.sin(w) ** .4


def patches(n, extent, phases, rotation):
    base = [[section(i, j, n, extent) for j in range(n + 1)] for i in range(n + 1)]
    roots = [cmath.rect(1, k * 2 * pi / 5) for k in range(5)]
    # Rotate the camera in each complex plane, combine the imaginary axes,
    # then set azimuth, elevation and roll for the orthographic view.
    phase_u, phase_v = (cmath.rect(1, radians(a)) for a in phases)
    az, el, roll = map(radians, rotation)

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


def wires(grid, steps):
    n = len(grid) - 1
    for i in range(0, n + 1, steps):
        # The other half of each seam is already drawn by the adjoining patch.
        yield (grid[i][n//2:] if i in (0, n) else grid[i]), 'warp'
        yield [row[i] for row in grid], 'rim' if i in (0, n) else 'weft'


def occluded(grids, samples):
    """Compare wire samples with the depth of triangles above them."""
    bins = defaultdict(list)
    density = 70
    for p in set(samples):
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


def refine_crossings(grids, lines, hidden):
    """Resolve the ends of fine strokes where one sheet passes behind another."""
    extra = []
    refined = []
    for line, kind in lines:
        points = [line[0]]
        for a, b in pairwise(line):
            if (a in hidden) != (b in hidden):
                for i in range(1, 16):
                    p = tuple(x + (y - x)*i/16 for x, y in zip(a, b))
                    points.append(p)
                    extra.append(p)
            points.append(b)
        refined.append((points, kind))
    hidden.update(occluded(grids, extra))
    return refined


def simplify(points):
    """Discard intermediate points within a tenth of an SVG unit of a chord."""
    x, y = points[0]
    dx, dy = points[-1][0] - x, points[-1][1] - y
    errors = [abs(dx*(b-y) - dy*(a-x)) for a, b in points]
    if len(points) > 2 and max(errors) > .1 * hypot(dx, dy):
        k = errors.index(max(errors))
        return simplify(points[:k+1])[:-1] + simplify(points[k:])
    return [points[0], points[-1]]


def strokes(points, kind, gallery):
    """Yield stroke width, opacity and points, fading the distant folds."""
    if not gallery:
        depth = sum(z for x, y, z in points) / len(points)
        tone = max(0, min(5, round(2*depth + 2)))
        if kind == 'rim':
            yield 1.95, .40 + .11*tone, points
        else:
            yield 1.24, .26 + .12*tone, points
        return

    # For the larger drawing, vary the tone along each wire. Slightly heavier
    # lines in one direction make the sweep of the surface easier to follow.
    def shade(segment):
        a, b = segment
        return max(0, min(9, round(1.6*(a[2] + b[2]) + 3.5)))

    for tone, segments in groupby(pairwise(points), key=shade):
        a, b = next(segments)
        run = [a, b, *(end for _, end in segments)]
        if kind == 'rim':
            yield 1.30, .32 + .074*tone, run
        elif kind == 'warp':
            yield .75, .19 + .084*tone, run
        else:
            yield .52, .14 + .068*tone, run


def draw(*, gallery=False):
    # Use even interval counts so both grids include the real axis.
    if gallery:
        width, intervals, steps = 500, 36, 5
        grids = list(patches(intervals * steps, .78, (19, -18), (-20, -18, -12)))
    else:
        width, intervals, steps = 540, 14, 8
        grids = list(patches(intervals * steps, .83, (15, 16), (34, 24, 18)))
    lines = [wire for grid in grids for wire in wires(grid, steps)]
    hidden = occluded(grids, (p for line, _ in lines for p in line))
    if gallery:
        lines = refine_crossings(grids, lines, hidden)
    xs = [x for line, _ in lines for x, y, z in line]
    ys = [y for line, _ in lines for x, y, z in line]
    if gallery:
        # Keep the lowest fold on the baseline of the introduction.
        scale = min(494 / (max(ys) - min(ys)), 486 / (max(xs) - min(xs)))
        y0 = 497 - scale * max(ys)
    else:
        scale = 428 / (max(ys) - min(ys))
        y0 = 250 - scale * (min(ys) + max(ys)) / 2
    x0 = width / 2 - scale * (min(xs) + max(xs)) / 2
    paths = defaultdict(list)
    for line, kind in lines:
        for behind, run in groupby(line, key=hidden.__contains__):
            if behind:
                continue
            points = list(run)
            if len(points) < 2:
                continue
            for weight, opacity, segment in strokes(points, kind, gallery):
                xy = simplify([(scale*x + x0, scale*y + y0) for x, y, z in segment])
                paths[weight, opacity].append('M' + ' '.join(f'{x:.1f},{y:.1f}' for x, y in xy))

    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} 500">',
           '<title>Projected mesh of a plane section of the Fermat quintic</title>',
           '<style>svg{color:#7a2e2e}@media(prefers-color-scheme:dark){svg{color:#d98a8a}}</style>',
           '<g fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round">']
    for (weight, opacity), lines in sorted(paths.items()):
        svg.append(f'<path stroke-width="{weight}" opacity="{opacity:.2f}" d="')
        svg.extend(lines)
        svg.append('"/>')
    return '\n'.join([*svg, '</g></svg>', ''])


if __name__ == '__main__':
    (ROOT / "assets/illustrations/quintic-mesh.svg").write_text(draw())
    (ROOT / "gallery/images/quintic-frontispiece.svg").write_text(draw(gallery=True))
