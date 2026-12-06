"""Capture one immutable environment observation and render the report from it."""
import json
import os
import platform
import shutil
import subprocess
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)


def observe(*args):
    result = subprocess.run(args, capture_output=True, text=True, check=False)
    return result.stdout.strip() if result.returncode == 0 else "unavailable"


def metadata():
    cpu = {key.strip(): value.strip() for key, value in
           (line.split(":", 1) for line in observe("lscpu").splitlines() if ":" in line)}
    tools = {}
    for name in ("node", "npm", "rustc", "cargo", "git", "python3", "make", "solc", "circom"):
        path = shutil.which(name, path=f"{ROOT}/.tools/bin:{os.environ['PATH']}")
        tools[name] = observe(path, "--version").splitlines()[-1 if name == "solc" else 0] if path else "missing"
    for name in json.loads(Path("package.json").read_text())["devDependencies"]:
        for base in (Path("."), Path(".cache/partial")):
            manifest = base / "node_modules" / name / "package.json"
            if manifest.exists():
                tools["npm/" + name] = json.loads(manifest.read_text())["version"] + f" ({base})"
                break
        else:
            tools["npm/" + name] = "missing"
    return {
        "UTC": datetime.now(timezone.utc).isoformat(),
        "Git revision at observation": observe("git", "rev-parse", "--verify", "HEAD"),
        "OS": platform.freedesktop_os_release()["PRETTY_NAME"],
        "OS version": platform.freedesktop_os_release()["VERSION_ID"],
        "Kernel": platform.release(), "CPU": cpu["Model name"],
        "Physical cores": int(cpu["Socket(s)"]) * int(cpu["Core(s) per socket"]),
        "Logical CPUs": cpu["CPU(s)"], "Affinity CPUs": len(os.sched_getaffinity(0)),
        "RAM (kernel MemTotal)": Path("/proc/meminfo").read_text().splitlines()[0].split(":")[1].strip(),
        **tools,
    }


if __name__ == "__main__":
    record = metadata()
    raw = Path("bench/raw") / ("env-" + record["UTC"].replace(":", "-") + ".json")
    with raw.open("x") as output:
        json.dump(record, output, indent=2)
        output.write("\n")
    saved = json.loads(raw.read_text())
    rows = [f"| {key} | {value} |" for key, value in saved.items()]
    Path("docs/ENV.md").write_text("\n".join([
        "# Environment", "", f"Generated from [the raw observation](../{raw}).", "",
        "| Observation | Value |", "|---|---|", *rows, "",
    ]))
