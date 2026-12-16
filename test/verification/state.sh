set -eo pipefail
{ sed '/^async function run()/,$d' test/integration.mjs; cat test/verification/state.mjs; } | node --input-type=module - "$PWD" "$1" "$2"
