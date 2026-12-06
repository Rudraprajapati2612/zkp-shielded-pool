"""Compile the settlement contracts and check available generated dependencies."""
import hashlib
import json
import os
from pathlib import Path
import shlex
import shutil
import subprocess
import sys

from environment import ROOT, metadata

env = metadata()
name = "contracts-" + env["UTC"].replace(":", "-")
raw = Path("bench/raw") / name
out = Path("artifacts/build") / name
raw.mkdir()
out.mkdir(parents=True)
report = {"environment": env, "checks": {}}
checks = report["checks"]
solc = shutil.which("solc", path=f"{ROOT}/.tools/bin:{os.environ['PATH']}")
settings = ["--optimize", "--optimize-runs", "200", "--evm-version", "cancun",
            "--combined-json", "abi,bin,hashes"]


def run(label, args, output=None, **kwargs):
    with (raw / (label + ".log")).open("x") as log:
        print(shlex.join(map(str, args)), file=log, flush=True)
        subprocess.run(args, stdout=output or log, stderr=log, check=True, **kwargs)


def compile_files(label, paths):
    path = out / (label + ".json")
    with path.open("x") as stream:
        run(label, [solc, *settings, *paths], stream)
    return json.loads(path.read_text())["contracts"]


def check_generated(compiled):
    manifest = Path("artifacts/MANIFEST.json")
    if not manifest.exists():
        return "blocked: no Stage 3 verifier manifest"
    records = json.loads(manifest.read_text())["depths"]
    for depth in (8, 12, 16, 20):
        for backend, interface in (("groth16", "IGroth16Verifier"), ("plonk", "IPlonkVerifier")):
            artifact = records[str(depth)]["backends"][backend]["verifier"]
            source = Path(artifact["path"])
            if hashlib.sha256(source.read_bytes()).hexdigest() != artifact["sha256"]:
                raise ValueError(f"Verifier source hash mismatch: {source}")
            generated = compile_files(f"{backend}-{depth}", [source])
            expected = compiled["contracts/VerifierAdapters.sol:" + interface]["hashes"]
            if not any(v["bin"] and expected.items() <= v["hashes"].items() for v in generated.values()):
                raise ValueError(f"Generated verifier ABI differs from {interface}: {source}")
    return "passed"


try:
    if not solc or "0.8.28+commit.7893614a" not in env["solc"]:
        raise ValueError("Pinned solc 0.8.28 required")
    sources = sorted(Path("contracts").glob("*.sol"))
    report["source_sha256"] = {str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in sources}
    compiled = compile_files("settlement", sources)
    checks["solidity"] = "passed"
    for tool, args in (("solhint", ["--config", ".solhint.json", "contracts/*.sol"]),
                       ("slither", ["contracts/ShieldedPool.sol", "--solc", solc])):
        executable = shutil.which(tool, path=f"{ROOT}/node_modules/.bin:{os.environ['PATH']}")
        if not executable:
            checks[tool] = "unavailable"
            continue
        run(tool + "-version", [executable, "--version"])
        try:
            run(tool, [executable, *args])
            checks[tool] = "completed; see log for findings"
        except subprocess.CalledProcessError as exc:
            checks[tool] = f"exited {exc.returncode}; see log for findings or execution errors"

    if Path("node_modules/circomlibjs/package.json").exists():
        run("poseidon", ["node", "scripts/poseidon-contracts.mjs", out])
        checks["poseidon"] = "generated"
    else:
        checks["poseidon"] = "blocked: missing circomlibjs"
    checks["verifier_abi"] = check_generated(compiled)
    # Resolve ESM imports using whichever installation is available, without
    # modifying the project's dependency tree. No private keys leave the simulator.
    cwd = ROOT if Path("node_modules/hardhat").is_dir() else ROOT / ".cache/partial"
    with Path("test/contracts-smoke.mjs").open() as source:
        run("erc20-smoke", ["node", "--input-type=module", "-", (out / "settlement.json").resolve()],
            stdin=source, cwd=cwd)
    checks["erc20_smoke"] = "passed"
except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as exc:
    checks["error"] = str(exc)
finally:
    report["status"] = "passed" if (checks.get("erc20_smoke") == "passed" and
        checks.get("poseidon") == "generated" and checks.get("verifier_abi") == "passed") else "incomplete"
    (raw / "status.json").write_text(json.dumps(report, indent=2) + "\n")
    print(raw, checks)
sys.exit(0 if report["status"] == "passed" else 1)
