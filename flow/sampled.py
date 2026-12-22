"""Render sampled simulation state after eight rising edges of the RTL trace."""
from pathlib import Path


def draw():
    names, current, samples = {}, {}, {}
    time = None
    for line in Path("build/alu32.vcd").read_text().splitlines():
        if line.startswith("$var "):
            parts = line.split()
            names[parts[3]] = parts[4]
        elif line.startswith("#"):
            if time is not None and time % 10000 == 5000:
                samples[time//1000] = current.copy()
            time = int(line[1:])
        elif line.startswith("b"):
            bits, key = line[1:].split()
            current[names[key]] = bits
        elif line and line[0] in "01xz":
            current[names[line[1:]]] = line[0]
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1260 402">',
           '<rect width="1260" height="402" fill="#0a1120"/>',
           '<g font-family="DejaVu Sans Mono, monospace" font-size="19" fill="#e8f0ff">',
           '<text x="30" y="44" font-size="24" font-weight="bold">RTL simulation</text>',
           '<text x="1230" y="44" text-anchor="end" fill="#9eb5d0">Rising edges · 10 ns period</text>']
    rows = ["Time", "op", "a", "b", "result", "expected"]
    for j, row in enumerate(rows):
        y = 96+j*44
        if j % 2 == 0:
            svg.append(f'<rect x="18" y="{y-28}" width="1224" height="43" fill="#13243b"/>')
        svg.append(f'<text x="30" y="{y}" fill="#9eb5d0">{row}</text>')
    ops = ["ADD", "SUB", "AND", "OR", "XOR", "SLL", "RSV", "RSV"]
    for i, ns in enumerate(range(25, 105, 10)):
        data = samples[ns]
        assert data["clk"] == "1" and data["result"] == data["expected"]
        values = [f"{ns} ns", ops[int(data["op"], 2)]] + [
            f"{int(data[k], 2):08X}" for k in rows[2:]]
        for j, value in enumerate(values):
            color = "#ffbf55" if (i,j) in [(1,1),(1,2),(1,3),(2,4),(2,5)] else (
                "#46d8ce" if j == 4 else "#e8f0ff")
            svg.append(f'<text x="{218+i*135}" y="{96+j*44}" fill="{color}" text-anchor="middle">{value}</text>')
    svg.append('<text x="30" y="373" fill="#ffbf55">SUB at 35 ns  →  00000000 − 00000001  →  FFFFFFFF at 45 ns</text></g></svg>')
    Path("docs/trace.svg").write_text("\n".join(svg))


if __name__ == "__main__":
    draw()
