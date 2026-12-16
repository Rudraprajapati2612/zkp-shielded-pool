set -euo pipefail
R=$(dirname "$0")
export TMPDIR="$PWD/.cache/verification" PYTHONDONTWRITEBYTECODE=1 PATH="$HOME/.nvm/versions/node/v22.22.2/bin:$PWD/.tools/bin:$PATH" npm_config_cache="$PWD/.cache/npm"
exec >"$R/record1.log" 2>&1
trap 'echo $? > "$R/record1.exit"' EXIT
tmux display-message -p '#S'
while ! test -f "$R/compare.exit"; do
 if test -f "$R/step1.exit" && ! grep -qx 0 "$R/step1.exit"; then tail -25 "$R/step1.log"; exit 1; fi
 sleep 5
done
python3 "$R/record.py"
