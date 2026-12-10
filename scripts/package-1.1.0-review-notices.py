# SPDX-License-Identifier: AGPL-3.0-only
"""Create deterministic additional review notices ZIP; no installer or original archive changes."""
import hashlib
from pathlib import Path
import sys
import zipfile

root=Path(__file__).resolve().parents[1]
review=root/"review/1.1.0"
out=Path(sys.argv[1])
files={
    "README.md":review/"RECIPIENT-SOURCE-GUIDE.md",
    "SHA256SUMS-original.txt":review/"SHA256SUMS-original.txt",
    "MAC-LGPL-REPLACEMENT-GUIDE.md":review/"MAC-LGPL-REPLACEMENT-GUIDE.md",
    "CPython-Windows-crtlicense.txt":review/"CPython-Windows-crtlicense.txt",
    "review-mac-lgpl-replacement.py":root/"scripts/review-mac-lgpl-replacement.py",
}
for p in sorted((review/"notices").rglob("*")):
    if p.is_file() and not p.is_symlink():
        files[p.relative_to(review).as_posix()]=p
assert len(files)>15
assert hashlib.sha256(files["review-mac-lgpl-replacement.py"].read_bytes()).hexdigest()==sys.argv[2]
with zipfile.ZipFile(out,"x",compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
    for name,p in sorted(files.items()):
        assert not p.is_symlink() and p.stat().st_size<2*1024*1024
        info=zipfile.ZipInfo(name,date_time=(2026,12,7,0,0,0))
        info.compress_type=zipfile.ZIP_DEFLATED
        info.external_attr=0o100644<<16
        z.writestr(info,p.read_bytes(),compresslevel=9)
with zipfile.ZipFile(out) as z:
    assert z.testzip() is None
    assert set(z.namelist())==set(files)
print(out.name,hashlib.sha256(out.read_bytes()).hexdigest(),len(files),"files")
