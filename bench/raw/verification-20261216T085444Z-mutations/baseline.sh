set -euo pipefail
export R=$(dirname "$0") W="$PWD/.cache/verification/mutation-ff86da4"
export PATH="$HOME/.nvm/versions/node/v22.22.2/bin:$PWD/.tools/bin:$PATH" TMPDIR="$W" PYTHONDONTWRITEBYTECODE=1
exec >"$R/baseline.log" 2>&1
trap 'echo $? > "$R/baseline.exit"' EXIT
tmux display-message -p '#S'
python3 -u "$R/common.py"
