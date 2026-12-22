"""Download only the ORFS files listed in the checked-in manifest."""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
import subprocess

REV = "ed27c0da399fac7fbd82792449c6ce408c7f553e"
ROOT = f"https://raw.githubusercontent.com/The-OpenROAD-Project/OpenROAD-flow-scripts/{REV}/flow/"


def fetch(line):
    digest, source, destination = line.split()
    path = Path("platform", destination)
    if path.exists() and sha256(path.read_bytes()).hexdigest() == digest:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    data = subprocess.check_output(["curl", "-fsSL", "--retry", "3", ROOT + source])
    if sha256(data).hexdigest() != digest:
        raise ValueError(f"Wrong digest for {source}")
    path.write_bytes(data)
    print(destination)


with ThreadPoolExecutor(5) as pool:
    list(pool.map(fetch, Path("flow/platform.sha256").read_text().splitlines()))
