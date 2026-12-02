# Model card: 14-day in-hospital death after acute stroke (logistic regression)

| Field | Value |
|---|---|
| Version and date | v1.0, 2026-12-02 |
| Authors and contact | Group 3: Maria Jose Colmenarez Ortiz, Diana Carolina Cordovez Young, Omar Ramzi F.Majdalawi, Mia Dragovic; contact: mdragovic.ieu2023@student.ie.edu |
| Notebook and saved model | `AI4HC_IST_group_notebook.ipynb`; `outputs/final_model_logistic_14d.joblib` (created when the notebook runs, Step 14.3) |
| Data and split fingerprints | data sha256 `a350aed2329bbcde23c05caaa96b9275b44b017adecc2fd02231d590454695d5` (Step 2); split manifest sha256 starting `f62c3e970b47ff39` (Step 5.3) |

## 1. Model details (Transparency)

- **Model type and inputs:** logistic regression on 20 variables known at randomisation (age, sex, consciousness, hours from stroke, symptoms on waking, atrial fibrillation, prior aspirin or heparin, CT findings, systolic blood pressure, 8 neurological deficits, stroke subtype). Missing numbers are filled with the training median, missing or "can't assess" categories are kept as their own category, giving 52 model inputs (Step 5.4). Tuned with 5-fold cross-validation on training patients only (Step 8). No recalibration needed at 14 days (Step 11)
- **Outcome and horizon:** death in hospital within 14 days of randomisation (separate models were also built for 3 and 7 days)
- **Time origin and what ends follow-up:** randomisation, at most 48 hours after stroke onset. Discharge alive is a competing event (counted as "did not die in hospital"); patients still in hospital at day 14 are censored when the trial's form closes
- **Why this model:** as good as Cox and random forest at every horizon (paired bootstrap, Step 10.2), simpler to explain and fully reproducible

Notebook source: Steps 2, 5 and 8

## 2. Intended use (Usefulness)

- **Decision supported:** flag patients at high risk of dying in hospital for closer monitoring on the stroke unit and an early senior review, including a timely conversation with the family
- **Intended users and setting:** stroke-unit doctors and nurses, at or soon after admission
- **Out-of-scope uses:** decisions to withhold or limit treatment; use by patients or insurers; children; any hospital or time period without local validation (the model was built on 1990s data); risk after discharge or beyond 14 days
- **Human oversight:** every alert is reviewed by a senior stroke doctor, who can override it at any time. The model never replaces clinical judgement, and "no alert" never means "safe"

Notebook source: Step 1

## 3. Data (Security and privacy, Transparency)

