"""Builds the four BLUMEN Sans fonts into ../fonts.   python build.py

BLUMEN Sans                  the default: paper, screens, anything with smooth edges
BLUMEN Sans Narrow           the same letters, about 13 % narrower
BLUMEN Sans Display          for black and white pixel screens such as e-ink; strokes and gaps are whole pixels at 20 pixel capitals
BLUMEN Sans Display Narrow   both"""
import os
from dataclasses import replace
from multiprocessing import Pool
from fontTools.ttLib import TTFont
import letters
from letters import Caps, CAP

VERSION = (1, 0)
URL = "https://github.com/lean-cmd/blumen-sans"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../fonts")
WIDE, NARROW = .98, .85
ALT = {"0": "boxlean", "1": "tilt", "2": "straight", "3": "line", "3f": "match", "4": "parmid", "5": "line", "5f": "one", "6": "p7t",
       "7": "plain", "8": "line", "A": "light", "Ak": 1, "Ake": 1, "B": "wide", "C": "uneven", "E": "short", "G": "bar48", "Gw": 510, "Gt": .73, "Gin": .025, "I": "bare", "J": "open",
       "Je": 0.22, "Jw": 340, "K": "branch", "Kend": "point", "Kfoot": "line", "L": "ell", "M": "line", "MWk": 0.78, "Mo": "clean",
       "N": "clean", "Nk": .84, "Q": "fine", "Qa": .71, "Qx": .96, "R": "joined", "S": "a24", "Sm": "line", "W": "line", "Wo": "upright", "X": "line", "´": "steep",
       "¸": "comma", "Ü": "over", "@": "A", "?": "bow", "&": "loop", "-": "mid", "%": "uneven", "°": "c", "Vk": .92, "Äd": 8, "Rg": 1, "least": 50, "udot": 56}
EINK = {"MWk": 0.62, "Jw": 325, "1": "stair", "1d": 1, "1w": 170}      # thinner slants in M and W and a straight flag on the 1
SLIM = {"Ak": .92, "Aw": 572, "Qa": .60, "Qx": .94}      # narrow: a wider A so its triangle stays open, the Q tail follows the steeper leg of the narrow K
SLIM_EINK = {"Ake": .85, "Aw": 590}
FONTS = {"BLUMEN Sans": (WIDE, False), "BLUMEN Sans Narrow": (NARROW, False), "BLUMEN Sans Display": (WIDE, True), "BLUMEN Sans Display Narrow": (NARROW, True)}

plain = letters.outlines
def two_lines(st, C=CAP, small=False):
    """letters share a middle line at 36 % of their height, numbers one at 50 %"""
    if small: st = replace(st, gap=st.gap * .9)
    low, unit = plain(replace(st, waist=(.375 if small else .35) if st.grid else .36), C, small)      # e-ink: 7 of 20 pixels, small caps 6 of 16
    if not small: up, _ = plain(replace(st, waist=.50), C, small); low = {ch: up[ch] if ch.isdigit() else v for ch, v in low.items()}
    return low, unit
letters.outlines = two_lines


def style(width, eink):
    s = Caps(width=width, soft=40, gap=30, waist=.36, signs=True, alt={**ALT, **(EINK if eink else {}), **({} if width > .9 else SLIM_EINK if eink else SLIM)})
    return replace(s, v=105, h=70, soft=33, gap=35, grid=35, same=True) if eink else s


def make(family):
    width, eink = FONTS[family]; name = family.replace(" ", "") + "-Regular"
    info = dict(familyName=family, styleName="Regular", styleMapFamilyName=family, styleMapStyleName="regular", postscriptFontName=name, versionMajor=VERSION[0], versionMinor=VERSION[1],
                copyright=f"Copyright 2026 The BLUMEN Sans Project Authors ({URL})", openTypeNameDesigner="The BLUMEN Sans Project Authors", openTypeNameManufacturerURL=URL,
                openTypeNameLicense="This Font Software is licensed under the SIL Open Font License, Version 1.1. This license is available with a FAQ at: https://openfontlicense.org",
                openTypeNameLicenseURL="https://openfontlicense.org", openTypeOS2Type=[], openTypeOS2WeightClass=400, openTypeOS2VendorID="NONE", openTypeOS2Selection=[7],
                ascender=950, descender=-250, openTypeHheaAscender=950, openTypeHheaDescender=-250, openTypeHheaLineGap=0, openTypeOS2TypoAscender=950, openTypeOS2TypoDescender=-250,
                openTypeOS2TypoLineGap=0, openTypeOS2WinAscent=950, openTypeOS2WinDescent=250, openTypeGaspRangeRecords=[dict(rangeMaxPPEM=65535, rangeGaspBehavior=[0, 1, 2, 3])])
    path = f"{OUT}/ttf/{name}.ttf"; letters.build(style(width, eink), path, info)
    f = TTFont(path); f.flavor = "woff2"; f.save(f"{OUT}/webfonts/{name}.woff2"); return name


if __name__ == "__main__":
    for d in ("ttf", "webfonts"): os.makedirs(f"{OUT}/{d}", exist_ok=True)
    with Pool(4) as pool: print("\n".join(pool.map(make, FONTS)))
