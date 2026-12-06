"""Summarize one raw run without pooling runs, process modes or failures."""
import argparse
import csv
import json
import math
import statistics
from collections import defaultdict
from pathlib import Path

import cairo


def quantile(values, p):
    # Linear interpolation between adjacent ordered observations (type 7).
    pos=(len(values)-1)*p
    lo=math.floor(pos)
    return values[lo]+(values[math.ceil(pos)]-values[lo])*(pos-lo)


def summarize(rows):
    groups=defaultdict(list)
    for row in rows:
        if row.get("warmup") or row.get("status","passed")!="passed":
            continue
        for metric,value in row["metrics"].items():
            if not math.isfinite(value):
                raise ValueError(f"Nonfinite {metric}")
            group=(metric,row["backend"],row.get("depth") or "",row["operation"],row["stage"],row["mode"])
            groups[group].append(value)
    records=[]
    for key,values in sorted(groups.items(),key=lambda pair:tuple(map(str,pair[0]))):
        values.sort()
        q1,q3=quantile(values,.25),quantile(values,.75)
        records.append(dict(zip(("metric","backend","depth","operation","stage","mode"),key),
                            n=len(values),median=statistics.median(values),q1=q1,q3=q3,
                            iqr=q3-q1,min=values[0],max=values[-1]))
    return records


def fig(records,path):
    # One metric per page. Labels stay readable at a single-column width.
    groups=defaultdict(list)
    for row in records:
        groups[row["metric"]].append(row)
    surface=cairo.PDFSurface(str(path),252,260)
    ctx=cairo.Context(surface)
    ctx.select_font_face("DejaVu Sans")
    def label(x,y,size,value):
        ctx.set_source_rgb(.1,.12,.15)
        ctx.set_font_size(size)
        ctx.move_to(x,y)
        ctx.show_text(value)
    for metric,series in groups.items():
        xmax=max((r["q3"] for r in series),default=1) or 1
        for offset in range(0,len(series),8):
            label(10,16,10,metric.replace("_"," "))
            label(10,31,7,"Median (dot) and interquartile range (line)")
            for i,r in enumerate(series[offset:offset+8]):
                y=48+i*25
                title=" / ".join(str(r[k]) for k in ("backend","depth","operation","stage","mode") if r[k]!="")
                label(10,y,6.8,title)
                def x(v): return 12+185*v/xmax
                ctx.set_source_rgb(.12,.37,.5)
                ctx.set_line_width(2)
                ctx.move_to(x(r["q1"]),y+7)
                ctx.line_to(x(r["q3"]),y+7)
                ctx.stroke()
                ctx.arc(x(r["median"]),y+7,2,0,2*math.pi)
                ctx.fill()
                label(203,y+9,7,f'{r["median"]:.5g}')
            label(10,252,6.8,f"Scale: 0 to {xmax:.5g}")
            ctx.show_page()
    surface.finish()


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run",nargs="?",type=Path)
    args=parser.parse_args()
    root=Path(__file__).resolve().parents[1]
    runs=root/"bench/raw"
    candidates=sorted(runs.glob("benchmark-*/status.json"))
    run=args.run.resolve() if args.run else candidates[-1].parent if candidates else None
    if run is None or run.parent != runs or not run.name.startswith("benchmark-"):
        parser.error("select a benchmark directory in bench/raw")
    env=json.loads((run/"environment.json").read_text())
    status=json.loads((run/"status.json").read_text())
    samplefile=run/"samples.jsonl"
    rows=[json.loads(s) for s in samplefile.read_text().splitlines()] if samplefile.exists() else []
    result=summarize(rows)
    output=root/"bench/analysis"/run.name
    output.mkdir(parents=True,exist_ok=True)
    rel=run.relative_to(root)
    lines=["# Benchmark results","",f"Run [{run.name}]({rel}/status.json) · **{status['status']}**.",
           "",f"Recorded {env['UTC']} at commit `{env['Git revision at observation']}`.",
           "",f"{env['CPU']} · {env['OS']} {env['OS version']} · kernel {env['Kernel']} · RAM {env['RAM (kernel MemTotal)']}.",
           "",f"Node {env['node']}, {env['solc']}, EVM {env['hardfork']}, optimizer runs {env['optimizer_runs']}.",
           "",f"Invocation `{env['command']}`. [Exact subprocess commands]({rel}/commands.jsonl) · "
           f"[versions]({rel}/environment.json) · [host conditions]({rel}/machine.jsonl)."]
    if status["failures"]:
        lines+=["","## Incomplete measurements",""]+[
            f"- {f['task']} — {f['reason']}" for f in status["failures"]]
    if result:
        table=output/"summary.csv"
        with table.open("w",newline="") as stream:
            writer=csv.DictWriter(stream,fieldnames=list(result[0]))
            writer.writeheader()
            writer.writerows(result)
        pdf=output/"measurements.pdf"
        fig(result,pdf)
        lines+=["","## Measurements","",
                f"[Full table]({table.relative_to(root)}) · [Single-column PDF]({pdf.relative_to(root)}) · "
                f"[Raw observations and receipts]({rel}/samples.jsonl).",
                "","| Metric | Backend | D | Operation | Stage | Mode | n | Median | IQR | Min | Max |",
                "|---|---|---:|---|---|---|---:|---:|---:|---:|---:|"]
        for r in result:
            lines.append("| "+" | ".join(str(r[k]) if k!="depth" or r[k] else "—" for k in
                ("metric","backend","depth","operation","stage","mode","n","median","iqr","min","max"))+" |")
    receipts=[r for r in rows if "trace" in r]
    if receipts:
        lines+=["","## Receipt gas accounting","","| Endpoint | Backend | D | Intrinsic | Execution net | Receipt total |",
                "|---|---|---:|---:|---:|---:|"]
        for row in receipts:
            t=row["trace"]
            lines.append(f"| {row['operation']} | {row['backend']} | {row['depth'] or '—'} | {t['intrinsic']} | {t['execution_net']} | {row['metrics']['gas_used']} |")
        lines.append("\nOpcode allocations and any unavailable trace details are in the raw receipt records.")
    lines+=["","## Claims supported / not supported by this data",""]
    baseline=[r for r in rows if r["operation"]=="erc20_transfer" and r["stage"]=="receipt"]
    if baseline:
        row=baseline[0]
        lines.append(f"The ERC-20 transfer used **{row['metrics']['gas_used']:,} gas** with the recorded calldata "
                     "and token balances. A single receipt establishes the cost for that prestate.")
    if status["status"]=="passed":
        lines.append("The matched observations support comparisons for the recorded circuits, fixtures, host and EVM configuration.")
    else:
        lines.append("The incomplete run cannot establish a matched Groth16 versus PLONK comparison or depth sensitivity.")
    lines+=["","These measurements cannot establish production setup security or public-network fee distributions.",""]
    sepolia = runs/"sepolia.json"
    if sepolia.is_file():
        observation = json.loads(sepolia.read_text())
        if observation["status"] == "passed":
            lines+=["## Sepolia run", "",
                    f"Public testnet observation for local run `{observation['benchmark']}`. "
                    "[Addresses and transaction receipts](bench/raw/sepolia.json).", "",
                    "| Operation | Transaction | Receipt gas |", "|---|---|---:|"]
            for item in observation["transactions"]:
                lines.append(f"| {item['operation']} | `{item['hash']}` | {item['receipt']['gasUsed']} |")
            lines.append("")
    (root/"RESULTS.md").write_text("\n".join(lines))


if __name__=="__main__":
    main()
