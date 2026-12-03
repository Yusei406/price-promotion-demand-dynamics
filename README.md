# Do Price Promotions Generate Incremental Demand or Shift Purchases Forward?

**When a promotion raises sales today, how much of that increase is offset by lower sales later?**

This project follows sales through eight weeks after a price promotion and examines whether households buy more at once or wait longer before buying again. It uses Dominick's store sales records for the main analysis and a separate completejourney household dataset for purchase behavior.

**The evidence is mixed:** detergent sales rise during the selected promotions and partly decline afterward, but that decline is sensitive to the analysis definition. The study does not establish how much of the initial increase is caused by stockpiling.

[日本語の要約](docs/summary_ja.md) · [Full research report](docs/research_report.md) · [Code guide](docs/code_guide.md)

## Key findings

Dominick's scanner data provide 2,969 matched laundry-detergent events and 3,200 bathroom-tissue events. Each comparison uses the same product in other stores during the same weeks, matched on earlier demand and adjusted for the pre-sale difference.

| Mean adjusted difference per store-product event | Laundry detergent | Bathroom tissue |
|---|---:|---:|
| During the sale, S | +5.07 packages [3.40, 6.74] | +67.87 [26.62, 109.12] |
| Following 8 weeks, P(8) | −1.91 [−4.09, +0.27] | +7.72 [−2.26, +17.71] |
| Sale through week +8, C(8) | +3.16 [+0.39, +5.93] | +75.59 [+32.08, +119.11] |

One event is a promotion for one product in one store. Each estimate is the difference from comparison stores, adjusted for the sales difference before the promotion. Brackets are 95% confidence intervals clustered by product, allowing events involving the same product to be correlated. Package sizes differ, so quantities should be interpreted within each category.

![Cumulative adjusted sales differences](results/figures/cumulative_effects.png)

- **Laundry detergent:** the post-sale decline offsets 37.7% of the during-sale increase in the main specification, with a wide 95% interval of −7.3% to 82.7%. The post-sale decline changes sign with a 20% discount threshold and a 26-week reference-price window. It is not a robust stockpiling estimate.
- **Revenue is a different outcome:** detergent's implied sales-dollar difference falls from +$19.77 during the sale to +$3.40 through week +8; the latter interval is [−$11.78, +$18.57]. Neither number measures profit or ROI.
- **Households provide mixed evidence:** in separate completejourney data, bathroom-tissue purchases on discount are followed by a 3.27-day longer wait [2.08, 4.46], measured over a maximum of 56 days. Same-household, same-product quantity increases are imprecise for both categories. These data do not directly measure inventories.
- **Product lift is not category expansion:** a secondary observed-category analysis has wide intervals spanning zero for cumulative demand in both categories. Brand switching and market-wide expansion remain unresolved.

## Why two datasets?

Store records show how total observed sales change around a promotion. Household records show how individual purchasers change the quantity and timing of their purchases. These are complementary questions: an aggregate sales dip alone does not establish household stockpiling.

