# Build and inspect the 32-bit ALU

Start with the [measured results](../reports/summary.txt) or follow the build from the repository root. The files in `layout/` and `reports/` are a saved run. Temporary outputs go into `build/`. To compare a new build with the published one, keep a separate copy of the project before rebuilding.

## 1. Prepare the tools and SKY130 data

The tested environment is Debian 13 on x86-64 with Python 3.12. On Windows, use a Linux environment such as WSL2 with compatible libraries. Have Bash, Make, curl, ca-certificates, dpkg-deb, Python with venv and pip, and the runtime libraries for Tcl 8.6, readline 8, libstdc++, libffi8, libgcc, zlib and libbz2 available.

```sh
make tools
make fetch
```

[tools.sh](../flow/tools.sh) extracts Icarus Verilog 12.0, Yosys 0.52 and Berkeley ABC locally, then installs OpenROAD 0.0.1 and KLayout 0.30.14 Python wheels into a virtual environment. The OpenROAD number identifies the wheel version. No GUI installation is needed to build the design. The first run requires network access. [fetch.py](../flow/fetch.py) verifies the platform files against SHA-256 digests. The platform provides standard-cell LEF, transistor-level CDL, GDS, timing Liberty, RC rules and verification decks.

## 2. Understand the hardware

Open [alu32.v](../rtl/alu32.v). Two operand registers and an opcode register feed the logic. A second bank registers the 32-bit output. This accounts for 32 + 32 + 3 + 32 = 99 flip-flops. The ALU accepts a new input on every rising edge.

Subtraction uses `A + ~B + 1`. XORing B with 32 copies of the subtraction select inverts every bit only on subtraction. The same select supplies the carry-in. Discarding carry-out gives modulo-2³² arithmetic. For SLL, B’s five low bits select a shift of 0–31. A shift operand of 32 therefore selects zero positions.

Reset overwrites the pending opcode with 111. Both reserved opcodes decode to zero, so stale operand bits cannot create an unintended output after reset.

| Rising edge | Input accepted | Output just after the edge |
|---|---|---|
| 0 | Reset asserted | 0 |
| 1 | ADD 7, 5 | 0 |
| 2 | SUB 3, 8 | 12 |
| 3 | SLL 1, 31 | 0xFFFFFFFB |
| 4 | Reset asserted | 0, pending shift discarded |

## 3. Verify latency and function

```sh
make test prove
```

The [Python reference](../tb/vectors.py) generates directed examples, all shift amounts, all eight opcode encodings, a seven-value boundary cross-product and 10,000 pseudorandom requests with seed `0xA132`. The last cycle drains the pipeline. The [SystemVerilog testbench](../tb/tb_alu32.sv) drives inputs at falling edges and checks outputs 1 ns after each rising edge. An unknown result fails the comparison.

Open [alu32.vcd](../reports/alu32.vcd) with GTKWave. Add `clk`, `rst`, `op`, `a`, `b`, `result` and `expected`. Choose hexadecimal display for the data buses. At 35 ns the ALU samples 0 minus 1. At 45 ns it returns FFFFFFFF. The trace covers only the opening examples to keep it small.

![Eight cycles sampled from the RTL VCD](trace.svg)

The [formal harness](../tb/formal.v) implements subtraction directly in an independent reference. [prove.ys](../flow/prove.ys) compares outputs at time step three, after two state transitions from arbitrary initial register values. This checks every operand, opcode and reset combination for the entire two-edge dependency window. It is an RTL property. Gate-level checks below use simulation.

## 4. Synthesize and simulate the mapped design

```sh
make synth mapped
```

[Yosys](../flow/synth.ys) flattens the design, maps the flip-flops and uses ABC for the combinational network. The ABC delay target is 8,500 ps to leave some of the clock period for register and wiring delays. The actual timing constraint is 10 ns. Inspect [synthesis.rpt](../reports/synthesis.rpt) for cell types and area. The [mapped netlist](../layout/mapped.v) runs against zero-delay models generated from the same Liberty file.

## 5. Apply timing constraints

Read [alu32.sdc](../flow/alu32.sdc) before launching placement. These interface budgets are assumptions for a standalone block. Replace them when integrating into a larger design.

