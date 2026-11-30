# OpenML KC2 — Exploratory Baseline Comparison

**Status:** Completed, exploratory; **not** an independent validation of scientific novelty.

## Evidence

Inputs: `paired_metrics.csv` from OpenML task 3913 (kc2), runs 10249991 (baseline) and 10249868 (challenger), positive class `yes`; 10 paired splits and 522 matched prediction rows as stated in the source screening result. FPR limit = 0.01. The calculation reproduces descriptive outcomes from the source metrics. No source provenance or preprocessing equivalence has been independently certified.

## Frozen decision definitions

1. **Recall-only baseline** flags a challenger improvement when its recall is strictly greater on a split, regardless of FPR or protocol evidence.
2. **FPR-aware baseline** flags a *conditionally admissible descriptive* improvement only when both methods have FPR ≤ 0.01 and challenger recall is strictly greater.
3. **Auditor's reconstructed decision semantics:** descriptive comparison follows rule (2); a scientifically verified support claim requires independent evidence of comparability, **which is unavailable here**. This comparison does not call the running Auditor endpoint; the earlier UI test showed `comparability=UNVERIFIED` and `scientific_claim_status=NOT_SUPPORTED_AS_STATED` for the aggregate claim.

## Observations

| Observed quantity | Count |
| --- | ---: |
| Paired splits | 10 |
| Recall-only challenger-improvement flags | 2 |
| FPR-aware conditional improvements | 0 |
| Auditor conditional descriptive improvements | 0 |
| Independently verified scientific support claims | 0 |
| Recall-only positive flags not satisfying both FPR limits | 2 |
| FPR-infeasible splits | 8 |
| Feasible splits with baseline better | 1 |
| Feasible split ties | 1 |

Specifically, splits 1 and 8 have greater challenger recall but violate joint FPR feasibility, hence the naive recall-only flags do not justify an improvement **under the specified FPR requirement**. This is not evidence that those model results are intrinsically invalid.

## Interpretation and decision gate

The **FPR-aware baseline and the Auditor's descriptive rule agree on this entire example**. Therefore this pilot shows the usefulness of *respecting the declared constraint*, **not** incremental numeric performance or novel scientific methodology. The extra comparability status is relevant, but cannot be benchmarked here because all relevant independent comparability evidence is missing and there are no independently annotated verified/incompatible cases.

**Next go/no-go requirement:** Assemble externally sourced experiments spanning verified comparable, documented incompatible, and evidence-insufficient conditions, independently label them before viewing the Auditor outputs, and compare both a transparent metadata-aware rule baseline and the Auditor. If they behave identically, report an engineering tool rather than asserting new research methodology.

Do **not** compute significance, false-positive scientific-support rates, or effectiveness percentages from these 10 correlated folds. They are from one task, not independent studies.

To reproduce: `python validation/openml_baseline_comparison.py validation/openml_pilot/paired_metrics.csv`.
