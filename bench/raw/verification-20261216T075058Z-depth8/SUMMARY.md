Depth 8, Circom 2.2.2, snarkjs 0.7.5. Square rows are zero-based in recipient, poolContext order. Each verifier column shows original, recipient + 1, poolContext + 1. The proof file stays fixed.

|Flag|Constraints|Wires|Public|Square rows|IC length|Infinity indices|Groth16|PLONK|
|---|---:|---:|---:|---|---:|---|---|---|
|--O0|11837|11850|7|46, 47|8|none|ACCEPT / REJECT / REJECT|ACCEPT / REJECT / REJECT|
|--O1|7927|7941|7|0, 1|8|none|ACCEPT / REJECT / REJECT|ACCEPT / REJECT / REJECT|
|--O2|3736|3750|7|0, 1|8|none|ACCEPT / REJECT / REJECT|ACCEPT / REJECT / REJECT|

Circom --help identifies --O1 as the default. See help.log and run.log for compiler output, commands and exit codes. Fixture seed is binding-depth8-v1. The power-17 transcript is development-only.
