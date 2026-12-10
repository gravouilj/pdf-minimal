# SPDX-License-Identifier: AGPL-3.0-only
"""Inspect native libraries in the exact retained Mac worker without running it.
No compilation, release changes, or execution of the installer or worker.
"""
import hashlib,json,os,pathlib,re,subprocess,sys,urllib.parse,urllib.request,zipfile
P=pathlib.Path
EXPECTED={"PDF-Minimal-1.1.0-macOS-arm64.dmg":"a29f17396815dfb5fa2ace6bf41aa86a8463f4ee863fea1f1ffc8156f72758cd",
"PDF-Minimal-1.1.0-macOS-arm64-sources.zip":"96816fdd51df78b8e50c468cbacaa6058e79683a52d19b97889fe412694d8bd3"}
def require(ok,msg):
    if not ok:raise ValueError(msg)
def digest(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def run(*a,**kw):
    return subprocess.run(list(map(str,a)),check=True,text=True,timeout=180,**kw)
def verify_input(src):
    for n,h in EXPECTED.items():require(digest(src/n)==h,"Retained asset mismatch "+n)
    with zipfile.ZipFile(src/"PDF-Minimal-1.1.0-macOS-arm64-sources.zip") as z:
        idx=json.loads(z.read("SOURCE-INDEX.json"))
        require(idx["build_commit"]=="d96616976b40a75f04c2abff123efffb7bc3b606","Wrong candidate")
        return idx
def prepare(src,work):
    idx=verify_input(src);work.mkdir(parents=True,exist_ok=False)
    wheel_dir=work/"wheels";wheel_dir.mkdir()
    # Install only the locked wheel versions needed to read the CArchive,
    # after checking the exact hashes from the original build manifest.
    selected={"pyinstaller","altgraph","macholib","packaging"}
    wheels=[]
    for row in idx["python_packages"]:
        if row["name"].lower() not in selected:continue
        u=urllib.parse.urlsplit(row["wheel"])
        require(u.scheme=="https" and u.netloc=="files.pythonhosted.org" and not u.query and not u.fragment,"Unexpected wheel origin")
        n=u.path.rsplit("/",1)[-1]
        require(re.fullmatch(r"[A-Za-z0-9_.+-]+\.whl",n),"Unexpected wheel filename")
        with urllib.request.urlopen(row["wheel"],timeout=60) as r:
            require(urllib.parse.urlsplit(r.geturl()).netloc=="files.pythonhosted.org","Unexpected wheel redirect")
            data=r.read(100*1024*1024+1)
        require(len(data)<=100*1024*1024 and hashlib.sha256(data).hexdigest()==row["wheel_sha256"],"Wheel hash mismatch")
        p=wheel_dir/n;p.write_bytes(data);wheels.append(p)
    require(len(wheels)==len(selected),"Incomplete archive reader dependencies")
    run(sys.executable,"-m","venv",work/"venv")
    py=work/"venv/bin/python"
    run(py,"-m","pip","install","--no-deps","--no-index",*wheels)
    run(py,P(__file__).resolve(),"inspect",src,work)
def inspect(src,work):
    from PyInstaller.archive.readers import CArchiveReader
    idx=verify_input(src)
    mount=work/"mounted";mount.mkdir()
    run("hdiutil","attach","-readonly","-nobrowse","-mountpoint",mount,src/"PDF-Minimal-1.1.0-macOS-arm64.dmg")
    try:
        runtime=mount/"PDF Minimal.app/Contents/Resources/runtime"
        worker=runtime/"pdf-worker"
        reader=CArchiveReader(str(worker))
        result={"candidate":idx["build_commit"],"worker_sha256":digest(worker),"native":[]}
        out=work/"native";out.mkdir()
        expected=set(idx["worker_native_filenames"])
        seen=set()
        aliases=0
        for number,name in enumerate(sorted(reader.toc)):
            normalized=name.replace("\\","/")
            leaf=pathlib.PurePosixPath(normalized).name
            # Same selection rule as the build's inspect-worker.py.
            if not (re.search(r"\.(?:dylib|dll|pyd|so)(?:\.\d+)*$",leaf,re.I) or normalized.endswith("/Python")):continue
            require(leaf in expected and re.fullmatch(r"[A-Za-z0-9_.+-]+",leaf),"Unexpected native entry")
            seen.add(leaf)
            data=reader.extract(name)
            kind=reader.toc[name][-1]
            row={"entry":normalized,"name":leaf,"type":kind,"sha256":hashlib.sha256(data).hexdigest(),"links":[],"version_evidence":[]}
            # PyInstaller has symbolic-link entries (type n), not just Mach-O
            # binaries; preserve their target as text, never follow it.
            if kind=="n":
                require(len(data)<=4096,"Unexpected alias length")
                row["alias_target"]=data.decode("utf-8").rstrip("\x00")
                aliases+=1
                result["native"].append(row)
                continue
            # Multiple framework paths can share a basename. Extract to a
            # unique indexed file, never to an archive-supplied path.
            p=out/(str(number)+"-"+leaf);p.write_bytes(data)
            row["links"]=[x.strip() for x in run("otool","-L",p,capture_output=True).stdout.splitlines()[1:]]
            if re.search(r"crypto|ssl|lzma|zstd|imaging|avif|jpeg|lcms|tiff|webp|xcb|zlib|decimal|expat|ffi|bz2|Python",leaf,re.I):
                lines=run("strings","-a",p,capture_output=True).stdout.splitlines()
                pat=r"OpenSSL [0-9]+\.[0-9]+\.[0-9]+|(?:libjpeg-turbo|libtiff|Little CMS|libpng|libwebp|libavif|liblzma|XZ Utils|zlib-ng|Zstandard|libexpat|libffi|libmpdec|bzip2)[ /:-]+[0-9]+\.[0-9]+"
                row["version_evidence"]=sorted({x[:300] for x in lines if re.search(pat,x,re.I)})[:40]
                if row["version_evidence"] or re.search(r"crypto|ssl",leaf,re.I):
                    print("Version evidence",normalized,json.dumps(row["version_evidence"]),flush=True)
            result["native"].append(row)
        require(seen==expected,"Native inventory mismatch: "+str(sorted(expected-seen)))
        print("Native archive records",len(result["native"]),"aliases",aliases,"unique filenames",len(seen),flush=True)
        result["status"]="Observed native files, load commands and version strings only. Source recipe names are not binary provenance proof."
        report=work/"NATIVE-EVIDENCE.json"
        report.write_text(json.dumps(result,indent=2,ensure_ascii=True)+"\n")
        print("Exact Mac worker native inventory matched",len(seen),"entries",flush=True)
    finally:
        run("hdiutil","detach",mount)
if __name__=="__main__":
    action=sys.argv[1]
    src=P(sys.argv[2]).resolve();work=P(sys.argv[3]).resolve()
    require(sys.platform=="darwin" and os.uname().machine=="arm64","Native Apple Silicon runner required")
    if action=="prepare":prepare(src,work)
    elif action=="inspect":inspect(src,work)
    else:raise ValueError("Unexpected action")
