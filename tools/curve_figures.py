"""Construct the computed inline diagrams in the universal curve counting guide."""
from math import cos, sin, sqrt, tau


def quartics():
    # Start with x⁴+y⁴=1. Rotate and scale it so that the diagonal
    # point (-2^(-1/4), -2^(-1/4)) becomes the shared origin P.
    pts = []
    for i in range(256):
        angle = tau*i/256
        x, y = cos(angle), sin(angle)
        r = (x**4+y**4)**(-.25) / 2**.75
        pts.append(f"{124*(1+r*(x+y)):.2f},{50*r*(y-x):.2f}")
    result = ['<defs><path id="quartic-oval" d="M'+' '.join(pts)+'Z"/></defs>']
    for j in range(-6, 7):
        style = 'stroke="var(--accent)" stroke-width="1.8"' if j == 0 else 'stroke-opacity=".72"'
        result.append(f'<use href="#quartic-oval" transform="rotate({j*3})" {style}/>')
    return '\n'.join(result)


def torus():
    # Project the product of circles to a drawing of a torus. Fixing either
    # parameter gives an ellipse, so a pair of SVG transforms suffices.
    major, minor, tilt = 101, 37, .49
    height = sqrt(1-tilt**2)
    lines = []
    for i in range(24):
        angle = tau*i/24
        radius = major+minor*cos(angle)
        cy = -height*minor*sin(angle)
        lines.append(f'<ellipse rx="{radius:.2f}" ry="{radius*tilt:.2f}" cy="{cy:.2f}"/>')
    for i in range(32):
        u = tau*(i+.5)/32
        x, y = cos(u), tilt*sin(u)
        lines.append(f'<circle r="{minor}" transform="matrix({x:.4f} {y:.4f} 0 {-height:.4f} {major*x:.2f} {major*y:.2f})"/>')
    lines.append(f'<ellipse class="around" rx="{major}" ry="{major*tilt}" cy="{-minor*height:.2f}"/>')
    lines.append(f'<ellipse class="across" cx="{major}" rx="{minor}" ry="{minor*height:.2f}"/>')
    return '\n'.join(lines)


def lifts():
    # Four-node example, d=1. For (a,1,1,0,b,c), list the coefficients
    # of x and x² from the eight rows of the universal table.
    table = {(0,0,0):(3,-2), (0,0,1):(-2,5), (0,0,2):(0,-2),
             (1,1,1):(-2,5), (1,1,2):(4,-10), (1,1,3):(0,3),
             (2,2,2):(0,-2), (2,2,3):(0,3)}
    candidates = [(a,b,c) for a in range(3) for b in range(max(0,a-1),6)
                  for c in range(max(a,b),min(5,2+b,3+b-a)+1)]
    assert len(candidates)==37 and set(table).issubset(candidates)
    assert tuple(map(sum,zip(*table.values())))==(3,0)
    dots = []
    for a,b,c in candidates:
        active = (a,b,c) in table
        dots.append(f'<circle class="{"supported" if active else "vanishing"}" '
                    f'cx="{a*110+b*15+12}" cy="{91-c*15}" r="{5.2 if active else 3.8}"/>')
    return '\n'.join(dots)


def fourth_power():
    return 'M'+' '.join(f"{24+244*t:.2f},{158-140*t**4:.2f}" for t in (i/64 for i in range(65)))


def sphere():
    # Orthographic projection of the sphere. Its equator has axes 103,53.
    r, tilt = 103, 53/103
    h = sqrt(1-tilt**2)
    paths = []
    for i in range(1,12):
        v = tau*i/24
        paths.append(f'<ellipse cy="{-r*h*cos(v):.2f}" rx="{r*sin(v):.2f}" ry="{r*tilt*sin(v):.2f}"/>')
    for i in range(12):
        u = tau*i/24
        paths.append(f'<circle r="{r}" transform="matrix({cos(u):.4f} {tilt*sin(u):.4f} 0 {-h:.4f} 0 0)"/>')
    return '<g fill="none" stroke="currentColor" opacity=".27">' + ''.join(paths) + '</g>'


def reflection():
    # Two coefficients of Ω₃, genus two, u₁=u₂=1. At a=1 centre by t⁹.
    # At a=0 the second row is the row diagram's 1,4,1, its transpose
    # and a central 4 from the hook after subtracting the product K₁K₂.
    axes = []
    for w in range(-5,6):
        x = 260+44*w
        axes.append(f'<path d="M{x} 45v78M{x} 181v92" stroke="var(--ink-soft)" stroke-opacity=".19"/>')
        axes.append(f'<text x="{x}" y="305" fill="var(--ink-soft)" text-anchor="middle">{str(w).replace("-", "−")}</text>')
    for split,rows in [('unequal',({0:1},{0:1,1:4,2:1})),
                       ('equal',({-3:1,3:1},dict(enumerate([1,4,1,4,1,4,1],-3))))]:
        points = []
        for y,row in zip((85,226),rows):
            for w,n in row.items():
                for j in range(n):
                    points.append(f'<circle cx="{44*w}" cy="{y+21*j-10.5*(n-1):g}"/>')
        axes.append(f'<g class="weights-{split}" transform="translate(260 0)">'
                    f'<g class="ucc-dots">{"".join(points)}</g>'
                    f'<g class="ucc-rings">{"".join(points)}</g></g>')
    return '\n'.join(axes)


def draw_figures(text):
    for name, draw in [('QUARTICS',quartics), ('TORUS',torus), ('FOURTH',fourth_power), ('LIFTS',lifts),
                       ('SPHERE', sphere), ('REFLECTION', reflection)]:
        mark = '{{'+name+'}}'
        assert text.count(mark)==1, f'Expected one {name} diagram'
        text = text.replace(mark,draw())
    return text
