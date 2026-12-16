# Verification recovery • --O2

Original checkout zkp-shielded-pool is on main at a6def43 with 230 staged paths. Worktree zkp-shielded-verification is on verification at b93b589. Only the three recovered raw directories were untracked. [Previous report](VERIFICATION_REPORT_O0.md) covers the earlier build.

## Recovery audit

- [Circuit logs](../bench/raw/circuit-2026-12-16T07-56-51.814398+00-00) and matching R1CS, WASM, wrapper and symbol hashes at 8, 12, 16, 20. Existing suite recorded 22 successes per depth. This is the prior run of scripts/circuit_stage.py with --O2 selected in memory. The checked-in default remains --O0.
- [Partial proof logs](../bench/raw/proving-2026-12-16T07-57-22.844105+00-00) show depth-8 Groth16 transfer and withdrawal plus PLONK transfer verified with all seven public-vector checks. The depth-8 PLONK withdrawal log was empty, with no associated exit record or proof. No diagnosis of the interruption is possible from it.
- [Partial comparison](../bench/raw/verification-20261216T075617Z-O2/public/) has seven --O1 public files. No comparison.txt, baseline.log, new manifest or --O2 integration status existed. Despite zero exit markers, all those outcomes were UNVERIFIED. The three markers did not establish completion.
- test/proof-signals.mjs already checked seven individual changes at proving. Integration had no IC check or binding step. No additional --O2 analysis, expanded witness matrix or mutation runs were found.
- Socket inspection first returned "Operation not permitted" and then "no server running on /home/rudra2612/ZKP-Paper/zkp-shielded-verification/.cache/verification/tmux.sock". See [inspection](../bench/raw/verification-20261216T081243Z-recovery/inspection.log) and [recovery output](../bench/raw/verification-20261216T081243Z-recovery/recovery.log).

```text
$ cat bench/raw/circuit-2026-12-16T07-56-51.814398+00-00/status.json
{"status":"passed"}
$ grep -c '"result":"pass"' bench/raw/circuit-2026-12-16T07-56-51.814398+00-00/tests-*.log
bench/raw/circuit-2026-12-16T07-56-51.814398+00-00/tests-12.log:22
bench/raw/circuit-2026-12-16T07-56-51.814398+00-00/tests-16.log:22
bench/raw/circuit-2026-12-16T07-56-51.814398+00-00/tests-20.log:22
bench/raw/circuit-2026-12-16T07-56-51.814398+00-00/tests-8.log:22
```
