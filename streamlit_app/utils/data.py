"""Data loading, validation and statistics.

Every rule here is the same as in notebooks/Project_Analysis_PartB.ipynb, so the
app, the notebook, the SQL database and Power BI all report the same numbers.
"""
from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"

MIN_N = 30       # groups below this size are flagged as unstable
HIDE_N = 5       # groups below this size are not shown (privacy, no meaning)
SEED = 42

SUBJECTS = ["Math", "Portuguese"]
RAW_FILES = {"Math": "student-mat.csv", "Portuguese": "student-por.csv"}
CLEAN_FILES = {"Math": "students_math_clean.csv", "Portuguese": "students_portuguese_clean.csv"}

BANDS = ["Fail (0-9)", "Sufficient (10-11)", "Satisfactory (12-13)", "Good (14-15)", "Excellent (16-20)"]
AGE_GROUPS = ["15-16", "17-18", "19+"]
STUDY_LABELS = {1: "<2h", 2: "2-5h", 3: "5-10h", 4: ">10h"}
SCHOOL_NAMES = {"GP": "Gabriel Pereira", "MS": "Mousinho da Silveira"}
EDU_LABELS = {0: "None", 1: "Primary", 2: "5th-9th", 3: "Secondary", 4: "Higher"}

YES_NO = ["yes", "no"]
JOBS = ["teacher", "health", "services", "at_home", "other"]
ALLOWED = {
    "school": ["GP", "MS"], "sex": ["F", "M"], "address": ["U", "R"],
    "famsize": ["LE3", "GT3"], "Pstatus": ["T", "A"], "Mjob": JOBS, "Fjob": JOBS,
    "reason": ["home", "reputation", "course", "other"],
    "guardian": ["mother", "father", "other"],
    **{c: YES_NO for c in ["schoolsup", "famsup", "paid", "activities", "nursery",
                           "higher", "internet", "romantic"]},
}
RANGES = {
    "age": (15, 22), "Medu": (0, 4), "Fedu": (0, 4), "traveltime": (1, 4), "studytime": (1, 4),
    "failures": (0, 4), "famrel": (1, 5), "freetime": (1, 5), "goout": (1, 5), "Dalc": (1, 5),
    "Walc": (1, 5), "health": (1, 5), "absences": (0, 93), "G1": (0, 20), "G2": (0, 20), "G3": (0, 20),
}
RAW_COLUMNS = list(pd.Index([
    "school", "sex", "age", "address", "famsize", "Pstatus", "Medu", "Fedu", "Mjob", "Fjob", "reason",
    "guardian", "traveltime", "studytime", "failures", "schoolsup", "famsup", "paid", "activities",
    "nursery", "higher", "internet", "romantic", "famrel", "freetime", "goout", "Dalc", "Walc",
    "health", "absences", "G1", "G2", "G3"]))

# Fields a user can break results down by: label, order of the groups, names of the groups
SCALE = {1: "1 very low", 2: "2", 3: "3", 4: "4", 5: "5 very high"}
YN = {"no": "No", "yes": "Yes"}
JOB_NAMES = {"at_home": "At home", "other": "Other", "services": "Services", "health": "Health", "teacher": "Teacher"}
FACTORS = {
    "studytime": ("Weekly study time", STUDY_LABELS),
    "failures": ("Past class failures", {0: "0", 1: "1", 2: "2", 3: "3"}),
    "absence_group": ("Absences", {k: k for k in ["0", "1-4", "5-9", "10-19", "20+"]}),
    "parent_edu_max": ("Highest parent education", EDU_LABELS),
    "Medu": ("Mother's education", EDU_LABELS),
    "Fedu": ("Father's education", EDU_LABELS),
    "Mjob": ("Mother's job", JOB_NAMES),
    "Fjob": ("Father's job", JOB_NAMES),
    "schoolsup": ("School support", YN),
    "famsup": ("Family support", YN),
    "paid": ("Paid extra classes", YN),
    "activities": ("Extracurricular activities", YN),
    "higher": ("Wants higher education", YN),
    "internet": ("Internet at home", YN),
    "romantic": ("In a relationship", YN),
    "freetime": ("Free time", SCALE),
    "goout": ("Going out with friends", SCALE),
    "Dalc": ("Workday alcohol", SCALE),
    "Walc": ("Weekend alcohol", SCALE),
    "famrel": ("Family relationship quality", {1: "1 very bad", 2: "2", 3: "3", 4: "4", 5: "5 excellent"}),
    "health": ("Self-reported health", {1: "1 very bad", 2: "2", 3: "3", 4: "4", 5: "5 very good"}),
    "traveltime": ("Travel time to school", {1: "<15 min", 2: "15-30 min", 3: "30-60 min", 4: ">1 h"}),
    "address": ("Home address", {"U": "Urban", "R": "Rural"}),
    "school": ("School", SCHOOL_NAMES),
    "sex": ("Sex", {"F": "Female", "M": "Male"}),
    "age_group": ("Age group", {a: a for a in AGE_GROUPS}),
}
OUTCOMES = {"G3": "Final grade (G3)", "G2": "Second-period grade (G2)", "G1": "First-period grade (G1)",
            "grade_change": "Grade change (G3 - G1)", "absences": "Absences"}


