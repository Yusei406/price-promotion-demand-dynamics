# Do Price Promotions Generate Incremental Demand or Shift Purchases Forward?

**When a promotion raises sales today, is that increase offset by lower sales later?**

This study follows promotions through eight subsequent weeks across **seven types of daily consumables**, then examines purchase quantity and timing in a separate household dataset. The goal is to distinguish an immediate sales lift from a cumulative change in recorded purchases.

**Sales rise during promotions in all seven types. Clear post-promotion declines are not established.** Five types retain a positive cumulative difference after correcting for multiple comparisons. These are observational associations for selected promotion episodes, not proof of increased consumption or a causal estimate of stockpiling.

[日本語の要約](docs/summary_ja.md) · [Research report](docs/research_report.md) · [Methods](docs/methodology.md) · [Code guide](docs/code_guide.md)

## Main results

The main sample contains **19,691 store–product promotion events**, spanning 528 UPCs across seven product types. Comparisons use the same product in other stores during the same calendar weeks, matched on earlier sales and adjusted for pre-promotion differences. Events can share products, stores and comparison observations; they are not independent experiments.

| Product type | During sale S | Following 8 weeks P(8) | Cumulative C(8) |
|---|---:|---:|---:|
| Laundry detergent | +5.07 [+3.40, +6.74] | -1.91 [-4.09, +0.27] | +3.16 [+0.39, +5.93] |
| Toilet paper | +68.81 [+27.00, +110.62] | +7.70 [-2.44, +17.84] | +76.51 [+32.40, +120.63] |
| Dish detergent | +10.47 [+5.24, +15.70] | -0.38 [-2.59, +1.84] | +10.09 [+3.86, +16.33] |
| Fabric softener | +4.45 [+3.01, +5.89] | -1.07 [-2.69, +0.54] | +3.38 [+1.58, +5.17] |
| Paper towels | +28.91 [+22.30, +35.52] | -10.20 [-29.71, +9.31] | +18.71 [-2.70, +40.11] |
| Toothpaste | +4.04 [+2.81, +5.28] | +1.53 [-0.14, +3.20] | +5.57 [+3.27, +7.87] |
| Bar soap | +4.52 [+3.09, +5.96] | +0.18 [-1.36, +1.73] | +4.71 [+2.13, +7.28] |

Numbers are mean adjusted packages per promotion event; brackets are **pointwise 95% UPC-cluster confidence intervals**. Package sizes differ, so raw quantities should not be compared across product types.

- **Immediate lift:** all seven S estimates remain positive at a 5% significance threshold after Holm correction across the 21 primary tests (S, P8 and C8 for seven types).
- **Cumulative lift:** toilet paper, dish detergent, fabric softener, toothpaste and bar soap retain positive C8 estimates after correction. Laundry detergent's unadjusted C8 interval excludes zero, but its adjusted p-value is 0.232. Paper towels are also inconclusive.
- **Post-promotion decline:** every P8 interval includes zero. This is insufficient evidence for a consistent offset, not evidence that timing shifts never occur.
- **Design concern:** dish detergent shows a pre-promotion trend diagnostic p-value of 0.024. Its positive cumulative estimate should not be given a strong causal interpretation.

![Promotion dynamics across seven product types](results/extension_v2/figures/comparison.png)

For cross-type comparison, this figure divides each event's contrast by its earlier weekly sales, then averages events. Its unit is **weeks of baseline sales**, not a sales growth rate. These normalized estimates and intervals differ from the raw-package table above. Intervals remain pointwise, not simultaneous.

## Household evidence and interpretation

In the separate completejourney data, discounted toilet-paper purchases are followed by a **3.34-day longer restricted waiting time** [2.09, 4.59]. This survives Holm correction across 18 household quantity/timing comparisons. Several other nominal associations do not survive correction. The paper-towel quantity association survives, but that household classification also includes holders, limiting interpretation.

The two sources are **analyzed separately, never linked by household, product or date**. They concern different retailers and periods. Household timing is consistent with some purchase shifting, but does not identify the fraction of store sales caused by inventories. Neither source measures household consumption directly.

## Data and scope

