// SPDX-License-Identifier: AGPL-3.0-only
import './style.css';
import {version} from '../package.json';
import {checkRelease,shouldAutoCheck} from './updates.js';
import {compressionAdvice,advicePaths} from './compression-advice.js';
import {compressionResult} from './compression-result.js';
import { languages, resolveLanguage, translate, translateError } from './i18n.js';
import icon from './icon.png';
import { invoke } from '@tauri-apps/api/core';
import { listen } from '@tauri-apps/api/event';
import { getCurrentWebview } from '@tauri-apps/api/webview';
import { open, save } from '@tauri-apps/plugin-dialog';
const api=request=>invoke('pdf_operation',{request});
const app=document.querySelector('#app');
let preference='auto';
try { preference=localStorage.getItem('pdfminimal.language') || 'auto'; } catch {}
if(!Object.hasOwn(languages,preference)) preference='auto';
let lang=resolveLanguage(preference,navigator.languages || [navigator.language]);
const t=(key,vars)=>translate(lang,key,vars);
const localizedError=e=>translateError(lang,e);
const readPreference=(key,fallback)=>{try{return localStorage.getItem(key)??fallback}catch{return fallback}};
const writePreference=(key,value)=>{try{localStorage.setItem(key,value)}catch{}};
const updateState={enabled:readPreference('pdfminimal.updates.enabled','false')==='true',last:Number(readPreference('pdfminimal.updates.last','0')),status:null,version:'',tag:'',checking:false,open:false};
function syncUpdateMenu(){void invoke('set_update_menu_language',{language:lang}).catch(()=>{});}
function openUpdates(check=false){
 if(state.result||state.busy||state.preview)return;
 updateState.open=true;render();
 if(check)void runUpdateCheck();
}
function closeUpdates(){updateState.open=false;render();app.querySelector('#updates-button')?.focus();}
function renderUpdates(){
 const btn=app.querySelector('#updates-button');
 if(btn){btn.textContent=t('updates');btn.classList.toggle('update-available',updateState.status==='updateAvailable');}
 const notice=app.querySelector('#update-notice');
 if(notice){notice.hidden=updateState.status!=='updateAvailable';notice.textContent=updateState.status==='updateAvailable'?t('updateAvailable',{version:updateState.version})+' ↗':'';}
 const el=app.querySelector('#update-panel');
 if(!el)return;
 const status=updateState.status;
 el.innerHTML=`<p class="hint">${t('installedVersion',{version})}</p><label class="opt"><input id="auto-updates" type="checkbox" ${updateState.enabled?'checked':''}> ${t('autoUpdates')}</label><p class="hint">${t('updateSummary')}</p><details class="update-privacy"><summary>${t('updateDetails')}</summary><p class="hint">${t('updatePrivacy')} ${t('updateOptIn')}</p></details><button id="check-update" ${updateState.checking?'disabled':''}>${t(updateState.checking?'checkingUpdate':'checkUpdate')}</button>${status?`<p class="hint" role="status">${esc(t(status,{version:updateState.version}))}</p>`:''}${status==='updateAvailable'?`<p class="hint">${t('updateDownloadInfo')}</p><button id="download-update" class="primary">${t('downloadInstaller')}</button><button id="release-notes">${t('releaseNotes')}</button>`:''}`;
 el.querySelector('#auto-updates').onchange=e=>{updateState.enabled=e.target.checked;writePreference('pdfminimal.updates.enabled',String(updateState.enabled));if(updateState.enabled&&shouldAutoCheck(updateState.last))void runUpdateCheck();};
 el.querySelector('#check-update').onclick=()=>runUpdateCheck();
 el.querySelector('#download-update')?.addEventListener('click',async()=>{try{await invoke('open_update_download',{tag:updateState.tag});}catch{updateState.status='updateError';renderUpdates();}});
 el.querySelector('#release-notes')?.addEventListener('click',async()=>{try{await invoke('open_update_release',{tag:updateState.tag});}catch{updateState.status='updateError';renderUpdates();}});
}
async function runUpdateCheck(){
 if(updateState.checking)return;
 updateState.checking=true;updateState.status=null;updateState.tag='';updateState.last=Date.now();
 writePreference('pdfminimal.updates.last',String(updateState.last));renderUpdates();
 try{const target=await invoke('update_target');const r=await checkRelease(version,target);updateState.status=r.status;updateState.version=r.version??'';updateState.tag=r.tag??'';}
 catch{updateState.status='updateError';}
 finally{updateState.checking=false;renderUpdates();}
}
function maybeCheckUpdates(){if(updateState.enabled&&shouldAutoCheck(updateState.last))void runUpdateCheck();}
function updatesDialog(){return updateState.open&&!state.result?`<dialog id="updates-dialog" aria-labelledby="updates-title"><h2 id="updates-title">${t('updates')}</h2><div id="update-panel"></div><button id="close-updates" class="close-updates">${t('close')}</button></dialog>`:'';}