# ---------------------------------------------------------------- cleaning
def grade_band(score):
    """Grade bands decided in Part A."""
    return pd.cut(score, [-1, 9, 11, 13, 15, 20], labels=BANDS).astype(str)


def add_derived(raw, subject, prefix):
    """Part B cleaning rules: keep every row, only add columns."""
    df = raw.copy().reset_index(drop=True)
    df["source_row"] = df.index + 2
    df["subject"] = subject
    df["record_id"] = [f"{prefix}_{i:04d}" for i in range(1, len(df) + 1)]
    df["grade_band"] = grade_band(df["G3"])
    df["age_group"] = pd.cut(df["age"], [0, 16, 18, 99], labels=AGE_GROUPS).astype(str)
    df["parent_edu_max"] = df[["Medu", "Fedu"]].max(axis=1)
    df["studytime_label"] = df["studytime"].map(STUDY_LABELS)
    df["grade_change"] = df["G3"] - df["G1"]
    df["lower_grade"] = df["G3"] <= 9
    df["zero_final"] = df["G3"] == 0
    df["zero_after_nonzero_G2"] = (df["G3"] == 0) & (df["G2"] > 0)
    df["school_name"] = df["school"].map(SCHOOL_NAMES)
    df["support_screen"] = screen(df)
    return df


def screen(df, grade_col="G3", max_grade=9, percentile=75, min_failures=1, cutoff=None):
    """Support screen: low grade AND (many absences OR past failures). Discussion only."""
    if cutoff is None:
        cutoff = df["absences"].quantile(percentile / 100)
    return (df[grade_col] <= max_grade) & ((df["absences"] >= cutoff) | (df["failures"] >= min_failures))


def add_app_columns(df):
    """Helper columns used only for charts and filters (never exported)."""
    df = df.copy()
    df["absence_group"] = pd.cut(df["absences"], [-1, 0, 4, 9, 19, 999],
                                 labels=["0", "1-4", "5-9", "10-19", "20+"]).astype(str)
    return df


@st.cache_data(show_spinner="Loading records...")
def load_clean():
    frames = [pd.read_csv(PROCESSED / CLEAN_FILES[s]) for s in SUBJECTS]
    return add_app_columns(pd.concat(frames, ignore_index=True))


@st.cache_data
def load_raw(subject):
    return pd.read_csv(RAW / RAW_FILES[subject], sep=";")


@st.cache_data
def load_table(name):
    return pd.read_csv(PROCESSED / name)


# ---------------------------------------------------------------- validation
def quality_report(raw):
    """Count the problems in one raw table."""
    return {
        "Records": len(raw),
        "Missing values": int(raw.isna().sum().sum()),
        "Duplicate rows": int(raw.duplicated().sum()),
        "Unknown categories": int(sum((~raw[c].isin(v)).sum() for c, v in ALLOWED.items())),
        "Out-of-range values": int(sum((~raw[c].between(lo, hi)).sum() for c, (lo, hi) in RANGES.items())),
    }


def validate_upload(df):
    """Return a list of problems. An empty list means the file can be analysed."""
    missing = [c for c in RAW_COLUMNS if c not in df.columns]
    if missing:
        return [f"Missing columns: {', '.join(missing)}"]
    if df.empty:
        return ["The file has no records."]
    problems = []
    for col, ok in ALLOWED.items():
        bad = df.loc[~df[col].isin(ok), col]
        if len(bad):
            problems.append(f"`{col}`: {len(bad)} unexpected value(s), for example `{bad.iloc[0]}`. Allowed: {', '.join(ok)}")
    for col, (lo, hi) in RANGES.items():
        num = pd.to_numeric(df[col], errors="coerce")
        bad = ~num.between(lo, hi) | (num % 1 != 0)
        if bad.any():
            problems.append(f"`{col}`: {int(bad.sum())} value(s) are missing, not whole numbers, or outside {lo}-{hi}")
    return problems


def prepare_upload(df, subject):
    clean = df[RAW_COLUMNS].copy()
    for col in RANGES:
        clean[col] = pd.to_numeric(clean[col]).astype(int)
    return add_app_columns(add_derived(clean, subject, "UPL"))


