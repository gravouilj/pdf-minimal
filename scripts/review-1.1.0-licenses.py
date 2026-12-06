# SPDX-License-Identifier: AGPL-3.0-only
"""Read-only review of the exact 1.1.0 retained source ZIPs. No extraction/execution/network."""
import hashlib
import io
import json
import re
import sys
import tarfile
import zipfile
from pathlib import Path

COMMIT="d96616976b40a75f04c2abff123efffb7bc3b606"
EXPECTED={
    "PDF-Minimal-1.1.0-macOS-arm64-sources.zip":(
        "96816fdd51df78b8e50c468cbacaa6058e79683a52d19b97889fe412694d8bd3",
        "PDF-Minimal-1.1.0-macOS-arm64.dmg",
        "a29f17396815dfb5fa2ace6bf41aa86a8463f4ee863fea1f1ffc8156f72758cd",
        "aarch64-apple-darwin"),
    "PDF-Minimal-1.1.0-Windows-x64-sources.zip":(
        "580bf88840cc2a7e3e6ebd6439057e00815901125e95f1b14e6ed8a691e5f520",
        "PDF-Minimal-1.1.0-Windows-x64.exe",
        "58a3a6edf6004341fdf5841c32be9eb329790c858356f59dcb5e457604128f8c",
        "x86_64-pc-windows-msvc"),
}
def require(condition,message):
    if not condition:
        raise ValueError(message)
def sha_file(path):
    h=hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda:f.read(1024*1024),b""):
            h.update(chunk)
    return h.hexdigest()
def sha_member(z,name):
    h=hashlib.sha256()
    with z.open(name) as f:
        for chunk in iter(lambda:f.read(1024*1024),b""):
            h.update(chunk)
    return h.hexdigest()
def small(z,name,limit=8*1024*1024):
    require(z.getinfo(name).file_size<=limit,"Unexpected member size: "+name)
    return z.read(name)
def markers(data):
    s=data.decode("utf-8",errors="replace").casefold()
    return {k:k.casefold() in s for k in (
        "Microsoft Distributable Code","GNU LESSER GENERAL PUBLIC LICENSE",
        "GNU GENERAL PUBLIC LICENSE","MIT-CMU","FreeType","HarfBuzz",
        "libavif","libjpeg","libtiff","libwebp","OpenJPEG","Little CMS",
        "OpenSSL","libffi","FriBiDi","libimagequant")}
