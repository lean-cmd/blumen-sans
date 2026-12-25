"""BLUMEN Sans, the letters and numbers. Small caps are drawn at their own height with nearly the full stroke, never shrunk
capitals. `alt` picks a variant per letter; build.py holds the ones the released fonts use, the others are kept as ideas."""
import math
from dataclasses import dataclass, field, replace
import pathops, ufoLib2, ufo2ft
from fontTools.ttLib import newTable
from fontTools.ttLib.tables.ttProgram import Program
from pen import Style, Draw, box, wind, ROUND

CAP, OV = 700, 10


@dataclass
class Caps(Style):
    ends: str = "soft"; soft: int = 26; k: float = .68; v: int = 115; h: int = 92
    sc: float = .80                                   # small-cap height against the capitals
    waist: float = .52                                # the one middle line: E F H B P R K Y A G Q (figures keep their own)
    row: float = 0                                    # height of one row when a row system sets everything (0 = no rows)
    same: bool = False                                # small caps keep the capitals' stroke
    signs: bool = False                               # also punctuation and other signs (signs.py)
    grid: int = 0                                     # Display cut: size of one e-ink pixel in units (35 = capitals 20 pixels high)
    gap: float = 0                                    # white between a letter and its dots or accent (0 = older, uneven placing)
    alt: dict = field(default_factory=dict)


S = dict(s=.50, r=.27, o=.15, d=.10)                  # side bearings: straight, round, open, diagonal


# the uneven S: deg slant of the middle, share of the bend at the top, in/rt/lb how far each side steps in,
# xt/xb where the bows peak, hi/lo where the sides stand upright, e1 height of the upper end
UNEVEN = {"base": {"w": 444, "share": .55, "in": .03, "rt": .03, "lb": 0, "xt": .53, "xb": .47, "hi": .46, "lo": .5, "e1": .71},
          "a18": {"deg": 18}, "a24": {"deg": 24}, "a30": {"deg": 30}}


