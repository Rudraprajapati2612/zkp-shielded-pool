"""Stage 6 controller. A run owns an immutable raw directory, including failures."""
import hashlib
import json
import os
import platform
import shutil
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import cairo
from environment import ROOT, metadata
from proving_stage import DEPTHS, digest, read, save

env = metadata()
run_id = "benchmark-" + env["UTC"].replace(":", "-")
raw = Path("bench/raw") / run_id
build = Path("artifacts/build") / run_id
raw.mkdir()
build.mkdir(parents=True)
samples = (raw / "samples.jsonl").resolve()
commands = raw / "commands.jsonl"
manifest_path = Path("artifacts/MANIFEST.json")
failed = []
warmups, trials = 3, 30


def append(file, data):
    with file.open("a") as output:
        print(json.dumps(data), file=output)


def machine_state():
    def fields(pattern):
        values = {}
        for p in Path("/sys").glob(pattern):
            try:
                values[str(p)] = p.read_text().strip()
            except OSError:
                values[str(p)] = "unavailable"
        return values
    return {"load_1_5_15_min": os.getloadavg(),
            "governors": fields("devices/system/cpu/cpu*/cpufreq/scaling_governor"),
            "thermal_millidegrees_C": fields("class/thermal/thermal_zone*/temp")}


def command(args, *, stdin=None, stdout=None, cwd=ROOT, context=None):
    args = list(map(str,args))
    tick = time.monotonic_ns()
    with (raw / "process.log").open("a") as log:
        result = subprocess.run(args, stdin=stdin, stdout=stdout or log, stderr=log, cwd=cwd)
    ms = (time.monotonic_ns()-tick)/1e6
    append(commands, {"utc_end":datetime.now(timezone.utc).isoformat(), "argv":args,
                      "cwd":str(cwd), "stdin":getattr(stdin,"name",None), "stdout":getattr(stdout,"name",str(raw/"process.log")),
                      "exit":result.returncode, "process_wall_ms":ms, "sample":context})
    result.check_returncode()
    return ms


def compile_sol(name, sources):
    compiler = shutil.which("solc",path=f"{ROOT}/.tools/bin:{os.environ['PATH']}")
    if not compiler or "0.8.28+commit.7893614a" not in env["solc"]:
        raise ValueError("pinned native solc missing")
    with (build / (name+".json")).open("x") as output:
        command([compiler,"--optimize","--optimize-runs","200","--evm-version","cancun",
                 "--combined-json","abi,bin",*sources],stdout=output)


def chain(backend, depth):
    cwd = ROOT if Path("node_modules/hardhat").is_dir() else ROOT/".cache/partial"
    with Path("scripts/bench/chain.mjs").open() as src:
        command(["node","--input-type=module","-",build.resolve(),samples,backend,depth,manifest_path.resolve()],
                stdin=src,cwd=cwd)


def attempt(label, action):
    try:
        return action()
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as exc:
        failure = {"task":label,"reason":str(exc)}
        failed.append(failure)
        append(raw / "failures.jsonl",failure)
        return None


def client(backend, depth, op, stage, mode):
    ranges = [(0,warmups+trials)] if mode=="warm" else [(i,i+1) for i in range(warmups+trials)]
    for first,end in ranges:
        ctx = dict(backend=backend,depth=depth,operation=op,stage=stage,mode=mode)
        ms = command(["node","scripts/bench/client.mjs",manifest_path,backend,depth,op,stage,mode,
                      first,end,samples],context={**ctx,"first":first,"end":end})
        if mode=="cold":
            append(samples,{**ctx,"iteration":first,"warmup":first<warmups,"metrics":{"launch_to_exit_ms":ms}})


def setup_metrics(manifest):
    directory = Path("bench/raw") / manifest["run"]
    for p in sorted(directory.glob("*.json")):
        rec = read(p)
        if not isinstance(rec,dict) or "wall_ns" not in rec or rec.get("returncode") != 0:
            continue
        tokens = p.stem.split("-")
        if tokens[0].isdigit() and tokens[1] in ("groth16","plonk"):
            phase = "-".join(tokens[2:])
            if phase not in ("setup","contribute","check-key","export-vkey","export-verifier"):
                continue
            depth, backend = int(tokens[0]), tokens[1]
        elif tokens[0] in ("download","tau"):
            phase,depth,backend=p.stem,None,"shared"
        else:
            continue
        append(samples,{"backend":backend,"depth":depth,"operation":phase,"mode":"one-time","stage":"setup",
                        "metrics":{"wall_ms":rec["wall_ns"]/1e6},"source":str(p)})


