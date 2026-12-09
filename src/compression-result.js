// SPDX-License-Identifier: AGPL-3.0-only
// One result model for individual and batch compression. Only saved inputs count toward the gain.
export function compressionResult(result, inputName='') {
  const batch=result.operation==='compress_batch';
  const rows=batch?result.results:[{name:inputName,status:'saved',before:result.before,bytes:result.bytes,output:result.name,target_status:result.target_status,pages:result.pages}];
  const saved=rows.filter(row=>row.status==='saved');
  const before=saved.reduce((n,row)=>n+row.before,0);
  const bytes=saved.reduce((n,row)=>n+row.bytes,0);
  return {batch,rows,saved:saved.length,unchanged:rows.filter(row=>row.status==='unchanged').length,
    failed:rows.filter(row=>row.status==='failed').length,allSaved:rows.length>0&&saved.length===rows.length,
    before,bytes,percent:before>bytes?Math.round((1-bytes/before)*100):null};
}
