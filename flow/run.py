"""Run OpenROAD in separate processes for placement/routing and ECO/STA."""
from pathlib import Path
import sys
import openroad
from openroad import odb

tech = openroad.Tech()
lib = "platform/lib/sky130_fd_sc_hd__tt_025C_1v80.lib"
stage = sys.argv[1]
if stage == "route":
    tech.readLef("platform/lef/sky130_fd_sc_hd.tlef")
    tech.readLef("platform/lef/sky130_fd_sc_hd_merged.lef")
    tech.readLiberty(lib)
    design = openroad.Design(tech)
    design.readVerilog("build/mapped.v")
    design.link("alu32")
    # OpenDB stores distances in database units. SKY130 uses 1000 per micron.
    fp = design.getFloorplan()
    site = tech.getDB().getLibs()[0].findSite("unithd")
    fp.initFloorplan(odb.Rect(0, 0, 144000, 144000),
                     odb.Rect(5000, 5000, 139000, 139000), site)
    for row in Path("platform/make_tracks.tcl").read_text().splitlines():
        tokens = row.split()
        layer = tech.getTech().findLayer(tokens[1])
        fp.makeTracks(layer, *[round(float(v)*1000) for v in tokens[3::2]])
elif stage == "finish":
    tech.readLiberty(lib)
    design = openroad.Design(tech)
    design.readDb("build/initial.odb")
else:
    raise SystemExit("Choose route or finish")

status = design.evalTclString("""
if {[catch {
    ord::set_thread_count 4
    read_sdc flow/alu32.sdc
    source flow/STAGE.tcl
} msg opts]} {
    puts stderr [dict get $opts -errorinfo]
    set status failed
} else {
    set status ok
}
set status
""".replace("STAGE", stage))
if status != "ok":
    raise SystemExit(f"OpenROAD failed ({status})")