def glyphs(st, C, f=1.0, only=None):
    """name -> (Draw, width, left, right). C = height, f = width factor (small caps are a little wider for their height)."""
    out, V, H = {}, st.v / 2, st.h / 2
    P = lambda n: round(n / st.grid) * st.grid if st.grid else n      # onto whole pixels
    W = lambda n: P(round(n * st.width * f))
    alt = lambda ch, d: st.alt.get(ch, d)

    def G(ch, w, lb, rb):
        d = Draw(st); out[ch] = (d, w, S[lb], S[rb]); return d

    def bend(d, pts, r):                              # a corner as a bow of radius r; pts = level end, corner, upright end
        (x0, y0), (cx, cy), (x1, y1) = pts
        a, b = (cx + (r if x0 > cx else -r), cy), (cx, cy + (r if y1 > cy else -r))
        return [(x0, y0), a, d.q_h(a, b), (x1, y1)]

    def bowl(d, x0, x1, r, y0, y1):                   # D, P, R, B: level, bow, level
        m = (y0 + y1) / 2
        d.stroke([(x0, y1), (x1, y1), d.q_h((x1, y1), (r, m)), d.q_v((r, m), (x1, y0)), (x0, y0)])

    mid = C * st.waist
    def tip(dx, far, goal, up):                       # where a point must turn so that its rounded tip ends at `goal`
        y = goal
        for _ in range(12):
            s_ = dx / (dx * dx + (far - y) ** 2) ** .5; y = goal + (1 if up else -1) * ((V - st.soft) / s_ + st.soft)
        return y
    SL = (W(422) * .64 - V * 1.12 + 8) / (C + 40 - H)  # the one slant of the numbers (4 5 6 7 9): run per rise
    def turn(parts, w): return [p.transform(-1, 0, 0, -1, w, C) for p in parts]
    def thin(k): return Draw(replace(st, v=round(st.v * k)))        # a diagonal pen, a little lighter, so that joints stay open
    def join(z, x0, x1, y1, how, top):                # height at which a diagonal starts on a stem: "low" leaves it below the round end, "wide" makes one broad shoulder
        y = top
        for _ in range(12):
            dx, dy = abs(x1 - x0), abs(y - y1); e_ = z.V * (dx * dx + dy * dy) ** .5 / dx
            y = (C - st.soft - 16 - e_ + V * dy / dx) if how == "low" else (C - e_ + (V + st.soft * (1.1 if how == "wide" else .12)) * dy / dx)      # "clean" ends where the stem ends
        return y
    # --- diagonals
    e = V * 1.02; a = alt("A", "flat"); w = W({"open": 500, "wide": 535, "light": alt("Aw", 516)}.get(a, 480)); d = G("A", w, "d", "d")
    if a == "arch":
        y, m, b = C * .62, w / 2, w * .94
        d.stroke([(V + w * .03, 0), (V + w * .03, y), d.q_v((V + w * .03, y), (m, C + OV - H)), d.q_h((m, C + OV - H), (b - V + w * .03, y)), (b - V + w * .03, 0)]); d.stroke([(V + w * .03, C * .33), (b - V, C * .33)])
    elif a in ("open", "wide", "light"):                        # lighter legs that meet higher up: more white over the bar
        z = thin(alt("Ak", .84) if a == "light" else .92); z.pen_line((e - 14, -40), [(w / 2, C * .94), (w - e + 14, -40)], False, (0, 0, w, C)); d.parts += z.parts; g = (w / 2 - e) * (C * .94 - mid) / (C * .94)
        d.stroke([(w / 2 - g, mid), (w / 2 + g, mid)])
    else:
        d.pen_line((e - 14, -40), [(w / 2, C - (H * .5 if a == "flat" else C * .16)), (w - e + 14, -40)], False, (0, 0, w, C)); ab = {"line": mid, "none": mid, "deep": mid - (st.row or C * .13), "half": (mid + C * .25) / 2, "low": C * .25}[alt("Ab", "line")]; t_ = ab / C
        if alt("Ab", "line") != "none": d.stroke([(w * (.5 - .28 * (1 - t_) / .75), ab), (w * (.5 + .28 * (1 - t_) / .75), ab)])
    w = W(470); d = G("V", w, "d", "d"); z = thin(alt("Vk", 1)); z.pen_line((e - 14, C + 40), [(w / 2, H * .5), (w - e + 14, C + 40)], False, (0, 0, w, C)); d.parts += z.parts
    def double_v(w, lean, goal, k_):                  # W with legs of slant `lean` and its peak ending at `goal`
        z = thin(k_); x0 = e - 10; q = x0 + lean * (C + 40 - H * .5)
        z.pen_line((x0, C + 40), [(q, H * .5), (w / 2, tip(w / 2 - q, H * .5, goal, False)), (w - q, H * .5), (w - x0, C + 40)], False, (0, 0, w, C)); return z.parts
    def em(w, goal, k_=1):                            # M with upright sides and its point ending at `goal`
        z = thin(k_); s = Draw(st); y = C * .9; lo_ = tip(w / 2 - V, y, goal, True)
        for x in (V, w - V): s.stroke([(x, 0), (x, C)])
        for _ in range(8): y = join(z, V, w / 2, lo_, "clean", y); lo_ = tip(w / 2 - V, y, goal, True)
        z.stroke([(V, y), (w / 2, lo_), (w - V, y)], clip=(0, 0, w, C)); return s.parts + z.parts
    if alt("Wo", "own") in ("lean", "upright"):
        wl, wg = alt("Wl", .20), {"line": mid + H, "half": C * .5 + H, "deep": C}[alt("Wg", "line")]      # Wl: how far the sides lean, Wg: how high the point goes, Ww: width
        if alt("Wo", "own") == "lean": w = W(alt("Ww", 720)); d = G("W", w, "d", "d"); d.parts += double_v(w, wl, wg, alt("WMk", .82))
        else: w = W(alt("Ww", 556)); d = G("W", w, "s", "s"); d.parts += turn(em(w, C - wg, alt("MWk", .92)), w)
    else:
        a = alt("Wo", "own"); w = W({"open": 730, "wide": 770, "slim": 655}.get(a, 690)); d = G("W", w, "d", "d"); q = w * .285; z = d if a == "own" else thin(.80 if a == "slim" else .90)
        z.pen_line((e - 10, C + 40), [(q, H * .5), (w / 2, {'mid': .80, 'full': .96, 'low': .58, 'm64': .64, 'm69': .69, 'm74': .74}.get(alt("W", "mid"), 0) * C or tip(w / 2 - q, H * .5, mid + H, False)), (w - q, H * .5), (w - e + 10, C + 40)], False, (0, 0, w, C))
        if z is not d: d.parts += z.parts
    w = W(480); d = G("X", w, "d", "d")
    if alt("X", "own") == "line":                      # crossing on the middle line
        dx = w / 2 - e + 14; up, dn = (V * (dx * dx + g * g) ** .5 / dx for g in (C + 40 - mid, mid + 40))   # each half ends at the other's crotch
        d.pen_line((e - 14, C + 40), [(w / 2, mid), (w - e + 14, C + 40)], False, (0, mid - dn, w, C)); d.pen_line((e - 14, -40), [(w / 2, mid), (w - e + 14, -40)], False, (0, 0, w, mid + up))
    else:
      for a, b in ((e, w - e), (w - e, e)): d.pen_line((a - (b - a) * .05, -C * .05), [(b + (b - a) * .05, C * 1.05)], False, (0, 0, w, C))
    w = W(466); d = G("Y", w, "d", "d"); y = mid
    d.pen_line((e - 22, C + 40), [(w / 2, y), (w - e + 22, C + 40)], False, (0, 0, w, C)); d.stroke([(w / 2, 0), (w / 2, y + 10)])
    w = W(452); d = G("K", w, "s", "d"); d.stroke([(V, 0), (V, C)])
    a = alt("K", "branch"); hi, lo = (w - V * 1.05 + 34, C + 40), (w - V * 1.05 + 22, -40)
    trim = alt("Kend", "point"); tr = {"point": 0, "cut": 20}.get(trim, 0)
    if trim == "square":                              # ends cut across the stroke, as on the Q; kept inside the letter height
        def sq(a_, b_):                               # move b_ back until the slanted end just reaches top or bottom
            dx, dy = b_[0] - a_[0], b_[1] - a_[1]; n = (dx * dx + dy * dy) ** .5; over = V * abs(dx) / n
            y = (C - over * .72) if dy > 0 else over * .72; return (a_[0] + dx * (y - a_[1]) / dy, y)
        s1, s2 = (V, mid - C * .22), (w * .40, mid + C * .04)
        d.pen_line(s1, [sq(s1, hi)], False, (V, 0, w + 40, C)); d.pen_line(s2, [sq(s2, lo) if alt("Kfoot", "cut") == "cut" else lo], False, (V, 0, w + 40, C))
    elif a == "branch": d.pen_line((V, mid - C * .22), [hi], False, (V, 0, w - tr, C)); d.pen_line((w * .40, mid + C * .04), [lo], False, (V, 0, w - tr, C))
    else:
        x, m = (V * 1.2 if a == "point" else w * .40), mid
        d.pen_line(hi, [(x, m), lo], False, (V, 0, w - tr, C))
        if a == "bridge": d.stroke([(V, m), (x + 10, m)])
    w = W(420); d = G("Z", w, "o", "o"); d.stroke([(16, C - H), (w - V * 1.25, C - H), (V * 1.25, H), (w - 8, H)], clip=(0, 0, w, C))
    a = alt("N", "own"); w = W(450 if a == "own" else 466); d = G("N", w, "s", "s")
    for x in (V, w - V): d.stroke([(x, 0), (x, C)])
    if a == "arch":                                   # a turned U: one bow, no slant
        d.parts = []; y = C * .66; d.stroke([(V, 0), (V, y), d.q_v((V, y), (w / 2, C + OV - H)), d.q_h((w / 2, C + OV - H), (w - V, y)), (w - V, 0)])
    elif a == "stop":                                  # the slant lands on the right stem at the middle line
        z = thin(.90); y = C * .9
        for _ in range(8): y = join(z, V, w - V, mid, "clean", y)
        z.stroke([(V, y), (w - V, mid)], clip=(0, 0, w - V, C)); d.parts += z.parts
    elif a in ("clean", "light"):
        z = thin((alt("Nk", 1) if not st.grid else 1 if w > 11 * st.grid else .72) if a == "clean" else .80); y = C * .9
        for _ in range(8): y = join(z, V, w - V, C - y, "clean", y)
        z.stroke([(V, y), (w - V, C - y)], clip=(0, 0, w, C)); d.parts += z.parts
    elif a == "own": d.stroke([(V * .9, C - H * .6), (w - V * .9, H * .6)], clip=(0, 0, w, C))
    else:
        z = thin(.90); y = C * .9
        for _ in range(8): y = join(z, V, w - V, C - y, a, y)
        z.stroke([(V, y), (w - V, C - y)], clip=(0, 0, w, C)); d.parts += z.parts
    mg = {"line": mid - H, "half": C * .5 - H, "deep": 0}[alt("Mg", "line")]
    if alt("Mo", "own") in ("lean", "half"):           # legs that lean like the W, or half as much
        a = alt("Mo", "own"); w = W(alt("Mw", 720 if a == "lean" else 640)); d = G("M", w, "d", "d"); d.parts += turn(double_v(w, alt("Ml", .20 if a == "lean" else .10), C - mg, alt("WMk", .84)), w)
    else:
        a = alt("Mo", "own"); w = W(545 if a == "own" else alt("Mw", 556)); d = G("M", w, "s", "s")
        for x in (V, w - V): d.stroke([(x, 0), (x, C)])
        if a == "arch":
            d.parts = []; y = C * .72; c = w / 2
            for x0, x1 in ((V, c), (c, w - V)): d.stroke([(x0, 0), (x0, y), d.q_v((x0, y), ((x0 + x1) / 2, C + OV - H)), d.q_h(((x0 + x1) / 2, C + OV - H), (x1, y)), (x1, 0 if x1 > c else mid)])
            d.parts = d.parts[:1] + d.parts[1:]
        elif a != "own":
            k_ = {"clean": alt("MWk", 1), "light": .80, "stop": .90}.get(a, .90); how = a if a in ("low", "wide") else "clean"
            z = thin(k_); y = C * .9; lo_ = tip(w / 2 - V, y, mg, True)
            for _ in range(8): y = join(z, V, w / 2, lo_, how, y); lo_ = tip(w / 2 - V, y, mg, True)
            z.stroke([(V, y), (w / 2, lo_), (w - V, y)], clip=(0, 0, w, C)); d.parts += z.parts
        else: d.stroke([(V * .9, C - H * .6), (w / 2, {"mid": C * .28, "deep": H * .9, "short": C * .50, "line": tip(w / 2 - V * .9, C - H * .6, mid - H, True)}[alt("M", "mid")]), (w - V * .9, C - H * .6)], clip=(0, 0, w, C))
    # --- straight
    w = W(435); d = G("H", w, "s", "s")
    for x in (V, w - V): d.stroke([(x, 0), (x, C)])
    d.stroke([(V, mid), (w - V, mid)])
    w = W(430) if not st.grid else (2 * round((430 * st.width / st.grid - 1.1) / 2) + 1) * st.grid      # e-ink: an odd number of pixels, so the 3 pixel stem sits in the middle
    if st.grid and round((w - st.v) / st.grid) % 2: w += st.grid      # e-ink: the stem stands in the middle, on whole pixels
    d = G("T", w, "o", "o"); d.stroke([(0, C - H), (w, C - H)]); d.stroke([(w / 2, 0), (w / 2, C - H)])
    if alt("I", "bare") == "slab":
        w = W(285); d = G("I", w, "r", "r"); d.stroke([(w / 2, 0), (w / 2, C)]); d.stroke([(0, H), (w, H)]); d.stroke([(0, C - H), (w, C - H)])
    else:
        d = G("I", st.v, "s", "s"); d.stroke([(V, 0), (V, C)])
    a = alt("E", "short"); w = W(378); d = G("E", w, "s", "o")
    arm, top = {"equal": (1, 1), "short": (.86, 1), "soft": (.86, 1), "foot": (.82, .93)}[a]
    if a == "soft":
        r = 105; d.stroke(bend(d, [(w, C - H), (V, C - H), (V, mid)], r)); d.stroke(bend(d, [(w, H), (V, H), (V, mid)], r))
    else:
        d.stroke([(w * top, C - H), (V, C - H), (V, H), (w, H)])
    d.stroke([(V, mid), (w * arm, mid)])
    w = W(368); d = G("F", w, "s", "o"); d.stroke([(w, C - H), (V, C - H), (V, 0)]); d.stroke([(V, mid), (w * .88, mid)])
    a = alt("L", "normal"); w = W({"short": 312, "normal": 352, "soft": 346, "long": 392, "ell": 372}[a]); d = G("L", w, "s", "o")
    if a == "soft": d.stroke(bend(d, [(w, H), (V, H), (V, C)], 105))
    else: d.stroke([(V, C), (V, H), (w, H)])
    # --- round
    w = W(490); d = G("O", w, "r", "r"); d.ring(0, -OV, w, C + OV)
    w = W(490); d = G("Q", w, "r", "r"); d.ring(0, -OV, w, C + OV); a = alt("Q", "cross")
    if a == "cross": d.pen_line((w * .56, C * .24), [(w * .97, -C * .07)], False, (0, -200, w + 100, C))
    if a == "outside": d.pen_line((w * .66, C * .075), [(w * .96, -C * .15)], False, (0, -200, w + 100, C))
    if a == "flat": d.stroke([(w * .50, H - OV), (w * 1.04, H - OV)])
    if a == "line": d.pen_line((w * .50, mid), [(w * .97, -C * .07)], False, (0, -200, w + 100, C))
    if a in ("stem", "stemlow"):                       # upright tail: no steps on a pixel screen
        x = w - V * (1.95 if a == "stem" else 1.95); d.stroke([(x, mid + H if a == "stem" else mid * .62), (x, -C * .11)])
    if a in ("fine", "finelow"):                       # 45 degrees, thinner: even steps on a pixel screen
        z = Draw(replace(st, v=round(st.v * .80), h=round(st.h * .92))); top = mid * alt("Qt", 1) if a == "fine" else mid * .62; qa, qx = alt("Qa", .80), alt("Qx", .97); x0 = w * qx - (top + C * .07) * qa
        g = st.grid; lo = (w * qx, -C * .07) if not g else (w * qx + C * .12 * qa, -C * .19)      # e-ink: cut level, two pixels below the letters
        z.pen_line((x0, top), [lo], False, (0, -200 if not g else -2 * g, w + 100, C)); d.parts += z.parts
    if a == "half": d.pen_line((w * .53, mid * .62), [(w * .97, -C * .07)], False, (0, -200, w + 100, C))
    w = W(455); d = G("C", w, "r", "o"); l, r, b, t = V, w - V, H - OV, C + OV - H; x = w * .52
    if alt("C", "own") == "own":
        d.stroke([(r, C * .70), d.q_v((r, C * .70), (x, t)), d.q_h((x, t), (l, C / 2)), d.q_v((l, C / 2), (x, b)), d.q_h((x, b), (r, C * .30))])
    else:                                              # uneven like the G: short upper end, longer lower one
        k = {"uneven": (.71, .33, .015, 0), "open": (.74, .28, .03, 0)}[alt("C", "own")]; rt, xt, xb = r - w * k[2] * (not st.grid), w * .53, w * .51
        if st.grid: k = (k[0], 7 * st.grid / C if C == CAP else k[1], 0)
        d.stroke([(rt, C * k[0]), d.q_v((rt, C * k[0]), (xt, t)), d.q_h((xt, t), (l, C * .5)), d.q_v((l, C * .5), (xb, b)), d.q_h((xb, b), (r, C * k[1]))])
    w = W(alt("Gw", 475)); d = G("G", w, "r", "s"); r = w - V; gy = min(mid, C * .56)
    gr, gl, gt = (r - w * alt("Gin", 0) * (not st.grid)), alt("Gl", .29), alt("Gt", .71)      # Gin: upper end set in, Gl: where the lower bow turns up, Gt: height of the upper end
    d.stroke([(gr, C * gt), d.q_v((gr, C * gt), (x, t)), d.q_h((x, t), (l, C / 2)), d.q_v((l, C / 2), (x, b)), d.q_h((x, b), (r, C * gl)), *{"bar": [(r, gy), (w * .56, gy)], "plain": [(r, C * .50)], "long": [(r, gy), (w * .40, gy)],
        **{f"bar{n}": [(r, gy), (w * n / 100, gy)] for n in (52, 48, 44, 40, 60)}, "soft": [d.q_v((r, C * gl), (r - w * .17, gy)), (w * alt("Gbar", .50), gy)]}[alt("G", "bar")]])
    w = W(460); d = G("D", w, "s", "r"); d.stroke([(V, 0), (V, C)]); bowl(d, V, w * .42, w - V, H, C - H)
    m, wB, tr, xb = {"line": (mid, 440, .95, .50), "wide": (mid, 452, .90, .44), "soft": (C * .43, 448, .92, .46), "half": (C * .50, 444, .94, .48)}[alt("B", "line")]
    w = W(wB); d = G("B", w, "s", "r"); d.stroke([(V, 0), (V, C)])      # wide/soft/half: larger lower room, top bow a little narrower
    bowl(d, V, w * xb, w * tr - V, m, C - H); bowl(d, V, w * xb, w - V, H, m)
    w = W(425); d = G("P", w, "s", "r"); d.stroke([(V, 0), (V, C)]); bowl(d, V, w * .48, w - V, mid, C - H)
    w = W(445); d = G("R", w, "s", "d"); d.stroke([(V, 0), (V, C)]); bowl(d, V, w * .48, (w * .96 if not (st.grid and alt("Rg", 0)) else round(w * .96 / st.grid) * st.grid) - V, mid, C - H)      # Rg: on e-ink the bow ends on a whole pixel
    a = alt("R", "leg"); lo = (w - V * 1.05 + 14, -40)
    if a == "leg": d.pen_line((w * .46, (mid + C * .02)), [lo], False, (0, 0, w, (mid + C * .06)))
    if a == "steep": d.pen_line((w * .56, (mid + C * .02)), [lo], False, (0, 0, w, (mid + C * .06)))
    if a == "joined":                                  # leaves the bow where it turns, straight down to the line
        d.pen_line((w * .62, (mid + C * .03)), [lo], False, (0, 0, w, (mid + C * .06)))
    if a == "soft":                                    # leaves the bow level, then bends once into the leg
        d.pen_line((w * .46, (mid + C * .02)), [((w * .62, (mid + C * .02)), (w * .70, (mid - C * .08)), lo)], False, (0, 0, w, (mid + C * .06)))
    if a == "stem": d.pen_line((V, (mid + C * .06)), [lo], False, (V, 0, w, (mid + C * .06)))
    if a == "bow": x = w * .46; d.stroke([(x, mid), d.q_h((x, mid), (w - V, (mid * .5))), (w - V, 0)])
    w = W(440); d = G("U", w, "s", "s"); y = C * .34
    d.stroke([(V, C), (V, y), d.q_v((V, y), (w / 2, H - OV)), d.q_h((w / 2, H - OV), (w - V, y)), (w - V, C)])
    a = alt("J", "plain"); w = W({"open": 392, "foot": 350}.get(a, 350)) if not alt("Jw", 0) else W(alt("Jw", 0)); d = G("J", w, "o", "s"); r = w - V; x = w * (.47 if a == "open" else .44); z = -C * .16 if a == "deep" else 0
    if a == "foot": d.stroke([(r, C), (r, C * .30), d.q_v((r, C * .30), (w * .30, H)), (0, H)])      # ends level, like L and 2
    else: d.stroke([(r, C), (r, C * .30 + z), d.q_v((r, C * .30 + z), (x, H - OV + z)), d.q_h((x, H - OV + z), (V * .95, (C * alt("Je", .24) if not st.grid else round(C * alt("Je", .24) / st.grid) * st.grid) + z))])
    if a == "bar": d.stroke([(w * .22, C - H), (r, C - H)])
    a = alt("S", "first")
    if a == "first":
        w = W(432); d = G("S", w, "r", "r"); T, q = C + OV, C + 2 * OV; y = lambda n: n * q - OV; l, r, x = V, w - V, w / 2; l2 = V + w * .02
        d.stroke([(r - 2, y(.74)), d.q_v((r - 2, y(.74)), (x, T - H)), d.q_h((x, T - H), (l2, y(.72))), ((l2, y(.50)), (r, y(.56)), (r, y(.275))),
                  d.q_v((r, y(.275)), (x, H - OV)), d.q_h((x, H - OV), (l - 2, y(.26)))])
    elif a in UNEVEN:                                  # top and bottom bow of different size and shape, as in G and R
        v = {**UNEVEN["base"], **UNEVEN[a]}; w = W(v["w"]); d = G("S", w, "r", "r"); T, B_ = C + OV - H, H - OV
        m = C * {"line": st.waist, "soft": .43}[alt("Sm", "line")]; l2, r, rt, l = V + w * v["in"], w - V, w - V - w * v["rt"] * (not st.grid), V + w * v["lb"]
        hi, lo = m + (T - m) * v["hi"], m - (m - B_) * v["lo"]; xt, xb = w * v["xt"], w * v["xb"]
        c = 2 * (hi - lo) - 2 * (r - l2) * math.tan(math.radians(v["deg"])); e1, e2 = C * v["e1"], min(C * .29, lo + V * .3)
        d.stroke([(rt, e1), d.q_v((rt, e1), (xt, T)), d.q_h((xt, T), (l2, hi)), ((l2, hi - c * v["share"]), (r, lo + c * (1 - v["share"])), (r, lo)),
                  d.q_v((r, lo), (xb, B_)), d.q_h((xb, B_), (l, e2))])
    else:                                              # ends cut at the height of the G, bows with the curves of R and G
        w = W({"level": 440, "calm": 446, "flow": 446, "tight": 432}[a]); d = G("S", w, "r", "r"); l, r, x, T, B_ = V, w - V, w * .50, C + OV - H, H - OV
        m = C * {"mid": .50, "soft": .43, "line": st.waist}[alt("Sm", "mid")]; hi, lo = (T + m) / 2, (m + B_) / 2; l2 = V + w * .015; e1, e2 = (.71, min(.29, (lo + V * .3) / C))
        top = [(r - w * .01, C * e1), d.q_v((r - w * .01, C * e1), (x, T)), d.q_h((x, T), (l2, hi))]; end = [d.q_v((r, lo), (x, B_)), d.q_h((x, B_), (l, C * e2))]
        if a == "level": d.stroke(top + [d.q_v((l2, hi), (x, m)), d.q_h((x, m), (r, lo))] + end)
        else:
            c = {"calm": .30, "flow": .20, "tight": .36}[a] * (hi - lo) / (T - B_) * 2     # how far the slanted middle is pulled level
            d.stroke(top + [((l2, hi - C * c), (r, lo + C * c), (r, lo))] + end)
    if st.grid:                                        # e-ink: letters with slants are drawn on the pixel grid, with even steps and open insides
        g = st.grid; n_ = round(st.v / g); C_, m_ = C / g, mid / g; small_ = C < CAP
        def shape(ch, *polys, w=None):
            d, w0, lb, rb = out[ch]; d = Draw(st); out[ch] = (d, w0 if w is None else w * g, lb, rb)
            for pts in polys:
                a_ = pathops.Path(); pen_ = a_.getPen(); q_ = [(x * g, y * g) for x, y in pts]; pen_.moveTo(q_[0]); [pen_.lineTo(z_) for z_ in q_[1:]]; pen_.closePath(); d.parts.append(a_)
            u_ = pathops.Path(); pathops.union([p_ for p_ in d.parts], u_.getPen()) if len(polys) > 1 else None
            if len(polys) > 1: d.parts = [u_]
            ROUND[id(d.parts[0])] = d.parts[0]
        px = lambda ch: round(out[ch][1] / g)
        k_ = (.82 if st.width < .9 else .88) if small_ else .95; leg = n_ * k_ if n_ > 2 else 2.1      # width of a slant along the row
        full = leg; leg = min(leg, n_ * alt("Ake", .85)) if n_ > 2 else leg; w_ = px("A"); c = w_ / 2; a_ = 1.5 if w_ % 2 else 1; o_ = .5; s_ = (c - o_ - a_) / C_; yi = (c - o_ - leg) / s_
        shape("A", [(o_, 0), (c - a_, C_), (c + a_, C_), (w_ - o_, 0), (w_ - o_ - leg, 0), (c, yi), (o_ + leg, 0)], [(2 + s_ * m_, m_ - 1), (2 + s_ * m_, m_ + 1), (w_ - 2 - s_ * m_, m_ + 1), (w_ - 2 - s_ * m_, m_ - 1)])
        leg = full; w_ = px("V"); c = w_ / 2; a_ = 1.5 if w_ % 2 else 1; o_ = -.5; s_ = (c - o_ - a_) / C_
        shape("V", [(o_, C_), (c - a_, 0), (c + a_, 0), (w_ - o_, C_), (w_ - o_ - leg, C_), (c, C_ - (c - o_ - leg) / s_), (o_ + leg, C_)])
        w_ = px("Y"); w_ += (w_ - n_) % 2; c = w_ / 2; y_ = m_ + 1; s_ = (c - o_ - n_ / 2) / (C_ - y_)
        shape("Y", [(o_, C_), (c - n_ / 2, y_), (c - n_ / 2, 0), (c + n_ / 2, 0), (c + n_ / 2, y_), (w_ - o_, C_), (w_ - o_ - leg, C_), (c, C_ - (c - o_ - leg) / s_), (o_ + leg, C_)], w=w_)
        w_ = px("X"); c = w_ / 2; i_ = .5; b_ = leg / 2; up, dn = (c - i_ - b_) / (C_ - m_), (c - i_ - b_) / m_
        shape("X", [(i_, C_), (c - b_, m_), (i_, 0), (i_ + leg, 0), (c, (c - i_ - leg) / dn), (w_ - i_ - leg, 0), (w_ - i_, 0), (c + b_, m_), (w_ - i_, C_), (w_ - i_ - leg, C_), (c, C_ - (c - i_ - leg) / up), (i_ + leg, C_)])
        w_ = px("M")
        if w_ - 2 * n_ <= 7 and alt("Mg", "line") == "line" and alt("Mo", "own") == "clean":                           # no room for a slanted stroke of the usual kind
            c = w_ / 2; lo_ = m_ + 1; e_ = n_ - .02
            shape("M", [(0, 0), (0, C_), (n_, C_), (c, lo_ + 4), (w_ - n_, C_), (w_, C_), (w_, 0), (w_ - n_, 0), (w_ - n_, C_ - 4), (c, lo_), (n_, C_ - 4), (n_, 0)])
    # --- umlauts: two round dots
    for ch, base in zip("ÄÖÜ", "AOU"):
        b, w, lb, rb = out[base]; d = Draw(st); d.parts = list(b.parts); out[ch] = (d, w, lb, rb)
        up, sp = {"small": (100, 92), "mid": (112, 92), "big": (124, 92), "close": (100, 108), "stems": (96, 0), "low": (90, 118), "over": (100, 108)}[alt("Ü", "mid")]
        rr = {"small": 48, "big": 73}.get(alt("Ü", "mid"), 60) * (1 if C == CAP else .92)
        if sp == 0: sp = max(92, (w / 2 - st.v / 2) / f) if base == "U" else 110          # over the stems of the U
        y = C + up * (1 if C == CAP else .92)
        if st.row: rr = min(st.row * .72, st.v * .56); y = C + 2 * st.row - rr
        if st.gap: y = C + (OV if base == "O" else 0) + st.gap + rr
        if alt("Ü", "mid") == "over":                 # each dot is as wide as a stroke; on Ü it continues the stem, on Ö and Ä it keeps nearly the same distance
            wu = out["U"][1]; rr = V; sp = {"U": w / 2 - V, "O": wu / 2 - V, "A": V * 2 + alt("Äd", 36)}[base] / f; y = C + st.gap + rr
            if st.grid: g = st.grid; sp = (round((w / 2 - sp * f - rr) / g) * g + rr - w / 2) / -f; y = C + g + rr; rr *= 1.06      # a full 3 x 3 pixels
        for x in (w / 2 - sp * f, w / 2 + sp * f): d.dot(x, y, rr)
    # --- accents, thinner than the strokes; French and Italian letters of Switzerland
    thin = replace(st, v=round(st.v * .82), h=round(st.h * .82), soft=round(st.soft * .82))
    def pixel_mark(d, kind, cx):
        """E-ink accents: drawn on the pixel grid, one pixel above the letter, symmetrical. n is the width in pixels, odd or even like the letter."""
        g = st.grid; odd = round(2 * cx / g) % 2; hole = None
        if kind in "´`":
            n = 5; pts = [(0, 1), (3, 1), (5, 5), (2, 5)]
            if kind == "`": pts = [(n - x, y) for x, y in pts]
        elif kind in "^v":
            n = 7 if odd else 8; c = n / 2; top = 1.5 if odd else 1
            pts = [(0, 1), (c - top, 5), (c + top, 5), (n, 1), (n - 2.6, 1), (c, 3.2), (2.6, 1)]
            if kind == "v": pts = [(x, 6 - y) for x, y in pts]
        elif kind == "~":
            n = 9 if odd else 10; pts = [(0, 3.2), (2, 5.2), (4, 5.2), (n - 4, 3.2), (n - 2, 3.2), (n, 5.2), (n, 2.8), (n - 2, .8), (n - 4, .8), (4, 2.8), (2, 2.8), (0, .8)]
        else:
            n = 5 if odd else 6; pts = [(1.2, 1), (n - 1.2, 1), (n, 2.2), (n, 4.8), (n - 1.2, 6), (1.2, 6), (0, 4.8), (0, 2.2)]; hole = [(2, 3), (2, 4), (n - 2, 4), (n - 2, 3)]
        x0 = math.floor(cx / g - n / 2 + .5); a = pathops.Path(); pen = a.getPen()
        for c_ in (pts, hole):
            if c_: q = [((x0 + x) * g, C + y * g) for x, y in c_]; pen.moveTo(q[0]); [pen.lineTo(z) for z in q[1:]]; pen.closePath()
        ROUND[id(a)] = a; d.parts.append(a)
    def mark(d, kind, cx, w):
        if st.grid and kind in "´`^v~o": return pixel_mark(d, kind, cx)
        a = Draw(thin); s = 1 if C == CAP else .9; y0 = C + 74 * s; k = alt("´", "steep")
        lo_, hi_ = {"steep": ((-34, 0), (40, 120)), "flat": ((-62, 6), (62, 92)), "short": ((-24, 0), (26, 92))}[k]
        if st.row: s = st.row * 1.12 / 120; y0 = C + st.row * .70
        if kind in "´`":
            sx = 1 if kind == "´" else -1
            a.pen_line((cx + sx * lo_[0] * f, y0 + lo_[1] * s), [(cx + sx * hi_[0] * f, y0 + hi_[1] * s)], False, (-300, C, w + 300, C + 400))
        if kind == "^":
            hw, hh = {"steep": (70, 104), "flat": (86, 80), "short": (60, 80)}[k]
            a.pen_line((cx - hw * f, y0), [(cx, y0 + hh * s), (cx + hw * f, y0)], False, (-300, C, w + 300, C + 400))
        slim = Draw(replace(st, v=round(st.v * .62), h=round(st.h * .74), soft=round(st.soft * .6)))      # caron, tilde and slash need thinner strokes to stay open
        if kind == "v": a = slim; a.pen_line((cx - 92 * f, y0 + 104 * s), [(cx, y0), (cx + 92 * f, y0 + 104 * s)], False, (-300, C, w + 300, C + 400))
        if kind == "~": a = slim; a.pen_line((cx - 128 * f, y0 + 14 * s), [((cx - 84 * f, y0 + 92 * s), (cx - 46 * f, y0 + 84 * s), (cx, y0 + 50 * s)), ((cx + 46 * f, y0 + 16 * s), (cx + 84 * f, y0 + 8 * s), (cx + 128 * f, y0 + 86 * s))], False, (-300, C, w + 300, C + 400))
        if kind == "o": a = Draw(replace(st, v=round(st.v * .55), h=round(st.h * .58), soft=8, k=.56)); a.ring(cx - 88, C + 30, cx + 88, C + 30 + 168)
        if kind == ",":                                # cedilla
            if alt("¸", "hook") == "hook":
                a.stroke([(cx + 6, H * .3), (cx + 6, -60), ((cx + 70 * f, -70), (cx + 64 * f, -150), (cx - 54 * f, -170))])
            else: a.pen_line((cx + 36 * f, 34), [(cx - 26 * f, -165)], False, (-300, -300, w + 300, H))
        a = a.finish()
        if st.gap and kind != ",": a = a.transform(1, 0, 0, 1, 0, C + (OV if base == "O" else 0) + st.gap - a.bounds[1])
        ROUND[id(a)] = a; d.parts.append(a)      # rounded on its own, with its own thinner corner
    for ch, base, kind in [("É", "E", "´"), ("È", "E", "`"), ("Ê", "E", "^"), ("Ë", "E", ":"), ("À", "A", "`"), ("Â", "A", "^"),
                           ("Ô", "O", "^"), ("Û", "U", "^"), ("Ù", "U", "`"), ("Î", "I", "^"), ("Ï", "I", ":"), ("Ç", "C", ","),
                           ("Á", "A", "´"), ("Í", "I", "´"), ("Ì", "I", "`"), ("Ó", "O", "´"), ("Ò", "O", "`"), ("Ú", "U", "´"), ("Ñ", "N", "~"), ("Ã", "A", "~"), ("Õ", "O", "~"),
                           ("Å", "A", "o"), ("Š", "S", "v"), ("Ž", "Z", "v"), ("Č", "C", "v"), ("Ø", "O", "/"), ("Ÿ", "Y", ":")]:
        b, w, lb, rb = out[base]; d = Draw(st); d.parts = list(b.parts); out[ch] = (d, w, lb, rb)
        cx = w / 2 if base != "E" else min(w / 2, V + (w - V) * .45)
        if kind == ":":
            up, sp = {"small": (100, 92), "mid": (112, 92), "big": (124, 92), "close": (100, 108), "stems": (96, 0), "low": (90, 118), "over": (100, 108)}[alt("Ü", "mid")]
            rr = {"small": 48, "big": 73}.get(alt("Ü", "mid"), 60) * (1 if C == CAP else .92); sp = sp or 110
            if base == "I": sp, rr = 64, rr * .8
            y = C + up * (1 if C == CAP else .92)
            if st.row: rr = min(rr, st.row * .72, st.v * .56); y = C + 2 * st.row - rr
            if st.gap: y = C + st.gap + rr
            if alt("Ü", "mid") == "over":             # same dots as on Ä Ö Ü
                rr = V; sp = (V + 28 if base == "I" else V * 2 + 10) / f; y = C + st.gap + rr
                if st.grid: g = st.grid; sp = (cx - rr - round((cx - sp * f - rr) / g) * g) / f; y = C + g + rr; rr *= 1.06
            for x in (cx - sp * f, cx + sp * f): d.dot(x, y, rr)
        elif kind == "/":                              # thin, so the inside stays open
            z = Draw(replace(st, v=round(st.v * .50), h=round(st.h * .6), soft=round(st.soft * .5))); z.pen_line((w * .5 - (w * .5) * .98, -C * .05), [(w * .5 + (w * .5) * .98, C * 1.05)], False, (-60, -60, w + 60, C + 60)); z = z.finish(); d.parts.append(z); ROUND[id(z)] = z
        else: mark(d, kind, cx if kind != "," else w * .52, w)
    a, wa, la, _ = out["A"]; o, wo, lo2, _ = out["O"]; w = W(378); E_ = Draw(st)
    E_.stroke([(V, 0), (V, C)]); [E_.stroke([(V, y), (w * n, y)]) for y, n in ((C - H, 1), (mid, .86), (H, 1))]
    dx = P(round(wo - 2 * V * .92)); d = G("Œ", dx + w, "r", "o"); d.parts = list(o.parts) + [p.transform(1, 0, 0, 1, dx, 0) for p in E_.parts]
    dx = P(round(wa * .52)); d = G("Æ", dx + w, "d", "o"); d.parts = [p.transform(1, 0, 0, 1, dx, 0) for p in E_.parts]
    z = thin2 = Draw(replace(st, v=round(st.v * .86))); z.pen_line((V - 14, -40), [(dx + V * .55, C + 30)], False, (0, 0, dx + w, C)); d.parts += z.parts; d.stroke([(V + (dx - V * .4) * mid / C, mid), (dx + V, mid)])
    # --- figures
    F = lambda n=430: W(n)
    a = alt("0", "plain"); w = W({"wdot": 462, "wdash": 440, "through": 440, "box": 404, "boxdash": 418, "boxlean": 418, "boxdot": 418, "seven": 446}.get(a, 418)); d = G("0", w, "r", "r")
    if a in ("box", "boxdash", "boxlean", "boxdot"): d.stroke([(V, C * .30), (V, C * .70), d.q_v((V, C * .70), (w / 2, C + OV - H)), d.q_h((w / 2, C + OV - H), (w - V, C * .70)), (w - V, C * .30), d.q_v((w - V, C * .30), (w / 2, H - OV)), d.q_h((w / 2, H - OV), (V, C * .30))])
    else: d.ring(0, -OV, w, C + OV)
    if a in ("sdot", "wdot", "boxdot"): d.dot(w / 2, C / 2, 42 if a == "wdot" else 34)
    if a == "seven":                                   # a thin stroke with the slant of the 7, from bow to bow
        rise = C * .42; z_ = Draw(replace(st, v=round(st.v * .46))); z_.pen_line((w / 2 - SL * rise, C / 2 - rise), [(w / 2 + SL * rise, C / 2 + rise)], False, (0, 0, w, C)); d.parts += z_.parts; ROUND[id(d.parts[-1])] = d.parts[-1]
    if a in ("dash", "wdash", "boxdash", "lean", "boxlean"):                         # an upright dash with round ends: whole pixels on e-ink
        g = pathops.Path(); n = g.getPen(); z, y = 27 if a != "wdash" else 30, C * .155; k = z * .5523; x = w / 2; y0, y1 = C / 2 - y, C / 2 + y
        n.moveTo((x - z, y0)); n.lineTo((x - z, y1)); n.curveTo((x - z, y1 + k), (x - k, y1 + z), (x, y1 + z)); n.curveTo((x + k, y1 + z), (x + z, y1 + k), (x + z, y1))
        n.lineTo((x + z, y0)); n.curveTo((x + z, y0 - k), (x + k, y0 - z), (x, y0 - z)); n.curveTo((x - k, y0 - z), (x - z, y0 - k), (x - z, y0)); n.closePath()
        if a in ("lean", "boxlean"): g = g.transform(1, 0, SL, 1, -SL * C / 2, 0)      # leaning like the 7
        if st.grid and w <= 10 * st.grid:              # narrow: a stair of two steps, one pixel wide
            q = st.grid; g = pathops.Path(); n = g.getPen(); c_ = w / 2 / q; n.moveTo(((c_ - 1.5) * q, 6 * q)); [n.lineTo((x * q, y * q)) for x, y in ((c_ - .5, 6), (c_ + 1.5, 14), (c_ + .5, 14))]; n.closePath()
        d.add(g); ROUND[id(d.parts[-1])] = d.parts[-1]
    if a == "through":                                 # a thin stroke from edge to edge
        z = Draw(replace(st, v=round(st.v * .52))); z.pen_line((V * 1.0, C * .20), [(w - V * 1.0, C * .80)], False, (V, 0, w - V, C)); d.parts += z.parts; ROUND[id(d.parts[-1])] = d.parts[-1]
    if a == "dot": d.oval(w / 2, C / 2, 44, 62); ROUND[id(d.parts[-1])] = d.parts[-1]
    if a == "slash":                                  # thin and free of the ring, so it does not clog
        g = pathops.Path(); n = g.getPen(); z = 33
        for i, p in enumerate(((w * .37 - 4, C * .32), (w * .37 + 2 * z - 14, C * .32), (w * .63 + 4, C * .68), (w * .63 - 2 * z + 14, C * .68))): (n.lineTo if i else n.moveTo)(p)
        n.closePath(); d.add(g); ROUND[id(d.parts[-1])] = d.parts[-1]
    if a == "cut":                                    # a slanted gap through the upper right and lower left
        g = pathops.Path(); n = g.getPen(); z = 30; dx, dy = w * .5, C * .36
        for s in (1, -1):
            cx, cy = w / 2 + s * w * .40, C / 2 + s * C * .33
            q4 = [(cx - 90, cy - 62 - z), (cx + 90, cy + 62 - z), (cx + 90, cy + 62 + z), (cx - 90, cy - 62 + z)]
            n.moveTo(q4[0]); [n.lineTo(p) for p in q4[1:]]; n.closePath()
        d.cut = g
    a = alt("1", "flag"); foot = a == "foot"; w = W(330 if foot else 262); d = G("1", w, "o" if not foot else "r", "s" if not foot else "r"); x = w - V if not foot else w * .54
    if a in ("joined", "steep", "tilt", "cut", "fall", "stair"):  # stem and flag are one stroke that turns at the top
        run, drop = {"joined": (W(200), .60), "steep": (W(182), .95), "tilt": (W(196), SL), "cut": (W(214), .60), "fall": (W(170), 1.45), "stair": (W(alt("1w", 190)), alt("1d", .8))}[a]; y = C - (H * H + (drop * V) ** 2) ** .5
        d.pen_line((x, 0), [(x, y), (x - run - 40, y - drop * (run + 40))], False, (x - run, 0, w, C))
        if a == "cut":                                 # the end of the flag is cut along the slant of the 5
            g = pathops.Path(); n = g.getPen(); x1 = x - run; y1 = y - drop * run - H * 1.4; n.moveTo((x1, y1)); n.lineTo((x1 + SL * C, y1 + C)); n.lineTo((w + C, y1 + C)); n.lineTo((w + C, -C)); n.lineTo((x1, -C)); n.closePath()
            d.parts[-1] = pathops.op(d.parts[-1], g, pathops.PathOp.INTERSECTION)
    else: d.stroke([(x, 0), (x, C)])
    if a in ("joined", "steep", "tilt", "cut", "fall", "stair"): pass
    elif a == "level": d.stroke([(x - W(190), C - H), (x, C - H)])      # a level arm, as on the 7
    else: d.pen_line((x, C - H * 1.1 - 42), [(x - W(205), C * .735 - 30)], False, (0, 0, w, C))
    if foot: d.stroke([(0, H), (w, H)])
    end_, end2_ = (.75, .25) if st.grid else (.735, .235)      # heights of the upper and lower open ends
    w = F(425); d = G("2", w, "r", "o"); r = w - V * 1.15
    if alt("2", "own") == "own":
        d.stroke([(V, C * .72), d.q_v((V, C * .72), (w / 2, C + OV - H)), d.q_h((w / 2, C + OV - H), (r, C * .71)), ((r, C * .50), (V * 1.2, C * .32), (V * 1.15, H)), (w - 6, H)])
    elif alt("2", "own") in ("straight", "swan"):
        a = alt("2", "own"); y = C * .72; r = w * .965 - V; foot = (V * 1.02, H)
        if a == "straight":                            # bow, then one straight line down to the foot
            q = (r - (r - foot[0]) * .16, mid - C * .005); k_ = (q[0] - foot[0]) / (q[1] - foot[1]); body = [((r, y - C * .12), (q[0] + k_ * C * .10, q[1] + C * .10), q), foot]
        else: body = [((r, y - C * .20), (foot[0], C * .40), foot)]      # one long S-shaped sweep
        d.stroke([(V, C * end_), d.q_v((V, C * end_), (w * .49, C + OV - H)), d.q_h((w * .49, C + OV - H), (r, y)), *body, (w - 6, H)])
    else:
        y = (mid + C) / 2; r = w * .955 - V; d.stroke([(V, C * .74), d.q_v((V, C * .74), (w * .48, C + OV - H)), d.q_h((w * .48, C + OV - H), (r, y)), ((r, y - (y - mid) * 1.05), (V * 1.25, mid - C * .13), (V * 1.15, H)), (w - 6, H)])
    w = F(425); d = G("3", w, "r", "r"); r = w - V; m = mid if alt("3", "own") == "line" else C * .53; x = w * .48
    a = alt("3f", "own")
    if a == "own":
        d.stroke([(V, C * .74), d.q_v((V, C * .74), (x, C + OV - H)), d.q_h((x, C + OV - H), (r * .97, (C + m) / 2)), d.q_v((r * .97, (C + m) / 2), (x, m)), (w * .34, m)])
        d.stroke([(w * .34, m), (x, m), d.q_h((x, m), (r, m * .5)), d.q_v((r, m * .5), (x, H - OV)), d.q_h((x, H - OV), (V * .95, C * .25))])
    elif a == "match":                                 # top bow of the 2, lower bow of the 6
        w = F(435); d.__dict__.update(Draw(st).__dict__); out["3"] = (d, w, S["r"], S["r"]); r = w - V; rt = w - V * 1.22; x = w * .49; e2 = (m + H - OV) / 2; yt = (C + m) / 2
        d.stroke([(V, C * end_), d.q_v((V, C * end_), (x, C + OV - H)), d.q_h((x, C + OV - H), (rt, yt)), d.q_v((rt, yt), (x, m)), (w * .40, m)])
        d.stroke([(w * .40, m), (x, m), d.q_h((x, m), (r, e2)), d.q_v((r, e2), (x, H - OV)), d.q_h((x, H - OV), (V, C * end2_))])
    elif a == "eight":                                 # the right half of the 8, ends as on S and G
        x = w * .50; rt = w * .955 - V; e2 = (m + H - OV) / 2
        d.stroke([(V * 1.1, C * .745), d.q_v((V * 1.1, C * .745), (x, C + OV - H)), d.q_h((x, C + OV - H), (rt, (C + m) / 2)), d.q_v((rt, (C + m) / 2), (x, m)), (w * .42, m)])
        d.stroke([(w * .42, m), (x, m), d.q_h((x, m), (r, e2)), d.q_v((r, e2), (x, H - OV)), d.q_h((x, H - OV), (V, C * .235))])
    else:                                              # flat top and slant, like 5 and 7
        x = w * .46; e2 = (m + H - OV) / 2; yb = m + H * .55
        d.stroke([(V * .75, C - H), (w - V * 1.35, C - H), (w * .37, m), (x, m), d.q_h((x, m), (r, e2)), d.q_v((r, e2), (x, H - OV)), d.q_h((x, H - OV), (V, C * .235))])
    w = F(455); d = G("4", w, "d", "d"); x = w * .70; y = C * .23
    a = alt("4", "closed")
    if a == "open": d.pen_line((w * .40, C + 40), [(V * .95, y), (w, y)], False, (0, 0, w, C)); d.stroke([(x, 0), (x, C * .60)])
    elif a in ("par", "parmid", "tallstem", "bow", "bowmid", "stub"):      # the arm leans like the 5, 6 and 7
        yy = C * {"par": .43, "parmid": .50, "tallstem": .43, "bow": .43, "bowmid": .50, "stub": .43}[a]; s4 = (F(422) * .64 - V * 1.12 + 8) / (C + 40 - H); x = w * .70
        x0 = V * .95; top = {"par": .80, "parmid": .84, "tallstem": 1, "bow": .80, "bowmid": .84, "stub": .60}[a]
        if a in ("bow", "bowmid"):                     # the arm turns into the bar in one round corner, as on the 5
            x0 = V; rr = C * .13; d.pen_line((x0 + s4 * (C + 40 - yy - rr), C + 40), [(x0 + s4 * 20, yy + rr + 20), ((x0, yy + rr * .45), (x0 + rr * .25, yy), (x0 + rr * .95, yy)), (w, yy)], False, (0, 0, w, C))
        else: d.pen_line((x0 + s4 * (C + 40 - yy), C + 40), [(x0, yy), (w, yy)], False, (0, 0, w, C))
        d.stroke([(x, 0), (x, C * top)])
    elif a in ("upright", "upright2", "lean"):           # no diagonal: an upright arm, the bar, the stem; the top stays open
        ax, top, yy = {"upright": (V, C, st.waist), "upright2": (V, C * .86, st.waist), "lean": (V * 1.4, C, st.waist)}[a]
        if a == "lean": d.stroke([(w * .30, top), (V * 1.0, C * yy + H), (V, C * yy), (w, C * yy)])
        else: d.stroke([(ax, top), (ax, C * yy), (w, C * yy)])
        d.stroke([(x, 0), (x, C * (.80 if a == "upright2" else .86))])
    elif a in ("wide", "tall", "level", "low", "between"):                 # open 4 with a larger inside: arm starts further right, stem higher
        top, yy, s = {"wide": (.50, .23, .62), "tall": (.46, .25, .70), "level": (.52, st.waist, min(.86, .36 + st.waist)), "low": (.52, .36, .72), "between": (.52, .43, .79)}[a]
        d.pen_line((w * top, C + 40), [(V * .95, C * yy), (w, C * yy)], False, (0, 0, w, C)); d.stroke([(x, 0), (x, C * s)])
    else:
        end = w if a == "closed" else x + V
        d.pen_line((x, C - H), [(V * .95, y), (end, y)], False, (0, 0, w, C)); d.stroke([(x, 0), (x, C)])
    w = F(425); d = G("5", w, "s", "r"); r = w - V; x = w * .48; m = mid if alt("5", "own") == "line" else C * .605; own5 = m > C * .6; a5 = (V * 1.15, m - C * (.205 if own5 else .125)); e5 = C * (.24 if own5 else .195); r5 = C * .30 if m > C * .6 else (m + H - OV) / 2      # m = top of the bowl
    a = alt("5f", "own")
    if a == "own":
        d.stroke([(w * .93, C - H), (V * 1.15, C - H), a5]); d.stroke([a5, d.q_v(a5, (x, m)), d.q_h((x, m), (r, r5)), d.q_v((r, r5), (x, H - OV)), d.q_h((x, H - OV), (V * .95, e5))])
    elif a == "corner":                                # the stem turns on the line, the bow leaves level
        s0 = V * 1.15; d.stroke([(w * .93, C - H), (s0, C - H), (s0, m), (x, m), d.q_h((x, m), (r, r5)), d.q_v((r, r5), (x, H - OV)), d.q_h((x, H - OV), (V * .95, C * .235))])
    else:                                              # the stem leans like the 7
        s0 = V * 1.0; s1 = s0 + (C - H - m) * (SL if a == "one" else .2); d.stroke([(w * (.99 if a == "one" else .97), C - H), (s1, C - H), (s0, m), (x, m), d.q_h((x, m), (r, r5)), d.q_v((r, r5), (x, H - OV)), d.q_h((x, H - OV), (V * .95, C * .235))])
    w = F(435); d = G("6", w, "r", "r"); r = w - V; x = w / 2
    a = alt("6", "curve"); top6 = {"p7l": C - mid + H, "p7u": mid + H, "p7t": mid + H}.get(a, C * .62); d.ring(0, -OV, w, top6)      # p7l: the 9 stands on the middle line, the 6 is its half turn
    w7 = F(422); s7 = (w7 * .64 - V * 1.12 + 8) / (C + 40 - H)   # the 7's slant, as run per rise
    if a in ("p7", "p7s", "p7f", "p7l", "p7u", "p7t"):                      # straight, parallel to the 7 (or a little steeper or flatter)
        k = s7 * {"p7": 1, "p7l": 1, "p7u": 1, "p7t": 1, "p7s": .82, "p7f": 1.18}[a]; e1 = (V + k * C * .10, C * .56)
        if a == "p7t":                                 # upright at the bowl's side, then one soft bend into a long straight parallel to the 7
            y0 = (top6 - OV) / 2; y1 = top6 - C * .08; h_ = y1 - y0; e1 = (V + k * h_ / 2, y1)
            d.pen_line((V, y0), [((V, y0 + h_ * .33), (e1[0] - k * h_ * .33, y1 - h_ * .33), e1), (e1[0] + k * (C * 1.06 - y1), C * 1.06)], False, (0, 0, w, C))
        else:
            e1 = (V + k * C * .10, C * .56) if top6 > C * .6 else (V + k * C * .10, top6 - C * (.15 if a == "p7t" else .06)); d.pen_line((V, (top6 - OV) / 2), [((V, e1[1] - C * .12), (V + k * C * .04, e1[1] - C * .06), e1), (e1[0] + k * (C * 1.06 - e1[1]), C * 1.06)], False, (0, 0, w, C))
    elif a == "straight": d.pen_line((V, C * .30), [((V, C * .50), (w * .34, C * .66), (w * .74, C * 1.06))], False, (0, 0, w, C))
    elif a == "curl": d.stroke([(V, C * .30), (V, C * .50), d.q_v((V, C * .50), (x, C + OV - H)), d.q_h((x, C + OV - H), (r, C * .66))])
    else: d.stroke([(V, C * .30), (V, C * .50), d.q_v((V, C * .50), (x * 1.04, C + OV - H)), d.q_h((x * 1.04, C + OV - H), (r * .97, C * .76))])
    six = d; d = G("9", w, "r", "r"); d.parts = [p.transform(-1, 0, 0, -1, w, C) for p in six.parts]
    a = alt("7", "plain"); w = F(422); d = G("7", w, "o", "d"); s7 = (w * .36, 0)
    if a == "curve": d.stroke([(8, C - H), (w - V * 1.1, C - H)]); d.stroke([(w - V * 1.1, C), (w - V * 1.1, C - H), ((w - V * 1.1, C * .62), (w * .40, C * .42), (w * .36, 0))])
    else: d.pen_line((8, C - H), [(w - V * 1.12, C - H), (s7[0] - 8, -40)], False, (0, 0, w, C))
    if a == "bar": d.stroke([(w * .25, C * .46), (w * .87, C * .46)])
    if a == "tick": d.stroke([(8 + V, C - H), (8 + V, C * .74)])
    w = F(435); d = G("8", w, "r", "r"); m = mid if alt("8", "own") == "line" else C * .535;
    if st.grid:                                        # e-ink: a narrower upper bow, and rounder bows, so the waist is really drawn in
        o = Draw(replace(st, k=st.alt.get("8k", .53))); o.ring(st.grid, m - H, w - st.grid, C + OV); o.ring(0, -OV, w, m + H); d.parts += o.parts
    else: d.ring(w * .045, m - H, w * .955, C + OV); d.ring(0, -OV, w, m + H)
    # --- points
    r = 64
    d = G(":", 2 * r, "s", "s"); d.dot(r, r, r); d.dot(r, C * .68, r)
    d = G(".", 2 * r, "s", "s"); d.dot(r, r, r)
    w = W(230); d = G("-", w, "r", "r"); d.stroke([(0, C * .40), (w, C * .40)])
    return out


