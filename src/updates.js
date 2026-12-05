// SPDX-License-Identifier: AGPL-3.0-only
// Only public release metadata, no credentials, no document data.
export const RELEASE_API='https://api.github.com/repos/gravouilj/pdf-minimal/releases';
export const TARGETS=['macOS-arm64','macOS-x86_64','Windows-x64'];
export const WEEK=7*24*60*60*1000;
export function shouldAutoCheck(last,now=Date.now()){
 return !Number.isFinite(last)||last<=0||last>now||now-last>=WEEK;
}
export function parseVersion(value){
 const match=typeof value==='string'&&value.match(/^v?(0|[1-9]\d{0,8})\.(0|[1-9]\d{0,8})\.(0|[1-9]\d{0,8})$/);
 return match?match.slice(1).map(Number):null;
}
export function installerName(version,target){
 if(!parseVersion(version)||!TARGETS.includes(target))return null;
 const v=parseVersion(version).join('.');
 return 'PDF-Minimal-'+v+'-'+target+(target==='Windows-x64'?'.exe':'.dmg');
}
export function compareVersions(a,b){
 const left=parseVersion(a),right=parseVersion(b);
 if(!left||!right)throw Error('Invalid release version');
 for(let i=0;i<3;i++)if(left[i]!==right[i])return Math.sign(left[i]-right[i]);
 return 0;
}
export function stableReleases(releases){
 if(!Array.isArray(releases))throw Error('Invalid release list');
 return releases.filter(r=>r?.draft===false&&r.prerelease===false&&parseVersion(r.tag_name)&&Array.isArray(r.assets))
   .sort((a,b)=>compareVersions(b.tag_name,a.tag_name));
}
export function hasInstaller(release,target){
 const expected=installerName(release.tag_name,target);
 return !!expected&&release.assets.some(a=>a?.state==='uploaded'&&a.name===expected);
}
export function releaseStatus(current,release,target){
 if(!parseVersion(current)||!stableReleases([release]).length||!hasInstaller(release,target))return {status:'updateUnavailable'};
 const remote=parseVersion(release.tag_name);
 return compareVersions(release.tag_name,current)>0?{status:'updateAvailable',version:remote.join('.'),tag:release.tag_name}:{status:'upToDate'};
}
export function latestCompatible(current,releases,target){
 const release=stableReleases(releases).find(r=>hasInstaller(r,target));
 return release?releaseStatus(current,release,target):{status:'updateUnavailable'};
}
export async function checkRelease(current,target,fetcher=globalThis.fetch){
 if(!TARGETS.includes(target)||!parseVersion(current))return {status:'updateUnavailable'};
 const controller=new AbortController();
 const timeout=setTimeout(()=>controller.abort(),8000);
 try{
  const releases=[];
  // Bound requests and time. Never silently report "up to date" from a truncated catalog.
  for(let page=1;page<=5;page++){
   const response=await fetcher(RELEASE_API+'?per_page=100&page='+page,{method:'GET',credentials:'omit',cache:'no-store',redirect:'error',referrerPolicy:'no-referrer',signal:controller.signal});
   if(response.status===404&&page===1)return {status:'updateUnavailable'};
   if(!response.ok)throw Error('Release check failed');
   const batch=await response.json();
   if(!Array.isArray(batch))throw Error('Invalid release list');
   releases.push(...batch);
   if(batch.length<100)return latestCompatible(current,releases,target);
  }
  throw Error('Release history exceeds check limit');
 }finally{clearTimeout(timeout);}
}
