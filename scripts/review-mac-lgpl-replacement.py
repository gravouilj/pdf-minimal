# SPDX-License-Identifier: AGPL-3.0-only
"""Test modified GNU shared libraries against the exact retained Mac candidate.
Use an isolated CI work directory, never /Applications or the original DMG.
No release writes, security bypasses, or dependency upgrades.
"""
import hashlib
import io
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import time
import plistlib
import tarfile
import zipfile

P=pathlib.Path
EXPECTED={
    "PDF-Minimal-1.1.0-macOS-arm64.dmg":"a29f17396815dfb5fa2ace6bf41aa86a8463f4ee863fea1f1ffc8156f72758cd",
    "PDF-Minimal-1.1.0-macOS-arm64-sources.zip":"96816fdd51df78b8e50c468cbacaa6058e79683a52d19b97889fe412694d8bd3",
}
SOURCES={
    "gettext-1.0":("85d99b79c981a404874c02e0342176cf75c7698e2b51fe41031cf6526d974f1a","gettext-runtime/intl/version.c","libintl.8.dylib"),
    "libidn-1.44":("499608bab3a65650a0ea52888c13a8deebe3f71408e319acd9ec52e02eb13959","lib/version.c","libidn.12.dylib"),
}
def run(*args, cwd=None, env=None, capture=False, timeout=600):
    print("+", " ".join(map(str,args)),flush=True)
    try:
        return subprocess.run(list(map(str,args)),cwd=cwd,env=env,check=True,text=True,
            capture_output=capture,timeout=timeout)
    except subprocess.CalledProcessError as exc:
        if capture:
            print("Captured stdout:",(exc.stdout or "")[-8000:],flush=True)
            print("Captured stderr:",(exc.stderr or "")[-8000:],flush=True)
        raise
def digest(p):
    with p.open("rb") as f: return hashlib.file_digest(f,"sha256").hexdigest()
def require(ok,msg):
    if not ok: raise RuntimeError(msg)
def deps(p):
    out=run("otool","-L",p,capture=True).stdout
    return [(x.strip().split(" (compatibility version")[0],re.search(r"compatibility version ([\d.]+)",x).group(1)) for x in out.splitlines()[1:] if " (compatibility version " in x]
def own(p):
    return run("otool","-D",p,capture=True).stdout.splitlines()[1].strip()
def libversion(p):
    name=own(p)
    rows=[v for n,v in deps(p) if n==name]
    require(len(rows)==1,"No unique install-name version")
    return tuple(map(int,rows[0].split(".")))
def isolated_env():
    e=os.environ.copy()
    for k in list(e):
        if k.startswith(("DYLD_","GS_")) or k in ("GH_TOKEN","GITHUB_TOKEN","PYTHONPATH","PYTHONHOME","LD_LIBRARY_PATH","CPATH","LIBRARY_PATH","CFLAGS","CPPFLAGS","LDFLAGS","PKG_CONFIG_PATH"):
            e.pop(k,None)
    return e
def prepare_sources(archive,work):
    # The outer archive and inner exact upstream tarballs are pinned. No execution
    # of Homebrew recipes, no use of unreviewed newer system library versions.
    with zipfile.ZipFile(archive) as z:
        with zipfile.ZipFile(io.BytesIO(z.read("homebrew-sources.zip"))) as hb:
            for stem,(sha,src,name) in SOURCES.items():
                paths=[n for n in hb.namelist() if n.startswith("sources/"+stem+"/") and n.endswith("-"+stem+".tar.gz")]
                require(len(paths)==1,"Missing source "+stem)
                p=work/(stem+".tar.gz")
                with hb.open(paths[0]) as inp,p.open("xb") as out: shutil.copyfileobj(inp,out)
                require(digest(p)==sha,"Source mismatch "+stem)
                with tarfile.open(p,"r:gz") as t: t.extractall(work,filter="data")
                f=work/stem/src
                marker="PDFMINIMAL_LGPL_MODIFIED_"+stem
                # A non-ABI-changing constructor gives positive evidence that
                # the modified library is loaded by the shipped executable.
                with f.open("a",encoding="utf-8") as out:
                    out.write('\n/* PDF Minimal isolated LGPL review: additional diagnostic only. */\n#include <unistd.h>\n__attribute__((constructor)) static void pdfminimal_review_marker(void) {\n  static const char message[] = "'+marker+'\\n";\n  (void) write(2, message, sizeof(message)-1);\n}\n')
                print("Verified source and appended diagnostic constructor:",stem,flush=True)