NAMES = {"Ä": "Adieresis", "Ö": "Odieresis", "Ü": "Udieresis", "É": "Eacute", "È": "Egrave", "Ê": "Ecircumflex", "Ë": "Edieresis",
         "À": "Agrave", "Â": "Acircumflex", "Ô": "Ocircumflex", "Û": "Ucircumflex", "Ù": "Ugrave", "Î": "Icircumflex", "Ï": "Idieresis", "Ç": "Ccedilla", ":": "colon", ".": "period", "-": "hyphen",
         **{c: n for c, n in zip("0123456789", "zero one two three four five six seven eight nine".split())}}
from fontTools.agl import UV2AGL
NAMES.update({c: UV2AGL[ord(c)] for c in "ÁÍÌÓÒÚÑÃÕÅŠŽČØŒÆŸ"})
OPEN = {"L": "T V Y W", "T": "A J", "A": "T V Y W", "V": "A J", "W": "A", "Y": "A J", "P": "A J", "F": "A J", "7": "4 A"}


from fontTools.pens.basePen import BasePen
class _Poly(BasePen):
    def __init__(s): super().__init__(None); s.c = []
    def _moveTo(s, p): s.c.append([p])
    def _lineTo(s, p): s.c[-1].append(p)
    def _curveToOne(s, b, d, e):
        a = s.c[-1][-1]
        for i in range(1, 9): u = i / 8; v = 1 - u; s.c[-1].append(tuple(v**3 * a[n] + 3 * v * v * u * b[n] + 3 * v * u * u * d[n] + u**3 * e[n] for n in (0, 1)))
    def _closePath(s): s.c[-1].append(s.c[-1][0])


