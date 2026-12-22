#!/usr/bin/env bash
set -euo pipefail
python3 platform/generate_klayout_tech.py --template platform/sky130hd.lyt \
    --output build/sky130hd.lyt --lef-files platform/lef/sky130_fd_sc_hd.tlef \
    platform/lef/sky130_fd_sc_hd_merged.lef
python3 platform/def2stream.py --design-name alu32 --in-def build/alu32.def \
    --in-files platform/gds/sky130_fd_sc_hd.gds --out-file build/alu32.gds \
    --tech-file build/sky130hd.lyt | tee build/stream.log
cat platform/cdl/sky130hd.cdl build/alu32.cdl > build/complete.cdl
python3 platform/klayout_drc.py --deck platform/drc/sky130hd_drc.py \
    --in-gds build/alu32.gds --report-file build/alu32.lyrdb > build/drc.log
python3 platform/klayout_lvs.py --deck platform/lvs/sky130hd_lvs.py \
    --in-gds build/alu32.gds --top-cell alu32 --cdl-file build/complete.cdl \
    --report-file build/alu32.lvsdb > build/lvs.log
tail -n 4 build/{drc,lvs}.log
# The deck runners can return success on a mismatch. Check their verdicts too.
grep -Eq 'Total violations: 0$' build/drc.log
grep -Fq 'Netlists match.' build/lvs.log

# Also check transistor layers in flat mode, keeping the default run above.
sed -e 's/^MODE = "deep"/MODE = "flat"/' -e 's/^FEOL = False/FEOL = True/' \
    platform/drc/sky130hd_drc.py > build/sky130hd_extended.py
python3 platform/klayout_drc.py --deck build/sky130hd_extended.py \
    --in-gds build/alu32.gds --report-file build/extended.lyrdb | tee build/extended.log
grep -q 'FEOL section' build/extended.log
grep -Eq 'Total violations: 0$' build/extended.log