| Source | Analytical role | Downloaded scope |
|---|---|---|
| [Dominick's, Kilts Center](https://www.chicagobooth.edu/research/kilts/research-data/dominicks) | Compare sales during and after promotions | 6,742,910 detergent rows; 1,627,284 tissue rows; 93 stores; 399 source weeks |
| [completejourney 1.1.1](https://bradleyboehmke.github.io/completejourney/) | Compare purchase quantity and timing within households | 1,469,307 purchase lines; 2,469 households; processed one-year slice |

**The datasets are analyzed separately.** They concern different retailers and periods; no households, products or dates are linked between them. Household findings help assess whether behavior is consistent with purchase timing shifts, but cannot explain a numerical share of the store-level sales increase.

The original household-only design failed a feasibility audit: 90.5% of observed candidate store-product-week price observations came from just one purchasing household. Only two isolated events met the main observation requirements. The primary source was changed before estimating store demand effects; the failed feasibility screen is retained in [the data audit](docs/data_audit.md).

completejourney is a processed shopping representation with dates assigned to 2017 by its preparation script, not independently verified, unmodified 2017 transactions. Source files and record-level intermediates are excluded from this repository. [Provenance, price definitions and use conditions](data/README.md).

## Analytical approach

1. **Identify observable promotions.** The main definition is a price reduction of at least 10% against a backward-looking reference: the 90th percentile of prices in the previous 13 weeks, with at least ten valid observations. Retain 1–4-week sales with four nonsale weeks before and eight afterward. Unknown prices remain unknown.
2. **Construct a comparison.** For each event, select 3–5 stores selling the same product without a sale in the same weeks. Match on sales in weeks −12 through −5, then adjust the treated–comparison difference by its average in the four pre-sale weeks.
3. **Separate immediate and cumulative outcomes.** Calculate during-sale change S, post-sale change P(H), and cumulative change C(H) = S + P(H). Confidence intervals incorporate covariance across weeks and clustering by product.
4. **Examine household behavior separately.** Use household or household–product fixed effects, week effects and coupon controls to compare purchase quantities and subsequent purchasing. Waiting time is capped at 56 days; purchases without a subsequent recorded purchase remain in the analysis.

The reported estimates are adjusted associations. The [methodology](docs/methodology.md) explains the identifying assumptions, inference and sample selection; the [code guide](docs/code_guide.md) maps each step to its implementation.

## Robustness

Checks vary the discount threshold, reference price, follow-up period, overlapping sales and pre-sale volume. They also examine pretrends, pseudo-events in nonsale periods, explicit coupon tags, alternative clustering, and estimates excluding each product in turn.

**The post-sale decline is not stable across definitions.** For detergent, it changes sign with a 20% discount threshold and a 26-week reference-price window. Some alternative specifications also show pretrend concerns. All results, including checks that weaken the interpretation, are retained in the [research report](docs/research_report.md) and [results tables](results/README.md).

## Interpretation and limits

Track during-sale units, post-sale units, cumulative units and sales dollars separately. The findings do not justify an optimal discount, a universal offset percentage, or a claim that consumption increased.

Promotions are endogenous; displays and advertising are not separately observed in the selected store files. Requiring observed prices selects positive-sales windows, so estimates do not represent all products or all promotions. Matching and nonsignificant pre-tests do not establish causality. The household analysis conditions on purchase and cannot observe shopping elsewhere or household inventory. Only two storable categories were analyzed; no perishability effect is estimated.

## Reproduce

Python 3.12 was used. Allow several GB of memory and disk space. The first run downloads about 95 MB of source files; extracted and intermediate data are larger.

```bash
git clone https://github.com/Yusei406/price-promotion-demand-dynamics.git
cd price-promotion-demand-dynamics
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python run_analysis.py --download --robustness
python -m pytest
```

After downloading, `python run_analysis.py` regenerates audits, both main analyses, the category check and primary figures. `--robustness` recomputes sensitivity tables. `--audit-only` reproduces the original household-source gate. Missing files, hash mismatches and insufficient primary support fail explicitly. [The manifest](data/source_manifest.json) records URLs, retrieval date and SHA-256 hashes. There is no need for R.

## Navigate the repository

| Task | Start here |
|---|---|
| Run the pipeline | [run_analysis.py](run_analysis.py) |
| Understand or modify the implementation | [Code guide](docs/code_guide.md), [src/](src/) |
| Review assumptions and evidence | [Methodology](docs/methodology.md), [research report](docs/research_report.md) |
| Inspect outputs and validation | [Results guide](results/README.md), [validation record](docs/validation.md), [tests/](tests/) |

The validation record documents 13 passing tests and agreement across 48 CSV tables after recomputing from the same source files in a fresh directory. Computational reproducibility does not resolve the observational design's identification limits.

## References

- Hendel & Nevo (2006), *Sales and Consumer Inventory*, RAND Journal of Economics. [DOI](https://doi.org/10.1111/j.1756-2171.2006.tb00030.x)
- Hendel & Nevo (2003), *The Post-Promotion Dip Puzzle*, Quantitative Marketing and Economics. [DOI](https://doi.org/10.1023/B:QMEC.0000004844.32036.5a)
- Hendel & Nevo (2006), *Measuring the Implications of Sales and Consumer Inventory Behavior*, Econometrica. [DOI](https://doi.org/10.1111/j.1468-0262.2006.00721.x)

We acknowledge the **James M. Kilts Center, University of Chicago Booth School of Business**, for the Dominick's data, and dunnhumby/84.51° and the completejourney maintainers for the household resource. [Literature review](docs/literature.md). [日本語の要約](docs/summary_ja.md).

Executed analyses and tests are recorded in [validation](docs/validation.md). The MIT license covers original code, not third-party data.
