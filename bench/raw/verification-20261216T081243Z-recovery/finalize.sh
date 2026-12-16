set -euo pipefail
N=$(dirname "$0")
R=bench/raw/verification-20261216T075617Z-O2
C=$(cat "$R/circuit")
P=$(cat "$R/proving")
B=artifacts/build/${C##*/}
A=artifacts/build/${P##*/}
export TMPDIR="$PWD/.cache/verification" PYTHONDONTWRITEBYTECODE=1 PATH="$HOME/.nvm/versions/node/v22.22.2/bin:$PWD/.tools/bin:$PATH" npm_config_cache="$PWD/.cache/npm"
exec >"$N/finalize.log" 2>&1
trap 'echo $? > "$N/finalize.exit"' EXIT
tmux display-message -p '#S'
python3 "$N/finalize.py" "$N"
git diff --check -- Makefile test/proof-signals.mjs docs/VERIFICATION_REPORT.md
git diff --exit-code main -- scripts contracts circuits
git status --short --branch
