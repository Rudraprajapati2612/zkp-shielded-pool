set -euo pipefail
N=$(dirname "$0")
R=bench/raw/verification-20261216T075617Z-O2
C=$(cat "$R/circuit")
P=$(cat "$R/proving")
B=artifacts/build/${C##*/}
A=artifacts/build/${P##*/}
export TMPDIR="$PWD/.cache/verification" PYTHONDONTWRITEBYTECODE=1 PATH="$HOME/.nvm/versions/node/v22.22.2/bin:$PWD/.tools/bin:$PATH" npm_config_cache="$PWD/.cache/npm"
exec >"$N/recovery.log" 2>&1
trap 'echo $? > "$N/recovery.exit"' EXIT
tmux display-message -p '#S'
python3 -u "$N/resume.py" "$N" "$R"
make integration-test | tee "$N/baseline.log"