def build(work,stem,prefix):
    source=work/stem
    e=isolated_env()
    # Restrict dependency discovery to the explicit review prefix and SDK.
    e.update(CC="/usr/bin/clang",CFLAGS="-O2 -arch arm64",MACOSX_DEPLOYMENT_TARGET="13.0",
             CPPFLAGS="-I"+str(prefix/"include"),LDFLAGS="-L"+str(prefix/"lib"),
             PKG_CONFIG_PATH=str(prefix/"lib/pkgconfig"))
    if stem.startswith("gettext"):
        # intl/configure alone does not generate gettext-runtime/config.h.
        # The parent configures intl via AC_CONFIG_SUBDIRS([intl]).
        cwd=source/"gettext-runtime"
        flags=["--enable-shared","--disable-static","--without-libiconv-prefix","--without-libunistring-prefix","--disable-java","--disable-csharp"]
    else:
        cwd=source
        # The retained libidn does not link dynamically to libintl. Build
        # this experimental ABI-compatible replacement without NLS so it
        # cannot accidentally pick up the previously compiled gettext.
        flags=["--enable-shared","--disable-static","--disable-java","--disable-csharp","--disable-nls","--without-libintl-prefix","--without-libiconv-prefix"]
    run("./configure","--prefix="+str(prefix),*flags,cwd=cwd,env=e)
    if stem.startswith("gettext"):
        require((cwd/"config.h").is_file() and (cwd/"intl/Makefile").is_file(),"Parent runtime configuration incomplete")
        run("make","-j4","-C","intl",cwd=cwd,env=e)
        run("make","-C","intl","install",cwd=cwd,env=e)
    else:
        # Match the order of the upstream top-level SUBDIRS: gl lib/gl lib.
        for directory in ("gl","lib/gl","lib"):
            run("make","-j4","-C",directory,cwd=cwd,env=e)
        run("make","-C","lib","install",cwd=cwd,env=e)
    p=prefix/"lib"/SOURCES[stem][2]
    require(p.is_file(),"Expected ABI library not built: "+str(p))
    return p.resolve()
def gs_test(gsroot,work,label,marker=None):
    e=isolated_env()
    e["PATH"]="/usr/bin:/bin:/usr/sbin:/sbin"
    e["GS_LIB"]=os.pathsep.join(str(gsroot/x) for x in ("Resource/Init","Resource","lib","fonts","iccprofiles") if (gsroot/x).is_dir())
    e["FONTCONFIG_FILE"]=str(gsroot/"fonts.conf")
    e["FONTCONFIG_PATH"]=str(gsroot)
    # Tiny synthetic page, first generate a PDF then pass it through pdfwrite.
    ps=work/(label+".ps")
    ps.write_text("%!PS-Adobe-3.0\n/Helvetica findfont 18 scalefont setfont\n72 720 moveto (PDF Minimal LGPL review) show\nshowpage\n")
    gs=gsroot/"bin/gs"
    one=work/(label+"-input.pdf")
    two=work/(label+"-output.pdf")
    for inp,out in [(ps,one),(one,two)]:
        r=run(gs,"-dSAFER","-dBATCH","-dNOPAUSE","-sDEVICE=pdfwrite","-sOutputFile="+str(out),"-f",inp,env=e,capture=True,timeout=90)
        print(r.stdout[-2000:],r.stderr[-2000:],flush=True)
        require(out.is_file() and out.stat().st_size>100 and out.read_bytes().startswith(b"%PDF-"),"Invalid generated PDF")
        for expected in ([marker] if isinstance(marker,str) else marker or []):
            require(expected in r.stderr,"Modified library did not report loading: "+expected)
    print("Ghostscript PDF generation/compression passed:",label,flush=True)
