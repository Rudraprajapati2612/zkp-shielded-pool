set -euo pipefail
export R=$(dirname "$0") W="$PWD/.cache/verification/mutation-ff86da4"
export PATH="$HOME/.nvm/versions/node/v22.22.2/bin:$PWD/.tools/bin:$PATH" TMPDIR="$W" PYTHONDONTWRITEBYTECODE=1
exec >"$R/mutations.log" 2>&1
trap 'echo $? > "$R/mutations.exit"' EXIT
tmux display-message -p '#S'
export PYTHONPATH="$PWD/$R"
python3 -c 'import ast,os,pathlib; ast.parse((pathlib.Path(os.environ["W"])/"run.py").read_text())'
git -C "$W/src" read-tree HEAD
git -C "$W/src" ls-files -z -- ':!circuits' ':!contracts' ':!test/contracts' | git -C "$W/src" update-index --skip-worktree -z --stdin
git -C "$W/src" status -sb
node --check test/verification/settlement-order.mjs
D=$(python3 -c 'import json; print(json.load(open("artifacts/MANIFEST.json"))["circuit_run"])')
for check in bits owner; do python3 test/verification/relation_checks.py "artifacts/build/$D/8" "$check"; done
solc --optimize --optimize-runs 200 --evm-version cancun --combined-json abi,bin contracts/*.sol test/contracts/IntegrationFixtures.sol "$PWD/test/verification/PayoutObserver.sol" >"$W/control.json"
while ! test -s "$R/baseline.exit"; do sleep 5; done
grep -qx 0 "$R/baseline.exit"
python3 -u "$W/run.py"
