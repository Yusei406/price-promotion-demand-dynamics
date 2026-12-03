"""Reproduce the expanded study from pinned sources; original results remain separate."""

from pathlib import Path
import argparse
import shutil
import runpy
from src.data_acquisition import acquire as acquire_original
from extensions.v2.acquire import acquire as acquire_extension

ROOT = Path(__file__).resolve().parent
WORK = ROOT / "data/processed/extension_v2"
OUT = ROOT / "results/extension_v2/tables"


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument(
        "--download",
        action="store_true",
        help="Download missing checksum-pinned sources",
    )
    args = p.parse_args()
    # Validate every source before replacing derived outputs. No implicit stale-cache reuse.
    acquire_original(ROOT, download=args.download)
    acquire_extension(download=args.download)
    for target in [WORK, ROOT / "results/extension_v2"]:
        if target.exists():
            shutil.rmtree(target)
    WORK.mkdir(parents=True)
    OUT.mkdir(parents=True)
    (ROOT / "results/extension_v2/figures").mkdir(parents=True)
    for module in [
        "prepare",
        "households",
        "engine",
        "robustness",
        "category_totals",
        "checks",
        "reporting",
    ]:
        print("STAGE", module, flush=True)
        runpy.run_module("extensions.v2." + module, run_name="__main__")


if __name__ == "__main__":
    main()
