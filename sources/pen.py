"""BLUMEN Sans, the pen: every letter is a centre line and an elliptical pen, so one number changes the whole alphabet.
All shapes are constructed here from scratch; no other font's outlines are read, traced or measured."""
from dataclasses import dataclass
import pathops
from pathops import LineCap, LineJoin, PathPen
from fontTools.pens.basePen import BasePen

CAP = 700


@dataclass
class Style:
    width: float = 1.0      # letter width against the middle version
    xh: int = 510           # x-height; capitals are 700
    v: int = 112            # thickness of upright strokes
    h: int = 100            # thickness of level strokes
    ends: str = "soft"      # round | soft | crisp
    soft: int = 22          # corner radius for "soft"
    k: float = .62          # curve: .55 = oval, more = squarer
    side: float = .0        # share of straight side in round letters
    space: float = 1.0      # side bearings


class Q:
    def __init__(s, u, l, end): s.u, s.l, s.end = u, l, end


ROUND = {}                                                      # dot outlines, kept out of the corner softening


class Draw:
    def __init__(s, st):
        s.st, s.parts, s.q = st, [], st.v / st.h     # the pen is an ellipse: stroke in a stretched space
        s.V, s.H = st.v / 2, st.h / 2
        s.cx = s.V if st.ends == "round" else 0               # how far a round end reaches past its point
        s.cy = s.H if st.ends == "round" else 0

    def add(s, path, clip=None):
        if clip:
            path = pathops.op(path, box(*clip), pathops.PathOp.INTERSECTION)
        s.parts.append(path)

    def pen_line(s, start, cmds, closed, clip):
        """Straight runs and free curves: the plain pen."""
        path = pathops.Path(); pen = path.getPen(); f = lambda pt: (pt[0], pt[1] * s.q)
        pen.moveTo(f(start))
        for c in cmds:
            pen.curveTo(*map(f, c)) if isinstance(c[0], tuple) else pen.lineTo(f(c))
        pen.closePath() if closed else pen.endPath()
        path.stroke(s.st.v, LineCap.BUTT_CAP, LineJoin.ROUND_JOIN if s.st.ends == "round" else LineJoin.MITER_JOIN, 8)
        path.convertConicsToQuads(); path = path.transform(1, 0, 0, 1 / s.q, 0, 0)
        path.simplify(fix_winding=True); s.add(path, clip)

    def curve(s, a, q, side):
        """One side of a quarter curve from a to q.end. Outside and inside are each a clean curve of their own,
        so narrow round letters keep an open, smooth inside."""
        k, up = s.st.k, a is q.u
        sx, sy = 1 if q.u[0] > q.l[0] else -1, 1 if q.l[1] > q.u[1] else -1
        left_is_out = (sx * sy > 0) != up                        # turning right puts the outside on the left
        out = 1 if (side > 0) == left_is_out else -1
        x, y, kk = q.u[0] + out * sx * s.V, q.l[1] + out * sy * s.H, k if out > 0 else min(.80, k + .06)
        c = [(x, q.u[1]), (x, q.u[1] + (y - q.u[1]) * kk), (q.l[0] + (x - q.l[0]) * kk, y), (q.l[0], y)]
        return c if up else c[::-1]

    def chain(s, qs, closed):
        """Quarter curves in a row (straight sides between them included) as one clean outline."""
        sides = []
        for side in (1, -1):
            c = []
            for q in qs: c.append(s.curve(q.u if q.end is q.l else q.l, q, side))
            sides.append(c)
        path = pathops.Path(); pen = path.getPen(); L, R = sides
        back = [c[::-1] for c in R[::-1]]
        def run(cs, first):
            for c in cs:
                if first: pen.moveTo(c[0]); first = False
                else: pen.lineTo(c[0])
                pen.curveTo(*c[1:])
        def ext(p0, p1, z=3):                                    # a little overlap into the neighbouring stroke
            return (p1[0] + (z if p1[0] > p0[0] else -z if p1[0] < p0[0] else 0), p1[1] + (z if p1[1] > p0[1] else -z if p1[1] < p0[1] else 0))
        if closed:
            run(L, True); pen.closePath(); run(back, True); pen.closePath()
        else:
            run(L, True); pen.lineTo(ext(L[-1][2], L[-1][3])); pen.lineTo(ext(R[-1][2], R[-1][3]))
            run(back, False); pen.lineTo(ext(R[0][1], R[0][0])); pen.lineTo(ext(L[0][1], L[0][0])); pen.closePath()
        s.add(path)

    def stroke(s, cmds, closed=False, clip=None):
        run, qs, at = [], [], cmds[0]
        start, has_q = at, any(isinstance(c, Q) for c in cmds[1:])
        rest = list(cmds[1:])
        for n, c in enumerate(rest):
            nxt = rest[n + 1] if n + 1 < len(rest) else None
            if isinstance(c, Q):
                if run: s.pen_line(start, run, False, clip); run = []
                qs.append(c); at = start = c.end
            elif qs and not isinstance(c[0], tuple) and isinstance(nxt, Q) and c[0] == at[0]:
                at = start = c                                   # a straight side between two curves
            else:
                if qs: s.chain(qs, False); qs = []
                at = c[-1] if isinstance(c[0], tuple) else c
                run.append(c)
        if qs: s.chain(qs, False)
        if run: s.pen_line(start, run, closed and not has_q, clip)
        if s.st.ends == "round" and not closed:
            for x, y in (cmds[0], at): s.oval(x, y, s.V, s.H)

    def oval(s, x, y, a, b):
        path = pathops.Path(); pen = path.getPen(); c, e = a * .5523, b * .5523
        pen.moveTo((x + a, y)); pen.curveTo((x + a, y + e), (x + c, y + b), (x, y + b)); pen.curveTo((x - c, y + b), (x - a, y + e), (x - a, y))
        pen.curveTo((x - a, y - e), (x - c, y - b), (x, y - b)); pen.curveTo((x + c, y - b), (x + a, y - e), (x + a, y)); pen.closePath()
        s.add(path)

    def dot(s, x, y, r): s.oval(x, y, r, r); ROUND[id(s.parts[-1])] = s.parts[-1]      # dots stay exact circles

    def q_v(s, a, b): return Q(a, b, b)      # quarter curve leaving a upright, arriving at b level
    def q_h(s, a, b): return Q(b, a, b)      # leaving a level, arriving at b upright

    def ring(s, x0, y0, x1, y1, side=1):
        l, r, b, t = x0 + s.V, x1 - s.V, y0 + s.H, y1 - s.H
        m, c = (l + r) / 2, (b + t) / 2
        d = (t - b) / 2 * s.st.side * side
        s.chain([s.q_v((l, c + d), (m, t)), s.q_h((m, t), (r, c + d)), s.q_v((r, c - d), (m, b)), s.q_h((m, b), (l, c - d))], True)

    def finish(s):
        p, dots = pathops.Path(), pathops.Path()
        for part in s.parts:
            if id(part) in ROUND: dots = pathops.op(dots, part, pathops.PathOp.UNION)
            else: p = pathops.op(p, part, pathops.PathOp.UNION)
        if s.st.ends == "soft":                                # round only the outer corners: shrink, then grow again
            before = ink(wind(p))
            for d in (0, .31, -.37, .73, -.81, 1.3):           # Skia now and then loses a contour; a hair more or less radius avoids it
                r, o = s.st.soft + d, p
                for op in (pathops.PathOp.DIFFERENCE, pathops.PathOp.UNION):
                    e = pathops.Path(o); e.stroke(2 * r, LineCap.ROUND_CAP, LineJoin.ROUND_JOIN, 4); e.convertConicsToQuads(); e.simplify(fix_winding=True)
                    o = pathops.op(o, e, op)
                if abs(ink(wind(o)) - before) < .06 * before + 3.6 * r * r: break      # four rounded corners take .86 r² each
            else: print("corner rounding failed", s.st.soft, round(before))
            p = o
        p = pathops.op(p, dots, pathops.PathOp.UNION)
        p.simplify(fix_winding=False, keep_starting_points=False)
        return wind(p)


