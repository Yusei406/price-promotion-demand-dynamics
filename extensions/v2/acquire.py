"""Acquire manifest-pinned inputs; never redistribute source records."""

from pathlib import Path
import hashlib
import json
import urllib.request

ROOT = Path(__file__).resolve().parents[2]


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(2**20), b""):
            h.update(block)
    return h.hexdigest()


def acquire(download=False):
    manifest = json.loads((ROOT / "extensions/v2/source_manifest.json").read_text())
    dest = ROOT / "data/raw/dominicks"
    dest.mkdir(parents=True, exist_ok=True)
    for item in manifest["files"]:
        target = dest / item["filename"]
        if not target.exists():
            if not download:
                raise FileNotFoundError(f"Missing {target.name}; use --download")
            tmp = target.with_suffix(target.suffix + ".part")
            try:
                with urllib.request.urlopen(
                    item["url"], timeout=120
                ) as response, tmp.open("wb") as f:
                    while block := response.read(2**20):
                        f.write(block)
                if digest(tmp) != item["sha256"]:
                    raise ValueError(f"Checksum mismatch: {target.name}")
                tmp.replace(target)
            finally:
                tmp.unlink(missing_ok=True)
        if digest(target) != item["sha256"]:
            raise ValueError(f"Checksum mismatch: {target.name}")
    return manifest


if __name__ == "__main__":
    import argparse

    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--download", action="store_true")
    acquire(p.parse_args().download)