def replace(gsroot,source,name):
    bin=gsroot/"bin"; dest=bin/name
    require(dest.is_file() and not dest.is_symlink(),"Missing original dylib")
    oldver=libversion(dest);newver=libversion(source)
    require(newver>=oldver,"Incompatible dylib version")
    oldhash=digest(dest)
    original_deps={P(n).name for n,v in deps(dest) if n!=own(dest)}
    print("Original dependencies:",name,deps(dest),flush=True)
    print("Rebuilt dependencies:",name,deps(source),flush=True)
    shutil.copy2(source,dest)
    dest.chmod(dest.stat().st_mode|0o200)
    identity=own(dest)
    for dep,v in deps(dest):
        if dep==identity: continue
        if dep.startswith(("/usr/lib/","/System/Library/")): continue
        basename=P(dep).name
        require(basename in original_deps and (bin/basename).is_file(),"Unexpected rebuilt dependency "+dep)
        run("install_name_tool","-change",dep,"@loader_path/"+basename,dest)
    run("install_name_tool","-id","@loader_path/"+name,dest)
    run("codesign","--force","--sign","-",dest)
    run("codesign","--verify","--strict",dest)
    require(digest(dest)!=oldhash,"Library was not changed")
    print("Modified isolated dylib",name,"old",oldhash,"new",digest(dest),flush=True)