class Flat(BasePen):
    """One contour as points."""
    def __init__(s): super().__init__(None); s.q = []
    def _moveTo(s, p): s.q.append(p)
    def _lineTo(s, p): s.q.append(p)
    def _curveToOne(s, b, d, e):
        a = s.q[-1]
        s.q += [tuple((1 - n / 8) ** 3 * a[k] + 3 * (1 - n / 8) ** 2 * n / 8 * b[k] + 3 * (1 - n / 8) * (n / 8) ** 2 * d[k] + (n / 8) ** 3 * e[k] for k in (0, 1)) for n in range(1, 9)]


def ink(p):
    """Black area of a path whose contours wind the right way."""
    t = 0
    for c in p.contours:
        f = Flat(); c.draw(f); t += sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(f.q, f.q[1:] + f.q[:1])) / 2
    return abs(t) or 1


def wind(p):
    """Outsides one way, insides the other, by counting what surrounds each contour. Skia's own fix sometimes fills a hole.
    Slivers under 60 square units (left over from the corner rounding) are dropped."""
    def flat(c): f = Flat(); c.draw(f); return f.q
    area = lambda q: sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(q, q[1:] + q[:1])) / 2
    def inside(pt, q):
        x, y = pt; r = False
        for (x0, y0), (x1, y1) in zip(q, q[1:] + q[:1]):
            if (y0 > y) != (y1 > y) and x < (x1 - x0) * (y - y0) / (y1 - y0) + x0: r = not r
        return r
    cs = [(c, flat(c)) for c in p.contours]; cs = [(c, q) for c, q in cs if abs(area(q)) >= 60]; out = pathops.Path(); pen = out.getPen()
    for c, q in cs:
        depth = sum(inside(((q[0][0] + q[1][0]) / 2, (q[0][1] + q[1][1]) / 2), o) for _, o in cs if o is not q)
        if (area(q) > 0) == (depth % 2 == 0): c.reverse()        # outsides clockwise, as TrueType wants
        c.draw(pen)
    return out


def box(x0, y0, x1, y1):
    p = pathops.Path(); n = p.getPen()
    n.moveTo((x0, y0)); n.lineTo((x1, y0)); n.lineTo((x1, y1)); n.lineTo((x0, y1)); n.closePath()
    return p
