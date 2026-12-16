set -euo pipefail
N=$(dirname "$0")
R=bench/raw/verification-20261216T075617Z-O2
C=$(cat "$R/circuit")
P=$(cat "$R/proving")
B=artifacts/build/${C##*/}
A=artifacts/build/${P##*/}
export TMPDIR="$PWD/.cache/verification" PYTHONDONTWRITEBYTECODE=1 PATH="$HOME/.nvm/versions/node/v22.22.2/bin:$PWD/.tools/bin:$PATH" npm_config_cache="$PWD/.cache/npm"
exec >"$N/vectors.log" 2>&1
trap 'echo $? > "$N/vectors.exit"' EXIT
tmux display-message -p '#S'
python3 -u "$N/vectors.py" build "$R" "$N"
while ! test -s artifacts/MANIFEST.json; do
 if test -e "$N/recovery.exit"; then tail -10 "$N/recovery.log"; exit 1; fi
 sleep 5
done
python3 -u "$N/vectors.py" check "$R" "$N" | tee "$N/comparison.txt"
