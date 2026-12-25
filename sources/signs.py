"""BLUMEN Sans, the signs: built from the strokes, slant, lines and bows of the letters and numbers. ch -> (path, advance)."""
import math
from dataclasses import replace
import pathops
import letters
from pen import Draw, ROUND

LOWCOLON = "\ue000"                                    # only a name inside this code: the glyph is colon.low and has no character of its own


def signs(st, C=letters.CAP):
    V, H = st.v / 2, st.h / 2; g = st.grid; P = (lambda n: round(n / g) * g) if g else round
    W = lambda n: P(n * st.width); half = C * .50; SL = (W(422) * .64 - V * 1.12 + 8) / (C + 40 - H)
    base = letters.glyphs(replace(st, waist=.35 if g else .36), C); out = {}; r = 70 if g else 64; end = .75 if g else .735
    def G(ch, w, lb=.27, rb=.27, like=None):
        d = Draw(like or st); out[ch] = (d, w, lb, rb); return d
    alt = lambda ch, first: st.alt.get(ch, first)
    pen = lambda v, h, soft, k=st.k: replace(st, v=round(st.v * v), h=round(st.h * h), soft=round(st.soft * soft), k=k) if not g else replace(st, v=70, h=70, soft=20, k=k)
    thin = pen(.72, .80, .62); fence = pen(.84, .90, .85) if not g else st
    def own(d, e): p = e.finish(); ROUND[id(p)] = p; d.parts.append(p)      # thinner bars, rounded on their own
    light = replace(st, v=round(st.v * .80), h=round(st.h * .80), soft=round(st.soft * .8)) if not g else st
    BIG = (-400, -300, 1600, 1100)
    def poly(d, pts, m=lambda x: x):                       # e-ink: exact corners, in pixels
        e = pathops.Path(); n = e.getPen(); q = [(m(x * g), y * g) for x, y in pts]; n.moveTo(q[0]); [n.lineTo(v) for v in q[1:]]; n.closePath(); d.parts.append(e); ROUND[id(e)] = e
    def pixel_ring(d, x0, y0, x1, y1):                     # e-ink: a small upright ring, same corners above and below
        e = pathops.Path(); n = e.getPen(); k = 1.2
        for q in ([(x0 + k, y0), (x0, y0 + k), (x0, y1 - k), (x0 + k, y1), (x1 - k, y1), (x1, y1 - k), (x1, y0 + k), (x1 - k, y0)], [(x0 + 2, y0 + 2), (x1 - 2, y0 + 2), (x1 - 2, y1 - 2), (x0 + 2, y1 - 2)]):
            n.moveTo((q[0][0] * g, q[0][1] * g)); [n.lineTo((a * g, b * g)) for a, b in q[1:]]; n.closePath()
        d.parts.append(e); ROUND[id(e)] = e
    def tick(d, x, y0, s, rows=6): poly(d, [(x, y0), (x + 3, y0), (x + 3 + s, y0 + rows), (x + s, y0 + rows)] if s > 0 else [(x - s, y0), (x - s + 3, y0), (x + 3, y0 + rows), (x, y0 + rows)])      # comma or quote: one step to the side half way up
    def lean(d, x, y0, y1, s=SL): d.pen_line((x + s * (y0 - 40), y0 - 40), [(x + s * (y1 + 40), y1 + 40)], False, (-400, y0, 1600, y1))   # leaning stroke, x = where it meets the base line
    d = G(",", W(170) if not g else 4 * g, .20, .35); lean(d, W(98), -C * .16, C * .16) if not g else tick(d, 0, -3, 1)
    d = G(";", W(170) if not g else 5 * g, .20, .35); lean(d, W(98), -C * .16, C * .16) if not g else tick(d, 0, -3, 1); d.dot(W(98) + SL * 40 if not g else 3 * g, C * .68 if not g else 14 * g, r)
    d = G("!", 2 * r if not g else 3 * g, .5, .5)
    if g: poly(d, [(0, 6), (3, 6), (3, 20), (0, 20)]); poly(d, [(0, 0), (3, 0), (3, 3), (0, 3)])
    else: d.stroke([(r, C * .30), (r, C)]); d.dot(r, r, r)
    w = W(400); d = G("?", w, .20, .20); x = w * .49; q = w - V; b = w * .49; top = C + 10 - H         # the bow of the 2, then down to the dot
    if alt("?", "bow") == "bow":                           # the upper half of the S, mirrored, then down to the dot
        u = {**letters.UNEVEN["base"], **letters.UNEVEN["a24"]}; u["rt"] *= not g; w = W(u["w"]); d = G("?", w, .20, .20); m = C * (.35 if g else .36); T, B_ = C + 10 - H, H - 10; l2, q = V + w * u["in"], w - V; b = w * .47 if not g else 6.5 * g
        hi, lo = m + (T - m) * u["hi"], m - (m - B_) * u["lo"]; c = 2 * (hi - lo) - 2 * (q - l2) * math.tan(math.radians(24)); f = lambda x: w - x; e1 = C * u["e1"]
        d.stroke([(f(w - V - w * u["rt"]), e1), d.q_v((f(w - V - w * u["rt"]), e1), (f(w * u["xt"]), T)), d.q_h((f(w * u["xt"]), T), (f(l2), hi))])
        d.pen_line((f(l2), hi + 3), [(f(l2), hi), ((f(l2), C * .49), (b, C * .555), (b, C * .41)), (b, C * .30)], False, BIG)
    else:                                                  # the bow of the P: level into the stem
        lo_ = P(C * .47); y = (top + lo_) / 2; d.stroke([(V, C * end), d.q_v((V, C * end), (x, top)), d.q_h((x, top), (q, y)), d.q_v((q, y), (x, lo_)), (b, lo_)]); d.stroke([(b, lo_ + H), (b, C * .30)])
    d.dot(b, r, r) if not g else poly(d, [(b / g - 1.5, 0), (b / g + 1.5, 0), (b / g + 1.5, 3), (b / g - 1.5, 3)])
    for ch, n in (("'", 1), ('"', 2)):
        d = G(ch, st.v + (n - 1) * P(st.v * 1.6), .4, .4)
        for i in range(n): d.stroke([(V + i * P(st.v * 1.6), C * .68), (V + i * P(st.v * 1.6), C)])
    for ch, n, y0, s in (("’", 1, C * .68, SL), ("‘", 1, C * .68, -SL), ("‚", 1, -C * .16, SL), ("”", 2, C * .68, SL), ("“", 2, C * .68, -SL), ("„", 2, -C * .16, SL)):
        st2 = P(st.v * 1.6); ww = st.v + abs(s) * C * .32 + (n - 1) * st2; d = G(ch, P(ww), .25, .25)
        if g:
            d = G(ch, (4 + 5 * (n - 1)) * g, .25, .25); [tick(d, 5 * i, round(y0 / g) if y0 > 0 else -3, 1 if s > 0 else -1) for i in range(n)]; continue
        for i in range(n): lean(d, V + i * st2 - (s * y0 if s > 0 else s * (y0 + C * .32)), y0, y0 + C * .32, s)
    for ch, s in (("/", 1), ("\\", -1)):
        if g: d = G(ch, 11 * g, .12, .12); poly(d, [(-.49, -2), (2.51, -2), (10.51, 22), (7.51, 22)], lambda x: x if s > 0 else 11 * g - x); continue
        k = SL * 1.35; ww = st.v + k * C * 1.16; d = G(ch, P(ww), .12, .12); lean(d, V + k * C * .08 if s > 0 else ww - V - k * C * .08, -C * .08, C * 1.08, s * k)
    d = G("|", st.v, .6, .6); d.stroke([(V, -C * .12), (V, C * 1.12)])
    w = P(W(215)); lo, hi = -C * .10, C * 1.10; fv, fh = fence.v / 2, fence.h / 2
    for ch, m in (("(", 0), (")", 1)):
        d = G(ch, w, .30 if not m else .14, .14 if not m else .30, fence); f = (lambda x: x) if not m else (lambda x: w - x)
        if g: d.pen_line((f(5.5 * g), 24 * g), [((f(.2 * g), 17 * g), (f(.2 * g), 3 * g), (f(5.5 * g), -4 * g))], False, (0, -2 * g, w, 22 * g)); continue
        d.pen_line((f(w - fv * .7), hi - 8), [((f(w * .02), C * .80), (f(w * .02), C * .20), (f(w - fv * .7), lo + 8))], False, BIG)
    for ch, m in (("[", 0), ("]", 1)):
        d = G(ch, w, .5 if not m else .16, .16 if not m else .5, fence); f = (lambda x: x) if not m else (lambda x: w - x); d.stroke([(f(w), hi - fh), (f(fv), hi - fh), (f(fv), lo + fh), (f(w), lo + fh)])
    w = W(420) if not g else 11 * g; m = w / 2
    d = G("+", w); d.stroke([(0, half), (w, half)]); d.stroke([(m, half - m * 1.05), (m, half + m * 1.05)])
    d = G("−", w); d.stroke([(0, half), (w, half)])
    d = G("=", w); [d.stroke([(0, half + s * P(C * .125)), (w, half + s * P(C * .125))]) for s in (1, -1)]
    d = G("×", w if not g else 11 * g); [poly(d, [(-.4, 6), (3.6, 6), (11.6, 14), (7.6, 14)], lambda x: x if s > 0 else 11 * g - x) for s in (1, -1)] if g else [d.pen_line((V * .8, half - s * (m - V * .8)), [(w - V * .8, half + s * (m - V * .8))], False, BIG) for s in (1, -1)]
    d = G("÷", w); d.stroke([(0, half), (w, half)]); [d.dot(m, half + s * C * .24, r * .9) if not g else poly(d, [(4, y_), (7, y_), (7, y_ + 3), (4, y_ + 3)]) for s, y_ in ((1, 13), (-1, 4))]
    for ch, s in (("<", 1), (">", -1)):
        d = G(ch, w if not g else 11 * g); f = (lambda x: x) if s > 0 else (lambda x: w - x)
        if g: poly(d, [(0, 10.3), (9.4, 15), (11, 15), (11, 13.3), (4.4, 10), (11, 6.7), (11, 5), (9.4, 5), (0, 9.7)], lambda x: x if s > 0 else 11 * g - x); continue
        d.pen_line((f(w - V * .5), half + C * .25), [(f(V * 1.3), half), (f(w - V * .5), half - C * .25)], False, BIG)
    line = {"line": C * .36 if not g else 7 * g, "mid": half}[alt("-", "mid")]
    for ch, n in (("-", 230), ("–", 380), ("—", 640)): d = G(ch, W(n), .55, .55); d.stroke([(0, line), (W(n), line)])
    d = G("_", W(430), 0, 0); d.stroke([(0, -C * .14), (W(430), -C * .14)])
    d = G(".", 2 * r, .5, .5); d.dot(r, r, r)
    cd = alt(":", 160) if not g else alt(":e", 4) * g       # colon: centred on the numbers and capitals, so it sits in the middle of a time
    d = G(":", 2 * r, .5, .5); [d.dot(r, half + s * cd, r) for s in (-1, 1)]
    d = G(LOWCOLON, 2 * r, .5, .5); d.dot(r, r, r); d.dot(r, C * .68 if not g else 14 * g, r)      # after small caps: on the base line, no higher than they are
    d = G("·", 2 * r, .3, .3); d.dot(r, half, r)
    d = G("•", P(190), .4, .4); d.dot(P(190) / 2, half, 95) if not g else d.dot(2.5 * g, 9.5 * g, 88)
    s3 = P(2 * r + 85); d = G("…", 2 * s3 + 2 * r, .5, .5); [d.dot(r + i * s3, r, r) for i in range(3)]
    ch_ = C * .19
    for ch, n in (("‹", 1), ("›", 1), ("«", 2), ("»", 2)):
        step = P(W(200)) if not g else 5 * g; a = W(200) if not g else 7 * g; ww = a + (n - 1) * step; d = G(ch, ww, .3, .3, light); f = (lambda x: x) if ch in "‹«" else (lambda x: ww - x)
        if g:                                              # slopes of exactly one pixel per row
            for i in range(n): x0 = 5 * i; poly(d, [(x0, 9.5), (x0 + 3.5, 13), (x0 + 6.5, 13), (x0 + 3, 9.5), (x0 + 6.5, 6), (x0 + 3.5, 6)], f)
            continue
        for i in range(n): d.pen_line((f(a - V * .5 + i * step), half + ch_), [(f(V * 1.1 + i * step), half), (f(a - V * .5 + i * step), half - ch_)], False, BIG)
    ring6 = pathops.Path(); n = ring6.getPen()              # e-ink: a ring of 6 x 6 pixels
    for c_ in ([(1.2, 14), (4.8, 14), (6, 15.2), (6, 18.8), (4.8, 20), (1.2, 20), (0, 18.8), (0, 15.2)], [(2, 16), (2, 18), (4, 18), (4, 16)]): n.moveTo((c_[0][0] * g, c_[0][1] * g)); [n.lineTo((x * g, y * g)) for x, y in c_[1:]]; n.closePath()
    a = alt("°", "c"); ro = {"c": 214, "mid": 236, "old": 250, "big": 314}[a] if not g else 210; v_, h_ = {"c": (70, 64), "mid": (72, 66)}.get(a, (74, 70)) if not g else (70, 70)
    d = G("°", ro, .3, .3, replace(thin, v=v_, h=h_, k=.56)); d.ring(0, C + 10 - ro, ro, C + 10) if not g else (d.parts.append(ring6), ROUND.update({id(ring6): ring6}))      # c: as high as the upper hook of C and S
    # percent. even: two equal rings that meet on the middle line of the 8. uneven: smaller above, larger below, like the 8. joined: a bar runs from the upper ring into the slash
    a = alt("%", "even"); un, jo, to = a in ("uneven", "both"), a in ("joined", "both"), a == "touch"; k = SL * 1.5
    o1, o2 = (P(W(272 if not g else 258)), P(W(334 if not g else 322))) if un else (P(W(302 if not g else 290)),) * 2; ww = P(W(764 if not to else 650)) if not g else P(W(740 if not to else 640)) + (0 if to else g); t1 = t2 = half + (H * .9 if not g else thin.h / 2); b1 = C - t1
    if un: b1, t2 = (C * .49, C * .53) if not g else (10 * g, 11 * g)
    pc = pen(.84, .90, .70) if not g else thin; d = G("%", ww, .25, .25, pc); top, low = (C + 10 if not jo else C, -10) if not g else (C, 0); [d.ring(*q_) if not g or q_[2] - q_[0] > 6.5 * g else pixel_ring(d, *[round(v / g) for v in q_]) for q_ in ((0, b1, o1, top), (ww - o2, low, ww, t2))]
    m_ = (ww if not g or to else ww - g) / 2 + (o1 - o2) / 2 + (P(W(30)) if jo else 0); lean(d, m_ - k * C / 2, 0, C, k)
    if jo: d.stroke([(o1 / 2, C - pc.h / 2), (m_ + k * C / 2 - pc.v * .2, C - pc.h / 2)])
    c, wc, *_ = base["C"]; d = G("€", wc + P(40), .10, .15); d.parts = [p.transform(1, 0, 0, 1, P(40), 0) for p in c.parts]
    e = Draw(light); [e.stroke([(0, half + s * P(C * .085)), (wc * .70 + P(40), half + s * P(C * .085))]) for s in (1, -1)]; own(d, e)
    s, ws, *_ = base["S"]; d = G("$", ws, .27, .27); d.parts = list(s.parts); n_ = round(ws / 2 / st.v * 3 - 1.5); [poly(d, [(n_, y_), (n_ + 3, y_), (n_ + 3, y_ + 3), (n_, y_ + 3)]) for y_ in (-2, 19)] if g else [d.stroke([(ws / 2, a), (ws / 2, b)]) for a, b in ((C - H, C * 1.12), (-C * .12, H))]
    w = W(430); d = G("£", w, .15, .15); x = V + w * .16
    d.stroke([(w - V, C * end), d.q_v((w - V, C * end), (w * .60, C + 10 - H)), d.q_h((w * .60, C + 10 - H), (x, C * .70)), (x, H)]); d.stroke([(0, H), (w, H)]); d.stroke([(0, C * .42), (w * .74, C * .42)]) if not g else poly(d, [(0, 8), (9, 8), (9, 10), (0, 10)])
    y, wy, *_ = base["Y"]; d = G("¥", wy, .10, .10); d.parts = list(y.parts); e = Draw(light)
    if g: n_ = round(wy / g); [poly(d, [(1, q), (n_ - 1, q), (n_ - 1, q + 2), (1, q + 2)]) for q in (2, 6)]
    else: [e.stroke([(wy * .10, q), (wy * .90, q)]) for q in (C * .15, C * .36)]; own(d, e)
    if alt("&", "loop") == "loop":                         # one stroke, from the foot up, around and through
        w = W(560); d = G("&", w, .20, .10); x0, y0, x1, y1 = w + 30, -46, w * .27, C * .62; u = (x1 - x0) / (y1 - y0); a = C * .13
        d.pen_line((x0, y0), [(x1, y1), ((x1 + u * a, y1 + a), (w * .19, C + 6 - H), (w * .43, C + 6 - H)), ((w * .60, C + 6 - H), (w * .69, C * .90), (w * .69, C * .80)),
            ((w * .69, C * .57), (V, C * .52), (V, C * .25)), ((V, C * .10), (w * .19, H - 8), (w * .38, H - 8)), ((w * .66, H - 8), (w * .84, C * .20), (w * .86, C * .44))], False, (0, -12, w, C + 12))
    else:                                                  # E and T in one: two bows, and the bar on the letters' line
        w = W(490); d = G("&", w, .20, .15); rr = w - W(105); ln = P(C * .52) if not g else 11 * g; x = w * .42; up, dn = C + 10 - H, H - 10; ul = V + W(18)
        d.stroke([(rr, C * .80), d.q_v((rr, C * .80), (x, up)), d.q_h((x, up), (ul, (up + ln) / 2)), d.q_v((ul, (up + ln) / 2), (x, ln)), (w, ln)])
        d.stroke([(x + 4, ln), (x, ln), d.q_h((x, ln), (V, (ln + dn) / 2)), d.q_v((V, (ln + dn) / 2), (x, dn)), d.q_h((x, dn), (rr, (ln + dn) / 2)), (rr, ln + C * .13)])
    w = W(560) if not g else 14 * g; d = G("#", w, .20, .20, light if not g else thin); [lean(d, w * n - SL * C / 2, 0, C) if not g else poly(d, [(x_, 0), (x_ + 2, 0), (x_ + 7, 20), (x_ + 5, 20)]) for n, x_ in ((.34, 2), (.66, 7))]; [d.stroke([(w * .02, q), (w * .98, q)]) if not g else poly(d, [(0, q), (14, q), (14, q + 2), (0, q + 2)]) for q in ((C * .33, C * .67) if not g else (5, 13))]
    w = W(350) if not g else 7 * g; star = replace(thin, h=thin.v) if not g else replace(thin, v=50, h=50, soft=8); d = G("*", w, .2, .2, star); R = w * .52; q = C + 6 - R
    if g:                                                  # six arms, the same on all sides
        w = 8 * g; d = G("*", w, .2, .2, star); poly(d, [(3, 13), (5, 13), (5, 20), (3, 20)])
        for s_ in (1, -1): poly(d, [(0, 16.5 - s_ * 2 - 1.05), (8, 16.5 + s_ * 2 - 1.05), (8, 16.5 + s_ * 2 + 1.05), (0, 16.5 - s_ * 2 + 1.05)])
    else:
      for n in range(5): an = math.radians(90 + 72 * n); d.pen_line((w / 2, q), [(w / 2 + R * math.cos(an), q + R * math.sin(an))], False, BIG)
    at = alt("@", "a"); ring_ = pen(.76, .78, .70); v, h = ring_.v / 2, ring_.h / 2        # the @, as high as a capital
    b, t = (-10, C + 10) if at != "low" else (-C * .17, C + 10); w = P(W(760)); d = G("@", w, .25, .25, ring_); m = (b + t) / 2; cx = w / 2
    if at == "A":                                          # a small capital A in an open ring
        cx = w * .485 if not g else w * .5; aw, ab, at_ = w * .235, (C * .215 if not g else 5 * g), (C * .775 if not g else 16 * g); rx = w - v; tx = cx + aw * .93 - v * .2; jx = (tx + rx) / 2 + v * .25
        d.stroke([(P(w * .80), b + h), (w / 2, b + h), d.q_h((w / 2, b + h), (v, m)), d.q_v((v, m), (w / 2, t - h)), d.q_h((w / 2, t - h), (rx, m)), (rx, ab + C * .19), d.q_v((rx, ab + C * .19), (jx, ab + h)), (tx, ab + h)])
        e = Draw(ring_)
        for s_ in (1, -1): e.pen_line((cx + s_ * (aw + 12), ab - 30), [(cx + s_ * v * .10, at_ + 14)], False, (0, ab, w, at_))
        e.stroke([(cx - aw * .62, ab + C * .14), (cx + aw * .62, ab + C * .14)]); d.parts += e.parts
    else:                                                  # a: a bow with an upright stem; o: only the bow; low: the a, hanging below the line
        i0, i1 = w * .275, w * .665; ib, it = b + (t - b) * .245, t - (t - b) * .245; ic = (ib + it) / 2; j0 = (i1 + w - v) / 2
        d.stroke([(w * .80, b + h), (cx, b + h), d.q_h((cx, b + h), (v, m)), d.q_v((v, m), (cx, t - h)), d.q_h((cx, t - h), (w - v, m)), (w - v, ic - 10), d.q_v((w - v, ic - 10), (j0, ib + h)), d.q_h((j0, ib + h), (i1, ic - 10)), (i1, ic + 10)])
        xm = (i0 + i1) / 2
        if at == "o": d.ring(i0 - v, ib, i1 + v, it)
        else: d.stroke([(i1 + v, it - h), (xm, it - h), d.q_h((xm, it - h), (i0, ic)), d.q_v((i0, ic), (xm, ib + h)), d.q_h((xm, ib + h), (i1, ic))]); d.stroke([(i1, it), (i1, ic - 12)])
    for ch, src in (("¡", "!"), ("¿", "?")):            # half turns
        q, w, lb, rb = out[src]; d = G(ch, w, rb, lb); d.parts = [p.transform(-1, 0, 0, -1, w, C) for p in q.parts]
        for p, o_ in zip(d.parts, q.parts):
            if id(o_) in ROUND: ROUND[id(p)] = p
    k = C * .22; w = P(V * 2 + 70 * st.width) if not g else 6 * g; d = G("`", w, .3, .3); poly(d, [(3, 16), (6, 16), (3, 20), (0, 20)]) if g else d.pen_line((V * .8, C + 10), [(w - V * .8, C - k + 10)], False, BIG)
    w = W(360) if not g else 8 * g; d = G("^", w, .2, .2, light); poly(d, [(0, 16.2), (4, 20.2), (8, 16.2), (8, 13.8), (4, 17.8), (0, 13.8)]) if g else d.pen_line((V * .8, C - k * 1.25), [(w / 2, C - H), (w - V * .8, C - k * 1.25)], False, BIG)
    w = W(420) if not g else 10 * g; d = G("~", w, .27, .27, light); poly(d, [(0, 10.2), (2, 12.2), (4, 12.2), (6, 10.2), (8, 10.2), (10, 12.2), (10, 9.8), (8, 7.8), (6, 7.8), (4, 9.8), (2, 9.8), (0, 7.8)]) if g else d.pen_line((V * .4, half - 22), [((w * .16, half + 66), (w * .34, half + 66), (w / 2, half)), ((w * .66, half - 66), (w * .84, half - 66), (w - V * .4, half + 22))], False, BIG)
    w = W(270); x = w * .54
    for ch, m in (("{", 0), ("}", 1)):
        d = G(ch, w, .2 if not m else .14, .14 if not m else .2, fence); f = (lambda x: x) if not m else (lambda x: w - x)
        if g:
            w = 7 * g; d = G(ch, w, .2 if not m else .14, .14 if not m else .2, fence); f = (lambda x: x) if not m else (lambda x: w - x); x = 3.5 * g
            for s_ in (1, -1): d.stroke([(f(w), half + s_ * 11 * g), (f(x + 2 * g), half + s_ * 11 * g), d.q_h((f(x + 2 * g), half + s_ * 11 * g), (f(x), half + s_ * 8 * g)), (f(x), half - s_ * g)])
            poly(d, [(0, 9), (3, 9), (3, 11), (0, 11)], f); continue
        for s_ in (1, -1):
            y = lambda n: half + s_ * n * C
            d.pen_line((f(w + 40), y(.60) - s_ * fh), [(f(w * .92), y(.60) - s_ * fh), ((f(w * .66), y(.60) - s_ * fh), (f(x), y(.52)), (f(x), y(.40))), (f(x), y(.20)), ((f(x), y(.08)), (f(w * .38), y(0)), (f(fv * .4), y(0)))], False, (0, -C * .1, w, C * 1.1))
    unit = 130 * (.6 + .4 * st.width); res = {}
    for ch, (d, w, lb, rb) in out.items():
        dx, rx = round(lb * unit), round(rb * unit)
        if g: dx, rx, w = max(0 if lb == 0 else 1, round(dx / g)) * g, max(0 if rb == 0 else 1, round(rx / g)) * g, round(w / g) * g
        res[ch] = (d.finish().transform(1, 0, 0, 1, dx, 0), round(dx + w + rx))
    return res