ROWS = 24
def sides(p, adv, C, ROWS=ROWS):
    """white on the left and right of a letter at ROWS heights; None where the row is empty"""
    pen = _Poly(); p.draw(pen); L, R = [], []
    for i in range(ROWS):
        y = C * (i + .5) / ROWS; xs = [a[0] + (y - a[1]) * (b[0] - a[0]) / (b[1] - a[1]) for c in pen.c for a, b in zip(c, c[1:]) if (a[1] <= y) != (b[1] <= y)]
        L.append(round(min(xs)) if xs else None); R.append(round(adv - max(xs)) if xs else None)
    return L, R


TARGET, REACH, LEAST, DIGITS = 118, 235, 38, 58      # DIGITS: smallest gap between two numbers                    # wanted mean white between two letters, how deep an opening counts, smallest gap
def kern(R, L, k=1.0, least=None, n=2):
    """space to add between a letter with right side R and one with left side L, so that every pair has the same white.
    The smallest gap also looks n rows up and down, so that a bar beside a bow does not touch it."""
    g = [REACH * 2 if a is None or b is None else a + b for a, b in zip(R, L)]; lo, hi = -130.0, 60.0
    for _ in range(12):
        m = (lo + hi) / 2
        if sum(min(x + m, REACH * k) for x in g) / len(g) > TARGET * k: hi = m
        else: lo = m
    close = [a + b for i, a in enumerate(R) if a is not None for b in L[max(0, i - n):i + n + 1] if b is not None]
    return round(max(lo, (least or LEAST) * k - min(close + g)))