- **Dominick's / Kilts Center:** historical store–UPC–week movement files. Nine candidate types were audited; seven meet the main support rule of at least 100 matched events, 30 UPCs and 20 stores. Shampoo (20 events, seven UPCs) and body wash (45 events, seven UPCs) remain supplementary.
- **completejourney 1.1.1:** 1,469,307 purchase lines from 2,469 households. It is a processed representation with dates reassigned to 2017, not independently verified, unmodified 2017 transactions.
- **Scope definitions:** name-confirmed shampoo, softeners excluding starch/stain treatments, dry toilet paper, and separate bar/body wash definitions avoid treating broad source file names as exact product types. Household paper towels cannot be cleanly separated from holders.

The household-only store-event design failed a price-coverage audit. Store records therefore supply the primary dynamic analysis, while household records describe purchaser behavior. [Data audit](docs/data_audit.md) · [Source definitions and terms](data/README.md).

## Method and robustness

A sale is a 10% or larger reduction from the prior 13-calendar-week 90th-percentile price, using at least ten observations and no future prices. Bounded 1–4-week episodes have four nonsale pre-weeks and eight nonsale follow-up weeks. Matched event contrasts yield S, P(H) and C(H)=S+P(H), with full covariance for cumulative intervals. This is a recurring-event comparison, not standard one-time-treatment DiD.

**All nine candidates have a common grid of nine specifications (81 combinations):** main, 5%/20% thresholds, alternative reference prices, repeated sales, a four-week window, placebo dates, and zero-preserving follow-up. Further checks vary event weights, pre-sale volume, common observation period, coupon tags and clustering; omit each UPC; and examine fixed pre-event assortments. [Full results catalog](results/README.md).

A key limitation is that zero-sales weeks have unobserved prices. Main complete-price windows consequently select positive-sales observations. The alternative preserves recorded zero quantities but permits subsequent promotions and uses different comparison paths. It is a different follow-up contrast, not a clean correction for missing-price bias. For example, laundry's P8 changes from −1.91 to +3.27 under that alternative. A universal offset percentage is not supported.

## Business implications and limits

Evaluate **during-sale quantities, subsequent quantities, cumulative quantities and sales dollars separately**, over an explicit horizon and by product type. Do not assume either that every sales spike is durable new demand or that it merely borrows from future purchases. The data do not justify a universal correction factor, an optimal discount or a profit/ROI estimate.

Promotions are not randomly assigned. Unobserved displays, advertising, local demand, stockouts, assortment and other-retailer shopping remain possible explanations. More product types improve breadth within these historical daily-consumable records; they do not solve causal identification or establish generalizability to all retail markets.

## Reproduce

Python 3.12 was used. Allow roughly 8 GB of RAM and several GB of free disk. The pinned original and extension downloads total about 255 MB; processing is larger. Source access is subject to provider terms.

```bash
git clone https://github.com/Yusei406/price-promotion-demand-dynamics.git
cd price-promotion-demand-dynamics
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python run_extension.py --download
python -m pytest
```

After inputs exist, `python run_extension.py` recomputes the expanded study, checks and figure. It verifies source checksums and rebuilds derived extension outputs, avoiding stale cached estimates. No R installation is needed. [Validation](docs/validation.md) describes what was actually checked.

`python run_analysis.py --download --robustness` reproduces the **initial two-type version**, retained for comparison. Its outputs in `results/tables` and `results/figures` are historical; current results are in `results/extension_v2`. The expansion also tightens classifications, so not all revised estimates equal their initial counterparts.

## References and data acknowledgment

- Hendel & Nevo (2006), *Sales and Consumer Inventory*, RAND Journal of Economics. [DOI](https://doi.org/10.1111/j.1756-2171.2006.tb00030.x)
- Hendel & Nevo (2003), *The Post-Promotion Dip Puzzle*, Quantitative Marketing and Economics. [DOI](https://doi.org/10.1023/B:QMEC.0000004844.32036.5a)
- Hendel & Nevo (2006), *Measuring the Implications of Sales and Consumer Inventory Behavior*, Econometrica. [DOI](https://doi.org/10.1111/j.1468-0262.2006.00721.x)

We acknowledge the **James M. Kilts Center for Marketing at the University of Chicago Booth School of Business**, and dunnhumby/84.51° and the completejourney maintainers. [Literature review](docs/literature.md). The MIT license covers original code; source data have separate terms. Raw data and keyed intermediate records are not redistributed.
