# ML Research Claim Auditor — Independent Validation Protocol (Draft v0.1)

**Purpose:** Determine whether the Auditor's claim decisions are accurate, reproducible, and useful beyond simple metric comparison. This protocol does **not** establish originality by itself.

## Research questions

- **RQ1 (decision safety):** How often does the Auditor falsely support an experimental claim when the underlying comparison is invalid or the evidence is insufficient?
- **RQ2 (discrimination):** Can it distinguish comparable-supported, comparable-unsupported, incompatible, and unverifiable evaluations on independently annotated studies?
- **RQ3 (incremental value):** Does it outperform a plain recall/FPR comparison and a metadata-rule baseline on these outcomes?

## Reference-set construction

1. Assemble **at least 40 independently documented experimental comparisons** (target, not a proven statistically sufficient sample size). Include published or openly reproducible experiments from more than one dataset, protocol, and author/repository. Record citation, snapshot/version, license, and evidence provenance.
2. Balance the sample intentionally across supported, unsupported, incompatible, and insufficient-evidence cases; report this as a challenge sample, not natural-world prevalence.
3. For each comparison, preserve reported metrics, FPR threshold, split identifiers, dataset and target-class definitions, plus source documentation or hashes of source files where available. Never assume matching string identifiers prove equal test populations.
4. **Two independent annotators** label each case using a written rubric while blinded to the Auditor decision. They should not use the Auditor to construct the reference label. Resolve disagreements with documented adjudication and report initial inter-annotator agreement.
5. Freeze the reference labels, exclusions, and analysis plan *before* running the final evaluation. Put uncertain/unresolvable cases into a separately reported category.
6. Keep a held-out subset gathered from different sources/experiments for the final result. Do not tune decision rules on the held-out subset.

## Reference labels

- `SUPPORTED_DESCRIPTIVELY`: Evidence identifies comparable methods and paired results satisfying the explicit constraint and supporting the directional, descriptive claim. **Not** a claim of significance.
- `NOT_SUPPORTED`: Evidence is comparable but fails the stated directional/constraint rule.
- `INCOMPATIBLE`: Documented differences make the comparison invalid for the stated claim.
- `INSUFFICIENT_EVIDENCE`: Available documentation cannot establish necessary comparability or support.
- `UNRESOLVED`: Independent annotators cannot confidently decide, even after adjudication; exclude from main accuracy denominator, report separately.

The existing program outputs (`DESCRIPTIVE_SUPPORT_ONLY`, `NOT_SUPPORTED_AS_STATED`, `BLOCKED_INCOMPATIBLE`, `NOT_VERIFIED`) must be mapped to the reference labels *before* evaluation, and the mapping version recorded. Conditional/partial support and missing-pair statuses may need explicit mappings or case-level handling: document rather than silently collapse.

## Baselines

1. **Naive metric baseline:** Compare recall numbers and FPR threshold only; ignore all provenance/comparability metadata. Specify exact handling of missing and ambiguous data.
2. **Explicit metadata-rule baseline:** Check matching declared dataset, protocol, class and split, and reject documented metadata conflicts; do not use Auditor internals. Define all tie and missing-value behavior independently.
3. **Auditor:** Run a frozen commit, input schema and configuration.

Important: Comparing against a deliberately weak metric baseline alone cannot demonstrate original method novelty. Explicit rules substantially overlapping with Auditor must be analyzed as such.

## Primary metrics and analysis

- **Unsafe support rate:** `false_positive_support / all_reference_NOT_SUPPORTED_or_INCOMPATIBLE_or_INSUFFICIENT_EVIDENCE` (report exact numerator, denominator, and 95% confidence interval). This is not the ML classifier's false-positive rate.
- Per-label confusion matrix, macro-F1, support precision and recall, abstention/uncertainty rate and coverage.
- Paired comparisons on identical cases (e.g. McNemar analysis of correctness, where valid), with uncertainty intervals. State unit of independence and avoid treating split-level measurements as independent studies.
- Stratify outcomes by dataset, source, protocol, metadata completeness and conflict type; describe selection bias.
- Document all excluded/unresolved cases and error examples. Avoid significance claims if the sample or assumptions do not justify them.

## Acceptance / stop criteria

- A clean, reproducible benchmark and high test pass rates establish software reliability, **not novelty**.
- A material performance or safety gain against meaningful baselines on independent cases supports *empirical utility*; novelty still requires demonstration that the mechanism or evidence goes beyond related prior art.
- If explicit metadata rules match Auditor, report that honestly and frame the result as a validated engineering implementation, not a newly discovered scientific method.
- Before drafting a contribution claim, conduct a more systematic nearest-neighbor literature review (including Evaluation Cards and mlscorecheck), and document precisely what is absent in earlier work.

## Pilot and decision gates

- **Gate A:** 10–12 independently sourced cases, full annotation rubric and baseline outputs. Check that labeling is feasible and categories can be distinguished. *Do not treat pilot numbers as confirmatory.*
- **Gate B:** Freeze protocol and extend to the 40+ target, or justify the final sample with a precision/power calculation.
- **Gate C:** Evaluate held-out cases, calculate uncertainty and conduct error analysis.
- **Gate D:** Decide whether any demonstrably new, generalizable contribution exists. If not, stop adding features and treat the app as a useful research-support tool.

## Integrity and leakage prevention

Avoid fabricating source provenance; do not create 'real' samples by perturbing synthetic rows. Use source evidence that can be inspected. Keep synthetic metamorphic tests separate from external validation. Do not count the earlier 28 software tests as 28 independent scientific observations.
