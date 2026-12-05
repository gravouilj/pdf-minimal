// SPDX-License-Identifier: AGPL-3.0-only
// Local review only: no upload, tag or publication.
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {createHash} from 'node:crypto';
import {execFileSync} from 'node:child_process';
import {validateCandidate,sourceHints} from '../src/release-check.js';
const root=fileURLToPath(new URL('../',import.meta.url));
const args=process.argv.slice(2);
if(args.length!==1)throw Error('Usage: node scripts/prepare-release.mjs release-local/INSTALLER');
const local=path.join(root,'release-local'),candidate=path.resolve(process.cwd(),args[0]),name=path.basename(candidate);
if(path.dirname(candidate)!==path.resolve(local)||!fs.lstatSync(candidate).isFile())throw Error('Choose a regular installer directly in release-local');
const stem=path.parse(name).name,audit=path.join(local,'audit',stem);
const inventory=JSON.parse(fs.readFileSync(path.join(audit,'inventory.json'),'utf8'));
async function digest(file){const h=createHash('sha256');for await(const chunk of fs.createReadStream(file))h.update(chunk);return h.digest('hex');}
const hash=await digest(candidate),info=validateCandidate(inventory,name,fs.statSync(candidate).size,hash);
const git=(...args)=>execFileSync('git',args,{cwd:root,encoding:'utf8'}).trim();
if(git('status','--porcelain'))throw Error('Commit or set aside local changes first');
git('merge-base','--is-ancestor',info.commit,'origin/main');
if(JSON.parse(git('show',info.commit+':package.json')).version!==info.version)throw Error('Build commit version mismatch');
const notices=inventory.runtime_files.filter(r=>r.path.startsWith('notices/'));
if(!notices.length)throw Error('No bundled notices inventoried');
for(const r of notices){
 const file=path.join(audit,...r.path.split('/'));
 if(!fs.lstatSync(file).isFile()||fs.statSync(file).size!==r.bytes||await digest(file)!==r.sha256)throw Error('Notice differs: '+r.path);
}
const dir=path.join(local,'prepared',stem);
if(fs.existsSync(dir))throw Error('Review directory already exists; preserve or rename it before retrying');
const stage=dir+'.tmp-'+process.pid;
fs.mkdirSync(path.dirname(dir),{recursive:true});fs.mkdirSync(stage);
try{
 fs.copyFileSync(candidate,path.join(stage,name),fs.constants.COPYFILE_EXCL);
 if(await digest(path.join(stage,name))!==hash)throw Error('Copied installer differs');
 fs.writeFileSync(path.join(stage,name+'.sha256'),hash+'  '+name+'\n');
 git('archive','--format=zip','--output='+path.join(stage,'PDF-Minimal-'+info.version+'-application-source.zip'),info.commit);
 for(const r of notices){
  const dest=path.join(stage,...r.path.split('/'));
  fs.mkdirSync(path.dirname(dest),{recursive:true});
  fs.copyFileSync(path.join(audit,...r.path.split('/')),dest);
 }
 fs.copyFileSync(path.join(audit,'inventory.json'),path.join(stage,'inventory.json'));
 const recipes=[];
 if(info.target.startsWith('macOS')){
  const versioned=path.join(local,'audit','homebrew-'+info.version);
  const hb=fs.existsSync(versioned)?versioned:path.join(local,'audit','homebrew');
  if(fs.existsSync(hb))for(const e of fs.readdirSync(hb,{withFileTypes:true})){
   if(!e.isDirectory())continue;
   const folder=path.join(hb,e.name,'formula');
   const files=fs.existsSync(folder)?fs.readdirSync(folder,{withFileTypes:true}).filter(x=>x.isFile()&&x.name.endsWith('.rb')):[];
   for(const f of files){const recipe=fs.readFileSync(path.join(folder,f.name),'utf8');recipes.push({formula:e.name,file:f.name,source_url_hints:sourceHints(recipe),review:'Confirm exact build recipe, source hashes, patches, resources and dependencies'});}
  }
 }
 const report={status:'REVIEW REQUIRED — NOT FOR PUBLIC DISTRIBUTION',...info,installer:{name,bytes:inventory.candidate.bytes,sha256:hash},ghostscript:inventory.manifest.ghostscript,python_version:inventory.manifest.python,python_packages:inventory.manifest.python_packages,native_libraries:inventory.runtime_files.filter(r=>r.path.startsWith('ghostscript/bin/')).map(r=>r.path),homebrew_recipe_hints:recipes,notices_count:notices.length,remaining:['Verify clean-machine install and PDF tools','Review exact versions and vulnerabilities, including frozen Python native libraries','Obtain corresponding sources, patches, build scripts and full notices for required components','Review redistribution rights, LGPL relinking if applicable, fonts and codecs','Validate payment and real public update download']};
 fs.writeFileSync(path.join(stage,'source-review.json'),JSON.stringify(report,null,2)+'\n');
 fs.writeFileSync(path.join(stage,'REVIEW-FIRST.txt'),'LOCAL CANDIDATE ONLY\nApplication-source ZIP is not complete third-party corresponding source. Recipe hints may be incomplete or from a newer build; verify against the exact installer. Do not upload the directory or raw receipts. Complete RELEASE-AUDIT.md before distribution.\n');
 fs.renameSync(stage,dir);console.log('Local candidate prepared:',dir);console.log('Review source-review.json. No release created.');
}catch(e){fs.rmSync(stage,{recursive:true,force:true});throw e;}
