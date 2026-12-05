# SPDX-License-Identifier: AGPL-3.0-only
"""Query OSV for exact installed Python and locked npm/Cargo versions. Build-time only."""
import importlib.metadata as md
import json
import re
import sys
import time
import tomllib
import urllib.error
import urllib.request
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def packages():
    result=set()
    for d in md.distributions():
        n=d.metadata.get('Name')
        if n and d.version:
            result.add(('PyPI',re.sub(r'[-_.]+','-',n).lower(),d.version))
    lock=json.loads((ROOT/'package-lock.json').read_text(encoding='utf-8'))
    for path,p in lock['packages'].items():
        if not path or 'node_modules/' not in path:
            continue
        if not p.get('version') or not p.get('resolved','').startswith('https://registry.npmjs.org/'):
            raise RuntimeError('Unrecognized npm package source: '+path)
        result.add(('npm',p.get('name') or path.rsplit('node_modules/',1)[-1],p['version']))
    cargo=tomllib.loads((ROOT/'src-tauri'/'Cargo.lock').read_text(encoding='utf-8'))
    for p in cargo['package']:
        if not p.get('source'):
            continue
        if p['source']!='registry+https://github.com/rust-lang/crates.io-index':
            raise RuntimeError('Unrecognized Cargo package source: '+p['name'])
        result.add(('crates.io',p['name'],p['version']))
    return sorted(result)
def query(rows):
    body=json.dumps({'queries':[{'package':{'ecosystem':e,'name':n},'version':v} for e,n,v in rows]}).encode()
    for attempt in range(3):
        try:
            request=urllib.request.Request('https://api.osv.dev/v1/querybatch',data=body,headers={'Content-Type':'application/json'},method='POST')
            with urllib.request.urlopen(request,timeout=45) as r:
                response=json.load(r)
            results=response['results']
            if len(results)!=len(rows):
                raise RuntimeError('OSV returned an incomplete batch')
            # Do not silently drop paginated results.
            if any(x.get('next_page_token') for x in results):
                raise RuntimeError('OSV results require pagination; review the reported dependency set')
            return results
        except (urllib.error.URLError,TimeoutError) as e:
            if attempt==2:
                raise RuntimeError('Dependency advisory service unavailable; do not proceed without review') from e
            time.sleep(2**attempt)
def main():
    rows=packages()
    findings=[]
    for i in range(0,len(rows),80):
        batch=rows[i:i+80]
        for (ecosystem,name,version),response in zip(batch,query(batch)):
            for item in response.get('vulns',[]):
                findings.append({'ecosystem':ecosystem,'name':name,'version':version,'advisory':item['id']})
    print(json.dumps({'checked':len(rows),'findings':findings},indent=2),flush=True)
    print('Scope: exact Python packages and npm/Cargo registry locks, including build tools and unused platform entries; OSV coverage is incomplete. Native codecs, CPython, Ghostscript, OS SDKs and distribution terms require separate review.')
    if findings:
        raise SystemExit('Advisories detected: review applicability and fixes before building; do not silently ignore.')
if __name__=='__main__':
    main()
