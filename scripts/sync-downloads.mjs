// SPDX-License-Identifier: AGPL-3.0-only
// Developer-only: reads GitHub release metadata using the authenticated gh CLI.
// Does not create releases, upload assets, commit, push or change visibility.
import {execFileSync} from 'node:child_process';
import {readFileSync,writeFileSync} from 'node:fs';
import {replaceDownloads} from '../src/release-catalog.js';
const args=process.argv.slice(2);
if(args.some(a=>a!=='--check'))throw Error('Usage: node scripts/sync-downloads.mjs [--check]');
const data=JSON.parse(execFileSync('gh',['api','--paginate','--slurp','repos/gravouilj/pdf-minimal/releases?per_page=100'],{encoding:'utf8',maxBuffer:32*1024*1024}));
if(!Array.isArray(data)||!data.every(Array.isArray))throw Error('Unexpected paginated GitHub response');
const file=new URL('../README.md',import.meta.url);
const original=readFileSync(file,'utf8'),next=replaceDownloads(original,data.flat());
if(args.includes('--check')){
 if(next!==original){console.error('README downloads need synchronization');process.exitCode=1;}
 else console.log('README downloads are current.');
}else if(next!==original){writeFileSync(file,next);console.log('README updated. Review and commit locally.');}
else console.log('README downloads already current.');
