# ログ画面の折れ線グラフ（SVG）を作る。1つのグラフに1つの量だけ（2つの縦軸は使わない）。
import json, sys
ASSET = [182400, 186950, 184200, 191700, 199850, 197300, 208640, 215900, 213480, 229760, 248162, 251372]
INDEX = [8642.10, 8655.30, 8631.75, 8668.40, 8690.12, 8671.55, 8702.80, 8688.06, 8695.41, 8712.90, 8700.93, 8713.33]
def fmt(v, dec): return f"{v:,.{dec}f}"
def chart(vals, w, h, ticks, dec, color, sel=None, left=64):
    top, bottom, right = 10, 26, 12
    pw, ph = w - left - right, h - top - bottom
    lo, hi = ticks[0], ticks[-1]
    X = lambda i: left + pw * i / (len(vals) - 1)
    Y = lambda v: top + ph * (1 - (v - lo) / (hi - lo))
    g = []
    for t in ticks:
        y = Y(t)
        g.append(f'<line x1="{left}" y1="{y:.1f}" x2="{w-right}" y2="{y:.1f}" stroke="#E4E2DC" stroke-width="1"></line>')
        g.append(f'<text x="{left-8}" y="{y+4:.1f}" text-anchor="end" font-size="12" fill="#66666E">{fmt(t, 0)}</text>')
    for i, anc in ((0, 'start'), (5, 'middle'), (11, 'end')):
        g.append(f'<text x="{X(i) + (6 if anc == "end" else 0):.1f}" y="{h-6}" text-anchor="{anc}" font-size="12" fill="#66666E">第{i+1}戦</text>')
    if sel is not None:
        g.append(f'<line x1="{X(sel):.1f}" y1="{top}" x2="{X(sel):.1f}" y2="{top+ph}" stroke="#9A9DA5" stroke-width="1" stroke-dasharray="3 3"></line>')
    pts = " ".join(f"{X(i):.1f},{Y(v):.1f}" for i, v in enumerate(vals))
    g.append(f'<polyline points="{pts}" fill="none" stroke="{color}" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"></polyline>')
    if sel is not None:
        g.append(f'<circle cx="{X(sel):.1f}" cy="{Y(vals[sel]):.1f}" r="5" fill="{color}" stroke="#FFFFFF" stroke-width="2"></circle>')
    return f'<svg width="100%" viewBox="0 0 {w} {h}" role="img" aria-label="{{label}}" style="display: block">' + "".join(g) + '</svg>'
if __name__ == '__main__':
    print(chart(ASSET, 460, 140, [180000, 215000, 250000], 0, '#7A4A00', 11)[:200])
