// SPDX-License-Identifier: AGPL-3.0-only
import test from 'node:test';
import assert from 'node:assert/strict';
import {compressionAdvice,advicePaths} from '../src/compression-advice.js';
test('standard no-gain exposes measured sizes and one retry',()=>{
 assert.deepEqual(compressionAdvice({saved:false,before:100,bytes:100,attempted_bytes:120},{level:'maximum'},1),{indices:[0],before:100,attempted:120,imageHint:false});
});
test('target already reached, successful save, errors and custom retries do not trigger advice',()=>{
 for(const r of [{saved:false,target_status:'already'},{saved:true},{ok:false,error:'engine failed'},null])assert.equal(compressionAdvice(r,{},1),null);
 assert.equal(compressionAdvice({saved:false},{custom:{dpi:96,grayscale:false}},1),null);
 assert.deepEqual(compressionAdvice({saved:false,before:100,target_status:'missed'},{target_bytes:20},1),{indices:[0],before:100,attempted:null,imageHint:false});
});
test('batch retry selects unchanged documents only, even when names collide',()=>{
 const rows=[{status:'saved',name:'same.pdf'},{status:'unchanged',name:'same.pdf'},{status:'failed'},{status:'unchanged',target_status:'already'}];
 const a=compressionAdvice({results:rows},{level:'recommended'},4);
 assert.deepEqual(a.indices,[1]);assert.deepEqual(advicePaths(['/a/same.pdf','/b/same.pdf','/c.pdf','/d.pdf'],a),['/b/same.pdf']);
 assert.equal(compressionAdvice({results:rows},{},3),null);
});

test('image evidence is optional and applies only to eligible unchanged rows',()=>{assert.equal(compressionAdvice({saved:false,large_image_hint:true},{},1).imageHint,true);assert.equal(compressionAdvice({results:[{status:'saved',large_image_hint:true},{status:'unchanged'}]}, {},2).imageHint,false);});
