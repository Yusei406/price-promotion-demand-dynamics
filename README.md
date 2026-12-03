# Do Price Promotions Generate Incremental Demand or Shift Purchases Forward?

**Short-run sales gains are clear in the selected events. A stable share attributable to purchase timing is not.** This project compares sales during a promotion with the following eight weeks, then examines purchase timing in a separate household dataset.

The question matters because a promotion can look successful today while borrowing purchases from tomorrow. This is an independent observational study inspired by Hendel and Nevo, not a replication or a randomized experiment.

## Key findings

Dominick's scanner data provide 2,969 matched laundry-detergent events and 3,200 bathroom-tissue events. Each comparison uses the same product in other stores during the same weeks, matched on earlier demand and adjusted for the pre-sale difference.

| Mean adjusted difference per store-product event | Laundry detergent | Bathroom tissue |
|---|---:|---:|
| During the sale, S | +5.07 packages [3.40, 6.74] | +67.87 [26.62, 109.12] |
| Following 8 weeks, P(8) | −1.91 [−4.09, +0.27] | +7.72 [−2.26, +17.71] |
| Sale through week +8, C(8) | +3.16 [+0.39, +5.93] | +75.59 [+32.08, +119.11] |

Brackets are 95% product-cluster confidence intervals. Package sizes differ; the columns are **not** a comparison of physical consumption or category profitability.

![Cumulative adjusted sales differences](results/figures/cumulative_effects.png)

- **Laundry detergent:** the main-specification offset is 37.7%, with a wide 95% interval of −7.3% to 82.7%. The post-sale decline changes sign with a 20% discount threshold and a 26-week reference-price window. It is not a robust stockpiling estimate.
- **Revenue is a different outcome:** detergent's implied sales-dollar difference falls from +$19.77 during the sale to +$3.40 through week +8; the latter interval is [−$11.78, +$18.57]. Neither number measures profit or ROI.
- **Households provide mixed evidence:** in separate completejourney data, bathroom-tissue purchases on discount are followed by a 3.27-day longer restricted wait [2.08, 4.46]. Same-household, same-product quantity increases are imprecise for both categories. These data do not directly measure inventories.
- **Product lift is not category expansion:** a secondary observed-category analysis has wide intervals spanning zero for cumulative demand in both categories. Brand switching and market-wide expansion remain unresolved.

## Data and the feasibility decision

| Source | Role | Downloaded scope |
|---|---|---|
| [Dominick's, Kilts Center](https://www.chicagobooth.edu/research/kilts/research-data/dominicks) | Primary sales dynamics | 6,742,910 detergent rows; 1,627,284 tissue rows; 93 stores; 399 source weeks |
| [completejourney 1.1.1](https://bradleyboehmke.github.io/completejourney/) | Separate household associations | 1,469,307 purchase lines; 2,469 households; processed one-year slice |

The initial household-only design was rejected: 90.5% of observed candidate store-product-week price cells relied on one purchasing household, leaving only two fully observed isolated events under the main screen. We retained this audit and changed the primary source **before estimating demand effects**. No identities, retailers, dates, or records are linked across sources.

completejourney is a processed representation of shopping transactions; its 2017 dates were assigned by its preparation script. It is not presented as independently verified, unmodified 2017 transactions. Source files and keyed intermediates are excluded from this repository. See [data provenance and terms](data/README.md) and [the audit](docs/data_audit.md).

## Method and checks

A sale is a 10% reduction relative to the prior 13-week 90th-percentile unit price, with at least ten prior valid observations. The main sample contains 1–4-week sale runs, four pre-weeks and eight post-weeks without another sale. Each event uses 3–5 same-product control stores matched using weeks −12 through −5. Zero or missing prices are unknown, never automatically “no sale.”

The estimator averages baseline-adjusted matched differences. Cumulative intervals use the full covariance matrix, clustered by product. Household models use household or household-product effects, week effects and household-cluster intervals. A 56-day restriction handles administrative follow-up without discarding nonreturning purchasers.

Checks cover discount thresholds, reference prices, event overlap, follow-up length, placebo events, coupon tags, pre-volume restrictions, leave-one-product-out stability, and alternative clustering. **Some checks fail to support the main post-sale decline; these are reported, not filtered out.** See [methods](docs/methodology.md), [all numerical results](results/tables/all_effects.csv), and [research report](docs/research_report.md).

## Interpretation and limits

Track during-sale units, post-sale units, cumulative units and sales dollars separately. The findings do not justify an optimal discount, a universal offset percentage, or a claim that consumption increased.

Promotions are endogenous; displays and advertising are not separately observed in the selected store files. Requiring observed prices selects positive-sales windows, so estimates do not represent all products or all promotions. Matching and nonsignificant pre-tests do not establish causality. The household analysis conditions on purchase and cannot observe shopping elsewhere or household inventory. Only two storable categories were analyzed; no perishability effect is estimated.

## Reproduce

Python 3.12 was used. Allow several GB of memory and disk space. The first run downloads about 95 MB of source files; extracted and intermediate data are larger.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python run_analysis.py --download --robustness
python -m pytest
```

After downloading, `python run_analysis.py` regenerates audits, both main analyses, the category check and primary figures. `--robustness` recomputes sensitivity tables. `--audit-only` reproduces the original household-source gate. Missing files, hash mismatches and insufficient primary support fail explicitly. [The manifest](data/source_manifest.json) records URLs, retrieval date and SHA-256 hashes. There is no need for R.

## References

- Hendel & Nevo (2006), *Sales and Consumer Inventory*, RAND Journal of Economics. [DOI](https://doi.org/10.1111/j.1756-2171.2006.tb00030.x)
- Hendel & Nevo (2003), *The Post-Promotion Dip Puzzle*, Quantitative Marketing and Economics. [DOI](https://doi.org/10.1023/B:QMEC.0000004844.32036.5a)
- Hendel & Nevo (2006), *Measuring the Implications of Sales and Consumer Inventory Behavior*, Econometrica. [DOI](https://doi.org/10.1111/j.1468-0262.2006.00721.x)

We acknowledge the **James M. Kilts Center, University of Chicago Booth School of Business**, for the Dominick's data, and dunnhumby/84.51° and the completejourney maintainers for the household resource. [Literature review](docs/literature.md). [日本語の要約](docs/summary_ja.md).

Executed analyses and tests are recorded in [validation](docs/validation.md). The MIT license covers original code, not third-party data.
