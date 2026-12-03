## Expanded study inputs

The current entry point is `python run_extension.py --download`. It verifies both `data/source_manifest.json` (original sources) and `extensions/v2/source_manifest.json` (six additional movement files and metadata). Downloads are fixed by URL and SHA-256; a mismatch stops execution rather than silently accepting revised data. Each analyst obtains the data directly from the provider. The source terms and acknowledgment below continue to apply.

Added Dominick’s files: dish detergent (`did`), fabric softeners (`fsf`), paper towels (`ptw`), shampoos (`sha`), toothpastes (`tpa`), and soaps (`soa`). The last file is divided into bar soap and name-confirmed body wash. File labels are broader than analytical types. Raw classification crosswalks and matched event records remain private under ignored data directories; only code rules and aggregate coverage are distributed.

The following section describes the original input set; expanded downloads are additional.

# Data provenance, acquisition and use

Sources were accessed on **2026-12-04**. Exact URLs and checksums are in `source_manifest.json`. Source downloads and all record-level intermediates live in ignored directories; no raw or processed individual/store-product records are distributed.

## Dominick's — primary source

Official [Kilts Center download page](https://www.chicagobooth.edu/research/kilts/research-data/dominicks) and [manual](https://www.chicagobooth.edu/-/media/enterprise/centers/kilts/datasets/dominicks-dataset/dominicks-manual-and-codebook_kiltscenter.pdf). The files are historical store scanner records. We use the laundry detergent and bathroom tissue movement CSV archives and UPC lookup CSVs. Their 399 numbered weeks begin with the manual's 1989-09-14 week. The selected files are not identified randomized assignments.

The provider restricts use to academic research and requires acknowledgment of the James M. Kilts Center, University of Chicago Booth School of Business. This project is an academic empirical analysis. We publish original analytical code and aggregate findings with that acknowledgment; we do not assert a right to redistribute or commercially repurpose the source data. The code license does not override source conditions. Downloads were available without account registration.

## completejourney — separate supplemental source

[Package site](https://bradleyboehmke.github.io/completejourney/), [user guide](https://bradleyboehmke.github.io/completejourney/articles/completejourney.html), [preparation code](https://github.com/bradleyboehmke/completejourney/blob/5b5d06192b9856edd04e4d405787af2f2e4a1fef/data-raw/prep-data.R), [original provider](https://www.dunnhumby.com/source-files/).

The official dunnhumby download requires a name, email, country, intended use and agreement to its terms. Data were acquired through the package distribution without registration; the original provider's registration form was not used. Package version 1.1.1 declares CC0; this does not establish the provenance or rights of every original upstream file. We conservatively exclude all source data and keyed derivatives.

The package selects original days 285–649 and assigns 2017 dates, changes discount signs, maps some positive original retail adjustments to zero, removes a Christmas-day record and modifies timestamps/product metadata. It is a processed shopping representation; source language does not warrant calling it untouched real 2017 transactions. The two-year original and one-year package are not interchangeable and were not combined.

For the positive-discount package convention, per-unit quantities are:

| Measure | Formula |
|---|---|
| Retailer receipt | sales_value / quantity |
| Net customer payment | (sales_value − coupon_disc) / quantity |
| Loyalty price before individual coupon matching | (sales_value + coupon_match_disc) / quantity |
| Reference price before recorded retail reduction | (sales_value + coupon_match_disc + retail_disc) / quantity |
| Retail discount rate | retail_disc / (sales_value + coupon_match_disc + retail_disc) |

These follow the guide's accounting narrative, worked example and sign-conversion code; the guide's printed subtraction formulas are inconsistent with its positive-discount example. Invalid quantities are not divided, and negative calculated customer payments are flagged rather than accepted as prices. Recorded retail reductions are not assumed universally available store offers.

## Download and placement

Run `python run_analysis.py --download --robustness`. The script downloads only missing manifest files, checks every SHA-256 value, converts inputs and executes the pipeline. To download manually, follow each manifest URL and use its filename under `data/raw/`, preserving the `dominicks/` subdirectory. The completejourney files are pinned to source commit `5b5d06192b9856edd04e4d405787af2f2e4a1fef`. A mismatch stops processing; do not replace hashes silently if a provider revises files.

The only artificial data are small unit-test fixtures. They are never used for empirical results. Neither household IDs nor keyed event/control paths appear in the distributed tables.