- **Source:** International Stroke Trial database, version 2 (Sandercock et al., *Trials* 2011;12:101), [Edinburgh DataShare](https://datashare.ed.ac.uk/handle/10283/128). Public and de-identified; 1991-1996; 467 hospitals in 36 countries
- **Cohort:** 19,435 patients randomised; 30 excluded because their in-hospital status is unknown, leaving 19,405 (Step 3.5)
- **Outcome by day 14:** 1,686 died in hospital (8.7%), 7,678 went home (39.6%), 10,041 still in hospital (51.7%) (Step 3.5)
- **Split by year (Step 5.2):** train 1991-1994: 10,192 patients, 931 deaths; validation 1995: 6,543 patients, 542 deaths; test 1996: 2,670 patients, 213 deaths (Step 14.1)
- **Known gaps:** atrial fibrillation and prior aspirin missing for 5.1% (pilot phase), prior heparin for 1.8%; "can't assess" common for some deficits (e.g. vision in 20%), mostly in drowsy patients (Step 3.6). The UK, Italy and Switzerland hold 60% of patients, and almost all are from Western Europe (Step 4.5). Trial patients were selected (consent, randomised within 48 hours). Early outcomes were recorded by doctors who knew the treatment arm

Notebook source: Steps 3, 4 and 5

## 4. Performance (Usefulness)

Test set (1996), opened once, day 14: 2,670 patients, 213 deaths (8.0%). 95% CIs from 1,000 bootstrap resamples (Step 14.1).

| Metric | Value (95% CI) | Baseline or reference |
|---|---|---|
| Discrimination, AUROC and C-index | AUROC 0.811 (0.785-0.836); validation 0.819 | Cox model AUROC 0.811 (0.786-0.837), Harrell's C-index 0.788 (0.760-0.814); random forest 0.804 (0.776-0.832) |
| AUPRC versus prevalence | 0.287 (0.236-0.351) | prevalence 0.080 (random guessing) |
| Brier score and Brier skill score | Brier 0.0650 (0.0584-0.0725); skill score 0.115 (0.073-0.154) | average-risk baseline (everyone given 8.0%); validation skill score 0.128 (0.103-0.150) (Step 10.1) |
| Calibration | slope 1.00 (0.89-1.14); observed/expected 0.95 (0.85-1.07); highest-risk tenth 33.5% predicted vs 28.1% observed (23.0-33.8%) (Step 14.2) | perfect calibration: slope 1, O/E 1 |

Notebook source: Steps 10, 11 and 14

## 5. Fairness and subgroups (Fairness)

Test set, day 14, alert if risk ≥ 13% (Step 14.2). Validation results in Step 13 show the same pattern.

| Subgroup | n | Deaths | Observed vs predicted risk | AUROC | Deaths flagged (95% CI) | Flag |
|---|---|---|---|---|---|---|
| Female | 1,186 | 101 | 8.5% vs 8.9% | 0.82 | 60% (50-70) | |
| Male | 1,484 | 112 | 7.5% vs 8.0% | 0.80 | 54% (46-64) | |
| Under 70 | 1,078 | 58 | 5.4% vs 5.2% | 0.82 | 41% (29-55) | ⚠️ deaths flagged less often |
| 70-79 | 905 | 70 | 7.7% vs 8.4% | 0.79 | 50% (38-61) | |
| 80 and over | 687 | 85 | 12.4% vs 13.5% | 0.79 | 74% (65-82) | |
| UK | 680 | 64 | 9.4% vs 9.9% | 0.80 | 62% (51-74) | |
| Italy | 412 | 24 | 5.8% vs 8.0% | 0.85 | 67% (48-85) | ⚠️ over-predicted, few deaths |
| Switzerland | 245 | 18 | 7.3% vs 10.0% | 0.77 | 61% (36-83) | ⚠️ over-predicted, few deaths |
| Other countries | 1,333 | 107 | 8.0% vs 7.4% | 0.82 | 51% (42-61) | |

- **Fairness definition used:** a patient who will die should have a similar chance of being flagged in every group, and predicted risks should match observed risks in every group. Different alert rates are expected where true risk differs (older patients really are at higher risk)
- **Main gap:** among under-70s who died, 41% were flagged versus 74% among patients 80 and over. The confidence intervals do not overlap, and the same gap was seen on validation (52% vs 68%, Step 13). The model ranks younger patients well, but their risks mostly stay below the single 13% threshold
- **Calibration:** risks were too high in Italy and Switzerland, based on only 24 and 18 deaths. No group had fewer than 10 deaths
- **Robustness:** a model retrained without each country ranked that country's patients almost exactly as well (AUROC change at most 0.002, validation, Step 13)

Notebook source: Step 13

## 6. Decision threshold and workload (Safety)

- **Threshold and why:** alert if predicted 14-day risk is at least 13.0%. The stroke team can review at most 20 of every 100 patients (capacity set in Step 1, before any results); 13.0% is the risk that flags the top 20% of validation patients (Step 12.2). It was not changed for the test set
- **Per 100 test patients:** 20.1 alerts, 4.6 deaths found, 3.4 deaths missed (122 of 213 deaths found, 57%); 4.4 reviews per death found (Step 14.2)
- **Net benefit at 13%:** 2.25 per 100 patients (1.49-3.10), versus 0 for alerting no one, and 7.99 (7.13-8.74) higher than alerting everyone (Step 14.2). On validation, the model beat both at every threshold from 1% to 30% (Step 12.1)
- **Compared with a simple rule:** flagging every drowsy or unconscious patient (23.5 alerts per 100) found 139 deaths; the model with the same number of alerts found 141 (+2, 95% CI -0.34 to +0.49 per 100). The model adds little over this bedside check for finding deaths (Steps 12.2 and 14.2)

Notebook source: Steps 12 and 14

## 7. Limitations and risks (Safety, Transparency)

- **Dominated by one bedside sign:** consciousness is by far the strongest input (Step 9), so the model largely reproduces the rule "drowsy or unconscious"
- **Possible shortcuts:** "CT before randomisation" lowers predicted risk (hazard ratio 0.83, Step 7.1), probably a marker of better-equipped hospitals rather than of the patient. Later randomisation also lowers risk because the sickest patients die early (survivor effect, Step 7.1)
- **Blood pressure:** risk is higher at low blood pressure (mild U-shape, Step 9.3), which a logistic regression with a straight-line term cannot capture
- **Associations, not causes:** no input should be read as something to change to lower risk
- **Old data:** 1990s care, before clot-dissolving drugs, clot removal and modern stroke units, so today's risks are likely lower
- **Small test set:** 213 deaths, so some estimates have wide intervals
- **Potential harms and mitigation:**
  - Missed deaths, especially in younger patients: "no alert" must not mean "safe"; consider a lower threshold for younger patients with clinicians
  - Alert fatigue (4.4 reviews per death found): keep alerts within capacity and monitor the alert rate
  - Self-fulfilling prophecy (a high score leading to less active care): the model is for more attention, never for limiting treatment
  - Unequal accuracy between countries: recalibrate locally before use

Notebook source: Steps 6, 7, 9 and 14

## 8. Monitoring and maintenance (Safety)

- **What to track, every month:** death rate, case mix (age, share drowsy or unconscious), alert rate per 100 patients, observed vs predicted deaths (O/E), calibration slope, and the share of deaths flagged by age group, sex and site
- **Triggers:**
  - O/E or slope outside 0.8-1.2: recalibrate on recent local patients
  - Alert rate outside 15-25 per 100: review the threshold with the stroke team
  - AUROC below 0.75 or a clear change in case mix: retrain
  - Decisions are taken by the stroke unit's lead clinician together with the data team
- **Next validation step:** external validation on recent patients from a modern stroke registry, then a silent pilot (alerts recorded but not shown) before any clinical use

Notebook source: Step 14

---
Based on Mitchell et al. (2019) Model Cards for Model Reporting, Sendak et al. (2020) Model Facts labels, and the CHAI Applied Model Card (2024 draft). Adapted for the AI for Healthcare group assignment.