| Budget | Value |
|---|---|
| Clock period | 10.0 ns |
| Setup / hold uncertainty | 0.20 / 0.05 ns |
| Minimum / maximum input delay | 0.5 / 1.5 ns |
| Minimum / maximum output delay | −0.1 / 1.5 ns |
| Input transition | 0.10 ns |
| Output load per bit | 0.020 pF |

## 6. Floorplan, power and placement

```sh
make route
```

This command runs steps 6–9. [run.py](../flow/run.py) loads the mapped netlist, sets the die and core and creates routing tracks. OpenROAD snaps the requested core to whole sites. The usable area is 291 sites × 0.46 µm × 49 rows × 2.72 µm. The 144 µm block includes margins around those rows.

[route.tcl](../flow/route.tcl) connects power and well pins, places 229 tap cells, creates M1 rails with M4 and M5 straps and assigns signal pins. Open `build/floorplan.def` to inspect the grid. A placement target density of 0.58 and one site of padding on each side leave room for routing. Target density and final occupied area measure different things.

Global placement minimizes wiring cost. The resizer buffers and resizes cells to address transition and capacitance limits. Detailed placement snaps cells to legal sites. Compare `build/placed.def` to `build/floorplan.def`.

## 7. Build the clock tree

CTS connects 99 register clock pins through nine clock buffers. Seven additional load cells balance branches. After CTS, the flow propagates clock latency, legalizes placement and runs setup and hold repair. Inspect `build/cts.def` for `clkbuf_0_clk` and the eight branches.

## 8. Route, check and fix antenna violations

Global routing chooses guides. Detailed routing assigns tracks, wires and vias. The initial global antenna repair used eight jumpers and two diodes. The detailed geometry still produced five violations. [finish.tcl](../flow/finish.tcl) reloads the checkpoint, removes fillers, inserts five more diodes, restores fillers, then reroutes. The [final log](../reports/physical.log) records the routing verdict, antenna counts and power connectivity.

This is why an early zero count alone is insufficient. The final routed geometry determines the actual conductor area attached to each gate.

## 9. Extract parasitics and inspect timing

OpenRCX extracts the wire resistance and capacitance into [SPEF](../layout/alu32.spef.gz). OpenSTA then analyzes timing with propagated clocks. Follow the launch and capture clocks in the expanded reports.

- The [setup path](../reports/setup.rpt) starts at the register for `op_q[2]` and ends at `result[31]`. Its data arrives at about 9.430 ns with a required time of about 10.071 ns. Setup slack is required time minus arrival time.
- The [hold path](../reports/hold.rpt) starts at input `a[9]`. Data arrives at 0.5001 ns against a requirement of 0.4100 ns. Hold slack is arrival time minus required time. Its margin depends on the assumed minimum input delay.

The typical-corner result does not establish worst-case operation over process, voltage and temperature.

## 10. Stream GDSII and check physical connectivity

```sh
make routed verify
```

The [routed netlist](../layout/routed.v) runs through the same simulation. [verify.sh](../flow/verify.sh) merges routed DEF with standard-cell GDS, checks missing and orphan cells, runs the default SKY130 HD DRC deck and compares the extracted layout to the top-level [CDL](../layout/alu32.cdl.gz) plus library device definitions. It checks the text verdicts because a deck runner may exit normally even when the comparison fails.

The additional [flat DRC run](../reports/extended.log) enables the transistor-layer (FEOL) group alongside the back-end and grid checks. The [extended marker database](../reports/extended.lyrdb) records this run. OpenROAD warns that it skips some LEF58 enclosure statements without CUTCLASS. KLayout checks the GDS independently with its own rule set. Neither deck covers every foundry rule.

Open [alu32.gds](../layout/alu32.gds) in KLayout. Select the `alu32` top cell and expand the hierarchy. For a wiring view, show layers 68/20 through 72/20. To inspect a cell, zoom in and enable the lower layers. The platform layer properties are in `platform/sky130hd.lyp`. Load [the DRC database](../reports/alu32.lyrdb) or decompress [the LVS database](../reports/alu32.lvsdb.gz) to review the comparisons.

## 11. Package a verified run

```sh
make release
sha256sum -c SHA256SUMS
```

The release script checks simulation, proof, slack, routing, antenna, power connectivity, DRC and LVS before packaging. A change to RTL, constraints, technology data or tool versions can move the critical path. Recheck the reports and update the measured values in the documentation after any change.
