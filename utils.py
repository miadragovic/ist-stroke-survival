"""Helper functions for the AI4HC group assignment on the International Stroke Trial (IST).

Kept out of the notebook so the analysis reads cleanly. Every function is small,
documented and free of hidden state: inputs in, outputs out.
"""
from __future__ import annotations

import hashlib
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

# ---------------------------------------------------------------------------
# Column groups (see IST_variables.csv for the data dictionary)
# ---------------------------------------------------------------------------

# Known at randomisation (time zero) and allowed as predictors
NUMERIC_PREDICTORS = ["AGE", "RDELAY", "RSBP"]
CATEGORICAL_PREDICTORS = [
    "SEX", "RCONSC", "RSLEEP", "RATRIAL", "RCT", "RVISINF", "RHEP24", "RASP3",
    "RDEF1", "RDEF2", "RDEF3", "RDEF4", "RDEF5", "RDEF6", "RDEF7", "RDEF8", "STYPE",
]
PREDICTORS = NUMERIC_PREDICTORS + CATEGORICAL_PREDICTORS

# Polish month abbreviations used in RDATE (the file was exported with a Polish locale)
POLISH_MONTHS = {
    "sty": 1, "lut": 2, "mar": 3, "kwi": 4, "maj": 5, "cze": 6,
    "lip": 7, "sie": 8, "wrz": 9, "paź": 10, "lis": 11, "gru": 12,
}

# Codes the source uses for "unknown"
MISSING_CODES = {
    "HOURLOCAL": [99], "MINLOCAL": [99],          # 99 = unknown local time
    "DALIVE": ["U"], "DDEAD": ["U"], "FDEAD": ["U"],  # U = unknown status
}


# ---------------------------------------------------------------------------
# Provenance
# ---------------------------------------------------------------------------

def sha256_file(path: str | Path) -> str:
    """Return the SHA-256 checksum of a file (data provenance)."""
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def sha256_frame(df: pd.DataFrame) -> str:
    """Checksum of a DataFrame's contents (used for the split manifest)."""
    return hashlib.sha256(pd.util.hash_pandas_object(df, index=False).values.tobytes()).hexdigest()


# ---------------------------------------------------------------------------
# Loading and cleaning
# ---------------------------------------------------------------------------

def load_ist(path: str | Path) -> pd.DataFrame:
    """Load the corrected IST file. It is encoded in cp1250, not UTF-8."""
    df = pd.read_csv(path, encoding="cp1250", low_memory=False)
    df.insert(0, "patient_id", np.arange(1, len(df) + 1))  # the source has no patient ID
    return df


