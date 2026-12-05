// SPDX-License-Identifier: AGPL-3.0-only
// Conservative literal parser: no Ruby execution, interpolation or bottle selection.
const urlPattern=/^\s*(url|mirror)\s+"(https?:\/\/[A-Za-z0-9.-]+\/[A-Za-z0-9._~/%+\-]+(?:\?full_index=1)?)"\s*(?:#.*)?$/;
const shaPattern=/^\s*sha256\s+"([a-f0-9]{64})"\s*(?:#.*)?$/;
const indentation=line=>line.match(/^\s*/)[0].length;
export function literalSources(recipe){
 const lines=recipe.split(/\r?\n/),items=[],unresolved=[],ignored=[];
 let skip=null;
 for(let i=0;i<lines.length;i++){
  const line=lines[i],trim=line.trim();
  if(skip){
   if(trim==='end'&&indentation(line)===skip.indent)skip=null;
   else if(/^url\b/.test(trim))ignored.push({line:i+1,reason:'Non-release '+skip.kind+' URL'});
   continue;
  }
  const block=trim.match(/^(livecheck|head) do$/);
  if(block){skip={kind:block[1],indent:indentation(line)};continue;}
  if(!/^url\b/.test(trim))continue;
  const m=line.match(urlPattern),mirrors=[];
  let j=i+1;
  for(;j<lines.length;j++){
   const next=lines[j];
   if(/^\s*(?:#.*)?$/.test(next))continue;
   const mirror=next.match(urlPattern);
   if(mirror?.[1]==='mirror'&&indentation(next)===indentation(line)){
    if(mirror[2].startsWith('https://'))mirrors.push(mirror[2]);
    else ignored.push({line:j+1,reason:'HTTP mirror not used'});
    continue;
   }
   break;
  }
  const sha=lines[j]?.match(shaPattern);
  if(!m||m[1]!=='url'||!m[2].startsWith('https://')||!sha||indentation(lines[j])!==indentation(line)){
   unresolved.push({line:i+1,reason:'Nonliteral URL or unmatched SHA-256; review manually'});continue;
  }
  items.push({url:m[2],sha256:sha[1],line:i+1,mirrors:[...new Set(mirrors)]});
 }
 if(skip)unresolved.push({reason:'Unclosed non-release block; review manually'});
 return {items:[...new Map(items.map(x=>[x.url+' '+x.sha256,x])).values()],unresolved,ignored};
}
export function safeName(s){return typeof s==='string'&&/^[A-Za-z0-9][A-Za-z0-9._+-]{0,180}$/.test(s);}
export function candidateRecipes(report){
 if(report?.target!=='macOS-arm64'&&report?.target!=='macOS-x86_64')throw Error('Expected macOS source review');
 if(!Array.isArray(report.homebrew_recipe_hints)||!report.homebrew_recipe_hints.length)throw Error('No recorded Homebrew recipes');
 const seen=new Set();
 return report.homebrew_recipe_hints.map(({formula,file})=>{
  if(!safeName(formula)||!safeName(file)||!file.endsWith('.rb'))throw Error('Invalid recipe path');
  const key=formula+'/'+file;if(seen.has(key))throw Error('Duplicate recipe');seen.add(key);return {formula,file};
 });
}
