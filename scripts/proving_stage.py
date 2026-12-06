"""Build paired snarkjs keys/proofs from one checked build; retain evidence per run."""
import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

from environment import ROOT, metadata

DEPTHS = (8, 12, 16, 20)
SNARK = Path("node_modules/.bin/snarkjs")
# BLAKE2b-512 checksums from the prepared ptau table in the pinned snarkjs README.
PUBLIC = {
    16: "6a6277a2f74e1073601b4f9fed6e1e55226917efb0f0db8a07d98ab01df1ccf43eb0e8c3159432acd4960e2f29fe84a4198501fa54c8dad9e43297453efec125",
    17: "6247a3433948b35fbfae414fa5a9355bfb45f56efa7ab4929e669264a0258976741dfbe3288bfb49828e5df02c2e633df38d2245e30162ae7e3bcca5b8b49345",
    18: "7e6a9c2e5f05179ddfc923f38f917c9e6831d16922a902b0b4758b8e79c2ab8a81bb5f29952e16ee6c5067ed044d7857b5de120a90704c1d3b637fd94b95b13e",
    19: "bca9d8b04242f175189872c42ceaa21e2951e0f0f272a0cc54fc37193ff6648600eaf1c555c70cdedfaf9fb74927de7aa1d33dc1e2a7f1a50619484989da0887",
}


def read(path):
    return json.loads(path.read_text())


def save(path, value):
    with path.open("x") as stream:
        json.dump(value, stream, indent=2)
        stream.write("\n")


def digest(path, algorithm="sha256"):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, algorithm).hexdigest()


def artifact(path):
    return {"path": str(path), "sha256": digest(path), "bytes": path.stat().st_size}


def select_build(requested):
    candidates = sorted(Path("bench/raw").glob("circuit-*/status.json"), reverse=True)
    for status in candidates:
        name = status.parent.name
        if (requested is None or name == requested) and read(status)["status"] == "passed":
            return status.parent, Path("artifacts/build") / name
    raise ValueError("No matching passed Stage 2 run. Run make circuit-test with the pinned tools.")


def shared_power(raw_build, build):
    bound = 0
    for depth in DEPTHS:
        directory = build / str(depth)
        hashes = read(raw_build / f"build-{depth}.json")["sha256"]
        for file in (directory / "main.r1cs", directory / "main_js/main.wasm"):
            if digest(file) != hashes[file.name]:
                raise ValueError(f"Stage 2 digest mismatch for {file}")
        # Each additional coefficient in an R1CS linear combination can require
        # an auxiliary addition gate in PLONK. Budget a gate per term plus one
        # per row, the public inputs and margin for the backend's blinding rows.
        data = read(directory / "constraints.json")
        rows = data["constraints"]
        gate_bound = 16 + sum(1 + sum(len(lc) for lc in row) for row in rows)
        bound = max(bound, gate_bound)
    return max(min(PUBLIC), (bound - 1).bit_length())


class Run:
    def __init__(self):
        self.env = metadata()
        name = "proving-" + self.env["UTC"].replace(":", "-")
        self.raw = Path("bench/raw") / name
        self.out = Path("artifacts/build") / name
        self.raw.mkdir()
        self.out.mkdir(parents=True)
        save(self.raw / "environment.json", self.env)

    def command(self, name, *args):
        argv = list(map(str, args))
        start = time.monotonic_ns()
        with (self.raw / (name + ".log")).open("x") as output:
            result = subprocess.run(argv, stdin=subprocess.DEVNULL, stdout=output,
                                    stderr=subprocess.STDOUT)
        save(self.raw / (name + ".json"), {"argv": argv, "returncode": result.returncode,
             "wall_ns": time.monotonic_ns() - start})
        result.check_returncode()


def transcript(run, power, local):
    final = run.out / "shared.ptau"
    source = "local development ceremony"
    if not local and power in PUBLIC:
        url = f"https://storage.googleapis.com/zkevm/ptau/powersOfTau28_hez_final_{power:02}.ptau"
        candidate = run.out / "download.ptau"
        try:
            run.command("download", "curl", "--fail", "--location", "--connect-timeout", "10",
                        "--retry", "1", "--output", candidate, url)
        except subprocess.CalledProcessError as error:
            # Only unreachability permits fallback. Local I/O and other errors propagate.
            if error.returncode not in (5, 6, 7, 18, 22, 28, 56):
                raise
        else:
            if digest(candidate, "blake2b") != PUBLIC[power]:
                raise ValueError("Downloaded transcript checksum differs from the pinned public digest")
            candidate.rename(final)
            source = url
    if not final.exists():
        initial = run.out / "dev-initial.ptau"
        contributed = run.out / "dev-contributed.ptau"
        run.command("tau-new", SNARK, "powersoftau", "new", "bn128", power, initial)
        run.command("tau-contribute", SNARK, "powersoftau", "contribute", initial, contributed,
                    "--name=DEV-ONLY", "-e=public-synthetic-benchmark")
        run.command("tau-prepare", SNARK, "powersoftau", "prepare", "phase2", contributed, final)
    run.command("tau-verify", SNARK, "powersoftau", "verify", final)
    return final, {"source": source, "power": power, **artifact(final)}