# ---------------------------------------------------------------- statistics
def kpis(df):
    """The project's KPI definitions (data/processed/metric_dictionary.csv)."""
    return {
        "n_records": len(df),
        "avg_final_grade": df["G3"].mean(),
        "median_final_grade": df["G3"].median(),
        "fail_band_share": df["lower_grade"].mean(),
        "avg_absences": df["absences"].mean(),
        "avg_grade_change": df["grade_change"].mean(),
    }


def group_stats(df, col, value="G3"):
    """n, mean, 95% interval, median and lower-grade share for each group of `col`."""
    names = FACTORS[col][1]
    out = df.groupby(["subject", col]).agg(
        n=(value, "size"), mean=(value, "mean"), sd=(value, "std"),
        median=(value, "median"), lower_share=("lower_grade", "mean")).reset_index()
    out = out[out["n"] >= HIDE_N].copy()
    out["ci"] = 1.96 * out["sd"] / np.sqrt(out["n"])
    out["group"] = out[col].map(names)
    out["order"] = out[col].map({k: i for i, k in enumerate(names)})
    return out.sort_values(["subject", "order"])


def mean_gap(a, b, n_boot=2000):
    """Mean(a) - mean(b) with a 95% bootstrap interval (same method and seed as the notebook)."""
    rng = np.random.default_rng(SEED)
    a, b = np.asarray(a, float), np.asarray(b, float)
    boot_a = rng.choice(a, size=(n_boot, a.size)).mean(axis=1)
    boot_b = rng.choice(b, size=(n_boot, b.size)).mean(axis=1)
    low, high = np.percentile(boot_a - boot_b, [2.5, 97.5])
    return a.mean() - b.mean(), low, high


def cohens_d(a, b):
    pooled = np.sqrt((a.var() + b.var()) / 2)
    return (a.mean() - b.mean()) / pooled if pooled else np.nan


def size_word(d):
    d = abs(d)
    return "negligible" if d < 0.2 else "small" if d < 0.5 else "medium" if d < 0.8 else "large"


GAP_TESTS = {
    "No past failure vs any": lambda d: (d["failures"] == 0, d["failures"] >= 1),
    "Wants higher education vs not": lambda d: (d["higher"] == "yes", d["higher"] == "no"),
    "Parent education 3-4 vs 0-2": lambda d: (d["parent_edu_max"] >= 3, d["parent_edu_max"] <= 2),
    "Study 5h+ vs under 5h": lambda d: (d["studytime"] >= 3, d["studytime"] <= 2),
    "Internet at home vs not": lambda d: (d["internet"] == "yes", d["internet"] == "no"),
    "School GP vs MS": lambda d: (d["school"] == "GP", d["school"] == "MS"),
    "Paid classes vs none": lambda d: (d["paid"] == "yes", d["paid"] == "no"),
    "Girls vs boys": lambda d: (d["sex"] == "F", d["sex"] == "M"),
    "Family support vs none": lambda d: (d["famsup"] == "yes", d["famsup"] == "no"),
    "School support vs none": lambda d: (d["schoolsup"] == "yes", d["schoolsup"] == "no"),
}


@st.cache_data(show_spinner="Resampling...")
def gap_table(df):
    """Gap in mean G3 for every test in GAP_TESTS, per subject."""
    rows = []
    for subject, part in df.groupby("subject"):
        for label, test in GAP_TESTS.items():
            mask_a, mask_b = test(part)
            a, b = part.loc[mask_a, "G3"], part.loc[mask_b, "G3"]
            if min(len(a), len(b)) < HIDE_N:
                continue
            gap, low, high = mean_gap(a, b)
            d = cohens_d(a, b)
            rows.append({"subject": subject, "comparison": label, "n_a": len(a), "n_b": len(b),
                         "mean_a": a.mean(), "mean_b": b.mean(), "gap": gap, "low": low, "high": high,
                         "d": d, "size": size_word(d), "small": min(len(a), len(b)) < MIN_N})
    return pd.DataFrame(rows)


CORR_FIELDS = {"failures": "Past failures", "Medu": "Mother's education", "Fedu": "Father's education",
               "studytime": "Study time", "age": "Age", "traveltime": "Travel time", "famrel": "Family relations",
               "freetime": "Free time", "goout": "Going out", "Dalc": "Workday alcohol", "Walc": "Weekend alcohol",
               "health": "Health", "absences": "Absences"}


def spearman_with_g3(df):
    """Rank correlation of every ordinal/numeric field with G3 (ranks suit 1-5 codes)."""
    ranks = df[list(CORR_FIELDS) + ["G3"]].rank()
    return ranks.corr()["G3"].drop("G3").rename(index=CORR_FIELDS)
