"""Run isolated backend tests and keep the offline wiring diagnostic separate."""
import hashlib
import json
import os
import shlex
import shutil
import subprocess
import sys
from pathlib import Path

from environment import ROOT, metadata

env = metadata()
name = "integration-" + env["UTC"].replace(":", "-")
raw = Path("bench/raw") / name
build = Path("artifacts/build") / name
raw.mkdir()
build.mkdir(parents=True)
status = {"environment": env, "hardfork": "cancun", "chainId": 31337, "checks": {}}
checks = status["checks"]


def command(label, args, output=None, **kwargs):
    with (raw / (label + ".log")).open("x") as log:
        print(shlex.join(map(str, args)), file=log, flush=True)
        subprocess.run(args, stdout=output or log, stderr=log, check=True, **kwargs)


def compile_file(label, sources):
    with (build / (label + ".json")).open("x") as output:
        command(label, [solc, "--optimize", "--optimize-runs", "200", "--evm-version", "cancun",
                        "--combined-json", "abi,bin", *sources], output)


def exercise(mode, cwd):
    with Path("test/integration.mjs").open() as source:
        command(mode, ["node", "--input-type=module", "-", ROOT, build.resolve(), mode],
                stdin=source, cwd=cwd)


def verified(record):
    path = Path(record["path"])
    with path.open("rb") as stream:
        actual = hashlib.file_digest(stream, "sha256").hexdigest()
    if actual != record["sha256"]:
        raise ValueError(f"Artifact hash mismatch: {path}")
    return path


try:
    solc = shutil.which("solc", path=f"{ROOT}/.tools/bin:{os.environ['PATH']}")
    if not solc or "0.8.28+commit.7893614a" not in env["solc"]:
        raise ValueError("Pinned native Solidity compiler required")
    compile_file("suite", [*sorted(Path("contracts").glob("*.sol")), "test/contracts/IntegrationFixtures.sol"])
    cwd = ROOT if Path("node_modules/hardhat").is_dir() else ROOT / ".cache/partial"
    try:
        exercise("diagnostic", cwd)
        checks["diagnostic"] = "passed"
    except subprocess.CalledProcessError as err:
        checks["diagnostic"] = str(err)
    manifest = Path("artifacts/MANIFEST.json")
    required = [manifest, *(Path("node_modules") / package / "package.json" for package in
                             ("circomlibjs", "snarkjs", "ethers", "hardhat"))]
    missing = [str(p) for p in required if not p.is_file()]
    if missing:
        for backend in ("groth16", "plonk"):
            checks[backend] = {"status": "blocked", "missing": missing}
    else:
        command("poseidon", ["node", "scripts/poseidon-contracts.mjs", build])
        data = json.loads(manifest.read_text())
        status["proving_run"] = data["run"]
        for backend in ("groth16", "plonk"):
            try:
                for depth in (8, 20):
                    record = data["depths"][str(depth)]
                    verified(record["wasm"])
                    files = record["backends"][backend]
                    verified(files["zkey"])
                    compile_file(f"{backend}-{depth}", [verified(files["verifier"])])
                exercise(backend, ROOT)
                checks[backend] = "passed"
            except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as err:
                checks[backend] = str(err)
except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as err:
    checks["error"] = str(err)
finally:
    status["status"] = "passed" if all(checks.get(m) == "passed" for m in
                                       ("diagnostic", "groth16", "plonk")) else "incomplete"
    (raw / "status.json").write_text(json.dumps(status, indent=2) + "\n")
    print(raw, checks, flush=True)
sys.exit(0 if status["status"] == "passed" else 1)