def prove_depth(run, depth, build, tau):
    circuit = build / str(depth)
    r1cs, wasm = circuit / "main.r1cs", circuit / "main_js/main.wasm"
    directory = run.out / str(depth)
    directory.mkdir()
    entry = {"r1cs": artifact(r1cs), "wasm": artifact(wasm), "inputs": {}, "backends": {}}
    for mode in ("transfer", "withdrawal"):
        fixture = circuit / (mode + ".json")
        witness = directory / (mode + ".wtns")
        run.command(f"{depth}-{mode}-witness", SNARK, "wtns", "calculate", wasm, fixture, witness)
        run.command(f"{depth}-{mode}-check", SNARK, "wtns", "check", r1cs, witness)
        entry["inputs"][mode] = {"fixture": artifact(fixture), "witness": artifact(witness)}
    for backend in ("groth16", "plonk"):
        out = directory / backend
        out.mkdir()
        prefix = f"{depth}-{backend}-"
        key, vk, verifier = out / "final.zkey", out / "vkey.json", out / "Verifier.sol"
        if backend == "groth16":
            initial = out / "initial.zkey"
            run.command(prefix + "setup", SNARK, backend, "setup", r1cs, tau, initial)
            run.command(prefix + "contribute", SNARK, "zkey", "contribute", initial, key,
                        "--name=DEV-ONLY", "-e=public-synthetic-benchmark")
            run.command(prefix + "check-key", SNARK, "zkey", "verify", r1cs, tau, key)
        else:
            run.command(prefix + "setup", SNARK, backend, "setup", r1cs, tau, key)
        run.command(prefix + "export-vkey", SNARK, "zkey", "export", "verificationkey", key, vk)
        run.command(prefix + "export-verifier", SNARK, "zkey", "export", "solidityverifier", key, verifier)
        record = {"zkey": artifact(key), "vkey": artifact(vk), "verifier": artifact(verifier)}
        for mode in entry["inputs"]:
            proof, signals = out / (mode + "-proof.json"), out / (mode + "-public.json")
            run.command(prefix + mode + "-prove", SNARK, backend, "prove", key,
                        directory / (mode + ".wtns"), proof, signals)
            run.command(prefix + mode + "-verify", "node", "test/proof-signals.mjs", backend,
                        circuit / (mode + ".json"), signals, vk, proof)
            record[mode] = {"proof": artifact(proof), "public": artifact(signals)}
        entry["backends"][backend] = record
    return entry


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build-run", help="Stage 2 run ID (default: latest passed)")
    parser.add_argument("--local-ptau", action="store_true", help="use a local DEV-ONLY transcript")
    options = parser.parse_args()
    run = Run()
    try:
        installed = shutil.which("rapidsnark") or shutil.which("prover")
        save(run.raw / "optional-prover.json", {"rapidsnark": "skipped; snarkjs comparison only",
                                               "candidate_executable": installed})
        raw_build, build = select_build(options.build_run)
        if not SNARK.is_file() or read(Path("node_modules/snarkjs/package.json"))["version"] != "0.7.5":
            raise ValueError("Pinned snarkjs 0.7.5 is required")
        power = shared_power(raw_build, build)
        tau, provenance = transcript(run, power, options.local_ptau)
        manifest = {"run": run.raw.name, "circuit_run": raw_build.name,
                    "circuit_environment": read(raw_build / "environment.json"),
                    "environment": run.env, "ptau": provenance, "depths": {},
                    "usage": "DEV-ONLY; local Groth16 phase two"}
        for depth in DEPTHS:
            record = prove_depth(run, depth, build, tau)
            manifest["depths"][str(depth)] = record
            save(run.raw / f"artifacts-{depth}.json", record)
        save(run.raw / "MANIFEST.json", manifest)
        # A concurrent reader sees only a complete manifest. Historical copies live in raw/.
        pending = Path("artifacts") / (run.raw.name + ".tmp")
        shutil.copyfile(run.raw / "MANIFEST.json", pending)
        os.replace(pending, "artifacts/MANIFEST.json")
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as exc:
        save(run.raw / "status.json", {"status": "failed", "reason": str(exc)})
        sys.exit(f"{run.raw}: {exc}")
    save(run.raw / "status.json", {"status": "passed"})
    print(run.raw)


if __name__ == "__main__":
    main()
