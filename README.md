# 32-bit ALU · RTL to GDSII on SKY130

A registered, six-operation arithmetic logic unit with a 10 ns clock target. The block accepts one request per rising edge and produces its result on the next rising edge. The routed design meets the target at the characterized typical corner.

[Step-by-step walkthrough](docs/walkthrough.md) · [GDSII layout](layout/alu32.gds) · [Run summary](reports/summary.txt) · [Timing path](reports/setup.rpt)

![Actual cell placement and top-level routing from the DEF and GDSII files](docs/physical.svg)

The left view shows cell footprints from the routed DEF, with fillers omitted. The right view shows top-level metal polygons from GDSII. Vertical M4 and horizontal M5 straps distribute power. Open the GDSII file to inspect the underlying cells, vias, labels and device geometry.

## Measured results

| Check | Result | Evidence |
|---|---|---|
| Functional regression | 10,439 cycles each at RTL, mapped gates and routed gates | [RTL](reports/rtl.log) · [Mapped](reports/mapped.log) · [Routed](reports/routed.log) |
| RTL proof | Passed for arbitrary operands, opcodes and reset across two rising edges | [SAT log](reports/prove.log) |
| Synthesis | 708 mapped cells, including 99 flip-flops · 5,675.44 µm² | [Yosys](reports/synthesis.rpt) |
| Floorplan | 144 × 144 µm block · 17,840.86 µm² of placement rows | [DEF](layout/alu32.def.gz) |
| Clock tree | 99 register sinks · 9 clock buffers | [Initial implementation](reports/initial.log) |
| Final design area | 6,010 µm² · 34% utilization reported by OpenROAD | [Final implementation](reports/physical.log) |
| 100 MHz after extraction | Setup slack +0.6407 ns · hold slack +0.0901 ns · zero total negative slack | [Setup](reports/setup.rpt) · [Hold](reports/hold.rpt) |
| Connectivity | All nets routed · VDD and VSS connected · zero antenna violations | [Summary](reports/summary.txt) |
| KLayout | Zero DRC markers in default and extended runs · LVS matched | [Default](reports/drc.log) · [FEOL enabled](reports/extended.log) · [LVS](reports/lvs.log) |

**Scope.** This is a core block without pads or a package. Timing uses SKY130 HD at TT, 1.80 V, 25 °C and OpenRCX parasitics. The simulations use zero-delay cell models. Multi-corner timing, foundry signoff, silicon validation and fabrication are outside the scope of this run.

## Interface

`clk` clocks the 32-bit operands `a` and `b` and the three-bit opcode `op`. Active-high synchronous `rst` clears `result` on the reset edge and discards the pending operation. The next edge also returns zero while accepting a new request. Apply reset before using the output.

| op | Operation | 32-bit result |
|---|---|---|
| 000 | ADD | `a + b` modulo 2³² |
| 001 | SUB | `a - b` modulo 2³² |
| 010 | AND | `a & b` |
| 011 | OR | `a \| b` |
| 100 | XOR | `a ^ b` |
| 101 | SLL | `a << b[4:0]`, zero filled |
| 110, 111 | Reserved | Zero |

No carry, borrow or overflow flags are exposed. The RTL shares one arithmetic datapath between addition and subtraction.

## Reproduce the run

Use a Linux x86-64 machine with glibc 2.38 or newer, Python 3.12 with venv, Make, curl, dpkg-deb and the runtime libraries in the [setup guide](docs/walkthrough.md). Run the commands from this directory.

```sh
sha256sum -c SHA256SUMS
make tools
make test prove
make mapped
make route
make routed verify
```

`make release` reruns the checks, refreshes the compact snapshot and updates its checksums. `make clean` removes only the temporary build directory. To inspect the existing layout without a rebuild, open [alu32.gds](layout/alu32.gds) in KLayout, select `alu32` and expand the hierarchy.

See [third-party notices](NOTICE.md) for the standard cells and physical verification sources.
