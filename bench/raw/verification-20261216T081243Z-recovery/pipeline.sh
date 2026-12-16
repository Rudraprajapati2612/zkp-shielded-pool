set -euo pipefail
N=$(dirname "$0")
R=bench/raw/verification-20261216T075617Z-O2
C=$(cat "$R/circuit")
P=$(cat "$R/proving")
B=artifacts/build/${C##*/}
A=artifacts/build/${P##*/}
export TMPDIR="$PWD/.cache/verification" PYTHONDONTWRITEBYTECODE=1 PATH="$HOME/.nvm/versions/node/v22.22.2/bin:$PWD/.tools/bin:$PATH" npm_config_cache="$PWD/.cache/npm"
exec >"$N/pipeline.log" 2>&1
trap 'echo $? > "$N/pipeline.exit"' EXIT
tmux display-message -p '#S'
while ! test -s "$N/recovery.exit" || ! test -s "$N/vectors.exit"; do
 for mode in recovery vectors; do
  if test -s "$N/$mode.exit" && ! grep -qx 0 "$N/$mode.exit"; then tail -20 "$N/$mode.log"; exit 1; fi
 done
 sleep 5
done
grep -qx 0 "$N/recovery.exit"
grep -qx 0 "$N/vectors.exit"
python3 "$N/record.py" "$N" 1
python3 "$N/install-check.py" "$N"
git diff --check -- Makefile test/proof-signals.mjs
make -n integration-test | tee "$N/make-plan.log"
make binding-test | tee "$N/bindings.log"
Z=artifacts/build/$(basename "$(cat "$N/proving")")/8/groth16
node test/proof-signals.mjs groth16 "$B/8/transfer.json" "$Z/transfer-public.json" "$Z/vkey.json" "$Z/transfer-proof.json" | tee "$N/cli.log"
python3 "$N/record.py" "$N" 2
