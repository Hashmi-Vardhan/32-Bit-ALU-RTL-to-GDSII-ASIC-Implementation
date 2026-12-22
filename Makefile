SHELL := /bin/bash
.SHELLFLAGS := -eu -o pipefail -c
export PATH := $(CURDIR)/.tools/usr/bin:$(CURDIR)/.tools/venv/bin:$(PATH)
PY = python3
LIB = platform/lib/sky130_fd_sc_hd__tt_025C_1v80.lib
SIM = iverilog -g2012 -Ibuild -s tb_alu32
.PHONY: all tools init fetch test prove synth mapped route routed verify release clean
all: test prove mapped routed verify

tools:
	bash flow/tools.sh
init:
	mkdir -p build reports layout
fetch: init
	$(PY) flow/fetch.py

build/vectors.hex: tb/vectors.py | init
	$(PY) $< > $@
test: build/vectors.hex
	$(SIM) -o build/sim rtl/alu32.v tb/tb_alu32.sv
	vvp build/sim +trace | tee build/rtl.log
prove: init
	yosys -Q -s flow/prove.ys > build/prove.log
	grep 'SAT proof finished' build/prove.log

build/mapped.v: rtl/alu32.v flow/synth.ys flow/platform.sha256 | fetch
	yosys -Q -s flow/synth.ys > build/synth.log
	grep -E 'Number of cells|Chip area' reports/synthesis.rpt
synth: build/mapped.v
build/cells.v: flow/platform.sha256 | fetch
	yosys -Q -p 'read_liberty -ignore_miss_func $(LIB); write_verilog -noattr $@' > build/cells.log
mapped: build/vectors.hex build/cells.v build/mapped.v
	$(SIM) -o build/msim build/cells.v build/mapped.v tb/tb_alu32.sv
	vvp build/msim | tee build/mapped.log

build/initial.odb: build/mapped.v flow/run.py flow/route.tcl flow/alu32.sdc
	$(PY) -u flow/run.py route 2>&1 | tee build/initial.log
build/route.ok: build/initial.odb flow/finish.tcl
	$(PY) -u flow/run.py finish 2>&1 | tee build/physical.log
	test -s build/alu32.spef
	touch $@
route: build/route.ok
routed: build/vectors.hex build/cells.v build/route.ok
	$(SIM) -o build/rsim build/cells.v build/routed.v tb/tb_alu32.sv
	vvp build/rsim | tee build/routed.log
verify: build/route.ok
	bash flow/verify.sh
release: all
	$(PY) flow/release.py
clean:
	rm -rf build
