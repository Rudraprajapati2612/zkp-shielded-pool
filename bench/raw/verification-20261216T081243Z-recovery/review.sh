set -euo pipefail
N=$(dirname "$0")
R=bench/raw/verification-20261216T075617Z-O2
C=$(cat "$R/circuit")
P=$(cat "$R/proving")
B=artifacts/build/${C##*/}
A=artifacts/build/${P##*/}
export TMPDIR="$PWD/.cache/verification" PYTHONDONTWRITEBYTECODE=1 PATH="$HOME/.nvm/versions/node/v22.22.2/bin:$PWD/.tools/bin:$PATH" npm_config_cache="$PWD/.cache/npm"
exec >"$N/review.log" 2>&1
trap 'echo $? > "$N/review.exit"' EXIT
tmux display-message -p '#S'
python3 "$N/review.py" "$N"
git diff --check -- Makefile test/proof-signals.mjs docs/VERIFICATION_REPORT.md
git diff --exit-code main -- scripts contracts circuits
test "$(git branch --show-current)" = verification
NEW=$(cat "$N/proving")
I=$(tail -1 "$N/baseline.log"|cut -d' ' -f1)
git add -- Makefile test/proof-signals.mjs test/verification/bindings.mjs docs/VERIFICATION_REPORT.md docs/VERIFICATION_REPORT_O0.md artifacts/MANIFEST.json "$C" "$P" "$R" "$NEW" "$I" "$N"
git restore --staged -- "$N/review.log"
git commit -q -m 'Require public-signal binding checks and archive recovered O2 verification evidence' 
git log -1 --oneline
