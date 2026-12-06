# SPDX-License-Identifier: AGPL-3.0-only
"""Collect candidate-bound notice evidence without changing any retained file.
Only extracts public upstream notice text into an isolated output directory.
No execution of archive members and no release mutation.
"""
import hashlib
import io
import json
import pathlib
import re
import sys
import tarfile
import urllib.parse
import urllib.request
import zipfile

P=pathlib.Path
EXPECTED={
    "macOS-arm64":"96816fdd51df78b8e50c468cbacaa6058e79683a52d19b97889fe412694d8bd3",
    "Windows-x64":"580bf88840cc2a7e3e6ebd6439057e00815901125e95f1b14e6ed8a691e5f520",
}
WHEELS={
    "macOS-arm64":"04a63720f79e22fd54d897c233a68314c50ca0603360f54ce2bd5db8f0f43782",
    "Windows-x64":"d4737f50d23ddd11d6685faacbb9252887dde0bc7997127757247983d74399d6",
}
NOTICE=re.compile(r"^(licen[cs]e|copying|copyright|notice|authors|credits)(?:[._ -]|$)",re.I)
def require(ok,msg):
    if not ok: raise ValueError(msg)
def digest(data): return hashlib.sha256(data).hexdigest()
def filehash(p):
    with p.open("rb") as f: return hashlib.file_digest(f,"sha256").hexdigest()
def safe(part):
    require(bool(re.fullmatch(r"[A-Za-z0-9._+-]+",part)) and part not in (".",".."),"Unsafe path "+part)
    return part
def write(out,relative,data):
    p=out.joinpath(*(safe(x) for x in relative.split("/")))
    require(not p.exists(),"Duplicate output "+relative)
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_bytes(data)
    return {"path":relative,"sha256":digest(data)}
def wheel_download(item):
    url=item["wheel"]
    u=urllib.parse.urlsplit(url)
    require(u.scheme=="https" and u.netloc=="files.pythonhosted.org" and not u.query and not u.fragment,"Unexpected wheel origin")
    with urllib.request.urlopen(url,timeout=60) as r:
        require(urllib.parse.urlsplit(r.geturl()).netloc=="files.pythonhosted.org","Unexpected redirect")
        data=r.read(100*1024*1024+1)
    require(len(data)<=100*1024*1024 and digest(data)==item["wheel_sha256"],"Wheel mismatch")
    return data
def inspect(platform,p,out):
    require(filehash(p)==EXPECTED[platform],"Source archive mismatch")
    report={"platform":platform,"source_archive_sha256":EXPECTED[platform],"rust":[],"pillow":{}}
    with zipfile.ZipFile(p) as z:
        idx=json.loads(z.read("SOURCE-INDEX.json"))
        require(idx["build_commit"]=="d96616976b40a75f04c2abff123efffb7bc3b606","Wrong candidate")
        supplemental={x["path"]:x for x in idx["supplemental_sources"]["sources"]}
        for row in idx["rust_packages"]:
            if row["notices"]: continue
            stem=safe(row["name"])+"-"+safe(row["version"])
            member="supplemental/rust-source/"+stem+".crate"
            require(member in supplemental,"Missing supplemental crate "+stem)
            data=z.read(member)
            require(digest(data)==supplemental[member]["sha256"],"Crate hash mismatch")
            notices=[]; candidates=[]
            with tarfile.open(fileobj=io.BytesIO(data),mode="r:gz") as t:
                for m in t:
                    if not m.isfile() or m.size>2*1024*1024: continue
                    parts=m.name.split("/")
                    if len(parts)<2 or parts[0]!=stem: continue
                    if NOTICE.match(parts[-1]):
                        notices.append(write(out,platform+"/rust/"+stem+"/"+"/".join(parts[1:]),t.extractfile(m).read()))
                    elif parts[-1].lower().startswith("readme") or parts[-1]=="Cargo.toml":
                        candidates.append(m.name)
            report["rust"].append({"name":stem,"declared_license":row["license"],"source_sha256":digest(data),"notices":notices,"other_review_paths":candidates,"status":"notice candidates collected" if notices else "manual header/README review still needed"})
            print(platform,stem,"notice files",len(notices),flush=True)
        py=next(x for x in idx["python_packages"] if x["name"].lower()=="pillow")
        require(py["wheel_sha256"]==WHEELS[platform],"Unexpected Pillow wheel")
        w=wheel_download(py)
        with zipfile.ZipFile(io.BytesIO(w)) as wheel:
            license_paths=[x for x in wheel.namelist() if ".dist-info/licenses/" in x and not x.endswith("/")]
            require(license_paths,"Missing Pillow wheel notice")
            entries=[]
            for n in license_paths:
                require(wheel.getinfo(n).file_size<=2*1024*1024,"Unexpected notice size")
                data=wheel.read(n)
                entries.append(write(out,platform+"/pillow/"+n,data))
                archived=z.read("notices/python/pillow/LICENSE") if n.endswith("/LICENSE") else None
                if archived is not None: require(data==archived,"Pillow wheel and retained notice differ")
            sboms=[]
            for n in wheel.namelist():
                if ".dist-info/sboms/" in n and n.endswith(".json"):
                    obj=json.loads(wheel.read(n))
                    sboms.extend({k:c[k] for k in ("name","version","licenses") if k in c} for c in obj.get("components",[]))
            report["pillow"]={"wheel_sha256":digest(w),"notices":entries,"sbom_components":sboms,
                "status":"verified wheel notices; SBOM does not establish actual binary inclusion"}
        print(platform,"Pillow notice matches exact wheel",flush=True)
    return report
def main():
    source=P(sys.argv[1]);out=P(sys.argv[2]);out.mkdir(parents=True,exist_ok=False)
    reports=[inspect(k,source/("PDF-Minimal-1.1.0-"+k+"-sources.zip"),out) for k in EXPECTED]
    (out/"REVIEW-INDEX.json").write_text(json.dumps(reports,indent=2,ensure_ascii=True)+"\n")
    for r in reports:
        print(r["platform"],"separate notice gaps originally",len(r["rust"]),"with source notice candidates",sum(bool(x["notices"]) for x in r["rust"]),flush=True)
    print("NOTICE EVIDENCE COLLECTED — no compliance or publication authorization",flush=True)
if __name__=="__main__": main()
