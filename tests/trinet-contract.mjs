import assert from 'node:assert/strict';
import {ALPHABET,toTrits,fromTrits} from '../upstream/trinet/tokens.mjs';
assert.equal(ALPHABET,'abcdefghijklmnopqrstuvwxyz ');
for(let i=0;i<27;i++){assert.equal(fromTrits(toTrits(i)),i);assert.deepEqual(toTrits(i),[Math.floor(i/9)-1,Math.floor(i/3)%3-1,i%3-1]);}
console.log('TriNet contract: 27 symbols');