def outlines(st, C=CAP, small=False):
    """ch -> (path, advance), spaced. C = height; small=True draws the small letters."""
    unit = 130 * st.space * (.6 + .4 * st.width); s = C / CAP
    if small and not st.same: st = replace(st, v=round(st.v * (.62 + .38 * s)), h=round(st.h * (.66 + .34 * s)))
    if small and st.grid and st.alt.get("sc") == "slim": st = replace(st, v=70, soft=24)      # e-ink: small caps with stems of 2 pixels
    res = {}
    for ch, (d, w, lb, rb) in glyphs(st, C, .42 + .58 * s if small else 1.0).items():
        if small and not ch.isalpha(): continue
        p = d.finish()
        if getattr(d, "cut", None): p = pathops.op(p, d.cut, pathops.PathOp.DIFFERENCE)
        dx = round(S[lb] * unit) if isinstance(lb, str) else round(lb * unit); adv = round(dx + w + rb * unit)
        if st.grid: g = st.grid; dx = max(1, round(dx / g)) * g; adv = dx + round(w / g) * g + max(1, round(rb * unit / g)) * g
        res[ch] = (p.transform(1, 0, 0, 1, dx, 0), adv)
    return res, unit


SPACES = [("space", "periodcentered", 70), ("periodcentered", "space", 70), ("space", "percent", 70), ("space", "Euro", 70), ("space", "ampersand", 35), ("ampersand", "space", 35), ("space", "endash", 35), ("endash", "space", 35), ("space", "bullet", 35), ("bullet", "space", 35)]
_pix = {}
def pix(p, g):
    """the black pixels of a letter (row, column) when one pixel is g units, taken at pixel centres"""
    if id(p) not in _pix:
        pen = _Poly(); p.draw(pen); b = p.bounds; out = set()
        for row in range(int(b[1] // g) - 1, int(b[3] // g) + 2):
            y = (row + .5) * g; xs = sorted((a[0] + (y - a[1]) * (c[0] - a[0]) / (c[1] - a[1]), 1 if c[1] > a[1] else -1) for q in pen.c for a, c in zip(q, q[1:]) if (a[1] <= y) != (c[1] <= y))
            w = 0
            for (x0, s), (x1, _) in zip(xs, xs[1:]):
                w += s
                if w: out |= {(row, c) for c in range(int(x0 // g) - 1, int(x1 // g) + 2) if x0 <= (c + .5) * g < x1}
        _pix[id(p)] = (out, p)
    return _pix[id(p)][0]


def build(st, path, info=None):
    """info: fields for the name and metrics tables, e.g. familyName"""
    u = ufoLib2.Font(); i = u.info
    i.familyName, i.styleName, i.unitsPerEm, i.ascender, i.descender, i.capHeight, i.xHeight = "BLUMEN Sans", "Regular", 1000, 900, -200, CAP, round(CAP * st.sc)
    for n_, v_ in (info or {}).items(): setattr(i, n_, v_)
    nd = u.newGlyph(".notdef"); nd.width = 420; b_ = pathops.op(box(60, 0, 360, CAP), box(115, 55, 305, CAP - 55), pathops.PathOp.DIFFERENCE); wind(b_).draw(nd.getPen())
    s = u.newGlyph("space"); s.width, s.unicodes = 210 if st.grid else round(225 * st.width), [32, 0xA0]
    for low in (False, True):
        gs, unit = outlines(st, CAP * st.sc if low else CAP, low)
        for ch, (p, adv) in gs.items():
            g = u.newGlyph(NAMES.get(ch, ch) + (".sc" if low else "")); g.unicodes = [ord(ch.lower() if low else ch)]
            p.draw(g.getPen()); g.width = adv
    side, rules, paths, adv_, marks = {}, [], {}, {}, {}
    if st.signs:
        from signs import signs, LOWCOLON
        for ch, (p, adv) in signs(st).items():
            key = NAMES.get(ch) or ("colon.low" if ch == LOWCOLON else UV2AGL.get(ord(ch), f"uni{ord(ch):04X}")); marks[key] = (*sides(p, adv, CAP), False, ch); paths[key], adv_[key] = p, adv
            if ch in ".:-": g = u[key]; g.clearContours()
            else: g = u.newGlyph(key)
            g.unicodes = [ord(ch)] if ch != LOWCOLON else []; p.draw(g.getPen()); g.width = adv
        for ch, base in (("ß", "S.sc"), ("ẞ", "S")):   # double s, as the small caps ask for
            g = u.newGlyph("germandbls" if ch == "ß" else "uni1E9E"); g.unicodes = [ord(ch)]; pen = g.getPen(); src = u[base]
            pen.addComponent(base, (1, 0, 0, 1, 0, 0)); pen.addComponent(base, (1, 0, 0, 1, src.width, 0)); g.width = 2 * src.width
    for low in (False, True):
        C = CAP * st.sc if low else CAP
        for ch, (p, adv) in outlines(st, C, low)[0].items(): paths[NAMES.get(ch, ch) + (".sc" if low else "")], adv_[NAMES.get(ch, ch) + (".sc" if low else "")] = p, adv; side[NAMES.get(ch, ch) + (".sc" if low else "")] = (*sides(p, adv, CAP if not low else C), low, ch)
    side = {**{k: v for k, v in side.items() if v[3].isalnum()}, **marks}
    high = {}
    for x, (_, R, lx, cx) in side.items():
        for y, (L, _, ly, cy) in side.items():
            mark = x in marks or y in marks
            if (lx and not ly and not mark) or (x in marks and y in marks): continue
            if ly and not lx: R_ = [R[min(ROWS - 1, int((n + .5) * st.sc))] for n in range(ROWS)]      # a capital before a small cap: only the lower part meets
            else: R_ = R
            v = kern(R_, L, .92 if ly else 1, (DIGITS if cx.isdigit() and cy.isdigit() else st.alt.get("Asp", st.alt.get("least")) if "A" in (cx, cy) else st.alt.get("least")) if not st.grid else 62) if not mark else max(min(0, kern(R_, L, 1, 76, 2)), -35 if (cx + cy)[0].isdigit() and cy in ".,:" or cx in ".,:" and cy.isdigit() else 0 if cx in "[]{}" or cy in "[]{}" else -130)      # signs only ever move closer, and keep a clear gap
            for key, own_, sd in ((x, cx, R_), (y, cy, L)):
                if mark and own_ in "-–—‹›«»":             # dashes and arrows: the same clear gap to whatever stands beside them
                    close = [a_ + b_ for i_, a_ in enumerate(R_) if a_ is not None for b_ in L[max(0, i_ - 3):i_ + 4] if b_ is not None]
                    v = max(-75, min(40, (88 if not st.grid else 105) - min(close, default=88)))
            if ord((cx + cy)[0]) > 127 or ord(cy[0]) > 127:  # accents and dots: they must not touch what stands beside them, up to their full height
                for key in (x, y):
                    if key not in high: high[key] = sides(paths[key], adv_[key], 950, 40)
                a_, b_ = high[x][1], high[y][0]; close = [m + o for i_, m in enumerate(a_) if m is not None for o in b_[max(0, i_ - 1):i_ + 2] if o is not None]
                v = max(v, (st.alt.get("udot", 34) if not st.grid else 34) - min(close, default=300))
            if not st.grid and (cx.isdigit() and cy == ":" or cx == ":" and cy.isdigit()):      # times: the arms of 4 and 7 keep a clear gap to the dots
                v = max(v, 60 - min(n for n in R_ if n is not None) - min(n for n in L if n is not None))
            if st.grid and cy == "°" and cx.isdigit(): v += st.grid      # the degree belongs to the C, not to the number
            if st.grid and cx == "°" and cy.isalpha(): v -= st.grid
            if st.grid and cx == "Q" and cy in ")]}": v = st.grid      # the tail stays clear of the bracket
            if st.grid:                                # whole pixels, and always at least one white pixel between two letters, also on the diagonal
                g = st.grid; v = round(v / g) * g; a, b = pix(paths[x], g), pix(paths[y], g); n = (adv_[x] + v) // g
                while any((r_, c_ + n + e_) in a for r, c in b for r_, c_ in ((r - 1, c), (r, c), (r + 1, c)) for e_ in (-1, 0, 1)): n += 1; v += g
            if abs(v) > 3: rules.append(f"pos {x} {y} {v};")
    for a, b, n in SPACES: rules.append(f"pos {a} {b} {-n if not st.grid else -round(n / st.grid) * st.grid};") if st.signs else None
    low_ = " ".join([k for k in u.keys() if k.endswith(".sc")] + ["germandbls"])      # the colon goes down to the base line after small caps
    calt = f"feature calt {{\n@sc = [{low_}];\nsub @sc colon' by colon.low;\nsub @sc space colon' by colon.low;\n}} calt;\n" if st.signs else ""
    u.features.text = calt + "feature kern {\n" + "\n".join(rules) + "\n} kern;"
    f = ufo2ft.compileTTF(u, removeOverlaps=False)
    # Tells every renderer to draw the outlines as they are. Without instructions FreeType (Pillow, most e-ink software) moves the
    # strokes by its own guess; it also does so when this table is 7 bytes or shorter, hence the two idle steps at the end.
    f["prep"] = p = newTable("prep"); p.program = Program(); p.program.fromAssembly(["PUSHW[ ] 511", "SCANCTRL[ ]", "PUSHB[ ] 4", "SCANTYPE[ ]", "PUSHB[ ] 0", "POP[ ]"])
    f.save(path)
