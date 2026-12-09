// SPDX-License-Identifier: AGPL-3.0-only
import test from 'node:test';
import assert from 'node:assert/strict';
import {compressionResult} from '../src/compression-result.js';
test('single and batch use identical successful-row accounting',()=>{
 const single=compressionResult({operation:'compress',before:100,bytes:20,name:'result.pdf',pages:1},'source.pdf');
 const batch=compressionResult({operation:'compress_batch',results:[{name:'source.pdf',status:'saved',before:100,bytes:20,output:'result.pdf',pages:1}]});
 for(const k of ['saved','unchanged','failed','allSaved','before','bytes','percent'])assert.equal(single[k],batch[k]);
 assert.equal(single.percent,80);assert.equal(single.rows[0].name,'source.pdf');
});
test('partial batch only counts saved files and is not full success',()=>{
 const s=compressionResult({operation:'compress_batch',results:[{status:'saved',before:100,bytes:10},{status:'unchanged',before:200,bytes:200},{status:'failed'}]});
 assert.deepEqual([s.saved,s.unchanged,s.failed,s.allSaved,s.percent,s.before,s.bytes],[1,1,1,false,90,100,10]);
});
test('no saved rows do not report a gain or success',()=>{
 const s=compressionResult({operation:'compress_batch',results:[{status:'failed'}]});
 assert.equal(s.allSaved,false);assert.equal(s.percent,null);
});
