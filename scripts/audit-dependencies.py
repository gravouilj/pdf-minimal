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
from datetime import date, datetime, timezone
ROOT=Path(__file__).resolve().parents[1]
# Reviewed on 2026-12-05 against RustSec and the exact OSV advisory revisions.
# These are INFO/unmaintained notices, not reports of a specific vulnerability.
# A changed version, advisory revision, missing revision or expired review blocks.
# Do not add a vulnerability here. Reassess transitive upstream migrations before renewal.
REVIEW_UNTIL=date(2027,1,5)
REVIEWED_MAINTENANCE={
    ('crates.io','chrono','0.4.45','RUSTSEC-2026-0543'): (
        '2026-11-17T10:15:02.344223779Z',
        'Unmaintained; transitive via serde_with. Track upstream migration to jiff/time.'),
    ('crates.io','zbus_names','4.3.5','RUSTSEC-2026-0371'): (
        '2026-10-17T15:30:02.407875527Z',
        'Standalone crate retired; transitive via zbus 5; track migration to zbus 6.'),
    ('crates.io','zvariant','5.15.1','RUSTSEC-2026-0370'): (
        '2026-10-17T15:30:02.390032532Z',
        'Standalone crate retired; transitive via zbus 5; track migration to zbus 6.'),
    ('crates.io','zvariant_derive','5.15.1','RUSTSEC-2026-0372'): (
        '2026-10-17T15:30:02.394812511Z',
        'Standalone crate retired; transitive via zbus 5; track migration to zbus 6.'),
}
def classify(row,item,today):
    ecosystem,name,version=row
    advisory=item['id']
    finding={'ecosystem':ecosystem,'name':name,'version':version,
             'advisory':advisory,'modified':item.get('modified')}
    review=REVIEWED_MAINTENANCE.get((*row,advisory))
    if review and today<REVIEW_UNTIL and item.get('modified')==review[0]:
        finding.update({'classification':'reviewed-maintenance-warning',
                        'reason':review[1],'review_until':REVIEW_UNTIL.isoformat(),
                        'reference':'https://rustsec.org/advisories/'+advisory+'.html'})
        return False,finding
    return True,finding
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
    warnings=[]
    today=datetime.now(timezone.utc).date()
    for i in range(0,len(rows),80):
        batch=rows[i:i+80]
        for (ecosystem,name,version),response in zip(batch,query(batch)):
            for item in response.get('vulns',[]):
                blocking,finding=classify((ecosystem,name,version),item,today)
                (findings if blocking else warnings).append(finding)
    print(json.dumps({'checked':len(rows),'findings':findings,'reviewed_maintenance_warnings':warnings},indent=2),flush=True)
    print('Scope: exact Python packages and npm/Cargo registry locks, including build tools and unused platform entries; OSV coverage is incomplete. Native codecs, CPython, Ghostscript, OS SDKs and distribution terms require separate review.')
    if warnings:
        print('Reviewed maintenance warnings remain open; review upstream migrations before publication and before expiry.')
    if findings:
        raise SystemExit('Advisories detected: review applicability and fixes before building; do not silently ignore.')
if __name__=='__main__':
    main()
