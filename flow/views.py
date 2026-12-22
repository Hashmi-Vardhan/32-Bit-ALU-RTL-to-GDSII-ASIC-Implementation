"""Draw physical views directly from the released DEF and GDS geometry."""
import re
from pathlib import Path
import klayout.db as db


def paths(segments, color, opacity=1):
    return (f'<path fill="{color}" opacity="{opacity}" d="'
            + "".join(segments) + '"/>\n')


def rect(x, y, w, h):
    return f"M{x} {y}h{w}v{h}h{-w}Z"


def draw():
    layout = db.Layout()
    layout.read("build/alu32.gds")
    top = layout.top_cell()
    assert top.name == "alu32" and abs(layout.dbu - .001) < 1e-9
    width = top.bbox().width()
    assert top.bbox() == db.Box(0, 0, width, width)
    lef = Path("platform/lef/sky130_fd_sc_hd_merged.lef").read_text()
    sizes = {cell: (round(float(w)*1000), round(float(h)*1000))
             for cell, w, h in re.findall(r"^MACRO (\S+).*?SIZE +([\d.]+) BY +([\d.]+)", lef, re.M | re.S)}
    design = Path("build/alu32.def").read_text()
    groups = {k: [] for k in ("Logic", "Registers", "Clock", "Diodes", "Taps")}
    for name, master, x, y in re.findall(
            r"^\s*- (\S+) (sky130_fd_sc_hd__\w+) .*?(?:PLACED|FIXED) \( (\d+) (\d+) \)", design, re.M):
        if "__fill_" in master:
            continue
        kind = ("Registers" if "__df" in master else "Diodes" if "__diode" in master
                else "Taps" if "__tap" in master else "Clock" if name.startswith("clk") else "Logic")
        w, h = sizes[master]
        groups[kind].append(rect(int(x)+50, int(y)+50, w-100, h-100))
    assert len(groups["Registers"]) == 99
    print({name: len(items) for name, items in groups.items()})
    colors = ["#36547a", "#31d8c8", "#ffbb4d", "#f77792", "#8b90ab"]
    metals = ["#437ec0", "#46d8ce", "#ffbf55", "#ff7393", "#c8b4ff"]
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 760">',
           '<rect width="1280" height="760" fill="#0a1120"/>',
           '<g font-family="DejaVu Sans, sans-serif" fill="#f0f6ff">']
    for i, (title, palette, labels) in enumerate([
            ("Cell placement", colors, list(groups)),
            ("Routed metal", metals, ["M1", "M2", "M3", "M4", "M5"])]):
        x = 32 + i*632
        svg.append(f'<text x="{x}" y="48" font-size="27" font-weight="bold">{title}</text>')
        svg.append(f'<text x="{x+584}" y="48" text-anchor="end" fill="#9caeca" font-size="17">{width/1000:g} µm × {width/1000:g} µm</text>')
        svg.append(f'<rect x="{x}" y="76" width="584" height="584" fill="#101d31" stroke="#4a6583"/>')
        svg.append(f'<g transform="translate({x},660) scale({584/width},-{584/width})">')
        if not i:
            for k, color in zip(groups, palette):
                svg.append(paths(groups[k], color))
        else:
            # Top-level metal only, so cell-internal wiring does not mask the routes.
            for layer, color in enumerate(palette, 68):
                region = db.Region(top.shapes(layout.layer(layer, 20)))
                assert not region.is_empty()
                data = []
                for p in region.each():
                    if p.is_box():
                        b = p.bbox()
                        data.append(rect(b.left, b.bottom, b.width(), b.height()))
                    else:
                        data.append("M" + " ".join(f"{v.x},{v.y}" for v in p.each_point_hull()) + "Z")
                svg.append(paths(data, color, .86 if layer < 71 else .68))
        svg.append("</g>")
        for j, (color, label) in enumerate(zip(palette, labels)):
            left = x + [0, 104, 251, 355, 477][j] if not i else x + j*126
            svg.append(f'<rect x="{left}" y="698" width="16" height="16" rx="3" fill="{color}"/>')
            svg.append(f'<text x="{left+24}" y="712" font-size="17">{label}</text>')
    svg.append("</g></svg>")
    Path("docs/physical.svg").write_text("\n".join(svg))


if __name__ == "__main__":
    draw()
