// Use the existing integration helpers on the same local network.
// Only the test body below is new. The original suite is never edited.
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {spawnSync} from 'node:child_process';

const [build, backend, name] = process.argv.slice(2);
const suite = readFileSync('test/integration.mjs', 'utf8');
let source = suite.slice(0, suite.indexOf('async function run()'));
assert.ok(source.includes('async function settle('));
if (name === 'history') {
    source += `
try {
    await start(8);
    const root = await pool.currentRoot();
    assert.notEqual(root, 0n);
    assert.equal(await pool.historyCount(), 1n);
    assert.equal(await pool.isKnownRoot(root), true);
    assert.equal(await pool.isKnownRoot(0n), false, "history ignores uninitialized slots");
    console.log("OK history ignores uninitialized slots");
} finally { await network.close(); }
process.exit(0);
`;
} else if (name === 'payout') {
    source += `
try {
    await start(8);
    const first = note(100n);
    await deposit(first);
    const observer = await deploy(compiled("PayoutObserver"));
    const outputs = [note(50n), note(30n)];
    const withdrawal = await prove(statement(first,0,outputs,20n,observer.target));
    const oldIndex = await pool.nextIndex();
    await settle("observer withdrawal", withdrawal);
    const after = await pool.nextIndex();
    assert.equal(after, oldIndex + 2n);
    assert.equal(await observer.observedIndex(), after, "callback observes committed outputs");
    assert.equal(await observer.observedRoot(), await pool.currentRoot(), "callback observes published root");
    console.log("OK callback observes committed outputs");
} finally { await network.close(); }
process.exit(0);
`;
} else throw Error('Expected history or payout');
const child = spawnSync(process.execPath, ['--input-type=module', '-', process.cwd(), build, backend],
    {input:source, stdio:['pipe','inherit','inherit']});
if (child.error) throw child.error;
process.exit(child.status ?? 1);
