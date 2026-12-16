set -euo pipefail
export R=$(dirname "$0") W="$PWD/.cache/verification/mutation-ff86da4"
export PATH="$HOME/.nvm/versions/node/v22.22.2/bin:$PWD/.tools/bin:$PATH" TMPDIR="$W" PYTHONDONTWRITEBYTECODE=1
exec >"$R/continued.log" 2>&1
trap 'echo $? > "$R/continued.exit"' EXIT
tmux display-message -p '#S'
export PYTHONPATH="$PWD/$R"
python3 -u "$R/check-history.py"
python3 -u "$W/continue.py"
