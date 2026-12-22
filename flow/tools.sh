#!/usr/bin/env bash
# Extract the tested binaries locally. No root access or system installs.
set -euo pipefail
mkdir -p .tools
cd .tools
deb() {
    curl --retry 3 -fsSL "https://deb.debian.org/debian/pool/main/$1" -o package.deb
    echo "$2  package.deb" | sha256sum --check -
    dpkg-deb -x package.deb .
    rm package.deb
}
deb i/iverilog/iverilog_12.0-2+b1_amd64.deb febe027d2d3f5a7e570844d55758339ab5490acc09f404f214a8719d89d07056
deb y/yosys/yosys_0.52-2_amd64.deb c950e58a1f554546a91602e5124eb05019a92040e57b0aaa43cf33b032ee9c40
deb b/berkeley-abc/berkeley-abc_1.01+20221019git70cb339+dfsg-4_amd64.deb 647287c7cfe518af90dbfea71316484aa0ca7cdac130450a1a17b9030a118e58
ln -sfn lib/x86_64-linux-gnu usr/x86_64-linux-gnu
ln -sfn berkeley-abc usr/bin/yosys-abc
python3 -m venv venv
venv/bin/python -m pip install --only-binary=:all: openroad==0.0.1 klayout==0.30.14
