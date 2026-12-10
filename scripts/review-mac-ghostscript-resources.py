# SPDX-License-Identifier: AGPL-3.0-only
"""Read-only evidence from exact retained Mac 1.1.0 assets. No app execution."""
import hashlib
import io
import json
import re
import subprocess
import sys
import tarfile
import tempfile
import zipfile
from pathlib import Path, PurePosixPath

DMG = "PDF-Minimal-1.1.0-macOS-arm64.dmg"
ZIP = "PDF-Minimal-1.1.0-macOS-arm64-sources.zip"
EXPECTED = {DMG: "a29f17396815dfb5fa2ace6bf41aa86a8463f4ee863fea1f1ffc8156f72758cd",
            ZIP: "96816fdd51df78b8e50c468cbacaa6058e79683a52d19b97889fe412694d8bd3"}
COMMIT = "d96616976b40a75f04c2abff123efffb7bc3b606"
MARKER = re.compile(r"jpeg.?xr|jxr_|jxrDecode|JpegXR|JXRGlue|PKImageDecode", re.I)
KINDS = {"Resource", "lib", "fonts", "iccprofiles"}

def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()

def inspect_sources(folder):
    result = {"source_archives": [], "recipe_evidence": [], "upstream_resources": {},
              "cmap_notice_groups": {}, "jpegxr_source_paths": []}
    with zipfile.ZipFile(folder / ZIP) as z:
        idx = json.loads(z.read("SOURCE-INDEX.json"))
        if idx["build_commit"] != COMMIT or idx["candidate"]["sha256"] != EXPECTED[DMG]:
            raise ValueError("Wrong source pairing")
        with zipfile.ZipFile(io.BytesIO(z.read("homebrew-sources.zip"))) as hb:
            for n in hb.namelist():
                if n.startswith("recipes/ghostscript-") and n.endswith(".rb"):
                    text = hb.read(n).decode("utf-8")
                    result["recipe_evidence"].append({"path": n, "sha256": hashlib.sha256(hb.read(n)).hexdigest(),
                        "relevant_lines": [line.strip() for line in text.splitlines()
                            if re.search(r"jpeg.?xr|compile.inits|ghostpdl|ghostscript|font|cmap|configure|patch|disable|enable|without|with-", line, re.I)]})
                if not n.startswith("sources/ghostscript-") or not re.search(r"\.tar\.(gz|xz|bz2)$|\.tgz$", n):
                    continue
                result["source_archives"].append(n)
                with hb.open(n) as stream, tarfile.open(fileobj=stream, mode="r|*") as t:
                    for m in t:
                        parts = PurePosixPath(m.name).parts
                        if not parts or not m.isfile():
                            continue
                        relative = "/".join(parts[1:])
                        # Font resource tarball has flat members under fonts/.
                        if "ghostscript-fonts-std-8.11.tar.gz" in n:
                            relative = "fonts/" + parts[-1]
                        elif len(parts) < 2:
                            continue
                        if relative.startswith("jpegxr/"):
                            result["jpegxr_source_paths"].append(relative)
                        if relative.split("/")[0] not in KINDS or m.size > 16 * 1024 * 1024:
                            continue
                        data = t.extractfile(m).read()
                        result["upstream_resources"][relative] = hashlib.sha256(data).hexdigest()
                        if relative.startswith("Resource/CMap/"):
                            lines = [line for line in data.splitlines() if line.startswith(b"%%Copyright:")]
                            if lines:
                                notice = b"\n".join(lines).decode("utf-8", errors="replace")
                                h = hashlib.sha256(notice.encode()).hexdigest()
                                group = result["cmap_notice_groups"].setdefault(h, {"notice": notice, "paths": []})
                                group["paths"].append(relative)
    return result

def inspect_dmg(folder, evidence):
    with tempfile.TemporaryDirectory() as td:
        mount = Path(td) / "mount"
        mount.mkdir()
        subprocess.run(["hdiutil", "attach", "-readonly", "-nobrowse", "-mountpoint", str(mount), str(folder / DMG)], check=True)
        try:
            root = mount / "PDF Minimal.app/Contents/Resources/runtime/ghostscript"
            if not (root / "bin/gs").is_file():
                raise ValueError("Expected Ghostscript runtime not found")
            evidence["installed_resources"] = []
            evidence["native_files"] = []
            evidence["jpegxr_binary_markers"] = []
            for p in sorted(root.rglob("*")):
                if p.is_symlink() or not p.is_file():
                    continue
                name = p.relative_to(root).as_posix()
                if name.split("/")[0] in KINDS:
                    h = digest(p)
                    evidence["installed_resources"].append({"path": name, "sha256": h,
                        "matching_source_paths": [n for n, s in evidence["upstream_resources"].items() if s == h]})
                elif name.startswith("bin/"):
                    evidence["native_files"].append({"path": name, "sha256": digest(p)})
                    for cmd in (["nm", "-a", str(p)], ["strings", "-a", str(p)]):
                        proc = subprocess.run(cmd, capture_output=True, text=True, errors="replace")
                        hits = sorted({m.group(0) for m in MARKER.finditer(proc.stdout)})
                        evidence["jpegxr_binary_markers"].append({"path": name, "method": cmd[0],
                            "exit": proc.returncode, "markers": hits})
            evidence["gs_load_commands"] = subprocess.check_output(["otool", "-L", str(root / "bin/gs")], text=True).splitlines()[1:]
        finally:
            subprocess.run(["hdiutil", "detach", str(mount)], check=True)

def main():
    folder, output = map(Path, sys.argv[1:])
    for name, expected in EXPECTED.items():
        if digest(folder / name) != expected:
            raise ValueError("Original asset mismatch: " + name)
    evidence = inspect_sources(folder)
    inspect_dmg(folder, evidence)
    evidence["status"] = "Read-only evidence; absence of strings/symbols is not proof of no static code; on-disk files do not capture all ROM resources."
    evidence["candidate"] = COMMIT
    output.write_text(json.dumps(evidence, indent=2, ensure_ascii=True) + "\n")
    print("Resource files:", len(evidence["installed_resources"]))
    print("Upstream resource files:", len(evidence["upstream_resources"]))
    print("Distinct CMap notice headers:", len(evidence["cmap_notice_groups"]))
    print("JPEG XR positive marker records:", sum(bool(row["markers"]) for row in evidence["jpegxr_binary_markers"]))
    print("Not a release clearance.")

if __name__ == "__main__":
    main()