def pdf_fixture(path):
    # A deterministic, one-page RGB image PDF, uncompressed on purpose.
    # No extra Python dependencies, no private documents.
    width=height=800
    pixels=bytes([40,90,160])*(width*height)
    stream=b"q 400 0 0 400 0 0 cm /Im0 Do Q\n"
    objects=[
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 400 400] /Resources << /XObject << /Im0 4 0 R >> >> /Contents 5 0 R >>",
        b"<< /Type /XObject /Subtype /Image /Width 800 /Height 800 /ColorSpace /DeviceRGB /BitsPerComponent 8 /Length "+str(len(pixels)).encode()+b" >>\nstream\n"+pixels+b"\nendstream",
        b"<< /Length "+str(len(stream)).encode()+b" >>\nstream\n"+stream+b"endstream",
    ]
    data=bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
    offsets=[0]
    for n,obj in enumerate(objects,1):
        offsets.append(len(data))
        data.extend(str(n).encode()+b" 0 obj\n"+obj+b"\nendobj\n")
    xref=len(data)
    data.extend(("xref\n0 "+str(len(offsets))+"\n0000000000 65535 f \n").encode())
    for offset in offsets[1:]:
        data.extend(f"{offset:010d} 00000 n \n".encode())
    data.extend(f"trailer\n<< /Size {len(offsets)} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode())
    path.write_bytes(data)
def test_complete_copy(original,work,replacements):
    app=work/"Modified PDF Minimal.app"
    run("ditto",original,app)
    runtime=app/"Contents/Resources/runtime"
    gsroot=runtime/"ghostscript"
    worker=runtime/"pdf-worker"
    original_runtime=original/"Contents/Resources/runtime"
    worker_hash=digest(original_runtime/"pdf-worker")
    gs_hash=digest(original_runtime/"ghostscript/bin/gs")
    for name,p in replacements.items():
        dest=gsroot/"bin"/name
        shutil.copy2(p,dest)
        require(digest(dest)==digest(p),"Replacement copy mismatch")
        run("codesign","--verify","--strict",dest)
    # Same local ad-hoc signing method as original build.sh. No platform
    # security preferences, library validation or SIP settings changed.
    run("codesign","--force","--sign","-",app)
    run("codesign","--verify","--deep","--strict",app)
    require(digest(worker)==worker_hash and digest(gsroot/"bin/gs")==gs_hash,
            "Original worker or Ghostscript executable changed")
    markers=["PDFMINIMAL_LGPL_MODIFIED_"+stem for stem in SOURCES]
    gs_test(gsroot,work,"combined-in-app",markers)
    e=isolated_env()
    e.update(PATH="/usr/bin:/bin:/usr/sbin:/sbin",
             PDFMINIMAL_BUNDLED_GS=str(gsroot/"bin/gs"),
             PDFMINIMAL_GS_ROOT=str(gsroot))
    def call(request):
        result=subprocess.run([str(worker)],input=json.dumps(request),text=True,
            capture_output=True,env=e,check=True,timeout=120)
        response=json.loads(result.stdout)
        require(response.get("ok") is True,"Frozen worker error: "+str(response))
        return response
    require(call({"op":"status"}).get("engine") is True,"Bundled engine unavailable")
    inp=work/"worker-input.pdf"
    out=work/"worker-compressed.pdf"
    pdf_fixture(inp)
    before=digest(inp)
    result=call({"op":"compress","paths":[str(inp)],"destination":str(out),"level":"maximum"})
    require(result.get("saved") is True and out.is_file(),"Worker did not save compressed result")
    require(out.stat().st_size<inp.stat().st_size and digest(inp)==before,"Unexpected size or original changed")
    require(call({"op":"inspect","paths":[str(out)]}).get("pages")==1,"Output page count mismatch")
    print("UNCHANGED FROZEN WORKER: compression passed in signed modified app",inp.stat().st_size,out.stat().st_size,flush=True)
    # Launch the unmodified GUI executable (apart from ad-hoc signature).
    # Process survival is startup evidence, not proof of clicking the UI.
    with (app/"Contents/Info.plist").open("rb") as stream:
        executable=plistlib.load(stream)["CFBundleExecutable"]
    require(P(executable).name==executable,"Invalid bundle executable name")
    log=work/"modified-app-startup.log"
    with log.open("w") as stream:
        p=subprocess.Popen([str(app/"Contents/MacOS"/executable)],env=e,stdout=stream,stderr=stream)
        try:
            time.sleep(10)
            require(p.poll() is None,"Modified application exited during startup")
        finally:
            if p.poll() is None:
                p.terminate()
                try: p.wait(timeout=10)
                except subprocess.TimeoutExpired: p.kill();p.wait(timeout=10)
    print("MODIFIED APP: verified ad-hoc signature and GUI process survived startup; no GUI click test",flush=True)
    require(digest(original_runtime/"pdf-worker")==worker_hash and digest(original_runtime/"ghostscript/bin/gs")==gs_hash,
            "Original application was modified")
    run("codesign","--verify","--deep","--strict",original)
def main():
    require(sys.platform=="darwin" and os.uname().machine=="arm64","Requires native ARM64 macOS")
    source_dir=P(sys.argv[1]).resolve(); work=P(sys.argv[2]).resolve()
    work.mkdir(parents=True,exist_ok=False)
    for name,h in EXPECTED.items(): require(digest(source_dir/name)==h,"Retained asset mismatch "+name)
    mount=work/"mounted"; mount.mkdir()
    run("hdiutil","attach","-readonly","-nobrowse","-mountpoint",mount,source_dir/next(n for n in EXPECTED if n.endswith(".dmg")))
    app=work/"Original.app"
    try:
        run("ditto",mount/"PDF Minimal.app",app)
    finally:
        run("hdiutil","detach",mount)
    run("codesign","--verify","--deep","--strict",app)
    gsroot=app/"Contents/Resources/runtime/ghostscript"
    for p in sorted((gsroot/"bin").iterdir()):
        if p.is_file():
            for n,v in deps(p):
                if n in ("@loader_path/libidn.12.dylib","@loader_path/libintl.8.dylib") and p.name!=P(n).name:
                    print("Actual consumer:",p.name,n,v,flush=True)
    run("codesign","-dv","--verbose=4",gsroot/"bin/gs")
    gs_test(gsroot,work,"baseline")
    prepare_sources(source_dir/next(n for n in EXPECTED if n.endswith(".zip")),work)
    replacements={}
    for stem,(_,_,name) in SOURCES.items():
        prefix=work/("prefix-"+stem)
        prefix.mkdir()
        library=build(work,stem,prefix)
        copied=work/stem/"isolated-ghostscript"
        shutil.copytree(gsroot,copied)
        replace(copied,library,name)
        gs_test(copied,work,stem,"PDFMINIMAL_LGPL_MODIFIED_"+stem)
        replacements[name]=copied/"bin"/name
    print("Both modified library loading tests passed for isolated shipped Ghostscript.",flush=True)
    test_complete_copy(app,work,replacements)
    print("Retained Mac app copy review passed; not a legal compliance certificate.",flush=True)
if __name__=="__main__":
    main()
