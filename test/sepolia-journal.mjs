// Offline simulator test. The random signing key exists only in memory.
import assert from 'node:assert/strict';
import {join} from 'node:path';
import {mkdtemp, rename} from 'node:fs/promises';
import {BrowserProvider, Wallet} from 'ethers';
import {createHardhatRuntimeEnvironment} from 'hardhat/hre';
import {CHAIN, requireSepolia, submit, readRecord, publish} from '../scripts/sepolia-journal.mjs';

const base = process.argv[2];
const hre = await createHardhatRuntimeEnvironment({networks:{test:{
    type:'edr-simulated',chainType:'l1',chainId:Number(CHAIN),hardfork:'cancun'}}});
const chain = await hre.network.connect('test');
try {
    const p = new BrowserProvider(chain.provider,undefined,{cacheTimeout:-1});
    p.pollingInterval = 20;
    const wallet = Wallet.createRandom().connect(p);
    await chain.provider.request({method:'hardhat_setBalance',params:[wallet.address,'0x100000000000000000']});
    const dir = await mkdtemp(join(base,'simulation-'));
    await assert.rejects(requireSepolia({send:async()=> '0x1'}),/wrong chain/);
    const recipient = (await p.getSigner(1)).address;
    const before = await p.getBalance(recipient);
    const receipt = await submit(dir,'send',wallet,async()=>({to:recipient,value:1n}));
    assert.equal(await p.getBalance(recipient),before+1n);
    const intent = await readRecord(join(dir,'send.intent.json'));
    assert.equal(intent.hash,receipt.hash);
    const never = ()=>{throw Error('replay built a new request');};
    assert.equal((await submit(dir,'send',wallet,never)).hash,receipt.hash);
    // Simulate the interruption after broadcast but before receipt persistence.
    await rename(join(dir,'send.receipt.json'),join(dir,'simulated-original.json'));
    assert.equal((await submit(dir,'send',wallet,never)).hash,receipt.hash);
    assert.equal(await p.getTransactionCount(wallet.address),1);
    await assert.rejects(publish(join(dir,'send.intent.json'),{}),{code:'EEXIST'});
    console.log('Local simulator passed chain restriction, signed submission, recovery, nonce and create-only record assertions.');
} finally {await chain.close();}
