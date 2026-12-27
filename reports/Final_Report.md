# Zippto Night Owl — Final Assessment Report

## Executive summary
Night orders are 16.91% of delivered orders since launch. Night contribution margin is approximately ₹-189.05/order after allocating all enabled-store night costs, including zero-order store-nights; day margin is ₹94.65/order. Recommendation: do not scale blanket night operations yet.

## Data quality and cleaning
| Issue | Finding | Treatment |
|---|---:|---|
| Duplicate order IDs | 3,702 extra rows | Deduplicate by order_id; prefer app copy where paired. |
| City variants | Bombay/Mumbai; BLR/Bangalore/Bengaluru; Gurgaon/Gurugram; Hyd/Hyderabad | Canonicalize to four cities. |
| UTC timestamps | 102,224 rows end in Z | Convert UTC to IST (+05:30); unmarked app timestamps treated as IST. |
| Refund rows | 10,128 negative rows | Link -R rows to base order; exclude refund rows from delivered count. |
| Test orders | 917 flagged rows | Exclude is_test=True. |
| Cancelled orders | 8,793 rows | Exclude; count delivered only. |

## Twelve business questions
1. **Cleaned delivered orders:** 316,981. Count cleaned, non-test DELIVERED rows after deduplication.
2. **Net GMV by city since launch:** Bengaluru ₹9,534,485.35; Mumbai ₹8,651,365.70; Hyderabad ₹5,109,788.25; Gurugram ₹5,062,052.38. Sum GMV less linked refunds by canonical city since 28-Sep-2026 IST.
3. **Night share:** 16.91%. Night delivered orders (00:00–03:59 IST) divided by all delivered orders since launch.
4. **AOV:** Night ₹474.36; Day ₹575.10.
5. **On-time delivery:** Night 79.67%; Day 67.00%.
6. **Contribution margin/order:** Night ₹-189.05; Day ₹94.65. Formula: (net revenue − rider − packaging − night store costs) / orders. Night store cost: 16 stores × 56 nights × ₹2,300, including zero-order store-nights.
7. **Worst city night CM/order:** Hyderabad, approximately ₹-284.06/night order. City-level night CM uses 4 enabled stores × 56 nights × ₹2,300 per city.
8. **Night repeat rate:** 39.27% (2,237 / 5,697). Customers with at least two night orders divided by customers with at least one night order.
9. **Refund rate:** Night 2.61%; Day 1.93%.
10. **Duplicate rows removed:** 3,702.
11. **UTC-stamped raw rows:** 102,224.
12. **Experiment night orders per assigned user:** Free delivery 0.2222; Control 0.1952; relative lift +13.81%.

## Unit economics and experiment
Net revenue is calculated as 22% × (GMV − discount − linked refunds) + delivery fee. Rider cost is mapped by order hour; packaging is ₹7/order. Night store costs include 16 enabled stores for each of 56 post-launch calendar nights, even when no orders occurred, totaling ₹20,60,800. The total fixed night-store cost is divided by all night orders for the overall night margin.

Free-delivery group: 0.2222 night orders per assigned user; control: 0.1952; relative lift: 13.81%. Customer-level Welch t-test on night-order counts: p=4.21×10⁻⁴. Bootstrap 95% CI for absolute difference: +0.0157 to +0.0389 night orders/user. Conversion: 62.34% vs 62.16%; order frequency: 1.257 vs 1.213 orders/assigned user; AOV: ₹559.30 vs ₹556.77. Validate randomization balance and pre-period comparability before causal claims.

## CFO memo — decision
**Decision:** Do not scale blanket midnight–4 AM delivery or blanket free delivery yet. Continue a limited city/store pilot with explicit contribution guardrails.

**Evidence:** (1) Night margin is ₹-189.05/order vs +₹94.65 day. (2) Night AOV is ₹474.36 vs ₹575.10 day, and refund rate is 2.61% vs 1.93%. (3) Night on-time is 79.67% vs 67.00%; free delivery is associated with +13.81% night orders per assigned user, but volume lift does not prove profit lift.

**Actions:** Prioritize Hyderabad and Gurugram for unit-economics fixes; consolidate low-utilization store-nights; test minimum basket/targeted delivery fee; evaluate incremental contribution per assigned user. Monitor repeat and weekly novelty trends before rollout.

**Risks:** Fixed-cost allocation, refund linkage, timestamp assumptions, self-selection in observed behavior, and short post-launch window. Reconcile with Finance.

## AI judgment
AI accelerated profiling, query scaffolding and interpretation. Outputs were checked with direct pandas aggregations, raw row counts, distinct order IDs, timestamp conversion and independent margin recomputation. Likely AI errors include treating all timestamps as IST or allocating store cost only to occupied store-nights; both would distort results. These assumptions were documented and tested.

## Reproducibility notes
The repository includes query templates and a cleaning notebook starter, but not the full raw/cleaned CSV extracts. The Streamlit dashboard source expects a generated cleaned launch extract at `data/cleaned/launch_delivered_orders.csv`; it is not a live hosted dashboard. Re-run the pipeline against the assessment dataset and verify the figures and assumptions before operational use.
