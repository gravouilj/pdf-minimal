// SPDX-License-Identifier: AGPL-3.0-only
import {installerName} from './updates.js';
const sha=/^[a-f0-9]{64}$/;
export function validateCandidate(inventory,name,bytes,digest){
 if(inventory?.schema!==1||inventory.git_clean!==true||!/^[a-f0-9]{40}$/.test(inventory.git_commit??''))throw Error('Missing clean build provenance');
 const v=inventory.app_version,m=inventory.manifest;
 const target=name.endsWith('-macOS-arm64.dmg')?'macOS-arm64':name.endsWith('-macOS-x86_64.dmg')?'macOS-x86_64':name.endsWith('-Windows-x64.exe')?'Windows-x64':'';
 if(installerName(v,target)!==name||m?.app!==v||m.ghostscript!=='10.08.0')throw Error('Version or target mismatch');
 const arch=String(m.arch).toLowerCase();
 if(target==='macOS-arm64'&&!['arm64','aarch64'].includes(arch)||target!=='macOS-arm64'&&!['x86_64','amd64'].includes(arch))throw Error('Architecture mismatch');
 const c=inventory.candidate;
 if(c?.path!==name||c.bytes!==bytes||bytes<=0||!sha.test(c.sha256??'')||c.sha256!==digest)throw Error('Installer hash or size mismatch');
 if(!Array.isArray(inventory.runtime_files)||!inventory.runtime_files.length)throw Error('Missing runtime inventory');
 const paths=new Set();
 for(const r of inventory.runtime_files){
  if(typeof r.path!=='string'||r.path.split('/').some(p=>!p||p==='.'||p==='..'||/[:\\\x00-\x1f]/.test(p))||paths.has(r.path)||!sha.test(r.sha256??'')||!Number.isSafeInteger(r.bytes)||r.bytes<0)throw Error('Invalid runtime inventory entry');
  paths.add(r.path);
 }
 return {version:v,target,commit:inventory.git_commit,tag:'v'+v};
}
// Literal public HTTPS source URL hints only; no raw receipts.
export function sourceHints(recipe){
 const hints=[];
 for(const line of recipe.split(/\r?\n/)){
  const m=line.match(/^\s*url\s+"(https:\/\/[A-Za-z0-9.-]+\/[A-Za-z0-9._~/%+\-]+)"/);
  if(m)hints.push(m[1]);
 }
 return [...new Set(hints)];
}
