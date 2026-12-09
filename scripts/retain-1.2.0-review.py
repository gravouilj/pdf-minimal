# SPDX-License-Identifier: AGPL-3.0-only
"""Retain review-only 1.2.0 candidates in a separate unpublished draft.
Never publish, delete, rename, replace, or touch the 1.0.0 release.
"""
import hashlib
import json
import os
import re
import subprocess
import sys
import zipfile
from pathlib import Path

REPO='gravouilj/pdf-minimal'
TAG='v1.2.0'
ROOT=Path(__file__).resolve().parents[1]
STEMS=('PDF-Minimal-1.2.0-macOS-arm64','PDF-Minimal-1.2.0-Windows-x64')
BODY="""# PDF Minimal 1.2.0 — unpublished review candidate

**DO NOT PUBLISH — final distribution and license review remains open.**

This draft retains the exact tested installers and corresponding source review archives for the two supported platforms. Automated installation/startup and native PDF tests are not legal clearance or interactive end-user validation.

Keep unpublished until the final review is complete. See COMPRESSION-ASSISTANCE.md in the repository. No previous release assets are modified.
"""
def gh(*args):
    return subprocess.check_output(['gh',*args],text=True,timeout=900)
def digest(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()
def fail(message):
    raise RuntimeError(message)
def context():
    commit=os.environ.get('GITHUB_SHA','')
    if (os.environ.get('GITHUB_REPOSITORY')!=REPO or os.environ.get('GITHUB_REF')!='refs/heads/main'
            or not re.fullmatch(r'[a-f0-9]{40}',commit)
            or gh('api',f'repos/{REPO}/git/ref/heads/main','--jq','.object.sha').strip()!=commit):
        fail('Expected exact current official main commit')
    if subprocess.check_output(['git','rev-parse','HEAD'],text=True,cwd=ROOT).strip()!=commit:
        fail('Checkout differs from workflow commit')
    if json.loads((ROOT/'package.json').read_text())['version']!='1.2.0':
        fail('Unexpected app version')
    refs=json.loads(gh('api',f'repos/{REPO}/git/matching-refs/tags/{TAG}'))
    if any(x['ref']=='refs/tags/'+TAG for x in refs):
        fail('Tag already exists; refuse to alter a tagged or published release')
    return commit
def releases():
    pages=json.loads(gh('api',f'repos/{REPO}/releases?per_page=100','--paginate','--slurp'))
    return [r for page in pages for r in page if r['tag_name']==TAG]
def validate_release(data,commit):
    if (data.get('draft') is not True or data.get('tag_name')!=TAG
            or data.get('target_commitish')!=commit or data.get('id') in (470420059,470621686)):
        fail('Expected distinct unpublished 1.2.0 draft at exact build commit')
    return data
def get_release(release_id,commit):
    if not re.fullmatch(r'[1-9][0-9]*',str(release_id)):
        fail('Invalid draft ID')
    return validate_release(json.loads(gh('api',f'repos/{REPO}/releases/{release_id}')),commit)
def output(key,value):
    with open(os.environ['GITHUB_OUTPUT'],'a',encoding='utf-8') as f:
        f.write(f'{key}={value}\n')
def prepare(commit):
    found=releases()
    if len(found)>1:
        fail('Ambiguous 1.2.0 release')
    if found:
        current=found[0]
        # One-time recovery of the verified EMPTY draft from the failed first build.
        if (current.get('id')==475363756 and current.get('draft') is True
                and current.get('tag_name')==TAG and current.get('target_commitish')=='631f11a020a3114e386d20745a16b4f8942e2ce0'
                and current.get('assets')==[] and commit!=current['target_commitish']):
            prior=json.loads(gh('api',f'repos/{REPO}/actions/runs/48331013666'))
            if prior.get('status')!='completed' or prior.get('conclusion')!='failure' or prior.get('head_sha')!=current['target_commitish']:
                fail('Previous empty candidate build not confirmed failed')
            again=json.loads(gh('api',f'repos/{REPO}/releases/475363756'))
            if again.get('draft') is not True or again.get('assets')!=[] or again.get('tag_name')!=TAG or again.get('target_commitish')!=current['target_commitish']:
                fail('Empty draft state changed')
            current=json.loads(gh('api','--method','PATCH',f'repos/{REPO}/releases/475363756','-f','target_commitish='+commit))
        data=validate_release(current,commit)
    else:
        data=validate_release(json.loads(gh('api','--method','POST',f'repos/{REPO}/releases',
            '-f','tag_name='+TAG,'-f','target_commitish='+commit,
            '-f','name=PDF Minimal 1.2.0','-f','body='+BODY,
            '-F','draft=true','-F','prerelease=false')),commit)
    output('release_id',data['id'])
    print('Retaining review files only in draft:',data['id'],commit)
def filenames(stem):
    return (stem+('.dmg' if stem.endswith('arm64') else '.exe'),stem+'-sources.zip')
def assets(data):
    result={}
    for a in data['assets']:
        if a['name'] in result:
            fail('Duplicate asset')
        result[a['name']]=a
    allowed={name for stem in STEMS for name in filenames(stem)}
    if set(result)-allowed:
        fail('Unexpected existing draft assets; do not overwrite or delete them')
    return result
def matches(a,p,h):
    return (a is not None and a.get('state')=='uploaded'
            and a.get('size')==p.stat().st_size and a.get('digest')=='sha256:'+h)
def retain(commit,release_id,stem):
    if stem not in STEMS:
        fail('Unknown platform')
    folder=ROOT/'release-local'/'draft'/stem
    installer,source=(folder/name for name in filenames(stem))
    report=json.loads((folder/(stem+'-review.json')).read_text(encoding='utf-8'))
    hi,hs=digest(installer),digest(source)
    if (report['build_commit']!=commit or report['candidate']['path']!=installer.name
            or report['candidate']['sha256']!=hi or report['candidate']['bytes']!=installer.stat().st_size
            or report['source_bundle_sha256']!=hs):
        fail('Local candidate evidence mismatch')
    with zipfile.ZipFile(source) as z:
        index=json.loads(z.read('SOURCE-INDEX.json'))
        if (index['version']!='1.2.0' or index['build_commit']!=commit
                or index['candidate']!=report['candidate'] or
                len(index['supplemental_sources']['sources'])!=20):
            fail('Incomplete or mismatched source index')
    for p,h in ((installer,hi),(source,hs)):
        if (folder/(p.name+'.sha256')).read_text(encoding='ascii').split()!=[h,p.name]:
            fail('Invalid local checksum')
        current=assets(get_release(release_id,commit)).get(p.name)
        if current:
            if not matches(current,p,h):
                fail('Existing asset differs; preserve it, never clobber')
        else:
            # Recheck draft state immediately before the upload. Never use --clobber.
            get_release(release_id,commit)
            gh('release','upload',TAG,str(p),'--repo',REPO)
        if not matches(assets(get_release(release_id,commit)).get(p.name),p,h):
            fail('Uploaded draft asset differs')
        print('Verified retained draft file:',p.name,h,p.stat().st_size)
    output('installer_hash',hi)
    output('source_hash',hs)
def verify(commit,release_id):
    data=get_release(release_id,commit)
    actual=assets(data)
    expected={}
    for prefix,stem in zip(('MAC','WIN'),STEMS):
        names=filenames(stem)
        for suffix,name in zip(('INSTALLER_HASH','SOURCE_HASH'),names):
            h=os.environ.get(prefix+'_'+suffix,'')
            if not re.fullmatch(r'[a-f0-9]{64}',h):
                fail('Missing candidate job checksum')
            expected[name]=h
    if set(actual)!=set(expected):
        fail('Expected exactly four retained files')
    for name,h in expected.items():
        a=actual[name]
        if a.get('state')!='uploaded' or a.get('digest')!='sha256:'+h or a.get('size',0)<=0:
            fail('Retained file digest differs: '+name)
        print(name,h,a['size'])
    print('OK — four exact review files retained; release remains unpublished. DO NOT PUBLISH before review.')
def main():
    commit=context()
    if sys.argv[1:]==['prepare']:
        prepare(commit)
    elif len(sys.argv)==4 and sys.argv[1]=='retain':
        retain(commit,sys.argv[2],sys.argv[3])
    elif len(sys.argv)==3 and sys.argv[1]=='verify':
        verify(commit,sys.argv[2])
    else:
        fail('Invalid operation')
if __name__=='__main__': main()
