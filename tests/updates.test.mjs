// SPDX-License-Identifier: AGPL-3.0-only
import test from 'node:test';
import assert from 'node:assert/strict';
import {releaseStatus,checkRelease,shouldAutoCheck,WEEK,RELEASE_API,installerName,latestCompatible,compareVersions} from '../src/updates.js';
const release=(tag_name,target='macOS-arm64')=>({tag_name,draft:false,prerelease:false,assets:[{name:installerName(tag_name,target),state:'uploaded'}]});
test('stable compatible release only',()=>{
 assert.deepEqual(releaseStatus('0.6.3',release('v0.10.0'),'macOS-arm64'),{status:'updateAvailable',version:'0.10.0',tag:'v0.10.0'});
 assert.equal(releaseStatus('1.0.0',release('v0.10.0'),'macOS-arm64').status,'upToDate');
 assert.equal(releaseStatus('0.6.3',release('v0.6.3'),'macOS-arm64').status,'upToDate');
 assert.equal(releaseStatus('0.6.3',release('v0.7.0-beta'),'macOS-arm64').status,'updateUnavailable');
 assert.equal(releaseStatus('0.6.3',release('v0.7.0'),'Windows-x64').status,'updateUnavailable');
 assert.equal(releaseStatus('0.6.3',{...release('v0.7.0'),prerelease:true},'macOS-arm64').status,'updateUnavailable');
});
test('weekly cadence',()=>{
 assert.equal(shouldAutoCheck(0,WEEK),true);
 assert.equal(shouldAutoCheck(100,100+WEEK-1),false);
 assert.equal(shouldAutoCheck(100,100+WEEK),true);
});
test('fixed URL, no credentials, private repo and network failure',async()=>{
 const r=await checkRelease('0.6.3','macOS-arm64',async(url,opts)=>{
  assert.equal(url,RELEASE_API+'?per_page=100&page=1');assert.equal(opts.credentials,'omit');assert.equal(opts.redirect,'error');assert.equal(opts.referrerPolicy,'no-referrer');
  return {status:404,ok:false};
 });
 assert.equal(r.status,'updateUnavailable');
 await assert.rejects(checkRelease('0.6.3','macOS-arm64',async()=>{throw Error('offline')}));
});

test('exact architecture and filename',()=>{
 assert.equal(releaseStatus('0.6.3',release('v0.7.0','macOS-x86_64'),'macOS-arm64').status,'updateUnavailable');
 assert.equal(releaseStatus('0.6.3',release('v0.7.0','Windows-x64'),'Windows-x64').status,'updateAvailable');
 assert.equal(installerName('../x','Windows-x64'),null);
 assert.equal(installerName('v0.7.0','unknown'),null);
});

test('independent platform releases, numerical sorting, no downgrade',()=>{
 const releases=[release('v0.9.0','Windows-x64'),release('v0.10.0'),release('v0.8.0','Windows-x64'),{...release('v9.0.0','Windows-x64'),draft:true}];
 assert.equal(compareVersions('v0.10.0','v0.9.0'),1);
 assert.deepEqual(latestCompatible('0.8.0',releases,'Windows-x64'),{status:'updateAvailable',version:'0.9.0',tag:'v0.9.0'});
 assert.equal(latestCompatible('0.10.0',releases,'Windows-x64').status,'upToDate');
 assert.equal(latestCompatible('0.8.0',releases,'macOS-x86_64').status,'updateUnavailable');
});
test('paginated list checks later compatible releases',async()=>{
 const calls=[];
 const r=await checkRelease('0.6.3','Windows-x64',async(url)=>{
  calls.push(url);
  return {ok:true,status:200,json:async()=>calls.length===1?Array.from({length:100},()=>release('v0.8.0')):[release('v0.7.0','Windows-x64')]};
 });
 assert.equal(calls.length,2);
 assert.equal(r.tag,'v0.7.0');
});
test('malformed response and truncation fail explicitly',async()=>{
 await assert.rejects(checkRelease('0.6.3','Windows-x64',async()=>({ok:true,status:200,json:async()=>({})})));
 await assert.rejects(checkRelease('0.6.3','Windows-x64',async()=>({ok:true,status:200,json:async()=>Array.from({length:100},()=>release('v0.8.0'))})));
});
