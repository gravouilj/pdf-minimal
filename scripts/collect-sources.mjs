// SPDX-License-Identifier: AGPL-3.0-only
// Local build evidence only. Never executes recipes, installs software or uploads.
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {createHash} from 'node:crypto';
import {execFileSync} from 'node:child_process';
import {literalSources,candidateRecipes,safeName} from '../src/source-collection.js';
const root=fileURLToPath(new URL('../',import.meta.url));
const args=process.argv.slice(2);
if(args.length<1||args.length>2||(args.length===2&&args[1]!=='--download'))throw Error('Usage: node scripts/collect-sources.mjs release-local/prepared/INSTALLER/source-review.json [--download]');
const reportPath=path.resolve(args[0]),report=JSON.parse(fs.readFileSync(reportPath,'utf8'));
const prepared=path.join(root,'release-local','prepared');
if(path.dirname(path.dirname(reportPath))!==prepared||path.basename(reportPath)!=='source-review.json')throw Error('Use a prepared local source-review.json');
const versionedEvidence=path.join(root,'release-local','audit','homebrew-'+report.version);
const evidence=fs.existsSync(versionedEvidence)?versionedEvidence:path.join(root,'release-local','audit','homebrew');
const output=path.join(path.dirname(reportPath),'source-collection');
fs.mkdirSync(output,{recursive:true});
const records=[];
const hashFile=async file=>{const h=createHash('sha256');for await(const chunk of fs.createReadStream(file))h.update(chunk);return h.digest('hex');};
let cacheFiles=[],cacheDir=null;
if(args[1]==='--download'){
 try{
  cacheDir=path.join(execFileSync('brew',['--cache'],{encoding:'utf8'}).trim(),'downloads');
  cacheFiles=fs.readdirSync(cacheDir,{withFileTypes:true}).filter(e=>e.isFile()).map(e=>e.name);
 }catch{cacheFiles=[];}
}
async function download(item,dest){
 if(fs.existsSync(dest)){
  if(!fs.lstatSync(dest).isFile()||await hashFile(dest)!==item.sha256)throw Error('Existing file does not match expected hash');
  return 'verified-existing';
 }
 const filename=new URL(item.url).pathname.split('/').pop();
 // Reuse only a matching archive from the Homebrew download cache.
 for(const file of cacheFiles.filter(f=>f.endsWith('--'+filename))){
  const cached=path.join(cacheDir,file);
  if(!fs.lstatSync(cached).isFile()||fs.statSync(cached).size>1024*1024*1024||await hashFile(cached)!==item.sha256)continue;
  const temp=dest+'.cache-'+process.pid;
  try{
   fs.copyFileSync(cached,temp,fs.constants.COPYFILE_EXCL);
   if(await hashFile(temp)!==item.sha256)throw Error('Cached copy checksum mismatch');
   fs.renameSync(temp,dest);return 'verified-cache';
  }finally{fs.rmSync(temp,{force:true});}
 }
 const errors=[];
 for(const url of [item.url,...(item.mirrors??[])]){
  try{return await fetchSource(url,item,dest);}
  catch(e){errors.push(new URL(url).hostname+': '+String(e.message).slice(0,120));}
 }
 throw Error(errors.join('; '));
}
async function fetchSource(sourceUrl,item,dest){
 const temp=dest+'.partial-'+process.pid;
 const deadline=Date.now()+300000;
 const maxBytes=1024*1024*1024;
 try{
  let url=sourceUrl;
  for(let i=0;i<6;i++){
   const parsed=new URL(url);
   if(parsed.protocol!=='https:'||parsed.username||parsed.password)throw Error('Non-HTTPS or credentialed source URL');
   const remaining=Math.floor((deadline-Date.now())/1000);
   if(remaining<=0)throw Error('Source download timeout');
   // Use system curl rather than Node fetch/Undici, whose HTTP parser crashed
   // while downloading source archives on macOS CI. Never follow redirects blindly.
   fs.rmSync(temp,{force:true});
   const info=execFileSync('curl',['--disable','--silent','--show-error',
    '--proto','=https','--proto-redir','=https','--connect-timeout','20',
    '--max-time',String(remaining),'--max-filesize',String(maxBytes),
    '--user-agent','PDF-Minimal-source-collector/1.2','--output',temp,
    '--write-out','%{http_code}\\n%{redirect_url}','--url',url],
    {encoding:'utf8',timeout:remaining*1000+1000,maxBuffer:16384});
   const [status,location]=info.split('\n');
   if(['301','302','303','307','308'].includes(status)){
    if(!location)throw Error('Missing redirect target');
    url=new URL(location,url).href;continue;
   }
   if(!/^2[0-9][0-9]$/.test(status))throw Error('Source download failed (HTTP '+status+')');
   const stat=fs.lstatSync(temp);
   if(!stat.isFile()||stat.size>maxBytes)throw Error('Source exceeds 1 GiB limit or is not a regular file');
   if(await hashFile(temp)!==item.sha256)throw Error('SHA-256 mismatch');
   fs.renameSync(temp,dest);return 'verified-download';
  }
  throw Error('Too many redirects');
 }finally{fs.rmSync(temp,{force:true});}
}
for(const {formula,file} of candidateRecipes(report)){
 const entry={formula,file,items:[],unresolved:[],review:'Confirm recipe and installed binary provenance, patches, resources, licenses and build inputs'};
 records.push(entry);
 try{
  const recipe=path.join(evidence,formula,'formula',file);
  if(!fs.lstatSync(recipe).isFile())throw Error('Missing recipe snapshot');
  const data=fs.readFileSync(recipe,'utf8'),parsed=literalSources(data);
  const dir=path.join(output,formula);fs.mkdirSync(dir,{recursive:true});
  // Record recipe hash for review; do not copy potentially local metadata into public assets.
  entry.recipe_sha256=createHash('sha256').update(data).digest('hex');
  entry.unresolved=parsed.unresolved;
  entry.ignored=parsed.ignored;
  if(!parsed.items.length)entry.unresolved.push({reason:'No literal source/hash pairs detected'});
  for(const item of parsed.items){
   const filename=new URL(item.url).pathname.split('/').pop();
   const record={...item,status:'planned'};entry.items.push(record);
   if(!safeName(filename)){record.status='manual-review';continue;}
   record.file=formula+'/'+item.sha256.slice(0,12)+'-'+filename;
   if(args[1]==='--download'){
    try{record.status=await download(item,path.join(output,record.file));}
    catch(e){record.status='failed';record.reason=String(e.message).slice(0,180);console.error('Source download failed:',formula,filename,record.reason);}
   }
  }
 }catch(e){entry.unresolved.push({reason:String(e.message).slice(0,180)});}
}
const summary={status:'INCOMPLETE — REVIEW REQUIRED',version:report.version,target:report.target,build_commit:report.commit,recipes:records,remaining:['Confirm captured recipes match the exact binary build','Review nonliteral resources, patches and conditional build inputs','Collect corresponding Python/native worker sources and full notices','Review license and redistribution obligations; do not publish automatically']};
fs.writeFileSync(path.join(output,'collection-report.json'),JSON.stringify(summary,null,2)+'\n');
const items=records.flatMap(r=>r.items);
console.log(JSON.stringify({recipes:records.length,planned:items.filter(i=>i.status==='planned').length,verified:items.filter(i=>i.status.startsWith('verified-')).length,failed:items.filter(i=>i.status==='failed').length,manualReview:records.reduce((n,r)=>n+r.unresolved.length,0)+items.filter(i=>i.status==='manual-review').length,report:path.relative(root,path.join(output,'collection-report.json'))},null,2));
