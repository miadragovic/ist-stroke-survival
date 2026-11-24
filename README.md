# Predicting in-hospital death after acute stroke (International Stroke Trial)

AI for Healthcare, final group assignment. _Group members: to add._

> **Status:** draft. Steps 1-5 of the notebook are filled in; sections marked _TODO_ are completed as the project progresses.

## 1. Introduction and purpose

About 1 in 11 patients with an acute stroke dies in hospital within two weeks, and over a third of those deaths happen in the first three days. If stroke teams knew early which patients are at highest risk, they could monitor them more closely, involve senior doctors sooner and talk with families in time.

**Question:** at randomisation (within 48 hours of stroke onset), which patients will die in hospital within 3, 7 and 14 days?

## 2. Project structure

| File | Role |
|---|---|
| `AI4HC_IST_group_notebook.ipynb` | The full analysis, 15 steps, each ending with a "So what!?" |
| `utils.py` | Reusable functions: loading, cleaning, outcome construction, tables, preprocessing |
| `environment.yml` | Pinned Python environment |
| `MODEL_CARD.md` | Summary of the final model (_TODO, Step 15_) |
| `data/` | `IST_corrected.csv` and `IST_variables.csv` (download, see below; not committed) |
| `outputs/` | Generated files, e.g. `split_manifest.csv` |
| `figures/` | Saved plots |

## 3. Install and environment

```bash
conda env create -f environment.yml
conda activate ist-survival
```

## 4. Quickstart

1. Download `IST_corrected.csv` and `IST_variables.csv` from [Edinburgh DataShare](https://datashare.ed.ac.uk/handle/10283/128) into `data/`
2. Run `jupyter lab`, open the notebook, then *Kernel → Restart kernel and run all*

## 5. Data description

| Item | Description |
|---|---|
| Source | International Stroke Trial database, version 2 (corrected), Sandercock et al., *Trials* 2011;12:101. Public, de-identified |
| Cohort | 19,435 patients randomised 1991-1996 in 467 hospitals, 36 countries; 30 excluded (in-hospital status unknown), leaving 19,405 |
| Time origin | Randomisation (within 48 hours of stroke onset) |
| Event | Death in hospital (1,686 patients, 8.7%, within 14 days) |
| Competing event | Discharge alive (7,678 patients, 39.6%) |
| Censoring | Still in hospital when the 14-day form closes (10,041 patients, 51.7%) |
| Predictors | 20 variables known at randomisation: age, sex, consciousness, hours from stroke, symptoms on waking, atrial fibrillation, prior aspirin or heparin, CT findings, systolic blood pressure, 8 neurological deficits, stroke subtype |
| Caveats | 1990s care before thrombolysis; trial patients selected; file encoded in cp1250 with Polish month names in `RDATE`; "99" and "U" codes mean unknown |

## 6. Model evaluation

_TODO (Steps 10-14): metrics with confidence intervals, calibration, trade-offs and the agreed decision threshold._

## 7. Reproducibility

| Item | Value |
|---|---|
| Random seed | 42 (Step 2 configuration cell) |
| Data checksum (sha256) | `a350aed2329bbcde23c05caaa96b9275b44b017adecc2fd02231d590454695d5` |
| Split | By randomisation year: train 1991-1994, validation 1995, test 1996 |
| Split manifest | `outputs/split_manifest.csv`, sha256 printed in Step 5.3 |
| Saved model | _TODO (Step 14)_ |