const tabs=[['compress','↓','tabCompress'],['merge','⊕','tabMerge'],['convert','⇄','tabConvert'],['remove_pages','✂','tabPages']];
const levels=[['maximum','max','maxDesc'],['recommended','rec','recDesc'],['light','light','lightDesc']];
const state={tab:'compress',direction:'images_to_pdf',paths:[],level:'recommended',targetMode:false,targetMb:'2',customMode:false,customDpi:150,grayscale:false,jpegMode:'auto',recursive:false,compress:false,busy:false,drag:false,pages:0,remove:new Set(),preview:null,message:'',error:false,ready:null,heic:false,epoch:0,thumbStart:1,thumbs:{},thumbLoading:false,thumbError:false,result:null,supportNotice:'',advice:null};
const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const base=p=>p.split(/[\\/]/).pop();
const stem=p=>base(p).replace(/\.[^.]+$/,'');
const mb=n=>new Intl.NumberFormat(lang,{maximumFractionDigits:2}).format(n/1e6)+(lang==='fr'?' Mo':' MB');
const op=()=>state.tab==='convert'?state.direction:state.tab;
const multi=()=>['compress','merge','images_to_pdf'].includes(op());
const images=()=>op()==='images_to_pdf';
const exts=()=>images()?['jpg','jpeg','png','webp','tif','tiff','bmp',...(state.heic?['heic','heif']:[])]:['pdf'];
const disabled=()=>state.busy?'disabled':'';
const targetBytes=()=>Math.floor(Number(state.targetMb)*1000000);
const targetActive=()=>op()==='compress'&&state.targetMode;
const customActive=()=>op()==='compress'&&state.customMode;
const compressionRequest=()=>targetActive()?{target_bytes:targetBytes()}:customActive()?{custom:{dpi:state.customDpi,grayscale:state.grayscale,...(state.jpegMode==='auto'?{}:{jpeg:state.jpegMode})}}:{};
const validTarget=()=>!targetActive()||(Number.isSafeInteger(targetBytes())&&targetBytes()>=1&&targetBytes()<=1000000000000);
const valid=()=>validTarget()&&!state.busy&&!state.thumbLoading&&state.paths.length>=(op()==='merge'?2:1)&&(op()!=='remove_pages'||(state.remove.size>0&&state.remove.size<state.pages));
function reset(){state.advice=null;state.epoch++;state.paths=[];state.pages=0;state.remove=new Set();state.preview=null;state.message='';state.error=false;state.compress=false;state.targetMode=false;state.customMode=false;state.jpegMode='auto';state.recursive=false;state.thumbStart=1;state.thumbs={};state.thumbLoading=false;state.thumbError=false;state.result=null;state.supportNotice='';}
function show(text,error=false){state.message=text;state.error=error;render();}
const PAGE_BATCH=12;
function pageGrid(){
 const first=state.thumbStart,last=Math.min(state.pages,first+PAGE_BATCH-1);
 return `<p class="hint">${t('pageHint',{pages:state.pages,removed:state.remove.size})}</p>
 <div class="page-nav"><button id="prev-pages" ${first===1||state.busy||state.thumbLoading?'disabled':''}>‹ ${t('previous')}</button><span>${t('pageRange',{first,last,total:state.pages})}</span><button id="next-pages" ${last===state.pages||state.busy||state.thumbLoading?'disabled':''}>${t('next')} ›</button></div>
 <div class="thumb-grid">${Array.from({length:last-first+1},(_,i)=>{const n=first+i;const image=state.thumbs[n];return `<div class="thumb ${state.remove.has(n)?'marked':''}"><label><span class="thumb-img">${image?`<img alt="${t('thumbnail',{n})}" src="data:image/jpeg;base64,${image}">`:`<span>${state.thumbLoading?t('loading'):t('unavailable')}</span>`}</span><span class="thumb-label"><input type="checkbox" data-page="${n}" ${state.remove.has(n)?'checked':''} ${disabled()}> ${t('page',{n})}</span></label><button data-preview="${n}" ${state.busy||state.thumbLoading?'disabled':''} aria-label="${t('enlargePage',{n})}">${t('enlarge')}</button></div>`}).join('')}</div>
 ${state.thumbError?`<p class="hint">${t('thumbError')}</p><button id="retry-thumbs" ${disabled()}>${t('retry')}</button>`:''}
 `;
}
function previewDialog(){
 const p=state.preview;if(!p)return '';
 return `<dialog id="preview-dialog" aria-labelledby="preview-title"><h2 id="preview-title">${t('preview',{n:p.page})}</h2><div class="preview-large">${p.image?`<img alt="${t('previewAlt')}" src="data:image/jpeg;base64,${p.image}">`:''}</div>${p.loading?`<p class="hint" role="status">${t('loading')}</p>`:p.error?`<p class="hint" role="status">${t('unavailable')}</p>`:''}<button id="close-preview" autofocus>${t('closePreview')}</button></dialog>`;
}
function closePreview(){const page=state.preview?.page;state.preview=null;render();app.querySelector('[data-preview="'+page+'"]')?.focus();}
function advicePanel(advice){
 if(!advice)return '';
 const size=advice.attempted!==null&&advice.before!==null?`<p class="hint">${esc(t('adviceSize',{before:new Intl.NumberFormat(lang).format(advice.before),after:new Intl.NumberFormat(lang).format(advice.attempted)}))}</p>`:'';
 return `<section class="compression-advice" aria-labelledby="advice-title"><h3 id="advice-title">${t('adviceTitle')}</h3><p>${t(advice.imageHint?'adviceImages':'adviceWhy')}</p>${size}<p class="hint">${t('adviceQuality')}</p><button id="apply-advice" type="button" ${disabled()}>${t('adviceAction')}</button></section>`;
}
function applyAdvice(){
 const advice=state.advice;
 if(!advice||state.busy)return;
 const selected=advicePaths(state.paths,advice);
 if(!selected.length)return;
 state.paths=selected;state.result=null;state.advice=null;state.message='';state.error=false;state.supportNotice='';
 state.targetMode=false;state.customMode=true;state.customDpi=96;state.grayscale=false;state.jpegMode='auto';
 render();app.querySelector('#custom-dpi')?.focus();
}
const targetLabel=status=>({already:'targetAlready',met:'targetMet',missed:'targetMissed'}[status]);
function resultGain(before,bytes){
 if(!(before>bytes&&bytes>=0))return '';
 return `<div class="result-gain"><strong>−${Math.round((1-bytes/before)*100)} %</strong><small>${mb(before)} → ${mb(bytes)} (${t('compression')})</small></div>`;
}
function resultSupport(){
 return `<section class="result-support"><strong>${t('supportTitle')}</strong><small>${t('supportText')}</small><button id="result-support" class="primary">${t('supportFull')}</button>${state.supportNotice?'<p class="hint" role="status">'+esc(state.supportNotice)+'</p>':''}</section>`;
}
function resultShell(title,body,success,saved){
 return `<dialog id="result-dialog" aria-labelledby="result-title">${success?'<div class="result-check" aria-hidden="true">✓</div>':''}<h2 id="result-title">${title}</h2>${body}<p class="hint">${t(saved?'savedLocal':'originals')}</p>${saved?resultSupport():''}<button id="result-close" class="result-done" autofocus>${t('done')}</button></dialog>`;
}
function resultDialog(){
 const r=state.result;if(!r)return '';
 if(r.operation==='compress'||r.operation==='compress_batch')return compressionResultDialog(r);
 const title={merge:t('successMerge'),images_to_pdf:t('successConvert'),pdf_to_images:t('successConvert'),remove_pages:t('successRemove')}[r.operation];
 const detail=r.operation==='pdf_to_images'?t('exported',{n:r.pages}):t('finalPages',{n:r.pages});
 const reduction=r.compressed?resultGain(r.compression_before,r.bytes):'';
 return resultShell(title,`<p class="result-name" dir="auto">${esc(r.name)}</p><p>${detail} · ${mb(r.bytes)}</p>${r.operation==='remove_pages'?`<p>${t('removed',{n:r.removed})}</p>`:''}${reduction}${r.requestedCompression&&!r.compressed?`<p class="hint">${t('noExtraGain')}</p>`:''}`,true,true);
}
function comparePanel(r){
 if(r.operation!=='compress'||!r.comparePaths)return '';
 const c=r.comparison;
 const body=c?.images?`<div class="compare-grid">${c.images.map((image,i)=>`<figure><figcaption>${t(i?'compareOutput':'compareOriginal')}</figcaption><img alt="${t(i?'compareOutput':'compareOriginal')}" src="data:image/jpeg;base64,${esc(image)}"></figure>`).join('')}</div>`:c?.loading?`<p class="hint" role="status">${t('loading')}</p>`:c?.error?`<p class="hint" role="status">${t('unavailable')}</p>`:'';
 return `<section class="compare-panel"><button id="compare-first" ${c?.loading?'disabled':''}>${t('compareFirst')}</button>${body}</section>`;
}
async function compareFirst(){
 const r=state.result;
 if(!r?.comparePaths||r.comparison?.loading)return;
 r.comparison={loading:true};render();
 try{
  const previews=await Promise.all(r.comparePaths.map(path=>api({op:'preview',paths:[path],page:1})));
  if(state.result!==r)return;
  r.comparison={images:previews.map(p=>p.image)};
 }catch{if(state.result!==r)return;r.comparison={error:true};}
 if(state.result===r){render();app.querySelector('#compare-first')?.focus();}
}
function compressionResultDialog(r){
 const s=compressionResult(r,base(state.paths[0]||''));
 const title=t(s.batch?'batchDone':'successCompress');
 const summary=t('batchSummary',{saved:s.saved,unchanged:s.unchanged,failed:s.failed});
 const rows=s.rows.map(row=>{
  const detail=row.status==='saved'?t('batchSaved')+' · '+mb(row.before)+' → '+mb(row.bytes):row.status==='unchanged'?t('batchUnchanged'):t('batchFailed')+' · '+localizedError(row.error);
  return `<li><strong dir="auto">${esc(row.name)}</strong><small>${esc(detail)}</small>${!s.batch&&row.pages?`<small>${t('finalPages',{n:row.pages})}</small>`:''}${row.target_status?`<small>${t(targetLabel(row.target_status))}${!s.batch?' · '+mb(r.target_bytes):''}</small>`:''}${row.output?`<small dir="auto">${esc(row.output)}</small>`:''}</li>`;
 }).join('');
 const body=`<p class="result-summary">${summary}</p>${s.batch&&s.saved?`<p class="result-name" dir="auto">${esc(r.name)}</p>`:''}${resultGain(s.before,s.bytes)}<ol class="batch-results">${rows}</ol>${advicePanel(state.advice)}${comparePanel(r)}`;
 return resultShell(title,body,s.allSaved,s.saved>0);
}
function closeResult(){state.advice=null;state.result=null;state.supportNotice='';render();app.querySelector('#execute')?.focus();}
async function loadThumbs(){
 if(op()!=='remove_pages'||!state.pages)return;
 const epoch=++state.epoch,first=state.thumbStart,last=Math.min(state.pages,first+PAGE_BATCH-1);
 state.thumbLoading=true;state.thumbError=false;state.thumbs={};render();
 try{const r=await api({op:'thumbnails',paths:[...state.paths],first,last});if(epoch!==state.epoch)return;state.thumbs=Object.fromEntries(r.thumbnails.map(t=>[t.page,t.image]));}
 catch(e){if(epoch!==state.epoch)return;state.thumbError=true;}
 finally{if(epoch===state.epoch){state.thumbLoading=false;render();}}
}
function render(){
 const current=op(); const title={compress:t('titleCompress'),merge:t('titleMerge'),images_to_pdf:t('titleImages'),pdf_to_images:t('titleJPEG'),remove_pages:t('titleRemove')}[current];
 const action={compress:t('actionCompress'),merge:t('actionMerge'),images_to_pdf:t('actionImages'),pdf_to_images:t('actionJPEG'),remove_pages:t('actionRemove')}[current];
 const showLevels=current==='compress'||current==='pdf_to_images'||state.compress;
 document.documentElement.lang=lang;
 document.documentElement.dir=lang==='ar'?'rtl':'ltr';
 app.innerHTML=`<div class="language-picker"><label for="language">${t('language')}</label><select id="language" ${disabled()}>${Object.entries(languages).map(([id,label])=>`<option value="${id}" ${preference===id?'selected':''}>${id==='auto'?t('auto'):label}</option>`).join('')}</select></div><header><img src="${icon}" alt="" class="logo"><h1>PDF Minimal</h1><p>${t('tagline')}</p></header>
 <section class="privacy"><strong>◈ ${t('privacy')}</strong><small>${t('privacySmall')}</small></section>
 <nav aria-label="${t('tools')}">${tabs.map(([id,g,name])=>`<button data-tab="${id}" ${disabled()} class="tab ${state.tab===id?'active':''}" aria-pressed="${state.tab===id}"><span>${g}</span>${t(name)}</button>`).join('')}</nav>
 <section class="panel"><h2>${title}</h2>
 ${state.tab==='convert'?`<div class="switch"><button data-direction="images_to_pdf" ${disabled()} class="${images()?'active':''}">${t('imagesPdf')}</button><button data-direction="pdf_to_images" ${disabled()} class="${!images()?'active':''}">PDF → JPEG</button></div>`:''}
 <button id="pick" class="drop ${state.drag?'drag':''}" ${disabled()}><span class="dropicon">⇧</span><strong dir="auto">${state.paths.length?(multi()?t('add'):esc(base(state.paths[0]))):t(images()?'dropImages':multi()?'dropPdfs':'dropPdf')}</strong><small>${t(state.paths.length&&!multi()?'change':'choose')}</small>${state.tab==='convert'?`<small class="format-hint">${t('formats')}: <bdi>${images()?'JPG, PNG, WebP, TIFF, BMP'+(state.heic?', HEIC/HEIF':''):'PDF'}</bdi></small>`:''}</button>
 ${current==='compress'?`<div class="folder-controls"><button id="pick-folder" ${disabled()}>${t('chooseFolder')}</button><label class="opt"><input type="checkbox" id="recursive" ${state.recursive?'checked':''} ${disabled()}> ${t('includeSubfolders')}</label></div>`:''}
 ${current==='compress'&&state.paths.length>1?`<p class="hint">${t('batchHint')}</p>`:''}
 ${state.paths.length&&multi()?`<ol class="files">${state.paths.map((p,i)=>`<li><span dir="auto" title="${esc(base(p))}">${esc(base(p))}</span>${current!=='compress'?`<button data-move="${i},-1" ${state.busy||i===0?'disabled':''} aria-label="${t('up')}">↑</button><button data-move="${i},1" ${state.busy||i===state.paths.length-1?'disabled':''} aria-label="${t('down')}">↓</button>`:''}<button data-delete="${i}" ${disabled()} aria-label="${t('delete')}">×</button></li>`).join('')}</ol>`:''}
 ${current==='remove_pages'&&state.pages?pageGrid():''}
 ${['merge','images_to_pdf','remove_pages'].includes(current)?`<label class="opt"><input type="checkbox" id="compress-also" ${state.compress?'checked':''} ${disabled()}> ${t('also')}</label>`:''}
 ${showLevels?`<div class="levels"><h3>${current==='pdf_to_images'?t('jpegQuality'):t('level')}</h3>${(current==='compress'?[...levels,['target','targetMode','targetHint'],['custom','customMode','customHint']]:levels).map(([id,name,desc])=>{const selected=targetActive()?id==='target':customActive()?id==='custom':state.level===id;return `<label class="level ${selected?'chosen':''}"><input type="radio" name="level" value="${id}" ${selected?'checked':''} ${disabled()}><span><strong>${t(name)}</strong><small>${t(desc)}</small></span></label>`}).join('')}${targetActive()?`<label class="target-size" for="target-mb">${t('targetAmount')}<input id="target-mb" type="number" min="0.000001" max="1000000" step="any" value="${esc(state.targetMb)}" ${disabled()}><span>${lang==='fr'?'Mo':'MB'}</span></label>`:''}${customActive()?`<div class="custom-settings"><label for="custom-dpi">${t('customDpi')}<select id="custom-dpi" ${disabled()}>${[72,96,150,200,300].map(dpi=>`<option value="${dpi}" ${state.customDpi===dpi?'selected':''}>${dpi} DPI</option>`).join('')}</select></label><label class="opt"><input type="checkbox" id="custom-gray" ${state.grayscale?'checked':''} ${disabled()}> ${t('customGray')}</label><label class="jpeg-mode" for="custom-jpeg">${t('jpegRecode')}<select id="custom-jpeg" ${disabled()}>${['auto','detail','balanced','small'].map(v=>`<option value="${v}" ${state.jpegMode===v?'selected':''}>${t({auto:'auto',detail:'jpegDetail',balanced:'jpegBalanced',small:'jpegSmall'}[v])}</option>`).join('')}</select></label><p class="hint">${t('jpegHint')}</p><p class="hint">${t('customNotice')}</p></div>`:''}</div>`:''}
 <button id="execute" class="primary" ${valid()?'':'disabled'}>${state.busy?t('busy'):(current==='compress'&&state.paths.length>1?t('batchAction'):action)+(state.compress&&['merge','images_to_pdf','remove_pages'].includes(current)?t('andCompress'):'')}</button>
 ${state.message?`<p class="message ${state.error?'error':''}" role="status">${esc(state.message)}</p>`:''}
 ${!state.result&&current==='compress'?advicePanel(state.advice):''}
 ${state.ready===false?`<p class="message error">${t('engineUnavailable')}</p>`:''}
 <p class="hint center">${t('originals')}</p></section>
 <div class="fixed-footer"><button id="update-notice" class="update-notice" hidden ${disabled()}></button><footer><div><strong>${t('free')}</strong><small>${t('independent')}</small></div><button id="support">${t('support')}</button></footer><p class="version">${t('publisher')} <button class="text-link" id="publisher" title="${t('browser')}">Enjevenir ↗</button> · v${esc(version)} · <button class="text-link" id="updates-button" ${disabled()}>${t('updates')}</button></p></div>${resultDialog()}${updatesDialog()}${previewDialog()}`;
 app.querySelector('#language').onchange=e=>{preference=e.target.value;try{localStorage.setItem('pdfminimal.language',preference)}catch{}lang=resolveLanguage(preference,navigator.languages || [navigator.language]);state.message='';state.supportNotice='';render();syncUpdateMenu();app.querySelector('#language')?.focus();};
 app.querySelectorAll('[data-tab]').forEach(b=>b.onclick=()=>{state.tab=b.dataset.tab;reset();render()});
 app.querySelectorAll('[data-direction]').forEach(b=>b.onclick=()=>{state.direction=b.dataset.direction;reset();render()});
 app.querySelector('#pick').onclick=choose;
 app.querySelector('#pick-folder')?.addEventListener('click',chooseFolder);
 app.querySelector('#recursive')?.addEventListener('change',e=>{state.recursive=e.target.checked;});
 app.querySelectorAll('[name=level]').forEach(b=>b.onchange=()=>{state.targetMode=b.value==='target';state.customMode=b.value==='custom';if(!state.targetMode&&!state.customMode)state.level=b.value;state.advice=null;state.message='';render()});
 app.querySelector('#custom-dpi')?.addEventListener('change',e=>{state.customDpi=Number(e.target.value);});
 app.querySelector('#custom-gray')?.addEventListener('change',e=>{state.grayscale=e.target.checked;});
 app.querySelector('#custom-jpeg')?.addEventListener('change',e=>{state.jpegMode=e.target.value;});
 app.querySelector('#target-mb')?.addEventListener('input',e=>{state.targetMb=e.target.value;app.querySelector('#execute').disabled=!valid();});
 app.querySelector('#compress-also')?.addEventListener('change',e=>{state.compress=e.target.checked;render()});
 app.querySelectorAll('[data-move]').forEach(b=>b.onclick=()=>{const [i,d]=b.dataset.move.split(',').map(Number);[state.paths[i],state.paths[i+d]]=[state.paths[i+d],state.paths[i]];render()});
 app.querySelectorAll('[data-delete]').forEach(b=>b.onclick=()=>{state.advice=null;state.paths.splice(+b.dataset.delete,1);render()});
 app.querySelectorAll('[data-page]').forEach(b=>b.onchange=()=>{const n=+b.dataset.page;b.checked?state.remove.add(n):state.remove.delete(n);render()});
 app.querySelectorAll('[data-preview]').forEach(b=>b.onclick=()=>preview(+b.dataset.preview));
 const previewModal=app.querySelector('#preview-dialog');
 if(previewModal){previewModal.showModal();previewModal.addEventListener('cancel',e=>{e.preventDefault();closePreview()});app.querySelector('#close-preview').onclick=closePreview;}
 app.querySelector('#prev-pages')?.addEventListener('click',()=>{state.thumbStart-=PAGE_BATCH;state.preview=null;loadThumbs()});
 app.querySelector('#next-pages')?.addEventListener('click',()=>{state.thumbStart+=PAGE_BATCH;state.preview=null;loadThumbs()});
 app.querySelector('#retry-thumbs')?.addEventListener('click',loadThumbs);
 app.querySelector('#execute').onclick=execute;
 app.querySelector('#apply-advice')?.addEventListener('click',applyAdvice);
 const modal=app.querySelector('#result-dialog');
 if(modal){modal.showModal();modal.addEventListener('cancel',e=>{e.preventDefault();closeResult()});app.querySelector('#result-close').onclick=closeResult;app.querySelector('#compare-first')?.addEventListener('click',compareFirst);app.querySelector('#result-support')?.addEventListener('click',()=>openLink('support',true));}
 app.querySelector('#support').onclick=()=>openLink('support');
 app.querySelector('#publisher').onclick=()=>openLink('publisher');
 app.querySelector('#updates-button').onclick=()=>openUpdates();
 app.querySelector('#update-notice').onclick=()=>openUpdates();
 const updateModal=app.querySelector('#updates-dialog');
 if(updateModal){updateModal.showModal();updateModal.addEventListener('cancel',e=>{e.preventDefault();closeUpdates()});app.querySelector('#close-updates').onclick=closeUpdates;}
 renderUpdates();
}
async function openLink(target, inResult=false){
 try{await invoke('open_project_link',{target});}
 catch(e){if(inResult&&state.result){state.supportNotice=localizedError(e);render();}else if(!inResult){show(localizedError(e));}}
}
async function addPaths(paths){if(state.busy||state.result)return; const allowed=paths.filter(p=>exts().includes(p.split('.').pop().toLowerCase()));if(!allowed.length||allowed.length!==paths.length)return show(t('badFormat'),true);state.advice=null;state.message='';state.error=false;state.preview=null;
 if(multi())state.paths=[...new Set([...state.paths,...allowed])]; else state.paths=[allowed[0]];
 if(op()==='remove_pages'){const epoch=++state.epoch;state.pages=0;state.remove=new Set();state.thumbStart=1;state.thumbs={};state.thumbLoading=false;state.thumbError=false;render();try{const r=await api({op:'inspect',paths:state.paths});if(epoch!==state.epoch)return;state.pages=r.pages;loadThumbs();}catch(e){if(epoch!==state.epoch)return;show(localizedError(e),true);}}
 render();}
