# BLUMEN Sans

A narrow sans serif with soft corners for headings, labels, signs and calendars.
It has capitals, small caps in place of small letters, numbers, and the signs and accents for German, French, Italian, Spanish and Portuguese.

![BLUMEN Sans](documentation/specimen.png)

## The four fonts

| Font | Use it for |
|---|---|
| **BLUMEN Sans** | the default: paper and normal screens |
| **BLUMEN Sans Narrow** | the same, about 13 % narrower, for long headings |
| **BLUMEN Sans Display** | black and white pixel screens such as e-ink |
| **BLUMEN Sans Display Narrow** | e-ink, narrower |

[Download all fonts](https://github.com/lean-cmd/blumen-sans/releases/latest/download/BLUMEN-Sans.zip)

`fonts/ttf` is for computers and devices, `fonts/webfonts` is for websites.

## On a website

```css
@font-face {
  font-family: "BLUMEN Sans";
  src: url("BLUMENSans-Regular.woff2") format("woff2");
  font-display: swap;
}
h1 { font-family: "BLUMEN Sans", sans-serif; }
```

## Design

- One middle line for all letters at 36 % of their height, one for all numbers at 50 %.
- 4, 5, 6, 7 and 9 share one slant.
- 0 has straight sides and a small slanted dash, so it cannot be taken for the letter O.
- Small letters are small caps with nearly the full stroke. ß becomes SS.
- The signs follow the letters and numbers: ? has the bow of the S, % and ° sit on the lines of the 8, dashes have equal space on both sides.
- The colon stands in the middle of numbers and capitals, for times such as 12:15. After small caps it sits on the baseline.
- Spacing is computed for every pair of letters.

## E-ink

In the Display fonts, strokes and gaps are whole pixels when the capitals are 20 pixels high (font size 28.57).
Capitals of 20 or 40 pixels look best. Below 20 pixels letters start to touch.
Signs and accents are drawn pixel by pixel for these sizes.
The 1 has a steeper flag there than in the default fonts, because a flat one looks bent in pixels.

![Capitals 20 pixels high, enlarged](documentation/eink.png)

## Build

All shapes are drawn by the Python code in `sources`. No outlines were taken from other fonts.

```bash
pip install -r requirements.txt
cd sources && python build.py
```

## License

[SIL Open Font License 1.1](OFL.txt). Use, change and share it freely, but do not sell the font files on their own.
