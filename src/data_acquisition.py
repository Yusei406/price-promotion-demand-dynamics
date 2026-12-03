"""Download manifest-pinned sources, verify hashes, and convert to Parquet."""

from pathlib import Path
import hashlib
import json
import urllib.request
import pyreadr


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def acquire(root, download=False):
    manifest = json.loads((root / "data/source_manifest.json").read_text())
    raw = root / "data/raw"
    processed = root / "data/processed"
    raw.mkdir(parents=True, exist_ok=True)
    processed.mkdir(parents=True, exist_ok=True)
    for item in manifest["files"]:
        name = item["filename"]
        p = raw / name
        p.parent.mkdir(parents=True, exist_ok=True)
        if not p.exists():
            if not download:
                raise FileNotFoundError(
                    f"Missing {name}. Run python run_analysis.py --download"
                )
            temp = p.with_suffix(p.suffix + ".part")
            try:
                with urllib.request.urlopen(item["url"], timeout=120) as response, open(
                    temp, "wb"
                ) as output:
                    while block := response.read(1024 * 1024):
                        output.write(block)
                if sha256(temp) != item["sha256"]:
                    raise ValueError(f"Checksum mismatch: {name}")
                temp.replace(p)
            finally:
                temp.unlink(missing_ok=True)
        if sha256(p) != item["sha256"]:
            raise ValueError(f"Checksum mismatch: {name}")
        if name.endswith((".rda", ".rds")):
            frame = next(iter(pyreadr.read_r(str(p)).values()))
            if len(frame) != item["rows"]:
                raise ValueError(f"Row count mismatch: {name}")
            frame.to_parquet(processed / (p.stem + ".parquet"), index=False)
        elif name in ["dominicks/wlnd.zip", "dominicks/wtti.zip"]:
            import pandas as pd

            frame = pd.read_csv(p, dtype={"UPC": str, "SALE": str}).drop(
                columns=["PRICE_HEX", "PROFIT_HEX"]
            )
            expected = 6742910 if name.endswith("wlnd.zip") else 1627284
            if len(frame) != expected:
                raise ValueError(f"Row count mismatch: {name}")
            category = "lnd" if name.endswith("wlnd.zip") else "tti"
            frame.to_parquet(processed / f"dominicks_{category}.parquet", index=False)
    return manifest
