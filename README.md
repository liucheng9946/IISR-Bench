# Incremental Imperfect-Similitude Structural Response Benchmark (IISR-Bench)

**Version 1.0** — release candidate (staging copy; not yet published). Licence status: **pending — no licence has been granted or assigned to this data; no rights are implied until a licence is added.**

## 1. Overview
IISR-Bench is a dataset of whole-history structural responses of non-perfectly-similar scaled structures. It is built by an incremental loop (predict -> select -> compute -> validate -> update): a surrogate predicts the not-yet-evaluated candidates, an acquisition rule selects the next candidates, only those are explicitly evaluated, their results are compared with the earlier predictions and added to the training set. The release contains **explicitly evaluated Reference responses** and **model-derived predicted responses for the remaining candidates**, with explicit provenance for every response.

## 2. Scientific scope
Prototype-level response prediction for scaled models under imperfect similitude; incremental dataset construction; evaluation of similitude methods (DA = dimensional analysis, CSL = classified similitude law, GSL = generalized similitude law) over sampled parameter pools. Statements apply to the sampled parameter domains only.

## 3. Benchmark scenarios
CQS (cyclic quasi-static, DA and CSL), SQS (monotonic static, DA, CSL and GSL), HS (hybrid-simulation history response, DA and CSL; displacement and restoring force matrix).

## 4. Candidate pools
| Scenario | Scale | Native pool | Reference |
|---|---|---:|---:|
| CQS | 1/2 | 560 | 235 |
| CQS | 1/4 | 385 | 385 |
| CQS | 1/10 | 455 | 295 |
| SQS | 1/2 | 560 | 560 |
| SQS | 1/4 | 385 | 267 |
| SQS | 1/10 | 455 | 221 |
| HS | 1/2 | 385 | 323 |
| HS | 1/4 | 315 | 263 |

## 5. Reference vs Predicted Response
* **Reference** — responses obtained by explicit numerical evaluation in the formal incremental protocol (initial, incrementally acquired, release-expansion, full-pool and Formal TEST Reference).
* **Predicted response** — outputs of the frozen final predictors for the candidates that are not Reference. **They are model-derived assets, not Reference, and are not claimed to be equally authoritative.** They are generated directly by the frozen predictors (no calibration or replacement) and are stored separately under `predicted_response/`.
* Every candidate has exactly one primary response provenance (`RELEASE_MANIFEST.csv`: `response_kind`, `provenance`).

| Pool | Reference | Predicted | Total |
|---|---:|---:|---:|
| CQS 1/2 | 235 | 325 | 560 |
| CQS 1/4 | 385 | 0 | 385 |
| CQS 1/10 | 295 | 160 | 455 |
| SQS 1/2 | 560 | 0 | 560 |
| SQS 1/4 | 267 | 118 | 385 |
| SQS 1/10 | 221 | 234 | 455 |
| HS 1/2 | 323 | 62 | 385 |
| HS 1/4 | 263 | 52 | 315 |
| TOTAL | 2549 | 951 | 3500 |

## 6. Incremental sequence
`sequences/` and `budget_splits.json` define, per pool, the frozen incremental path N30 -> N35 -> ... -> N100 and the release expansion that follows. Sequence version 1.0, global hash `370e081255c71b64c5921c0327239e69182e7db0ca11d44a023af0bcfe177c1b` (`INCREMENTAL_SEQUENCE_VERSION.json`).

## 7. N100
N100 is the common core incremental budget of the official acquisition trajectories (the number of explicitly evaluated Reference samples used for incremental modelling). It is **not** the final number of Reference responses.

## 8. Release expansion
After N100, additional Reference samples are retained through a frozen, sequential, batch-of-5 release-expansion sequence balancing parameter coverage, predictor uncertainty, predictor-derived boundary proximity and diversity. CQS 1/4 and SQS 1/2 are released as full pools with a frozen completion order.

## 9. SQS method-specific sequences
SQS DA, CSL and GSL each keep their own N30-N100 trajectory (`SQS_*_{DA,CSL,GSL}_incremental_sequence.csv`). Release expansion starts from the union of the three N100 sets (`RELEASE_BASE_UNION`: 146 / 153 / 126 candidates for 1/2, 1/4, 1/10); this union is not N100.

## 10. HS Formal TEST
75 (1/2) and 65 (1/4) HS candidates are Formal TEST Reference responses: included in the release totals, stored in `HS/scale_*/formal_test/`, **evaluation only — never to be used for training or acquisition**.

## 11. Data structure
```
README.md  RELEASE_MANIFEST.csv  CANDIDATE_INDEX.csv  DATA_PROVENANCE.csv  CHECKSUMS.csv
INCREMENTAL_SEQUENCE_VERSION.json  PREDICTED_RESPONSE_VERSION.json  PREDICTED_RESPONSE_MANIFEST.csv
budget_splits.json  FINAL_RELEASE_COMPOSITION.csv  sequences/  tools/read_iisr.py
CQS/scale_*/reference/<candidate>__<method>.csv      SQS/scale_*/reference/*.npz      HS/scale_*/{reference,formal_test}/*.npz
predicted_response/{CQS,SQS,HS}/scale_*/...
```
CQS responses are per-candidate CSV files (630 points: prototype displacement and force). SQS responses are NPZ bundles (151 points per candidate). HS responses are NPZ bundles (5 channels x 1005 steps; floor displacement and restoring force matrix). SQS/HS bundles are exact row slices of the source arrays.

## 12. Provenance
`DATA_PROVENANCE.csv` (one row per candidate x method: source type, provenance class, tier, source asset, record checksum), `RELEASE_MANIFEST.csv` (3500 candidate-level records), `PREDICTED_RESPONSE_MANIFEST.csv` (predictor version, training-set hash, kernel/normalisation/decoder hashes, file checksums), `CHECKSUMS.csv` (SHA-256 of every file).

## 13. Budget splits
`budget_splits.json` maps (scenario, scale, method, budget) -> candidate IDs. Responses are stored once; splits contain IDs only. For HS the release-expansion keys are total release sizes including Formal TEST, and the values list training-eligible IDs only.

## 14. Usage
* **Benchmark model training:** use **Reference only**, following the frozen sequence and budget splits.
* **Formal TEST:** use the HS Formal TEST only for evaluation.
* **Full response-space exploration / downstream use:** Reference + Predicted may be combined, always filtering by provenance.
```
python tools/read_iisr.py reference     # or: predicted | all
```
`tools/read_iisr.py` provides `list_candidates(provenance=...)` and `load_response(row, method)`.

## 15. Reproducibility
Predicted responses were generated twice in independent runs and are bit-identical. The HS physical decoder is the official frozen representation pipeline, re-executed from the official unlock ledgers and validated against the persisted latent predictions and official metrics for all 60 formal stages. Hashes of scripts, configurations and sequences are recorded in the version files.

## 16. Version
Incremental sequence v1.0 (frozen). Predicted Response Asset v1.0. Any change to the sequence requires a new sequence version.

## 17. Limitations
Results apply to the sampled parameter pools only. CQS/SQS candidate-complement evaluations are not pre-frozen Formal TESTs. For SQS, the representation dimension was selected using candidate-pool-level response information, so SQS results are not a fully blind hold-out. Predicted responses carry model error and must not be used as Reference.

## 18. License status
**Pending.** No licence is attached to this release.
