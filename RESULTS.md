# Benchmark results

Run [benchmark-2026-12-06T18-54-07.012353+00-00](bench/raw/benchmark-2026-12-06T18-54-07.012353+00-00/status.json) · **incomplete**.

Recorded 2026-12-06T18:54:07.012353+00:00 at commit `60bc8ddce48ae31ceca8cc648e20ae2c347ae06c`.

Intel(R) Core(TM) i5-10210U CPU @ 1.60GHz · Omarchy 4.5.0 · kernel 7.2.15-1-omarchy · RAM 7897180 kB.

Node v22.22.2, Version: 0.8.28+commit.7893614a.Linux.g++, EVM cancun, optimizer runs 200.

Invocation `make bench`. [Exact subprocess commands](bench/raw/benchmark-2026-12-06T18-54-07.012353+00-00/commands.jsonl) · [versions](bench/raw/benchmark-2026-12-06T18-54-07.012353+00-00/environment.json) · [host conditions](bench/raw/benchmark-2026-12-06T18-54-07.012353+00-00/machine.jsonl).

## Incomplete measurements

- backend measurements — Missing artifacts/MANIFEST.json from a successful Stage 3 run

## Measurements

[Full table](bench/analysis/benchmark-2026-12-06T18-54-07.012353+00-00/summary.csv) · [Single-column PDF](bench/analysis/benchmark-2026-12-06T18-54-07.012353+00-00/measurements.pdf) · [Raw observations and receipts](bench/raw/benchmark-2026-12-06T18-54-07.012353+00-00/samples.jsonl).

| Metric | Backend | D | Operation | Stage | Mode | n | Median | IQR | Min | Max |
|---|---|---:|---|---|---|---:|---:|---:|---:|---:|
| calldata_bytes | baseline | — | erc20_transfer | receipt | chain | 1 | 68 | 0.0 | 68 | 68 |
| gas_used | baseline | — | erc20_transfer | receipt | chain | 1 | 51722 | 0.0 | 51722 | 51722 |

## Receipt gas accounting

| Endpoint | Backend | D | Intrinsic | Execution net | Receipt total |
|---|---|---:|---:|---:|---:|
| erc20_transfer | baseline | — | 21572 | 30150 | 51722 |

Opcode allocations and any unavailable trace details are in the raw receipt records.

## Claims supported / not supported by this data

The ERC-20 transfer used **51,722 gas** with the recorded calldata and token balances. A single receipt establishes the cost for that prestate.
The incomplete run cannot establish a matched Groth16 versus PLONK comparison or depth sensitivity.

These measurements cannot establish production setup security or public-network fee distributions.
