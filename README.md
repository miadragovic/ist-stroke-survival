# Predicting in-hospital death after acute stroke (International Stroke Trial)

AI for Healthcare, Final Group Assignment. **Group:** 3

## 1. Purpose

About 1 in 11 patients with an acute stroke dies in hospital within two weeks, and over a third of those deaths happen in the first three days. If stroke teams knew early which patients are at highest risk, they could monitor them more closely, involve senior doctors sooner and talk with families in time.

**Question:** at randomisation (within 48 hours of stroke onset), which patients will die in hospital within 3, 7 and 14 days?

**Intended use:** flag high-risk patients for closer monitoring and an early senior review, within a capacity of 20 alerts per 100 patients. Not for patients, insurers or decisions to withhold treatment.

## 2. Main results (test set: 2,670 patients from 1996, opened once)

| | Result |
|---|---|
| Final model | Logistic regression, 14-day horizon (chosen in Step 10.2: as good as Cox and random forest, simpler and fully reproducible) |
| Ranking (AUROC) | 0.811 (95% CI 0.785-0.836); validation 1995: 0.819. Cox model C-index 0.788 (0.760-0.814) |
| Accuracy of the percentages | Brier skill score 0.115 (0.073-0.154); calibration slope 1.00 (0.89-1.14), observed/expected 0.95; highest-risk tenth slightly over-predicted (33.5% vs 28.1% observed) |
| Workload at the agreed threshold (risk ≥ 13%) | 20.1 alerts per 100 patients; 122 of 213 deaths found (57%); 4.4 reviews per death found |
| Compared with a simple rule (flag every drowsy or unconscious patient) | at the same number of alerts, 141 vs 139 deaths found (+2, 95% CI includes 0) |
| Subgroups | similar for women and men; deaths among under-70s flagged less often (41%) than among patients 80 and over (74%) |

**Success criteria fixed in Step 1, checked on the test set (Step 14.2):**

| Criterion | Met? |
|---|---|
| 1. Finds more deaths than the simple rule at the same workload | No: the difference is too small to be sure |
| 2. Calibration slope about 0.8-1.2 | Yes |
| 3. More benefit than alerting everyone or no one | Yes |
| 4. No subgroup clearly worse | Partly: younger patients who die are flagged less often |

**Recommendation:** a promising proof of concept, not a tool ready for hospitals. A simple bedside check (drowsy or unconscious at arrival) finds about as many deaths. The model adds an honest risk percentage for every patient and can be matched to a team's capacity, but it was built on 1990s data and needs validation on modern patients first. Full recommendation, limitations, monitoring plan and next steps: notebook Step 14 and `MODEL_CARD.md`.

## 3. Project structure

| File | Role |
|---|---|
| `AI4HC_IST_group_notebook.ipynb` | The full analysis in 15 steps, each ending with a "So what!?" in plain language |
| `utils.py` | Reusable functions: loading, cleaning, outcome construction, tables, preprocessing |
| `environment.yml` | Pinned Python environment |
| `MODEL_CARD.md` | Summary of the final model (Step 15) |
| `data/` | `IST_corrected.csv` and `IST_variables.csv` (download, see below; not committed) |
| `outputs/` | Generated tables: split manifest, leakage audit, results of Steps 10-14 (CSV) and the saved final model |
| `figures/` | Saved plots |

## 4. Install

```bash
conda env create -f environment.yml
conda activate ist-survival
```

## 5. Quickstart

1. Download `IST_corrected.csv` and `IST_variables.csv` from [Edinburgh DataShare](https://datashare.ed.ac.uk/handle/10283/128) into `data/`
2. Open the notebook with the `ist-survival` kernel, then *Restart kernel and Run All*. A full run takes about 10-20 minutes (mostly the 1,000 bootstrap resamples in Steps 10-14)
3. The notebook checks the data checksum first and stops if the file is different

## 6. Data

| Item | Description |
|---|---|
| Source | International Stroke Trial database, version 2 (corrected), Sandercock et al., *Trials* 2011;12:101. Public, de-identified |
| Cohort | 19,435 patients randomised 1991-1996 in 467 hospitals, 36 countries; 30 excluded (in-hospital status unknown), leaving 19,405 |
| Time origin | Randomisation (within 48 hours of stroke onset) |
| Event | Death in hospital (1,686 patients, 8.7%, within 14 days) |
| Competing event | Discharge alive (7,678 patients, 39.6%) |
| Censoring | Still in hospital when the 14-day form closes (10,041 patients, 51.7%) |
| Predictors | 20 variables known at randomisation: age, sex, consciousness, hours from stroke, symptoms on waking, atrial fibrillation, prior aspirin or heparin, CT findings, systolic blood pressure, 8 neurological deficits, stroke subtype |
| Not used as predictors | Anything recorded after randomisation, another model's predicted risk (`EXPD14`), trial drug allocation, country and hospital (used for fairness checks only). Full list: `outputs/leakage_audit.csv` |
| Caveats | 1990s care before thrombolysis; trial patients selected; file encoded in cp1250 with Polish month names in `RDATE`; "99" and "U" codes mean unknown |

## 7. Methods in brief

| Steps | What we did |
|---|---|
| 1-2 | Clinical question, capacity (20 alerts per 100), success criteria and comparator fixed before any modelling; one configuration cell |
| 3-5 | Data checks, cohort flow, exploratory analysis; leakage audit of all 120 columns; split by year: train 1991-1994 (10,192), validation 1995 (6,543), test 1996 (2,670) |
| 6-7 | Kaplan-Meier, cumulative incidence (discharge as a competing event), Nelson-Aalen, log-rank; cause-specific Cox models, proportional hazards checks, competing-risk risks |
| 8-9 | One model per horizon (3, 7, 14 days): Cox, logistic regression, decision tree, random forest; explanations with permutation importance, SHAP, PDP/ICE and a shuffled-label check |
| 10-11 | Discrimination with bootstrap 95% CIs and paired comparisons; seeds and tuning vs noise; reliability plots with 95% intervals and a check of the highest-risk tenth; recalibration fitted on validation only |
| 12-13 | Decision curves; workload at capacity; fair comparison with the simple rule; subgroups by sex, age and country; country-held-out robustness |
| 14-15 | One final evaluation on the test set (temporal validation on a later year); saved model; recommendation; model card |

## 8. Reproducibility

| Item | Value |
|---|---|
| Random seed | 42 (Step 2 configuration cell); every bootstrap, split and model uses it |
| Data checksum (sha256) | `a350aed2329bbcde23c05caaa96b9275b44b017adecc2fd02231d590454695d5` |
| Split | By randomisation year: train 1991-1994, validation 1995, test 1996 |
| Split manifest | `outputs/split_manifest.csv`, sha256 starting `f62c3e970b47ff39` (Step 5.3) |
| Test set | Not used for any choice; opened only in Step 14 |
| Saved model | `outputs/final_model_logistic_14d.joblib` (pipeline, alert threshold, data and split checksums, package versions), reloaded and checked in Step 14.3. It is created when the notebook runs and is not stored on GitHub |
| Environment | Python 3.11, pandas 2.2.3, numpy 1.26.4, scikit-learn 1.4.2, lifelines 0.29.0, scikit-survival 0.23.1, shap 0.46.0 (`environment.yml`) |