def backends():
    if not manifest_path.is_file():
        raise ValueError("Missing artifacts/MANIFEST.json from a successful Stage 3 run")
    manifest=read(manifest_path)
    save(raw/"proving-manifest.json",manifest)
    setup_metrics(manifest)
    command(["node","scripts/poseidon-contracts.mjs",build])
    for idx,d in enumerate(DEPTHS):
        record=manifest["depths"][str(d)]
        inputs=[record["wasm"],record["r1cs"]]
        for mode in ("transfer","withdrawal"):
            inputs.extend(record["inputs"][mode].values())
        for item in inputs:
            if digest(Path(item["path"])) != item["sha256"]:
                raise ValueError("Input digest mismatch: "+item["path"])
        order=("groth16","plonk") if idx%2==0 else ("plonk","groth16")
        for backend in order:
            keys=record["backends"][backend]
            files=[keys["zkey"],keys["vkey"],keys["verifier"]]
            for op in ("transfer","withdrawal"):
                files.extend(keys[op].values())
            for item in files:
                if digest(Path(item["path"])) != item["sha256"]:
                    raise ValueError("Backend artifact digest mismatch: "+item["path"])
            append(samples,{"backend":backend,"depth":d,"operation":"key","stage":"artifact","mode":"one-time",
                            "metrics":{"proving_key_bytes":Path(keys["zkey"]["path"]).stat().st_size}})
            compile_sol(f"{backend}-{d}",[keys["verifier"]["path"]])
            attempt(f"chain/{backend}/{d}",lambda:chain(backend,d))
        for op in ("transfer","withdrawal"):
            for mode in ("cold","warm"):
                for stage in ("witness","prove","verify"):
                    for backend in order:
                        attempt(f"{backend}/{d}/{op}/{mode}/{stage}",lambda:client(backend,d,op,stage,mode))
            append(raw/"machine.jsonl",{"depth":d,"operation":op,**machine_state()})


def check_pairs():
    rows=[json.loads(line) for line in samples.read_text().splitlines()]
    # A successful process is insufficient if any planned iteration is missing,
    # duplicated, or assigned to the wrong process mode.
    from collections import defaultdict
    iterations = defaultdict(list)
    for r in rows:
        metric = r["stage"]+"_ms"
        if "iteration" in r and metric in r["metrics"]:
            if r["warmup"] != (r["iteration"] < warmups):
                raise ValueError("Unexpected warm-up flag")
            iterations[r["backend"],r["depth"],r["operation"],r["stage"],r["mode"]].append(r["iteration"])
    for d in DEPTHS:
        for backend in ("groth16","plonk"):
            for op in ("transfer","withdrawal"):
                for stage in ("witness","prove","verify"):
                    for mode in ("cold","warm"):
                        group = (backend,d,op,stage,mode)
                        if sorted(iterations[group]) != list(range(warmups+trials)):
                            raise ValueError(f"Missing or duplicate client iterations for {group}")
        for op in ("deposit","transfer","withdrawal"):
            selected=[r for r in rows if r["depth"]==d and r["mode"]=="chain" and r["operation"]==op]
            if len(selected)!=2 or {r["backend"] for r in selected}!={"groth16","plonk"}:
                raise ValueError(f"Missing matched receipts for {op}/{d}")
            states=[dict(r["prestate"]) for r in selected]
            for state in states:
                state.pop("proofHash",None)
            if states[0]!=states[1]:
                raise ValueError(f"Different backend prestates for {op}/{d}")


save(raw/"environment.json",{**env,"pycairo":cairo.version,"libcairo":cairo.cairo_version_string(),
     "python":platform.python_version(),"hardfork":"cancun","optimizer_runs":200,
     "command":"make bench","warmups":warmups,"measured":trials,"depths":list(DEPTHS),
     "source_sha256":{str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in [
         Path(__file__),*sorted(Path("scripts/bench").glob("*.mjs")),*sorted(Path("contracts").glob("*.sol"))]}})
append(raw/"machine.jsonl",{"point":"begin",**machine_state()})
attempt("compile settlement",lambda:compile_sol("pool",sorted(Path("contracts").glob("*.sol"))))
attempt("ERC-20 baseline",lambda:chain("baseline",0))
attempt("backend measurements",backends)
if manifest_path.exists():
    attempt("backend parity",check_pairs)
append(raw/"machine.jsonl",{"point":"end",**machine_state()})
save(raw/"status.json",{"status":"incomplete" if failed else "passed","failures":failed})
print(raw,failed,flush=True)
subprocess.run([sys.executable,"scripts/analyze.py",raw],check=True)
sys.exit(bool(failed))
