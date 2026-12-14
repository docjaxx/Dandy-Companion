"""Install pinned binary wheels in the staged Windows embeddable runtime."""
import hashlib
import json
from pathlib import Path
import shutil
import sys
import tempfile
from urllib.request import urlopen
from zipfile import ZipFile


def install(target, fetch=urlopen):
    packages = target / "Lib" / "site-packages"
    lock = Path(__file__).with_name("runtime-lock.json")
    for url, expected in json.loads(lock.read_text(encoding="utf-8")):
        print("Installing", url.rsplit("/", 1)[1], flush=True)
        with tempfile.TemporaryFile() as tmp:
            with fetch(url, timeout=120) as source:
                shutil.copyfileobj(source, tmp)
            tmp.seek(0)
            if hashlib.file_digest(tmp, "sha256").hexdigest() != expected:
                raise ValueError("Package checksum mismatch")
            with ZipFile(tmp) as archive:
                # These specific wheels store imports at root. Skip duplicate
                # command-line DLLs and headers under the wheel data directory.
                for entry in archive.infolist():
                    if not entry.filename.split("/")[0].endswith(".data"):
                        archive.extract(entry, packages)
    for name in ("PySide6/plugins/platforms/qwindows.dll", "sherpa_onnx/lib/onnxruntime.dll"):
        if not (packages / name).is_file():
            raise RuntimeError("Missing runtime component " + name)
    (target / "python312._pth").write_text("python312.zip\n.\n..\nLib/site-packages\n", encoding="ascii")


if __name__ == "__main__":
    root = Path(sys.executable).resolve().parent
    if not root.parent.name.startswith(".runtime-") or not (root / "python312._pth").exists():
        raise SystemExit("Use Start Dandy Companion.cmd to set up the local runtime.")
    install(root)