def recode_missing(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Turn the source's 'unknown' codes into missing values, before any imputation.

    Also harmonises the pilot-phase heparin code (H = M, per the data dictionary).
    Returns the cleaned frame and a log of how many values were changed.
    """
    df = df.copy()
    log = []
    for col, codes in MISSING_CODES.items():
        mask = df[col].isin(codes)
        log.append({"column": col, "code": ", ".join(map(str, codes)), "recoded to": "missing", "n": int(mask.sum())})
        df.loc[mask, col] = np.nan
    mask = df["RXHEP"].eq("H")
    log.append({"column": "RXHEP", "code": "H (pilot)", "recoded to": "M", "n": int(mask.sum())})
    df.loc[mask, "RXHEP"] = "M"
    return df, pd.DataFrame(log)


def parse_rdate(rdate: pd.Series) -> pd.Series:
    """Convert 'sty-91' style month-year strings (Polish locale) to the first day of that month."""
    month = rdate.str.split("-").str[0].map(POLISH_MONTHS)
    year = 1900 + rdate.str.split("-").str[1].astype(int)
    if month.isna().any():
        raise ValueError(f"Unknown month codes: {rdate[month.isna()].unique()}")
    return pd.to_datetime(pd.DataFrame({"year": year, "month": month, "day": 1}))


def build_outcome(df: pd.DataFrame, max_days: float = 14, zero_time: float = 0.5) -> pd.DataFrame:
    """Build follow-up time and an event code for in-hospital death within `max_days`.

    event: 1 = died in hospital, 2 = discharged alive (competing event), 0 = censored
    (still in hospital when the 14-day form closes, or the event happened after `max_days`).
    Events recorded on day 0 get `zero_time` days, because survival software needs time > 0.
    Patients whose in-hospital status is unknown get status 'unknown' and are excluded later.
    """
    dead = df["DDEAD"].eq("Y")
    disc = df["DALIVE"].eq("Y")
    still = df["DALIVE"].eq("N") & df["DDEAD"].eq("N")
    out = pd.DataFrame(index=df.index)
    out["status_known"] = dead | disc | still
    time = np.select([dead, disc], [df["DDEADD"], df["DALIVED"]], default=max_days).astype(float)
    event = np.select([dead, disc], [1, 2], default=0)
    after_window = time > max_days
    time[after_window] = max_days
    event[after_window] = 0
    out["day0_event"] = (time == 0) & (event > 0)
    time[time == 0] = zero_time
    out["time_days"] = time
    out["event"] = event
    out["event_label"] = pd.Series(event, index=df.index).map(
        {0: "Still in hospital (censored)", 1: "Died in hospital", 2: "Discharged alive"})
    return out


def horizon_labels(time: pd.Series, event: pd.Series, horizons) -> pd.DataFrame:
    """Binary label per horizon: 1 if died in hospital by day h, else 0.

    A patient discharged alive before h is a known 0 (they can no longer die in hospital).
    Returns the labels plus an 'evaluable' flag (False only if censored before h).
    """
    out = {}
    for h in horizons:
        out[f"died_by_{h}d"] = ((event == 1) & (time <= h)).astype(int)
        out[f"evaluable_{h}d"] = ~((event == 0) & (time < h))
    return pd.DataFrame(out, index=time.index)


# ---------------------------------------------------------------------------
# Description tables
# ---------------------------------------------------------------------------

def missingness_profile(df: pd.DataFrame, cols) -> pd.DataFrame:
    """Share missing and share 'C' (can't assess) for each column."""
    rows = []
    for c in cols:
        rows.append({
            "variable": c,
            "missing_n": int(df[c].isna().sum()),
            "missing_%": round(100 * df[c].isna().mean(), 1),
            # compare as text so it works whatever dtype pandas gives the column
            "cant_assess_n": int(df[c].astype(str).eq("C").sum()),
        })
    return (pd.DataFrame(rows).sort_values(["missing_n", "cant_assess_n"], ascending=False)
            .reset_index(drop=True))


def case_mix_by_group(df: pd.DataFrame, group: str) -> pd.DataFrame:
    """Predictor summary per group (no outcomes), to check how similar the splits are."""
    def summarise(g: pd.DataFrame) -> dict:
        return {
            "patients": len(g),
            "Age, mean": round(g.AGE.mean(), 1),
            "Female, %": round(100 * g.SEX.eq("F").mean(), 1),
            "Drowsy or unconscious, %": round(100 * g.RCONSC.isin(["D", "U"]).mean(), 1),
            "Total anterior stroke (TACS), %": round(100 * g.STYPE.eq("TACS").mean(), 1),
            "Atrial fibrillation, % of known": round(100 * g.RATRIAL.eq("Y").sum() / max(g.RATRIAL.notna().sum(), 1), 1),
            "CT before randomisation, %": round(100 * g.RCT.eq("Y").mean(), 1),
            "Hours from stroke, median": g.RDELAY.median(),
            "Systolic BP, median": g.RSBP.median(),
        }
    return pd.DataFrame({name: summarise(g) for name, g in df.groupby(group, sort=False)})


def at_risk_table(time: pd.Series, event: pd.Series, horizons) -> pd.DataFrame:
    """Patients still in hospital (at risk) and cumulative outcomes at each horizon."""
    rows = []
    for h in [0] + list(horizons):
        rows.append({
            "day": h,
            # still in hospital at the end of day h: no event yet, or censored at day h (form closed)
            "still in hospital (at risk)": int(((time > h) | ((event == 0) & (time >= h))).sum()),
            "died in hospital by day": int(((event == 1) & (time <= h)).sum()),
            "discharged alive by day": int(((event == 2) & (time <= h)).sum()),
        })
    return pd.DataFrame(rows)


def cohort_table(df: pd.DataFrame, group: str) -> pd.DataFrame:
    """Baseline characteristics by outcome group (Table 1)."""
    def summarise(g: pd.DataFrame) -> dict:
        return {
            "n": len(g),
            "Age, mean (SD)": f"{g.AGE.mean():.1f} ({g.AGE.std():.1f})",
            "Female, %": f"{100 * g.SEX.eq('F').mean():.1f}",
            "Drowsy, %": f"{100 * g.RCONSC.eq('D').mean():.1f}",
            "Unconscious, %": f"{100 * g.RCONSC.eq('U').mean():.1f}",
            "Total anterior stroke (TACS), %": f"{100 * g.STYPE.eq('TACS').mean():.1f}",
            "Atrial fibrillation, % of known": f"{100 * g.RATRIAL.eq('Y').sum() / g.RATRIAL.notna().sum():.1f}",
            "Systolic BP, median (IQR)": f"{g.RSBP.median():.0f} ({g.RSBP.quantile(.25):.0f}-{g.RSBP.quantile(.75):.0f})",
            "Hours from stroke, median (IQR)": f"{g.RDELAY.median():.0f} ({g.RDELAY.quantile(.25):.0f}-{g.RDELAY.quantile(.75):.0f})",
        }
    cols = {"All": summarise(df)}
    for name, g in df.groupby(group):
        cols[name] = summarise(g)
    return pd.DataFrame(cols)


# ---------------------------------------------------------------------------
# Preprocessing (always fitted on training data only, inside a pipeline)
# ---------------------------------------------------------------------------

def make_preprocessor(numeric=NUMERIC_PREDICTORS, categorical=CATEGORICAL_PREDICTORS) -> ColumnTransformer:
    """Median imputation + scaling for numbers; 'Missing' category + one-hot for categories.

    'C' (can't assess) is kept as its own category: being unassessable is itself informative.
    """
    num = Pipeline([("impute", SimpleImputer(strategy="median")), ("scale", StandardScaler())])
    cat = Pipeline([
        ("impute", SimpleImputer(strategy="constant", fill_value="Missing")),
        ("onehot", OneHotEncoder(handle_unknown="ignore", sparse_output=False)),
    ])
    return ColumnTransformer([("num", num, list(numeric)), ("cat", cat, list(categorical))])
