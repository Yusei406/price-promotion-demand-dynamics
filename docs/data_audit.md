# Data audit and source decision

## The initial household source was inadequate for RQ1

The downloaded completejourney files contain 1,469,307 transaction lines, 2,469 households, 457 store IDs, 68,509 transacted products, 92,331 metadata products and 20,940,529 promotion records. Transaction fields are complete and transaction keys unique. Metadata are missing for 4,836 lines. Missing package size affects 30,586 metadata rows; physical-volume comparisons would need additional parsing and validation.

There are 8,869 nonpositive quantities, 11,226 nonpositive sales values and 3,507 negative reconstructed customer payments. These are flagged; without cancellation metadata we do not label all of them returns. Raw quantity totals across departments are meaningless: fuel and miscellaneous units dominate them. The source's positive-discount conversion is verified. An accounting-identity check has maximum floating-point error below 2e−14. Product joins conserve counts, quantity and revenue.

Promotion keys repeat 12,785 times, with no exact duplicate full rows. We collapse keys before coverage joins, rather than multiply transactions. None of the promotion records has both display and mailer codes equal to zero. Therefore, absent records are not a complete “no promotion” panel. Only 26.04% of candidate price cells match a promotion key. Features/displays identify promotional support, not the shelf price for nonbuyers.

Eleven candidate broad categories were screened without examining post-event demand effects. They include laundry detergent, tissue, hair care, shelf-stable vegetables, pasta, cereal, milk products, beef, chicken, apples and salad mix. Broad groups are not automatically perishable/storable classes: milk products include creamers, and hair care includes more than shampoo. Composition is exported separately.

The 152,231 observed store-product-week cells contain only one purchasing household in 90.47% of cases. The median observed history for a store-product pair is one or two weeks in these categories. We required two purchasing households, a recorded discount range within five percentage points, observed sale boundaries, four nonsale pre-weeks and eight nonsale post-weeks. Only two isolated events pass; both concern one milk-product UPC. Reducing the minimum to one household yields 19 events (18 milk, one tissue). Varying the threshold to 5% or 20% does not repair the core support problem. Even allowing repeat sales leaves only four fully observed main-screen windows. These counts are not independent randomized assignments.

A conservative adequacy screen of 30 events, 10 stores and five products per category was specified before effect estimation. It is not a formal power calculation; the source fails by a large margin. We do not infer “no stockpiling.” We infer that this household source cannot support the selected store-event design. Household purchase associations remain feasible. Detailed counts are in `event_feasibility.csv`.

## The approved primary store source

| Audit item | Detergent | Tissue |
|---|---:|---:|
| Source rows | 6,742,910 | 1,627,284 |
| Stores | 93 | 93 |
| Products | 581 | 128 |
| Source weeks | 1–399 | 1–399 |
| OK=0 rows excluded | 126,770 | 26,886 |
| Nonpositive price rows | 3,439,736 | 468,268 |
| Current valid unit prices | 3,277,445 | 1,149,973 |
| Usable backward-looking discount rows | 2,340,222 | 939,047 |
| Main matched events | 2,969 | 3,200 |
| Event product clusters | 141 | 47 |
| Event stores | 86 | 88 |

Store-product-week keys and UPC metadata keys are unique; metadata match all selected source rows. QTY is a temporary multipurchase bundle count, not MOVE and not product package size. The manual requires PRICE×MOVE/QTY for revenue. OK=1 marks valid records. The source SALE flag is incomplete and cannot substitute for a price panel.

**Selection limitation:** all zero-MOVE rows have zero PRICE. Thus the main event/control windows exclude zero-sales weeks. This can underrepresent inactive products and large negative responses; the design estimates only complete-price, positive-sales windows. The stronger pre-volume restriction is informative but does not eliminate this problem. No post-sale missing price is filled with a nonsale label. Recorded zero quantities are retained in the secondary category check.

Complete selection funnels are exported for every model in `event_selection_*.json`. The selected isolated matched events are a small fraction of all bounded runs, not all retailer promotions. Candidate categories and eligibility thresholds were not selected to produce a dip. The main samples retain 3.75% of detergent bounded runs and 5.93% of tissue bounded runs; those denominators include runs with unsuitable duration or observation windows.

## Source versions and access

The original dunnhumby form was inspected but not submitted. The package fallback is a one-year, date-reindexed and otherwise processed extract, not the two-year original. Its stored UTC timestamps convert to local dates 2017-01-01 through 2017-12-31; these dates are assigned upstream. No two source versions or retailer IDs are combined. URLs, hashes, terms and exclusions are in `data/README.md` and `data/source_manifest.json`.