def inspect(path):
    expected,installer,installer_hash,target=EXPECTED[path.name]
    require(path.is_file() and not path.is_symlink(),"Missing regular source file")
    require(sha_file(path)==expected,"Archive hash mismatch: "+path.name)
    with zipfile.ZipFile(path) as z:
        names=z.namelist()
        require(len(names)==len(set(names)),"Duplicate archive members")
        index=json.loads(small(z,"SOURCE-INDEX.json"))
        require(index["version"]=="1.1.0" and index["build_commit"]==COMMIT and index["target"]==target,"Candidate source revision mismatch")
        require(index["candidate"]["path"]==installer and index["candidate"]["sha256"]==installer_hash,"Installer pairing mismatch")
        require(index["python_version"]=="3.15.2","Python version mismatch")
        rows=index["supplemental_sources"]["sources"]
        require(len(rows)==20 and len({r["path"] for r in rows})==20,"Supplemental count mismatch")
        for r in rows:
            require(z.getinfo(r["path"]).file_size==r["bytes"] and sha_member(z,r["path"])==r["sha256"],"Supplemental digest mismatch")
        py=index["python_packages"]
        require(all("sha256" in p for p in py),"Missing Python source record")
        pillow=next(p for p in py if p["name"].lower()=="pillow")
        require(pillow["version"]=="13.0.0","Pillow version mismatch")
        # Only known, hashed archive bytes are parsed; no paths extracted to disk.
        cpython="supplemental/cpython-source/Python-3.15.2.tar.xz"
        with z.open(cpython) as raw:
            with tarfile.open(fileobj=raw,mode="r|xz") as t:
                crt=None
                for m in t:
                    if m.isfile() and m.name.endswith("/PC/crtlicense.txt"):
                        require(m.size<=65536,"Unexpected CRT license size")
                        crt=markers(t.extractfile(m).read())
                        break
                require(crt and crt["Microsoft Distributable Code"],"CRT conditions not found in exact source")
        relevant=[n for n in names if n.startswith("notices/") and not n.endswith("/") and ("cpython/" in n.lower() or "pillow/" in n.lower() or "pypdf/" in n.lower() or "pyinstaller/" in n.lower()) and "/sboms/" not in n]
        result={
            "archive":path.name,"sha256":expected,"build_commit":COMMIT,
            "installer_pairing":installer,"supplemental_verified":len(rows),
            "python_packages":[{k:p.get(k) for k in ("name","version","wheel_sha256","sha256")} for p in py],
            "pillow_notice_markers":{n:markers(small(z,n)) for n in relevant if "pillow/" in n.lower()},
            "cpython_notice_markers":{n:markers(small(z,n)) for n in relevant if "cpython/" in n.lower()},
            "python_notice_paths":relevant,
            "rust_license_expressions":sorted({str(p.get("license")) for p in index["rust_packages"]}),
            "rust_copyleft_or_unknown":[{k:p.get(k) for k in ("name","version","license","source","notices")} for p in index["rust_packages"] if not p.get("license") or re.search("GPL|MPL|EPL|CDDL|LicenseRef",p["license"],re.I)],
            "rust_separate_notice_gaps":[p["name"]+" "+p["version"] for p in index["rust_packages"] if not p["notices"]],
            "npm_runtime_license_records":[{k:p.get(k) for k in ("name","version","license","notices")} for p in index["npm_packages"] if not p["dev"]],
            "worker_native_filenames":index["worker_native_filenames"],
            "codec_versions":index["local_codec_versions"],
            "crt_conditions_in_upstream_source":True,
            "status":"Evidence only — manual legal review still required"
        }
        if target.startswith("aarch64"):
            with zipfile.ZipFile(io.BytesIO(small(z,"homebrew-sources.zip",1024*1024*1024))) as hb:
                hn=hb.namelist()
                require(len(hn)==len(set(hn)),"Duplicate Homebrew members")
                result["homebrew_recipe_paths"]=[n for n in hn if n.startswith("recipes/")]
                result["homebrew_source_paths"]=[n for n in hn if n.startswith("sources/")]
                result["homebrew_libidn_gettext_notices"]={n:markers(small(hb,n)) for n in hn if n.startswith("notices/") and re.search("libidn|gettext",n,re.I) and not n.endswith("/")}
        else:
            require(sha_member(z,"ghostscript-source/ghostpdl-10.08.0.tar.xz")=="94943e3c4adb7115d132b3c28b913672f2e62e6a9d802f7e754e716b1634174a","Ghostscript source mismatch")
        with zipfile.ZipFile(io.BytesIO(small(z,"application-source.zip",64*1024*1024))) as app:
            require(b"pypdf==7.2.0" in app.read("engine/requirements.txt"),"Application dependency mismatch")
            require(b"Pillow==13.0.0" in app.read("engine/requirements.txt"),"Application dependency mismatch")
            require(b"GNU AFFERO GENERAL PUBLIC LICENSE" in app.read("LICENSE"),"Application license mismatch")
        return result
def main():
    if len(sys.argv)!=2:
        raise SystemExit("Usage: python3 scripts/review-1.1.0-licenses.py DIRECTORY_CONTAINING_BOTH_SOURCE_ZIPS")
    base=Path(sys.argv[1])
    print(json.dumps({"candidate":COMMIT,"results":[inspect(base/name) for name in EXPECTED]},indent=2,ensure_ascii=True))
if __name__=="__main__":
    main()
