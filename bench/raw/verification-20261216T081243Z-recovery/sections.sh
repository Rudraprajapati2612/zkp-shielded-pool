set -euo pipefail
N=$(dirname "$0")
R=bench/raw/verification-20261216T075617Z-O2
C=$(cat "$R/circuit")
P=$(cat "$R/proving")
B=artifacts/build/${C##*/}
A=artifacts/build/${P##*/}
export TMPDIR="$PWD/.cache/verification" PYTHONDONTWRITEBYTECODE=1 PATH="$HOME/.nvm/versions/node/v22.22.2/bin:$PWD/.tools/bin:$PATH" npm_config_cache="$PWD/.cache/npm"
exec >"$N/sections.log" 2>&1
trap 'echo $? > "$N/sections.exit"' EXIT
tmux display-message -p '#S'
while ! test -s "$N/pipeline.exit"; do sleep 5; done
grep -qx 0 "$N/pipeline.exit"
test -s "$N/report-2.md"
npm install --prefix .tools/verification-lint --no-audit --no-fund --fetch-retries=1 solhint@6.2.5 > "$N/lint-install.log" 2>&1
.tools/verification-lint/node_modules/.bin/solhint --version
.tools/verification-lint/node_modules/.bin/solhint 'contracts/**/*.sol' > "$N/lint.log" 2>&1
python3 "$N/sections.py" "$N" 3
for depth in 8 12 16 20; do
 D="artifacts/build/$(basename "$N")-cases/$depth"
 mkdir -p "$D"
 cp -r "$B/$depth/main.r1cs" "$B/$depth/main_js" "$D/"
 node --experimental-strip-types test/transact.mjs "$D" "$depth" > "$N/cases-$depth.log" 2>&1
 if test "$depth" = 8; then node --experimental-strip-types test/verification/zero.mjs "$D" > "$N/zero.log" 2>&1; fi
done
python3 "$N/sections.py" "$N" 4
python3 "$N/sections.py" "$N" 5
cat "$N/terminal.txt"
