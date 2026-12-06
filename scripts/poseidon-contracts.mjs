import {readFile, writeFile} from 'node:fs/promises';
import {join} from 'node:path';
import {poseidonContract} from 'circomlibjs';
import {Interface, getBytes, keccak256} from 'ethers';

const version = JSON.parse(await readFile('node_modules/circomlibjs/package.json', 'utf8')).version;
if (version !== '0.1.7') throw Error('unexpected circomlibjs version: ' + version);
for (const arity of [2, 4]) {
    const abi = poseidonContract.generateABI(arity);
    const signature = `poseidon(uint256[${arity}])`;
    if (!new Interface(abi).hasFunction(signature)) throw Error('missing ' + signature);
    const bytecode = poseidonContract.createCode(arity);
    if (!getBytes(bytecode).length) throw Error('empty creation code');
    const artifact = {source: 'circomlibjs', version, arity, abi, bytecode, creationCodeHash: keccak256(bytecode)};
    const path = join(process.argv[2], `PoseidonT${arity + 1}.json`);
    await writeFile(path, JSON.stringify(artifact, null, 2) + '\n', {flag: 'wx'});
    console.log(JSON.stringify({path, version, signature, creationCodeHash: artifact.creationCodeHash}));
}
