"""The three roots of unity and the level curves of log|z³ − 1|."""
from cmath import exp
from math import pi, sin


def contours():
    def point(z):
        return f"{138*z.real:.2f},{-138*z.imag:.2f}"

    def level(radius):
        # Trace 1 + r exp(it), sampling more densely at the cusp of the
        # inverse map. When r > 1 a single contour uses all three sheets.
        arc = []
        for i in range(-60, 61):
            angle = pi * sin(pi*i/120)
            w = 1 + radius * exp(1j*angle)
            arc.append(0j if abs(w) < 1e-12 else w**(1/3))
        parts = [" ".join(point(z*root) for z in arc) for root in roots]
        if radius <= 1:
            return "".join("M" + part + "Z" for part in parts)
        return "M" + " ".join(parts) + "Z"

    roots = [exp(2j*pi*k/3) for k in range(3)]
    lines = []
    for r in [.16, .29, .41, .52, .62, .71, .79, .86, .92, .97, 1,
              1.04, 1.11, 1.21, 1.34, 1.5, 1.7, 1.94, 2.23, 2.57, 2.96, 3.41]:
        ink = 'stroke="var(--red)" stroke-width="2.25"' if r == 1 else (
            f'stroke-opacity="{min(.88, 1.14-.245*r):.2f}"')
        lines.append(f'<path {ink} d="{level(r)}"/>')
    dots = ''.join(f'<circle cx="{138*z.real:.3f}" cy="{-138*z.imag:.3f}" r="5.5"/>' for z in roots)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="-248 -248 496 496">
<title>Three points in the plane</title>
<desc>Contours of log|z³ − 1| around the three cube roots of unity. The red contour passes through the origin.</desc>
<style>
  :root {{ --sea:#225e59; --red:#822f30; }}
  @media (prefers-color-scheme:dark) {{ :root {{ --sea:#92c8be; --red:#ed9994; }} }}
</style>
<g transform="rotate(-18)">
<g stroke="var(--sea)" fill="none" stroke-linejoin="round" stroke-width="1.12">
{chr(10).join(lines)}
</g>
<g fill="var(--red)">{dots}</g>
</g></svg>'''
