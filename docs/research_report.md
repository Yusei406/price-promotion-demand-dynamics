# Promotion dynamics across daily consumables

## Question and integrated conclusion

This study asks whether immediate promotion-related sales increases are offset by later recorded sales declines. Seven adequately supported product types show positive during-sale contrasts. Five have positive eight-week cumulative contrasts after multiplicity correction. No type has a clear eight-week post-sale decrease in the primary specification. This is not a finding that stockpiling is absent: restricted household timing provides some consistent evidence, and treatment measurement and observational confounding remain unresolved.

## Main estimates

| Product type | During sale S | Following 8 weeks P(8) | Cumulative C(8) |
|---|---:|---:|---:|
| Laundry detergent | +5.07 [+3.40, +6.74] | -1.91 [-4.09, +0.27] | +3.16 [+0.39, +5.93] |
| Toilet paper | +68.81 [+27.00, +110.62] | +7.70 [-2.44, +17.84] | +76.51 [+32.40, +120.63] |
| Dish detergent | +10.47 [+5.24, +15.70] | -0.38 [-2.59, +1.84] | +10.09 [+3.86, +16.33] |
| Fabric softener | +4.45 [+3.01, +5.89] | -1.07 [-2.69, +0.54] | +3.38 [+1.58, +5.17] |
| Paper towels | +28.91 [+22.30, +35.52] | -10.20 [-29.71, +9.31] | +18.71 [-2.70, +40.11] |
| Toothpaste | +4.04 [+2.81, +5.28] | +1.53 [-0.14, +3.20] | +5.57 [+3.27, +7.87] |
| Bar soap | +4.52 [+3.09, +5.96] | +0.18 [-1.36, +1.73] | +4.71 [+2.13, +7.28] |

Packages per matched event; pointwise 95% UPC-cluster intervals. Seven types contribute 19,691 events and 528 UPCs. Main selection requires 100 events, 30 UPCs and 20 stores per type. These are operational minimums, not a power guarantee. Events can share controls and products.

Holm adjustment covers all 21 primary tests jointly: S, P8 and C8 for seven eligible types. All S estimates and five C8 estimates survive at 5%. Laundry C8 has adjusted p=0.232 despite its unadjusted positive interval; paper-towel C8 is also inconclusive. No P8 estimate is significant even before correction. See [exact corrected estimates](../results/extension_v2/tables/primary_corrected.csv).

Dish detergent's pretrend diagnostic has nominal p=0.024. This concern limits a causal interpretation; other nonsignificant pretrend diagnostics do not validate the comparison design. The seven types should not be counted as seven independent experiments because promotions and local shocks may be correlated.

## Scope and the initial analysis

The expansion adds dish detergent, fabric softener, paper towels, toothpaste and bar soap to the original two types. Shampoo and body wash fail the main event/product support requirements (20/7 and 45/7 events/UPCs). Their estimates remain supplementary; higher-coverage alternative definitions do not retroactively qualify them for the main result.

The expansion protocol and metadata rules were set before estimating the new types, after the initial two-type findings were known. This is not whole-study preregistration. Product names and commodity codes were screened without choosing products for desired post-sale responses. Shampoo is a conservative name-confirmed subset; softener files include excluded stain treatments/starch, and wet tissue products are excluded from the revised toilet-paper scope. The household crosswalk was also narrowed. These changes explain differences from the [initial report](archive/research_report_v1.md).

## Sensitivity and observation selection

The nine-specification grid is shared across all nine candidates: main, 5%/20% discount thresholds, 13-week maximum and 26-week 90th-percentile references, repeated sales, four-week follow-up, placebo dates and zero-preserving follow-up. Additional estimates examine UPC-equal weights, pre-volume restrictions, one-week events, the common calendar period, coupon tags, alternative clusters, discount strata when support permits, and leave-one-UPC-out stability. All outcomes are retained in the [results catalog](../results/README.md).

Main complete-price windows exclude zero-sales weeks because zero MOVE is accompanied by zero/unobserved PRICE. Zero-preserving follow-up retains observed valid quantities, including zero, but requires observed sale boundaries. It permits later promotions and rematches controls using their earlier status. Thus it changes both the sample and the estimand. Common-event comparisons still rematch controls. Neither approach establishes a population treatment effect or a pure missingness-bias correction.

Laundry P8 is −1.91 [−4.09, 0.27] in the main specification and +3.27 [1.00, 5.55] with zero-preserving follow-up. The original 37.7% offset is therefore an unstable descriptive ratio, not a stockpiling share or a budget multiplier. Ratios remain unbounded and are omitted when the S positivity screen fails. Four-, two- and eight-week cumulative results within the main specification use the same eight-week eligible cohort; the separate four-week specification changes eligibility. Twelve-week follow-up was not run.

## Household purchase behavior

Within-household-product quantity models and household restricted-wait models include calendar-week effects and coupon use, with household-cluster uncertainty. All condition on an observed purchase. No future household activity is used to select purchasers; purchases in the final 56 days are excluded by date. No next purchase within the horizon contributes 56 days rather than being dropped. Attrition from this retailer is not observed.

Eighteen primary household quantity/wait comparisons receive Holm adjustment. Toilet-paper waiting time is +3.34 days [2.09, 4.59] and survives correction. The paper-towel quantity association also survives, but the source type includes holders, so it is not clean corroboration for pure paper towels. Nominal quantity associations for dish detergent and bar soap and the toothpaste wait association do not survive correction. Some within-product quantity comparisons have fewer than 100 switching households and are explicitly exploratory. See [household primary results](../results/extension_v2/tables/household_primary_corrected.csv).

Additional outcomes cover future purchase days, future and cumulative packages, same-day aggregation, return to the same UPC, and adjustment for purchase intervals known before the index occasion. Conditioning on current purchase quantity is secondary because quantity can be a mediator. Cross-source agreement cannot identify what fraction of a particular store's sales is caused by inventory behavior.

## Revenue and substitution

Quantity lift is not revenue lift. For example, dish detergent's cumulative package contrast is positive but its sales-dollar contrast is −$1.63 [−$17.50, $14.24]; detergent remains +$3.40 [−$11.78, $18.57]. These are nominal historical receipts implied by MOVE×PRICE/QTY, not profit. Revenue tests are supplementary and are not in the 21 primary quantity tests.

A fixed-pre-event-assortment diagnostic selects each store's product universe using at least ten valid quantity records during the prior thirteen weeks, then requires complete quantities across the whole event window for that universe. Missing records are not set to zero. Coverage is substantially reduced, and the store-specific universes and product-event matching do not establish category-wide counterfactual demand. These are secondary contrasts, not evidence of market expansion or a decomposition of brand substitution.

## Practical meaning

Measure promotion-period, post-period and cumulative units and dollars over an explicit horizon. Avoid assuming either permanent expansion or complete purchase acceleration. More product types improve scope within one historical chain, not causal identification, external validity, or measurement of consumption. Unobserved promotion support, local demand, stockouts, assortment and shopping elsewhere can explain the findings. No optimal discount, profit, inventory quantity or universal offset is estimated.
