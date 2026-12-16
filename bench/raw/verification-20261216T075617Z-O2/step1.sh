set -euo pipefail
R=$(dirname "$0")
export TMPDIR="$PWD/.cache/verification" PYTHONDONTWRITEBYTECODE=1 PATH="$HOME/.nvm/versions/node/v22.22.2/bin:$PWD/.tools/bin:$PATH"
exec >"$R/step1.log" 2>&1
trap 'echo $? > "$R/step1.exit"' EXIT
tmux display-message -p '#S'
git rev-parse HEAD
node -v
circom --version
python3 -u "$R/rebuild.py" ../zkp-shielded-pool
make integration-test | tee "$R/baseline.log"
