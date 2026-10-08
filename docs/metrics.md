# Metrics

`dah eval` scores `inputs.md`, `brd.md`, and `prd.md` in milliseconds with no model calls. Each metric is 0-1 (n/a when it does not apply); the composite is the weighted mean of applicable metrics, shown as 0-100. Weights, budgets, bands, thresholds, and the weak-language lexicon are configurable in `dah.json`.

## Dimensions and weights

| Document | Dimensions (weight) |
|---|---|
| inputs | structure 20, provenance 60, concision 20 |
| BRD | structure 15, grounding 35, clarity 20, objectives 15, concision 15 |
| PRD | structure 10, traceability 30, clarity 15, testability 25, measurability 10, concision 10 |

Bands: **ready** at 85+, **needs-work** at 70-84, **poor** below 70, and **blocked** whenever a gate fails.

## Grounding and traceability

A citation **supports** an item when, after removing stopwords, generic terms, IDs, and numbers and stemming, the two texts share at least 2 content stems, or 1 stem covering at least 25% of the citing item's stems. Only supporting citations count, so citing more items cannot raise a score.

| Metric | Formula | Weight (BRD / PRD) | Basis |
|---|---|---|---|
| citation_coverage | items with a supporting citation to an allowed upstream family ÷ items that must cite | 9 / 9 | Ragas faithfulness; requirement-to-source linkage (NASA SATC) |
| citation_precision | supporting upstream citations ÷ all upstream citations | 8 / 7 | anti-stuffing complement |
| input_coverage (BRD) | confidence-weighted IN items reached by a supporting citation or supported prose disposition ÷ all IN | 8 / - | Ragas context recall |
| upstream_coverage (PRD) | BO and BR (or IN without a BRD) reached by a supporting citation ÷ total | - / 9 | coverage, completeness |
| numbers_grounded | numeric claims that appear in the text of a cited item ÷ numeric claims | 5 / 5 | hallucinated-number check |
| evidence_strength (BRD) | mean confidence weight of IN reached (validated 1.0, assumed 0.6, unknown 0.3) | 5 / - | evidence quality |

Upstream families: BO, BR, CON cite IN; FR, NFR cite BR, BO, CON, or IN; US cites BR, BO, or IN; SM cites BO, BR, or IN; AC cites FR, US, or NFR. A cited `DEC` grounds numbers only when it names its decider ("agreed by &lt;Name&gt;") or cites an IN; an `ASM` only when it cites an IN. Required item families that are empty score 0, not n/a.

## Clarity, testability, and measurability

| Metric | Formula | Weight (BRD / PRD) | Basis |
|---|---|---|---|
| ambiguity | 1 − mean(min(1, 0.5 × weak-term hits)) per item; quoted text is ignored; quality and comparative terms are waived when the item has a number | 10 / 8 | Requirements Smells; NASA SATC quality indicators (original word lists) |
| atomicity | 1 − share of items with 2+ normative modals, "and/or", semicolons, 3+ sentences, or 2+ "then" | 6 / 4 | ISO/IEC/IEEE 29148 "singular" |
| modality | BRD: BR uses must, shall, will, or needs to. PRD: FR matches "[condition,] the &lt;system&gt; shall &lt;response&gt;"; US matches "As a &lt;role&gt;, I want &lt;goal&gt;, so that &lt;benefit&gt;" (0.8 without the benefit) | 4 / 3 | EARS (Mavin et al.); Quality User Story framework |
| alignment (BRD) | BR items citing a BO ÷ BR items | 5 / - | objective traceability |
| smart | per BO (BRD) or SM (PRD): specific, measurable (a target value; a baseline after "from" or "currently" does not count), relevant, time-bound (a deadline such as a date, quarter, fiscal year, or "within N months"; a frequency such as "weekly" does not count, and "within N days" beside a dated deadline is the target), plus a measurement method for SM; mean pass rate | 10 / 10 | SMART objectives |
| ac_coverage (PRD) | FR and US with at least one AC ÷ FR and US | - / 10 | requirement-to-test linkage (NASA SATC) |
| ac_form (PRD) | 1.0 Given/When/Then; 0.85 When/Then; 0.5 Then only | - / 7 | Gherkin keywords |
| nfr_quantified (PRD) | 0.6 for a threshold (number with unit or comparator) + 0.4 for a verification method | - / 8 | measurable quality attributes |

## Structure and concision

