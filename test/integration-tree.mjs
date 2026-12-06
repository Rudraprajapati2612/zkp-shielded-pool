// Sparse levels are indexed by node position, independent of the Solidity frontier.
export class ReferenceTree {
    constructor(depth, hash) {
        this.depth = depth;
        this.hash = hash;
        this.layers = Array.from({length: depth + 1}, () => new Map());
        this.empty = [0n];
        for (let i = 0; i < depth; i++) this.empty.push(hash(this.empty[i], this.empty[i]));
        this.count = 0;
        this.history = [this.empty[depth]];
    }
    get(level, index) { return this.layers[level].get(index) ?? this.empty[level]; }
    get root() { return this.get(this.depth, 0); }
    append(leaf) {
        let index = this.count++;
        if (index >= 2 ** this.depth) throw Error('reference tree full');
        this.layers[0].set(index, leaf);
        for (let i = 0; i < this.depth; i++) {
            index >>= 1;
            this.layers[i + 1].set(index, this.hash(this.get(i, 2 * index), this.get(i, 2 * index + 1)));
        }
    }
    publish() { this.history.push(this.root); }
    path(index) {
        if (index < 0 || index >= this.count) throw Error('unknown leaf');
        const merklePathElements = [], merklePathIndices = [];
        for (let i = 0; i < this.depth; i++) {
            merklePathElements.push(this.get(i, index ^ 1));
            merklePathIndices.push(index & 1);
            index >>= 1;
        }
        return {merklePathElements, merklePathIndices};
    }
}
