// This file can run through stdin from the partial offline installation as well.
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {createHardhatRuntimeEnvironment} from 'hardhat/hre';
import {BrowserProvider, ContractFactory} from 'ethers';
const {contracts} = JSON.parse(await readFile(process.argv[2], 'utf8'));
const hre = await createHardhatRuntimeEnvironment({
    networks: {local: {type: 'edr-simulated', chainType: 'l1', hardfork: 'cancun', chainId: 31337}}
});
const network = await hre.network.connect('local');
try {
    const provider = new BrowserProvider(network.provider);
    const sender = await provider.getSigner(0);
    const receiver = await (await provider.getSigner(1)).getAddress();
    const token = contracts['contracts/MockERC20.sol:MockERC20'];
    const deployed = await new ContractFactory(token.abi, '0x' + token.bin, sender).deploy(1000n);
    await deployed.waitForDeployment();
    assert.equal(await deployed.totalSupply(), 1000n);
    assert.equal(await deployed.balanceOf(receiver), 0n);
    const receipt = await (await deployed.transfer(receiver, 13n)).wait();
    assert.equal(receipt.status, 1);
    const event = deployed.interface.parseLog(receipt.logs[0]);
    assert.equal(event.name, 'Transfer');
    assert.deepEqual([...event.args], [await sender.getAddress(), receiver, 13n]);
    assert.equal(await deployed.balanceOf(await sender.getAddress()), 987n);
    assert.equal(await deployed.balanceOf(receiver), 13n);
    console.log(JSON.stringify({test:'fixed supply, transfer, event and balances', result:'passed'}));
} finally {
    await network.close();
}
