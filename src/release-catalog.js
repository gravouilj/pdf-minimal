// SPDX-License-Identifier: AGPL-3.0-only
import {TARGETS,stableReleases,hasInstaller,installerName} from './updates.js';
const BASE='https://github.com/gravouilj/pdf-minimal/releases';
const labels=['macOS Apple Silicon','macOS Intel','Windows x64'];
const installerUrl=(r,target)=>BASE+'/download/'+r.tag_name+'/'+installerName(r.tag_name,target);
const download=(r,target,label=target==='Windows-x64'?'EXE':'DMG')=>'['+label+']('+installerUrl(r,target)+')';
const badge=(r,target,i)=>'[![Download '+labels[i]+' ('+r.tag_name+')](docs/downloads/'+target+'.svg)]('+installerUrl(r,target)+')';
export function downloadsMarkdown(releases){
 const published=stableReleases(releases).filter(r=>TARGETS.some(t=>hasInstaller(r,t)));
 const lines=[];
 if(!published.length){
  lines.push('**The first public release is being prepared.** Direct installer links will appear here as soon as the corresponding stable release assets are published. The source ZIP is not an installer.');
  lines.push('','[All releases and release notes]('+BASE+')');
  return lines.join('\n');
 }
 lines.push('**Free download — choose your platform**','');
 const available=TARGETS.map((t,i)=>({t,i,r:published.find(r=>hasInstaller(r,t))})).filter(x=>x.r);
 lines.push(available.map(({r,t,i})=>badge(r,t,i)).join('  '),'');
 lines.push('Only use the installers linked here; never download assets whose names begin with `superseded-`.','','### Latest available download by platform','','| Platform | Version | Installer |','| --- | --- | --- |');
 TARGETS.forEach((t,i)=>{
  const r=published.find(r=>hasInstaller(r,t));
  lines.push('| '+labels[i]+' | '+(r?r.tag_name:'Not released')+' | '+(r?download(r,t,t==='Windows-x64'?'Download EXE':'Download DMG'):'—')+' |');
 });
 lines.push('','### Release history — newest version first','','| Version | macOS Apple Silicon | macOS Intel | Windows x64 |','| --- | --- | --- | --- |');
 for(const r of published){
  lines.push('| ['+r.tag_name+']('+BASE+'/tag/'+r.tag_name+') | '+TARGETS.map(t=>hasInstaller(r,t)?download(r,t):'—').join(' | ')+' |');
 }
 lines.push('','[All releases and release notes]('+BASE+')','','Only uploaded installers in stable releases are listed. Older versions are provided for reference; prefer the newest compatible release. Check release notes for checksums, sources and platform requirements.');
 return lines.join('\n');
}
export function replaceDownloads(readme,releases){
 const begin='<!-- DOWNLOADS:BEGIN -->',end='<!-- DOWNLOADS:END -->';
 if(readme.split(begin).length!==2||readme.split(end).length!==2||readme.indexOf(begin)>readme.indexOf(end))throw Error('Invalid README download markers');
 return readme.slice(0,readme.indexOf(begin)+begin.length)+'\n'+downloadsMarkdown(releases)+'\n'+readme.slice(readme.indexOf(end));
}