async function choose(){try{const paths=await open({multiple:multi(),directory:false,filters:[{name:images()?t('images'):'PDF',extensions:exts()}]});if(paths)await addPaths(Array.isArray(paths)?paths:[paths]);}catch(e){show(localizedError(e),true)}}
async function chooseFolder(){
 if(state.busy||state.result||op()!=='compress')return;
 state.advice=null;state.busy=true;state.message='';state.error=false;render();
 try{
  const folder=await open({directory:true,multiple:false});
  if(!folder)return;
  const r=await api({op:'scan_pdfs',folder,recursive:state.recursive});
  if(!r.paths.length){state.message=t('folderEmpty');return;}
  state.paths=[...new Set([...state.paths,...r.paths])];
 }catch(e){state.message=localizedError(e);state.error=true;}
 finally{state.busy=false;render();}
}
async function preview(page){if(state.busy||state.thumbLoading||state.preview)return;const p={page,image:state.thumbs[page]||null,loading:true,error:false};state.preview=p;render();try{const r=await api({op:'preview',paths:[...state.paths],page});if(state.preview===p)p.image=r.image;}catch{if(state.preview===p)p.error=true;}finally{if(state.preview===p){p.loading=false;render();}}}
async function execute(){if(!valid())return;state.advice=null;state.busy=true;state.message='';state.error=false;render();try{const current=op();if(current==='compress'&&state.paths.length>1){const destination=await open({directory:true,multiple:false});if(!destination)return;const request={op:'compress_batch',paths:[...state.paths],destination,level:state.level,...compressionRequest()};const r=await api(request);state.advice=compressionAdvice(r,request,state.paths.length);state.result={...r,operation:'compress_batch'};state.supportNotice='';return;}const name=current==='merge'?t('mergeName'):current==='images_to_pdf'?'images.pdf':stem(state.paths[0])+(current==='compress'?t('compressedName'):t('editedName'));const destination=current==='pdf_to_images'?await open({directory:true,multiple:false}):await save({defaultPath:name,filters:[{name:'PDF',extensions:['pdf']}]});if(!destination)return;const request={op:current,paths:state.paths,destination,level:state.level,...compressionRequest(),compress:state.compress,remove:[...state.remove]};const r=await api(request);if(!r.saved){if(current==='compress')state.advice=compressionAdvice(r,request,state.paths.length);state.message=r.target_status?t(targetLabel(r.target_status))+' · '+t('noGain'):localizedError(r.message);return;}state.result={...r,operation:current,removed:state.remove.size,requestedCompression:state.compress,...(current==='compress'?{comparePaths:[state.paths[0],destination]}:{})};state.supportNotice='';state.message=current==='pdf_to_images'?t('exportStatus',{n:r.pages,name:r.name,size:mb(r.bytes)}):current==='compress'?`${mb(r.before)} → ${mb(r.bytes)} · −${Math.round((1-r.bytes/r.before)*100)} %`:`${t('pageCount',{n:r.pages})} · ${mb(r.bytes)} · ${r.compressed?t('savedCompressed'):t('saved')}`;
 }catch(e){state.message=localizedError(e);state.error=true}finally{state.busy=false;render()}}
render();
syncUpdateMenu();
listen('check-for-updates',()=>openUpdates(true)).catch(()=>{});
maybeCheckUpdates();
setInterval(maybeCheckUpdates,60*60*1000);
getCurrentWebview().onDragDropEvent(event=>{if(state.busy||state.result||state.preview||updateState.open)return;const p=event.payload;if(p.type==='drop'){state.drag=false;addPaths(p.paths)}else{state.drag=p.type==='enter'||p.type==='over';render()}}).catch(()=>show(t('dragError'),true));
api({op:'status'}).then(r=>{state.ready=r.engine;state.heic=r.heic===true;render()}).catch(e=>show(localizedError(e),true));
