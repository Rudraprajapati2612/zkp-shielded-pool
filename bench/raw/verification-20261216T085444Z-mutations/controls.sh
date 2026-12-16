set -euo pipefail
export R=$(dirname "$0") W="$PWD/.cache/verification/mutation-ff86da4"
export PATH="$HOME/.nvm/versions/node/v22.22.2/bin:$PWD/.tools/bin:$PATH" TMPDIR="$W" PYTHONDONTWRITEBYTECODE=1
exec >"$R/controls.log" 2>&1
trap 'echo $? > "$R/controls.exit"' EXIT
tmux display-message -p '#S'
bash test/verification/run-regressions.sh