| Metric | Formula | Weights (inputs / BRD / PRD) |
|---|---|---|
| sections | required sections present and non-empty ÷ required | 10 / 8 / 6 |
| ids | 1 − (duplicate + misplaced + malformed IDs) ÷ items | 5 / 4 / 2 |
| placeholders | 1 − 0.25 × count of TBD, TODO, FIXME, `{{...}}`, `[insert ...]`, `???` | 5 / 3 / 2 |
| length_budget | 1 within budget (inputs 1,500, BRD 1,200, PRD 1,800 words), else 1 − overflow ÷ budget | 10 / 6 / 4 |
| item_length | 1 − share of items over 45 words | 10 / 4 / 3 |
| sentences | 1 − 2 × share of prose sentences over 30 words | - / 3 / 2 |
| readability | clamp((Flesch Reading Ease − 10) ÷ 40, 0, 1) | - / 2 / 1 |

## Provenance (inputs)

| Metric | Formula | Weight |
|---|---|---|
| attribution | IN items citing an existing SRC ÷ IN items | 30 |
| confidence | IN items marked `[validated]`, `[assumed]`, or `[unknown]` ÷ IN items | 20 |
| quotes_verified | quotes of 4+ words found verbatim in a local file named by a cited SRC ÷ checkable quotes | 10 |

## Gates

| Gate | Applies | Fails when |
|---|---|---|
| duplicate_ids | every status | an ID is defined twice anywhere in the spec |
| dangling_refs | every status | a document references an ID that does not exist |
| core_items | every status | inputs has no IN, BRD no BR, PRD no FR or US |
| targets | every status; `dah check` reports it as a warning in draft and an error at review and approved | a BO (BRD) or SM (PRD) lacks a target value or a deadline |
| placeholders | review, approved | any placeholder remains |
| numbers | review, approved | any numeric claim is not grounded |
| approval | approved | `approved_by` or `approved_sha` is missing, or the body changed after approval |

## Optional LLM judge

`dah judge-pack <file>` prints a rubric (grounded, necessary, unambiguous, feasible, consistent, complete, concise; 1-5 each), the JSON contract, the document, and its upstream items, bound to the body hash `doc_sha`. The `dah-req-review` judge writes the result to `.eval/<kind>.judge.json`; `dah eval` reports it as fresh or stale. Its weight is 0 by default (`judge.weight` in `dah.json`) because LLM judges show verbosity and self-enhancement bias.

## Limits

- Lexical support is a proxy: a paraphrase can be supported without shared words, and shared words do not prove meaning. The judge and human review cover meaning.
- Lexical smell checks have moderate precision (Femmer et al. report about 59%); treat them as review prompts.
- Default weights are calibrated only on the fixtures in `tests/fixtures` (good 99-100, poor 29-32, adversarial below ready). Re-calibrate on your own reviewed documents.
- Flesch scores are distorted by technical vocabulary, so readability carries little weight.

## Sources

Retrieved 2026-10-06. Standards are cited by name only; no text or word lists were copied.

- ISO/IEC/IEEE 29148:2018, requirements engineering: https://www.iso.org/standard/72089.html
- Kumar et al. (2024), NLP metric for ISO 29148 quality: https://doi.org/10.1115/DETC2024-139583
- Mavin et al. (2009), Easy Approach to Requirements Syntax: https://doi.org/10.1109/RE.2009.9
- Rosenberg et al., NASA SATC, Testing, Requirements, and Metrics: https://ntrs.nasa.gov/citations/19990095055
- Femmer et al. (2017), Rapid quality assurance with Requirements Smells: https://doi.org/10.1016/j.jss.2016.02.047
- Lucassen et al. (2016), Quality User Story framework and AQUSA: https://doi.org/10.1007/s00766-016-0250-x
- Ragas faithfulness and context recall: https://docs.ragas.io/en/stable/concepts/metrics/available_metrics/faithfulness/
- Liu et al. (2023), G-Eval: https://aclanthology.org/2023.emnlp-main.153/
- Zheng et al. (2023), Judging LLM-as-a-Judge: https://arxiv.org/abs/2306.05685
- Quattrocchi et al., LLM generation and assessment of user stories: https://arxiv.org/abs/2507.15157
- Le et al. (2024), LLMs for requirements quality assurance: https://arxiv.org/abs/2408.10886
- Flesch (1948), A new readability yardstick: https://doi.org/10.1037/h0057532
- Gherkin reference: https://cucumber.io/docs/gherkin/reference/
- Atlassian, product requirements documents: https://www.atlassian.com/agile/product-management/requirements
