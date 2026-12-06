"""Compile the same relation once per depth and retain exact commands, logs and hashes."""
import hashlib
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
from pathlib import Path

from environment import ROOT, metadata

os.chdir(ROOT)
env = metadata()
run_id = "circuit-" + env["UTC"].replace(":", "-")
raw = Path("bench/raw") / run_id
raw.mkdir()
(raw / "environment.json").write_text(json.dumps(env, indent=2) + "\n")
build = Path("artifacts/build") / run_id
public = "root,nullifier,outCommitment1,outCommitment2,publicOut,recipient,poolContext"


def run(args, name):
    args = list(map(str, args))
    with (raw / (name + ".log")).open("x") as log:
        print(shlex.join(args), file=log, flush=True)
        subprocess.run(args, stdout=log, stderr=subprocess.STDOUT, check=True)


def compile_depth(depth, compiler):
    directory = build / str(depth)
    directory.mkdir(parents=True)
    main = directory / "main.circom"
    main.write_text('pragma circom 2.2.2;\ninclude "transact.circom";\n'
                    f'component main {{public [{public}]}} = Transact({depth});\n')
    run([compiler, main, "-l", "circuits", "-l", "node_modules", "--O0", "--r1cs",
         "--wasm", "--sym", "-o", directory], f"compile-{depth}")
    r1cs = directory / "main.r1cs"
    # R1CS info has separate linear and nonlinear counts in some compiler logs.
    # snarkjs gives the total actually encoded in the binary.
    run(["node_modules/.bin/snarkjs", "r1cs", "info", r1cs], f"info-{depth}")
    info = (raw / f"info-{depth}.log").read_text()
    counts = {}
    for label in ("Constraints", "Wires", "Public Inputs", "Outputs"):
        match = re.search(r"#\s*(?:of\s+)?" + label + r":\s*(\d+)", info, re.I)
        if not match:
            raise ValueError(f"Cannot parse {label} from {raw}/info-{depth}.log")
        counts[label] = int(match[1])
    if counts["Public Inputs"] != 7 or counts["Outputs"] != 0:
        raise ValueError("Unexpected public interface")
    # Symbol records are label ID, witness wire ID, component ID, qualified name.
    signal_wires = {}
    for line in (directory / "main.sym").read_text().splitlines():
        _, wire, _, name = line.split(",", 3)
        signal_wires[name] = int(wire)
    for wire, name in enumerate(public.split(","), start=1):
        if signal_wires.get("main." + name) != wire:
            raise ValueError(f"Unexpected wire for public signal {name}")
    export = directory / "constraints.json"
    run(["node_modules/.bin/snarkjs", "r1cs", "export", "json", r1cs, export],
        f"export-{depth}")
    constraints = json.loads(export.read_text())["constraints"]
    # With --O0 the private square wires must survive compilation. Inspect
    # A*B=C, allowing snarkjs to place signs on either side of the equation.
    for name, square in (("recipient", "recipientSquare"), ("poolContext", "contextSquare")):
        field = str(signal_wires["main." + name])
        result = str(signal_wires["main." + square])
        if not any(field in a and field in b and result in c for a, b, c in constraints):
            raise ValueError(f"Missing compiled square binding for {name}")
    hashes = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in
              (main, r1cs, directory / "main.sym", directory / "main_js/main.wasm")}
    (raw / f"build-{depth}.json").write_text(json.dumps(
        {"depth": depth, "counts": counts, "sha256": hashes}, indent=2) + "\n")
    run(["node", "--experimental-strip-types", "test/transact.mjs", directory, depth],
        f"tests-{depth}")


try:
    compiler = shutil.which("circom", path=f"{ROOT}/.tools/bin:{os.environ['PATH']}")
    if not compiler:
        raise FileNotFoundError("Pinned Circom compiler absent; compilation did not start")
    version = subprocess.check_output([compiler, "--version"], text=True).strip()
    if version != "circom compiler 2.2.2":
        raise ValueError(f"Unexpected compiler version: {version}")
    for d in (8, 12, 16, 20):
        compile_depth(d, compiler)
except (OSError, ValueError, subprocess.CalledProcessError) as exc:
    (raw / "status.json").write_text(json.dumps({"status": "failed", "reason": str(exc)}) + "\n")
    sys.exit(f"{raw}: {exc}")
(raw / "status.json").write_text('{"status":"passed"}\n')
print(raw)
