"""Prepare the optional Sepolia observation from a completed matched local experiment."""
import argparse
import fcntl
import hashlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

from environment import ROOT, metadata


def read(path):
    return json.loads(path.read_text())


def local_inputs():
    raw = Path("bench/raw")
    manifest = Path("artifacts/MANIFEST.json")
    if not manifest.is_file():
        raise ValueError("No local proving manifest")
    data = read(manifest)
    passed = [p.parent for p in sorted(raw.glob("benchmark-*/status.json"), reverse=True)
              if read(p)["status"] == "passed"]
    bench = next((p for p in passed if read(p / "proving-manifest.json") == data), None)
    if bench is None:
        raise ValueError("No complete local benchmark matching the proving manifest")
    if not any(read(p).get("proving_run") == data["run"] and read(p)["status"] == "passed"
               for p in raw.glob("integration-*/status.json")):
        raise ValueError("No passing integration run for these proving artifacts")
    for name, expected in read(bench / "environment.json")["source_sha256"].items():
        if name.startswith("contracts/") and digest(Path(name)) != expected:
            raise ValueError("Contract source differs from local benchmark: " + name)
    record = data["depths"]["8"]
    items = [record["wasm"]]
    for backend in ("groth16","plonk"):
        items.extend(record["backends"][backend][k] for k in ("verifier","vkey","zkey"))
    for item in items:
        if digest(Path(item["path"])) != item["sha256"]:
            raise ValueError("Digest mismatch: " + item["path"])
    return bench, data


def digest(path):
    with path.open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--send", action="store_true", help="deploy and run on Sepolia")
    opt = parser.parse_args()
    env = metadata()
    run = Path("bench/raw") / ("sepolia-attempt-" + env["UTC"].replace(":", "-"))
    run.mkdir()
    status = {"environment": env, "mode": "live" if opt.send else "preflight"}
    code = 1
    try:
        bench, manifest = local_inputs()
        status.update(benchmark=bench.name, proving_run=manifest["run"])
        if not opt.send:
            status["status"] = "ready"
            return 0
        if not all(os.environ.get(k) for k in ("SEPOLIA_RPC_URL","SEPOLIA_PRIVATE_KEY")):
            raise ValueError("Live run requires SEPOLIA_RPC_URL and SEPOLIA_PRIVATE_KEY")
        journal = Path("bench/raw/sepolia-transactions")
        journal.mkdir(exist_ok=True)
        with (journal / "writer.lock").open("a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            final = Path("bench/raw/sepolia.json")
            if final.exists():
                raise ValueError("The completed Sepolia observation already exists")
            out = Path("artifacts/build") / run.name
            out.mkdir(parents=True)
            compiler = shutil.which("solc", path=f"{ROOT}/.tools/bin:{os.environ['PATH']}")
            if not compiler or "0.8.28+commit.7893614a" not in env["solc"]:
                raise ValueError("Pinned native solc required")
            sources = {"pool": sorted(Path("contracts").glob("*.sol"))}
            for backend, rec in manifest["depths"]["8"]["backends"].items():
                sources[backend] = [rec["verifier"]["path"]]
            # Keep credentials out of the compiler, generator and analyzer environments.
            offline = {k:v for k,v in os.environ.items() if k not in ("SEPOLIA_RPC_URL","SEPOLIA_PRIVATE_KEY")}
            with (run / "build.log").open("x") as log:
                for name, files in sources.items():
                    with (out / (name+".json")).open("x") as compiled:
                        subprocess.run([compiler,"--optimize","--optimize-runs","200","--evm-version","cancun",
                                        "--combined-json","abi,bin",*files],stdout=compiled,stderr=log,check=True,env=offline)
                subprocess.run(["node","scripts/poseidon-contracts.mjs",out],stdout=log,stderr=log,check=True,env=offline)
            subprocess.run(["node","scripts/sepolia.mjs",out,bench.name,run.name],check=True)
            status["status"] = "complete"
            subprocess.run([sys.executable,"scripts/analyze.py",bench],check=True,env=offline)
        code = 0
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as exc:
        status.update(status="incomplete",reason=str(exc))
    finally:
        (run / "status.json").write_text(json.dumps(status,indent=2)+"\n")
        print(run, status["status"], status.get("reason",""))
    return code


if __name__ == "__main__":
    sys.exit(main())
