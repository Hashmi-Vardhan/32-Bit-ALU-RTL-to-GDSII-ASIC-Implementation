"""Check build evidence before publishing the compact results snapshot."""
import gzip
import hashlib
from pathlib import Path
import re
import shutil
import views
import sampled

build = Path("build")
out = Path("layout")
reports = Path("reports")


def require(condition, name):
    if not condition:
        raise SystemExit(f"Failed release check: {name}")


def log(name):
    return (build / (name + ".log")).read_text()


def last(pattern, data):
    matches = re.findall(pattern, data)
    require(matches, pattern)
    return matches[-1]


physical = log("physical")
initial = log("initial")
for name in ["rtl", "mapped", "routed"]:
    require("PASS 10439 checked cycles" in log(name), name)
require("SAT proof finished - no model found: SUCCESS!" in log("prove"), "RTL proof")
for line in ["DRC markers: 0", "Routed: 1", "Found 0 net violations.",
             "Found 0 pin violations.", "All shapes on net VDD are connected.",
             "All shapes on net VSS are connected."]:
    require(line in physical, line)
require("(VIOLATED)" not in physical, "slew/capacitance limits")
require("Total violations: 0" in log("drc"), "KLayout DRC")
require("Total violations: 0" in log("extended") and "FEOL section" in log("extended"), "Extended DRC")
require("Netlists match." in log("lvs"), "LVS")
require("All LEF cells have matching" in log("stream"), "cell merge")
for sense in ("max", "min"):
    require(float(last(r"worst slack " + sense + r" ([-.\d]+)", physical)) >= 0, sense)
require((build / "alu32.spef").stat().st_size > 1000, "SPEF")
views.draw()
sampled.draw()
for name in ["alu32.gds", "routed.v", "mapped.v"]:
    shutil.copyfile(build / name, out / name)
for name in ["alu32.def", "alu32.spef", "alu32.cdl"]:
    (out / (name + ".gz")).write_bytes(gzip.compress((build / name).read_bytes(), mtime=0))
for name in ["initial.log", "physical.log", "drc.log", "lvs.log", "stream.log",
             "extended.lyrdb", "extended.log", "alu32.vcd", "prove.log", "rtl.log", "mapped.log", "routed.log", "alu32.lyrdb"]:
    shutil.copyfile(build / name, reports / name)
(reports / "alu32.lvsdb.gz").write_bytes(gzip.compress((build / "alu32.lvsdb").read_bytes(), mtime=0))
evidence = []
for name in ["rtl", "mapped", "routed", "prove", "stream", "drc", "extended", "lvs"]:
    evidence.extend(f"{name:>9}  {s}" for s in log(name).splitlines()
                    if any(x in s for x in ["PASS ", "SAT proof finished", "matching GDS",
                                           "Total violations:", "Netlists match."]))
evidence += [s for s in initial.splitlines() if "Total number of Sinks:" in s or "Created 9 clock" in s]
evidence += [s for s in physical.splitlines() if any(x in s for x in [
    "DRC markers:", "Routed:", "ANT-000", "worst slack", "tns ", "Design area",
    "All shapes on net", "GRT-001", "RCX-0045"])]
evidence += [last(r"Total wire length = .*", physical), last(r"Total number of vias = .*", physical)]
(reports / "summary.txt").write_text("\n".join(evidence) + "\n")
files = sorted([*out.glob("*"), *reports.glob("*"), Path("docs/physical.svg"), Path("docs/trace.svg")])
Path("SHA256SUMS").write_text("".join(f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p}\n" for p in files))
print("\n".join(evidence))
