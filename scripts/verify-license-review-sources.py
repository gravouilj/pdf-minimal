# SPDX-License-Identifier: AGPL-3.0-only
"""Verify public upstream source hashes and license files; no extraction or upload."""
import hashlib
import pathlib
import tarfile
import tempfile
import urllib.request
ROOT=pathlib.Path(__file__).resolve().parents[1]
NOTICES=ROOT/"review/1.1.0/notices"
CRATES=[["cssparser","0.38.0","11119743ad110e8c1bdccd930d7f5c30c99e5fc76a7b63ec9807e84eef0c5f59"],["cssparser-macros","0.7.1","d045de693cb712d0b22c6a64be5b953f67b3ce00ab5ad3dd5d8b441886ab8e1a"],["dtoa-short","0.3.5","cd1511a7b6a56299bd043a9c167a6d2bfb37bf84a6dfceaba651168adfb43c87"],["option-ext","0.2.0","04744f49eae99ab78e0d5c0b603ab218f515ea8cfe5a456d7629ad883a3b6e7d"],["selectors","0.41.0","8322aebea94a6cc288ff884e8a49bdbceef60206c400c6c46d22e62fc4fd91a6"]]
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):
        raise ValueError("Unexpected redirect")
def download(url,dest,digest):
    h=hashlib.sha256()
    size=0
    with urllib.request.build_opener(NoRedirect()).open(urllib.request.Request(url,headers={"User-Agent":"PDF-Minimal source review"}),timeout=90) as r,dest.open("xb") as f:
        while chunk:=r.read(1024*1024):
            size+=len(chunk)
            if size>100*1024*1024:
                raise ValueError("Source exceeds limit")
            h.update(chunk)
            f.write(chunk)
    if h.hexdigest()!=digest:
        raise ValueError("Source hash mismatch: "+dest.name)
    print("Verified",dest.name,digest,flush=True)
def compare(t,member,local):
    m=t.getmember(member)
    if not m.isfile() or m.size>1024*1024:
        raise ValueError("Invalid license member")
    data=t.extractfile(m).read()
    expected=(NOTICES/local).read_bytes()
    if data!=expected:
        raise ValueError("Tag/tarball notice differs: "+member)
    print("Exact notice match",member,flush=True)
def main():
    with tempfile.TemporaryDirectory() as d:
        base=pathlib.Path(d)
        for name,version,digest in CRATES:
            stem=name+"-"+version
            p=base/(stem+".crate")
            download("https://static.crates.io/crates/"+name+"/"+p.name,p,digest)
            with tarfile.open(p,"r:gz") as t:
                m=t.getmember(stem+"/Cargo.toml")
                if not m.isfile() or m.size>1024*1024:
                    raise ValueError("Invalid crate manifest")
                import tomllib
                package=tomllib.loads(t.extractfile(m).read().decode())["package"]
                if package["name"]!=name or package["version"]!=version or package["license"]!="MPL-2.0":
                    raise ValueError("Unexpected crate metadata: "+stem)
                print("MPL-2.0 manifest confirmed",stem,flush=True)
        for stem,digest,files in [
            ("gettext-1.0","85d99b79c981a404874c02e0342176cf75c7698e2b51fe41031cf6526d974f1a",[("gettext-runtime/intl/COPYING.LIB","gettext-1.0-LGPL-2.1.txt"),("gettext-runtime/intl/version.c","gettext-1.0-libintl-version.c.txt")]),
            ("libidn-1.44","499608bab3a65650a0ea52888c13a8deebe3f71408e319acd9ec52e02eb13959",[("COPYING.LESSERv3","libidn-1.44-LGPL-3.0.txt"),("COPYING","libidn-1.44-GPL-3.0.txt"),("COPYINGv2","libidn-1.44-GPL-2.0.txt")])]:
            p=base/(stem+".tar.gz")
            download("https://ftp.gnu.org/gnu/"+stem.rsplit("-",1)[0]+"/"+p.name,p,digest)
            with tarfile.open(p,"r:gz") as t:
                for member,local in files:
                    compare(t,stem+"/"+member,local)
    print("Public source/notice review checks passed. Not legal clearance.")
if __name__=="__main__":
    main()
