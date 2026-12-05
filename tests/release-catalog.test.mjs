// SPDX-License-Identifier: AGPL-3.0-only
import test from 'node:test';
import assert from 'node:assert/strict';
import {downloadsMarkdown,replaceDownloads} from '../src/release-catalog.js';
import {installerName} from '../src/updates.js';
const r=(tag_name,target,other={})=>({tag_name,draft:false,prerelease:false,assets:[{name:installerName(tag_name,target),state:'uploaded'}],...other});
test('download catalog shows actual assets newest first',()=>{
 const s=downloadsMarkdown([r('v0.9.0','Windows-x64'),r('v0.10.0','macOS-arm64'),r('v8.0.0','macOS-x86_64',{draft:true}),r('v9.0.0','Windows-x64',{prerelease:true})]);
 assert.match(s,/macOS Apple Silicon \| v0\.10\.0/);
 assert.match(s,/Windows x64 \| v0\.9\.0/);
 assert.ok(s.indexOf('/tag/v0.10.0')<s.indexOf('/tag/v0.9.0'));
 assert.ok(!s.includes('v8.0.0')&&!s.includes('v9.0.0'));
 assert.ok(!s.includes('PDF-Minimal-0.10.0-Windows-x64.exe'));
 assert.match(s,/\[Download DMG\]\(https:\/\/github\.com\/gravouilj\/pdf-minimal\/releases\/download\/v0\.10\.0\/PDF-Minimal-0\.10\.0-macOS-arm64\.dmg\)/);
 assert.match(s,/\[Download EXE\]\(https:\/\/github\.com\/gravouilj\/pdf-minimal\/releases\/download\/v0\.9\.0\/PDF-Minimal-0\.9\.0-Windows-x64\.exe\)/);
 assert.ok(s.indexOf('Download DMG')<s.indexOf('All releases and release notes'));
});
test('empty releases and markers',()=>{
 assert.match(downloadsMarkdown([]),/first public release is being prepared/);
 const readme='intro\n<!-- DOWNLOADS:BEGIN -->\nold\n<!-- DOWNLOADS:END -->\nend';
 const next=replaceDownloads(readme,[]);
 assert.ok(next.startsWith('intro\n')&&next.endsWith('\nend'));
 assert.equal(replaceDownloads(next,[]),next);
 assert.throws(()=>replaceDownloads('missing',[]));
});

test('visual downloads only link to uploaded canonical installers',()=>{
 const s=downloadsMarkdown([r('v1.0.0','macOS-arm64'),r('v1.0.0','Windows-x64',{assets:[{name:installerName('v1.0.0','Windows-x64'),state:'uploaded'},{name:'superseded-123-PDF-Minimal-1.0.0-Windows-x64.exe',state:'uploaded'}]})]);
 assert.ok(s.includes('[![Download macOS Apple Silicon (v1.0.0)](docs/downloads/macOS-arm64.svg)](https://github.com/gravouilj/pdf-minimal/releases/download/v1.0.0/PDF-Minimal-1.0.0-macOS-arm64.dmg)'));
 assert.ok(s.includes('[![Download Windows x64 (v1.0.0)](docs/downloads/Windows-x64.svg)](https://github.com/gravouilj/pdf-minimal/releases/download/v1.0.0/PDF-Minimal-1.0.0-Windows-x64.exe)'));
 assert.ok(!s.includes('docs/downloads/macOS-x86_64.svg'));
 assert.ok(!s.includes('superseded-123-'));
 assert.ok(!downloadsMarkdown([r('v1.0.0','Windows-x64',{assets:[{name:installerName('v1.0.0','Windows-x64'),state:'new'}]})]).includes('docs/downloads/Windows-x64.svg'));
});
