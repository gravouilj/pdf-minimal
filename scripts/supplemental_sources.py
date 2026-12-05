# SPDX-License-Identifier: AGPL-3.0-only
"""Collect upstream source inputs with pinned hashes. No upload or execution."""
import hashlib
import json
import re
import tempfile
import tomllib
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
# Published checksum: https://www.python.org/downloads/release/python-3152/
CPYTHON_URL='https://www.python.org/ftp/python/3.15.2/Python-3.15.2.tar.xz'
CPYTHON_SHA='8b5536d280142ecf6cdfe15d12a21ba1c65e300bbf7b28a8d0cdb849575797de'
# The union of the exact 19 crates flagged by the separate-notice collector
# in both 1.0.0 and 1.1.0. Source inputs, not a claim of runtime inclusion.
CRATES=(
    ('alloc-stdlib','0.3.0','0b5c1865780388bfa186411ab5f247819487fc4864c6e9c3106611fa347586e1'),
    ('block2','0.6.2','cdeb9d870516001442e364c5220d3574d2da8dc765554b4a617230d33fa58ef5'),
    ('dispatch2','0.3.1','1e0e367e4e7da84520dedcac1901e4da967309406d1e51017ae1abfb97adbd38'),
    ('objc2','0.6.5','08849bbd4767dfae9457696856ae1c84fe4e0281bbe4a7abff2d0e06fb7981f8'),
    ('objc2-app-kit','0.3.2','d49e936b501e5c5bf01fda3a9452ff86dc3ea98ad5f283e1455153142d97518c'),
    ('objc2-core-foundation','0.3.2','2a180dd8642fa45cdb7dd721cd4c11b1cadd4929ce112ebd8b9f5803cc79d536'),
    ('objc2-core-graphics','0.3.2','e022c9d066895efa1345f8e33e584b9f958da2fd4cd116792e15e07e4720a807'),
    ('objc2-encode','4.1.0','ef25abbcd74fb2609453eb695bd2f860d389e457f67dc17cafc8b8cbc89d0c33'),
    ('objc2-exception-helper','0.1.1','c7a1c5fbb72d7735b076bb47b578523aedc40f3c439bea6dfd595c089d79d98a'),
    ('objc2-foundation','0.3.2','e3e0adef53c21f888deb4fa59fc59f7eb17404926ee8a6f59f5df0fd7f9f3272'),
    ('objc2-io-surface','0.3.2','180788110936d59bab6bd83b6060ffdfffb3b922ba1396b312ae795e1de9d81d'),
    ('objc2-quartz-core','0.3.2','96c1358452b371bf9f104e21ec536d37a650eb10f7ee379fff67d2e08d537f1f'),
    ('objc2-uniform-type-identifiers','0.3.2','7902ac02859fc1f7045f8b598c63f1ae0cc7efeaa06a9bc9f3d9a3c955974fa4'),
    ('objc2-web-kit','0.3.2','b2e5aaab980c433cf470df9d7af96a7b46a9d892d521a2cbbb2f8a4c16751e7f'),
    ('selectors','0.41.0','8322aebea94a6cc288ff884e8a49bdbceef60206c400c6c46d22e62fc4fd91a6'),
    ('tauri-plugin','2.8.0','7ace389bb5d5ac6379af1e50981a7860e254157c8d333627473a2c9d23134047'),
    ('webview2-com','0.39.1','3f89fca7a704cee10dcb3654c1dbb8941d1783132f1917358af75bec37a7d7e6'),
    ('webview2-com-macros','0.8.1','67a921c1b6914c367b2b823cd4cde6f96beec77d30a939c8199bb377cf9b9b54'),
    ('webview2-com-sys','0.39.1','b3a07132775117d6065853d9d1178157b8c90e228de47129d6bce2c7edebedfb'),
)
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):
        raise ValueError('Unexpected source redirect')

def download_verified(url,path,expected):
    parsed=urllib.parse.urlsplit(url)
    if (parsed.scheme!='https' or parsed.netloc not in ('www.python.org','static.crates.io')
            or parsed.query or parsed.fragment or not re.fullmatch(r'[a-f0-9]{64}',expected)):
        raise ValueError('Invalid source URL or digest')
    h=hashlib.sha256()
    total=0
    opener=urllib.request.build_opener(NoRedirect())
    request=urllib.request.Request(url,headers={'User-Agent':'PDF-Minimal source review'})
    with opener.open(request,timeout=60) as response,path.open('xb') as f:
        while chunk:=response.read(1024*1024):
            total+=len(chunk)
            if total>100*1024*1024:
                raise ValueError('Source exceeds size limit')
            h.update(chunk);f.write(chunk)
    if not total or h.hexdigest()!=expected:
        raise ValueError('Source checksum mismatch: '+path.name)
    return total

def sources(lock_path):
    lock=tomllib.loads(lock_path.read_text(encoding='utf-8'))
    exact={(p['name'],p['version']):p.get('checksum') for p in lock['package']
           if p.get('source')=='registry+https://github.com/rust-lang/crates.io-index'}
    yield ('cpython-source/Python-3.15.2.tar.xz',CPYTHON_URL,CPYTHON_SHA)
    for name,version,expected in CRATES:
        if exact.get((name,version))!=expected:
            raise ValueError('Reviewed crate changed: '+name)
        filename=f'{name}-{version}.crate'
        yield ('rust-source/'+filename,f'https://static.crates.io/crates/{name}/{filename}',expected)

def add_supplemental_sources(z,temp):
    plan=list(sources(ROOT/'src-tauri'/'Cargo.lock'))
    records=[]
    for entry,url,expected in plan:
        dest=temp/Path(entry).name
        size=download_verified(url,dest,expected)
        z.write(dest,'supplemental/'+entry)
        dest.unlink()
        records.append({'path':'supplemental/'+entry,'url':url,'sha256':expected,'bytes':size})
        print('Verified supplemental source:',entry,flush=True)
    for p in sorted((ROOT/'third-party-notices').iterdir()):
        if p.is_file() and not p.is_symlink() and p.suffix in ('.md','.txt'):
            z.write(p,'supplemental/notices/'+p.name)
    index={'status':'REVIEW MATERIAL — NOT REDISTRIBUTION CLEARANCE',
           'sources':records,
           'limitations':['CPython upstream source archive is not the complete build input set for the hosted binary.',
                          'Crate archives do not establish inclusion or completeness of all linked components.',
                          'Review native dependencies, platform terms, notices and LGPL obligations separately.']}
    z.writestr('supplemental/INDEX.json',json.dumps(index,indent=2)+'\n')
    return index

def main():
    # Standalone validation only; the review archive is temporary and not uploaded.
    with tempfile.TemporaryDirectory() as td:
        folder=Path(td)
        out=folder/'supplemental.zip'
        with zipfile.ZipFile(out,'x',compression=zipfile.ZIP_STORED) as z:
            index=add_supplemental_sources(z,folder)
        with zipfile.ZipFile(out) as z:
            assert z.testzip() is None
            for row in index['sources']:
                with z.open(row['path']) as f:
                    assert hashlib.file_digest(f,'sha256').hexdigest()==row['sha256']
        print('OK —',len(index['sources']),'pinned supplemental source archives verified; no upload')
if __name__=='__main__': main()
