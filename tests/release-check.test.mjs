// SPDX-License-Identifier: AGPL-3.0-only
import test from 'node:test';
import assert from 'node:assert/strict';
import {validateCandidate,sourceHints} from '../src/release-check.js';
const name='PDF-Minimal-0.7.0-macOS-arm64.dmg',hash='a'.repeat(64);
const fixture=()=>({schema:1,git_clean:true,git_commit:'b'.repeat(40),app_version:'0.7.0',manifest:{app:'0.7.0',ghostscript:'10.08.0',arch:'arm64'},candidate:{path:name,bytes:42,sha256:hash},runtime_files:[{path:'notices/LICENSE',bytes:12,sha256:hash}]});
test('clean matching candidate',()=>assert.equal(validateCandidate(fixture(),name,42,hash).tag,'v0.7.0'));
test('reject provenance, content, arch and unsafe paths',()=>{
 for(const patch of [{git_clean:false},{git_commit:'HEAD'},{manifest:{app:'0.7.0',ghostscript:'10.08.0',arch:'x86_64'}},{runtime_files:[{path:'notices/../secret',bytes:12,sha256:hash}]}])assert.throws(()=>validateCandidate({...fixture(),...patch},name,42,hash));
 assert.throws(()=>validateCandidate(fixture(),name,43,hash));
 assert.throws(()=>validateCandidate(fixture(),name,42,'c'.repeat(64)));
});
test('only literal HTTPS source hints',()=>assert.deepEqual(sourceHints('  url "https://example.org/a.tar.gz"\n  url "https://example.org/a.tar.gz"\n  url "https://example.org/b?token=secret"\n  url "https://user:pass@example.org/c"\n  url "file:///tmp/x"'),['https://example.org/a.tar.gz']));
