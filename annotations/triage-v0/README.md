# A2 annotation artifacts

This directory contains 20 first-pass labels and a 10-episode review, both prepared with AI assistance. The user adopted the initial labels and confidence ratings; the review combines two user judgments structured with AI and eight AI re-reviews. Agreement is descriptive, not an independent blind-repeat result; labels remain provisional.

| Path | Purpose |
| --- | --- |
| first-pass.jsonl | 20 first-pass annotations; method wording shortened, judgments unchanged |
| first-pass-session.json | Annotation method, provenance and pending-review metadata |
| selection.json | Original selection of 20 episodes |
| repeat-selection.json | Original purposive selection and presentation order of 10; retained as historical metadata |
| ai-assisted/ai-assisted-review.jsonl | 10 review annotations with per-record provenance |
| ai-assisted/comparison-pairs.csv | Comparison generated directly from the original first-pass file and review, joined by episode ID |
| integration-check.json | Integration checks and SHA-256 hashes of data files |

The first-pass session remains not_frozen; full evidence-window verification is pending. Keep uncertain judgments for 000127 and 000065; the latter's review failure type remains missing. Do not replace the first-pass labels with review labels.

Integration verified 20 unique first-pass IDs, 10 unique review IDs, review membership in the first pass, selection membership/order and the first-pass session hash. This checks packaging, not the semantic correctness of the labels. Raw episode logs were not revalidated during integration.

Keep this entire directory out of agent prompts, retrieval, tools and prompt-tuning inputs. Related to #10; no completion claim.

The comparison CSV uses user_with_ai_assistance for all 10 review_source values at the user's request. Detailed original judgment sources remain in ai-assisted/ai-assisted-review.jsonl.

## Agreement reproduction

Run `python tools/calculate_agreement.py` from the repository root. The script joins the two JSONL files directly; it does not use the normalized CSV source column.

- `ai-assisted/agreement-results.json`: calculated metrics, exclusions, disagreements and input hashes.
- `ai-assisted/review-report.md`: methodology, results, validation and remaining work.
