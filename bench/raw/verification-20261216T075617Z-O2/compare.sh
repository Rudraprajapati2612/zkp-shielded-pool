set -euo pipefail
R=$(dirname "$0")
export TMPDIR="$PWD/.cache/verification" PYTHONDONTWRITEBYTECODE=1 PATH="$HOME/.nvm/versions/node/v22.22.2/bin:$PWD/.tools/bin:$PATH" npm_config_cache="$PWD/.cache/npm"
exec >"$R/compare.log" 2>&1
trap 'echo $? > "$R/compare.exit"' EXIT
tmux display-message -p '#S'
python3 -u "$R/compare.py" build
while ! test -f "$R/step1.exit"; do sleep 5; done
test "$(cat "$R/step1.exit")" = 0
python3 -u "$R/compare.py" check | tee "$R/comparison.txt"
