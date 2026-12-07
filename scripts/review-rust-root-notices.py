# SPDX-License-Identifier: AGPL-3.0-only
"""Collect root license files from exact VCS revisions recorded in locked crates.
Read-only evidence: no archive code execution, no release modification.
"""
import hashlib,io,json,pathlib,re,sys,tarfile,tomllib,urllib.error,urllib.parse,urllib.request,zipfile
P=pathlib.Path
EXPECTED={"macOS-arm64":"96816fdd51df78b8e50c468cbacaa6058e79683a52d19b97889fe412694d8bd3","Windows-x64":"580bf88840cc2a7e3e6ebd6439057e00815901125e95f1b14e6ed8a691e5f520"}
NOTICE=re.compile(r"^(licen[cs]e|copying|copyright|notice|authors|credits)(?:[._ -]|$)",re.I)
def sha(b):return hashlib.sha256(b).hexdigest()
def require(ok,msg):
    if not ok:raise ValueError(msg)
def readurl(url,limit=4*1024*1024):
    req=urllib.request.Request(url,headers={"User-Agent":"PDF-Minimal license evidence review","Accept":"application/vnd.github+json"})
    try:
        with urllib.request.urlopen(req,timeout=25) as r:
            require(urllib.parse.urlsplit(r.geturl()).netloc in ("api.github.com","raw.githubusercontent.com"),"Unexpected source origin")
            data=r.read(limit+1)
        require(len(data)<=limit,"Response too large")
        return data
    except urllib.error.HTTPError as e:
        if e.code==404:return None
        raise
def save(out,relative,data):
    parts=relative.split("/")
    require(all(re.fullmatch(r"[A-Za-z0-9._+-]+",p) and p not in (".","..") for p in parts),"Invalid output path")
    path=out.joinpath(*parts);path.parent.mkdir(parents=True,exist_ok=True)
    if path.exists():require(path.read_bytes()==data,"Conflicting notice")
    else:path.write_bytes(data)
    return {"path":relative,"sha256":sha(data)}
def inspect(z,idx,out,cache):
    result=[]
    supplemental={p["path"]:p for p in idx["supplemental_sources"]["sources"]}
    for row in idx["rust_packages"]:
        if row["notices"]:continue
        stem=row["name"]+"-"+row["version"]
        path="supplemental/rust-source/"+stem+".crate"
        data=z.read(path);require(sha(data)==supplemental[path]["sha256"],"Crate hash mismatch")
        rec={"crate":stem,"license":row["license"],"crate_sha256":sha(data),"notices":[]}
        with tarfile.open(fileobj=io.BytesIO(data),mode="r:gz") as t:
            names={m.name:m for m in t if m.isfile()}
            def get(name):
                m=names.get(stem+"/"+name)
                return t.extractfile(m).read() if m and m.size<=2*1024*1024 else None
            cargo=tomllib.loads(get("Cargo.toml").decode())["package"]
            require(cargo["name"]==row["name"] and cargo["version"]==row["version"],"Crate identity mismatch")
            rec["manifest_license"]=cargo.get("license")
            rec["repository"]=cargo.get("repository")
            vcs=get(".cargo_vcs_info.json")
            for name,m in names.items():
                if NOTICE.match(P(name).name) and m.size<=2*1024*1024:
                    rec["notices"].append(save(out,"crates/"+name,t.extractfile(m).read()))
            # Preserve package README/manifest for exact attribution review.
            for name in ("Cargo.toml","README.md","README","README.txt",".cargo_vcs_info.json"):
                blob=get(name)
                if blob is not None:save(out,"crates/"+stem+"/"+name,blob)
        if not vcs:
            rec["status"]="missing VCS metadata; manual review"
            result.append(rec);continue
        v=json.loads(vcs);commit=v.get("git",{}).get("sha1","");sub=v.get("path_in_vcs","")
        rec["commit"]=commit;rec["path_in_vcs"]=sub
        repo=re.fullmatch(r"https://github\.com/([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+?)(?:\.git)?/?",cargo.get("repository") or "")
        if not repo or not re.fullmatch(r"[0-9a-f]{40}",commit) or v.get("git",{}).get("dirty") or any(p in (".","..") for p in sub.split("/")):
            rec["status"]="unresolved exact upstream mapping";result.append(rec);continue
        name=repo.group(1);key=(name,commit)
        rec["upstream"]="https://github.com/"+name+"/tree/"+commit
        try:
            if key not in cache:
                raw=readurl("https://api.github.com/repos/"+name+"/git/trees/"+commit)
                cache[key]=json.loads(raw)["tree"] if raw else []
            root=cache[key]
            # Collect root licenses and package-level licenses in each ancestor
            # directory. Source headers remain available in exact crate archive.
            dirs=[""]
            if sub:
                parts=sub.split("/")
                dirs.extend("/".join(parts[:i]) for i in range(1,len(parts)+1))
            for folder in dirs:
                if folder:
                    k=(name,commit,folder)
                    if k not in cache:
                        url="https://api.github.com/repos/"+name+"/contents/"+urllib.parse.quote(folder,safe="/")+"?ref="+commit
                        raw=readurl(url)
                        cache[k]=[{"path":x["name"],"type":"blob" if x["type"]=="file" else x["type"]} for x in json.loads(raw)] if raw else []
                    rows=cache[k]
                else:rows=root
                for entry in rows:
                    leaf=entry["path"]
                    if entry["type"]!="blob" or not NOTICE.match(leaf):continue
                    rel=(folder+"/" if folder else "")+leaf
                    if not all(re.fullmatch(r"[A-Za-z0-9._+-]+",p) for p in rel.split("/")):continue
                    url="https://raw.githubusercontent.com/"+name+"/"+commit+"/"+rel
                    k=(name,commit,rel,"file")
                    if k not in cache:cache[k]=readurl(url,2*1024*1024)
                    blob=cache[k]
                    if blob is None:continue
                    item=save(out,"upstream/"+name+"/"+commit+"/"+rel,blob)
                    item["source"]=url
                    rec["notices"].append(item)
            rec["status"]="exact-revision notice candidates collected" if rec["notices"] else "no separate notice found; review source headers"
        except (urllib.error.URLError,TimeoutError,KeyError,ValueError) as e:
            rec["status"]="upstream retrieval incomplete: "+str(e)[:160]
        print(stem,rec["manifest_license"],rec.get("upstream",""),"notice candidates",len(rec["notices"]),rec["status"],flush=True)
        result.append(rec)
    return result
def main():
    src=P(sys.argv[1]);out=P(sys.argv[2]);out.mkdir(parents=True,exist_ok=False)
    cache={};report={}
    for platform,expected in EXPECTED.items():
        path=src/("PDF-Minimal-1.1.0-"+platform+"-sources.zip")
        with path.open("rb") as f:require(hashlib.file_digest(f,"sha256").hexdigest()==expected,"Source ZIP mismatch")
        with zipfile.ZipFile(path) as z:
            idx=json.loads(z.read("SOURCE-INDEX.json"))
            require(idx["build_commit"]=="d96616976b40a75f04c2abff123efffb7bc3b606","Wrong candidate")
            report[platform]=inspect(z,idx,out,cache)
        print(platform,"with notice candidates",sum(bool(r["notices"]) for r in report[platform]),"of",len(report[platform]),flush=True)
    (out/"ROOT-NOTICE-INDEX.json").write_text(json.dumps(report,indent=2,ensure_ascii=True)+"\n")
    print("Review evidence only; inspect attribution and applicability before distribution.",flush=True)
if __name__=="__main__":main()
