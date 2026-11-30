"""Generate Project_Analysis.ipynb (Part A + Part B + high-level analytics in one notebook)."""
from pathlib import Path
import json

cells = []

def md(source: str):
    cells.append({"cell_type": "markdown", "metadata": {}, "source": source.splitlines(keepends=True)})

def code(source: str):
    cells.append({
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": source.splitlines(keepends=True),
    })

md("""# Student Performance & Academic Outcomes Analytics
## Parts A–B in one notebook (plus high-level analytics practice)

**Group 3 | Data Visualization | Semester 5**

**Folder structure (unchanged):** `data/raw`, `data/processed`, `notebooks/`, `sql/`, `powerbi/`, `streamlit_app/`, `report/`, `presentation/`

This single notebook covers:
1. **Part A** — dataset understanding, data dictionary, analytical questions, quality risks  
2. **Part B** — Python / NumPy / Pandas cleaning, EDA, visuals, findings  
3. **High-level analytics** — profiling, outliers, effect sizes, small cells, sensitivity, metric dictionary, ranked insights, support-screen (discussion only)

**Source:** https://archive.ics.uci.edu/dataset/320/student+performance  
**Files used:** `student-mat.csv` (Math, 395) + `student-por.csv` (Portuguese, 649)  
**Caution:** Descriptive associations only — not causal claims. Protect privacy; do not invent fields.
""")

md("""## Part A — Dataset understanding & problem definition

### A1. Scenario and objective
A school academic coordination office wants descriptive analytics on student achievement (demographics, family, school, lifestyle, grades). We act as a junior analyst team: clean the UCI Student Performance data, analyse associations, and surface where **academic support may be worth discussing** — without claiming causation or predicting failure certainty.

### A2. Observation unit, geography, coverage
| Dimension | Detail |
|-----------|--------|
| Unit | One **student–subject enrolment** (Math or Portuguese row) |
| Geography | Two public secondary schools in **Portugal**: GP (Gabriel Pereira), MS (Mousinho da Silveira) |
| Time | Period grades **G1 → G2 → G3** (not a multi-year calendar panel; no date field) |
| Target | `G3` final grade (0–20) |
| Overlap | UCI notes ~382 students appear in both subject files — stacked rows are **records**, not unique people |

### A3. Field types
- **Identifiers:** none in source → we create `record_id`; optional person match via demographic keys  
- **Numeric / ordinal:** age, Medu/Fedu, traveltime, studytime, failures, Likert scales, absences, G1–G3  
- **Categorical:** school, sex, address, famsize, Pstatus, jobs, reason, guardian, yes/no support & lifestyle flags  
- **Date/time:** none  

### A4. Analytical questions (Section 5 + project set)
1. Distributions of G1, G2, G3?  
2. Average final grades: Math vs Portuguese?  
3. Study time vs final grade?  
4. Past failures vs current outcomes?  
5. Absences across grade bands?  
6. Family education vs grades?  
7. School / family / paid support vs outcomes?  
8. Activities & free-time patterns by grade group?  
9. Outcomes by school, sex, age group (with sample sizes)?  
10. Common indicator combinations in the lower grade range?  
11. Grade change G1 → G2 → G3?  
12. Support-oriented recommendations without causal claims?  

### A5. Data-quality / interpretation risks
1. No student ID + dual-subject overlap → double-count people if mislabelled  
2. Ordinal codes look continuous → overstated precision  
3. `failures` special coding / capping  
4. Only two Portuguese schools → limited external validity  
5. Support flags may mark students **already** struggling (confounding)  
6. Self-reported lifestyle fields → bias  
7. `G3 == 0` may be institutional, not measured performance  
8. Small cells after multi-way splits → unstable %  
9. No calendar dates → do not call G1–G3 a time-series trend  
10. Privacy: rare combinations can re-identify in small schools  

### A6. High-level analytics bar (applied inside this notebook)
Assignment checklist is the minimum. This notebook also does what strong descriptive analysts do:
- Stakeholder / decision framing and clear **grain** (record vs person)  
- Reproducible paths + package versions  
- Full profiling before storytelling (shape, outliers, rare levels, zeros)  
- Every comparison shows **n**; flag tiny cells  
- **Effect sizes** (mean diff, Cohen’s d), not only “higher/lower”  
- **Sensitivity** (e.g. with/without G3==0)  
- Single **metric dictionary** for later SQL / Power BI / Streamlit  
- Ranked insight backlog: question → evidence → magnitude → caveat → action discussion  
- Association ≠ causation; privacy-safe aggregates  
""")

md("""## A7. Data dictionary (all source fields)

| Field | Type | Meaning | Analytical role |
|-------|------|---------|-----------------|
| school | cat | GP / MS | Dimension |
| sex | cat | F / M | Dimension |
| age | num | 15–22 | Dimension / measure |
| address | cat | U urban / R rural | Dimension |
| famsize | cat | LE3 / GT3 | Dimension |
| Pstatus | cat | T together / A apart | Dimension |
| Medu, Fedu | ordinal 0–4 | Mother/father education | Dimension / measure |
| Mjob, Fjob | cat | Job category | Dimension |
| reason | cat | School choice reason | Dimension |
| guardian | cat | mother / father / other | Dimension |
| traveltime | ordinal 1–4 | Travel band | Dimension / measure |
| studytime | ordinal 1–4 | Weekly study band | Dimension / measure |
| failures | num coded | Past failures | Dimension / measure |
| schoolsup, famsup, paid | yes/no | Support / paid classes | Dimension |
| activities, nursery, higher, internet, romantic | yes/no | Context flags | Dimension |
| famrel, freetime, goout, Dalc, Walc, health | ordinal 1–5 | Likert lifestyle/family | Dimension / measure |
| absences | num | 0–93 | Measure |
| G1, G2, G3 | num | Period / final grades 0–20 | Measure / target |
| subject (derived) | cat | Math / Portuguese | Dimension |
| record_id (derived) | id | Row key | Identifier |
| grade_band, age_group, parent_edu_*, grade_change_*, flags (derived) | mixed | Analysis aids | Dimension / measure |
""")

md("""## 0. Setup and reusable helpers""")

code("""from pathlib import Path
import warnings

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

warnings.filterwarnings("ignore", category=FutureWarning)

# Resolve project root whether the kernel cwd is repo root or notebooks/
_cwd = Path.cwd().resolve()
if (_cwd / "data" / "raw").exists():
    PROJECT_ROOT = _cwd
elif (_cwd.parent / "data" / "raw").exists():
    PROJECT_ROOT = _cwd.parent
else:
    # Fallback: walk up looking for data/raw
    PROJECT_ROOT = _cwd
    for parent in [_cwd, *_cwd.parents]:
        if (parent / "data" / "raw" / "student-mat.csv").exists():
            PROJECT_ROOT = parent
            break

RAW_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

sns.set_theme(style="whitegrid", context="notebook")
plt.rcParams["figure.figsize"] = (8, 4.5)
plt.rcParams["axes.titlesize"] = 12
plt.rcParams["axes.labelsize"] = 10

RANDOM_SEED = 42
LOWER_GRADE_THRESHOLD = 10  # G3 <= 10 => lower grade band (documented definition)

print("Project root:", PROJECT_ROOT)
print("Raw dir exists:", RAW_DIR.exists())
print("\\nEnvironment (reproducibility):")
print("  pandas", pd.__version__, "| numpy", np.__version__, "| matplotlib", __import__("matplotlib").__version__, "| seaborn", sns.__version__)
""")

code("""# --- Reusable validation / cleaning helpers ---

EXPECTED_COLUMNS = [
    "school", "sex", "age", "address", "famsize", "Pstatus",
    "Medu", "Fedu", "Mjob", "Fjob", "reason", "guardian",
    "traveltime", "studytime", "failures", "schoolsup", "famsup",
    "paid", "activities", "nursery", "higher", "internet", "romantic",
    "famrel", "freetime", "goout", "Dalc", "Walc", "health",
    "absences", "G1", "G2", "G3",
]

CATEGORY_VALUES = {
    "school": {"GP", "MS"},
    "sex": {"F", "M"},
    "address": {"U", "R"},
    "famsize": {"LE3", "GT3"},
    "Pstatus": {"T", "A"},
    "Mjob": {"teacher", "health", "services", "at_home", "other"},
    "Fjob": {"teacher", "health", "services", "at_home", "other"},
    "reason": {"home", "reputation", "course", "other"},
    "guardian": {"mother", "father", "other"},
    "schoolsup": {"yes", "no"},
    "famsup": {"yes", "no"},
    "paid": {"yes", "no"},
    "activities": {"yes", "no"},
    "nursery": {"yes", "no"},
    "higher": {"yes", "no"},
    "internet": {"yes", "no"},
    "romantic": {"yes", "no"},
}

NUMERIC_RANGES = {
    "age": (15, 22),
    "Medu": (0, 4),
    "Fedu": (0, 4),
    "traveltime": (1, 4),
    "studytime": (1, 4),
    "failures": (0, 4),
    "famrel": (1, 5),
    "freetime": (1, 5),
    "goout": (1, 5),
    "Dalc": (1, 5),
    "Walc": (1, 5),
    "health": (1, 5),
    "absences": (0, 93),
    "G1": (0, 20),
    "G2": (0, 20),
    "G3": (0, 20),
}


def load_subject_csv(path: Path, subject: str) -> pd.DataFrame:
    \"\"\"Load a semicolon-separated subject file and tag with subject label.\"\"\"
    frame = pd.read_csv(path, sep=";")
    frame["subject"] = subject
    return frame


def validate_schema(frame: pd.DataFrame, label: str) -> list[str]:
    \"\"\"Return a list of schema issues (empty if OK).\"\"\"
    issues = []
    missing_cols = [c for c in EXPECTED_COLUMNS if c not in frame.columns]
    extra_cols = [c for c in frame.columns if c not in EXPECTED_COLUMNS + ["subject", "record_id"]]
    if missing_cols:
        issues.append(f"{label}: missing columns {missing_cols}")
    if extra_cols:
        issues.append(f"{label}: unexpected columns {extra_cols}")
    return issues


def report_missing_and_duplicates(frame: pd.DataFrame, label: str) -> dict:
    \"\"\"Summarise missing values and exact duplicate rows.\"\"\"
    missing = frame.isna().sum()
    missing = missing[missing > 0]
    n_dupes = int(frame.duplicated().sum())
    summary = {
        "label": label,
        "rows": len(frame),
        "missing_fields": missing.to_dict(),
        "duplicate_rows": n_dupes,
    }
    print(f"\\n[{label}] rows={summary['rows']}, duplicate_rows={n_dupes}")
    if len(missing):
        print("Missing values:\\n", missing)
    else:
        print("No missing values detected.")
    return summary


def find_invalid_categories(frame: pd.DataFrame) -> pd.DataFrame:
    \"\"\"Flag rows with category values outside the documented domain.\"\"\"
    rows = []
    for col, allowed in CATEGORY_VALUES.items():
        if col not in frame.columns:
            continue
        bad_mask = ~frame[col].isin(allowed) & frame[col].notna()
        for idx in frame.index[bad_mask]:
            rows.append({"index": idx, "column": col, "value": frame.at[idx, col]})
    return pd.DataFrame(rows)


def find_out_of_range(frame: pd.DataFrame) -> pd.DataFrame:
    \"\"\"Flag numeric values outside documented ranges.\"\"\"
    rows = []
    for col, (lo, hi) in NUMERIC_RANGES.items():
        if col not in frame.columns:
            continue
        series = pd.to_numeric(frame[col], errors="coerce")
        bad = series.notna() & ((series < lo) | (series > hi))
        for idx in frame.index[bad]:
            rows.append({"index": idx, "column": col, "value": frame.at[idx, col], "expected": f"[{lo}, {hi}]"})
    return pd.DataFrame(rows)


def grade_band(g3: float, threshold: int = LOWER_GRADE_THRESHOLD) -> str:
    \"\"\"Map final grade to Low / Mid / High bands.\"\"\"
    if pd.isna(g3):
        return "Unknown"
    if g3 <= threshold:
        return "Low (G3<=10)"
    if g3 <= 15:
        return "Mid (11-15)"
    return "High (16-20)"


def age_group(age: float) -> str:
    if pd.isna(age):
        return "Unknown"
    age = int(age)
    if age <= 16:
        return "15-16"
    if age <= 18:
        return "17-18"
    return "19+"


def describe_numpy(arr: np.ndarray, name: str) -> dict:
    \"\"\"Descriptive stats for a numeric NumPy array (NaNs removed).\"\"\"
    clean = arr[~np.isnan(arr)]
    stats = {
        "name": name,
        "n": int(clean.size),
        "mean": float(np.mean(clean)) if clean.size else np.nan,
        "median": float(np.median(clean)) if clean.size else np.nan,
        "min": float(np.min(clean)) if clean.size else np.nan,
        "max": float(np.max(clean)) if clean.size else np.nan,
        "std": float(np.std(clean, ddof=1)) if clean.size > 1 else np.nan,
    }
    print(
        f"{name}: n={stats['n']}, mean={stats['mean']:.2f}, median={stats['median']:.2f}, "
        f"min={stats['min']:.2f}, max={stats['max']:.2f}, std={stats['std']:.2f}"
    )
    return stats


print("Helper functions loaded.")
""")

code("""# Programmatic data dictionary (high-level: machine-readable + human table in one place)
dtype_hint = {c: "categorical" for c in CATEGORY_VALUES}
dtype_hint.update({c: "numeric/ordinal" for c in NUMERIC_RANGES})

data_dictionary = pd.DataFrame([
    {
        "field": col,
        "declared_type": dtype_hint.get(col, "other"),
        "allowed_or_range": (
            ", ".join(sorted(CATEGORY_VALUES[col])) if col in CATEGORY_VALUES
            else f"{NUMERIC_RANGES[col][0]}..{NUMERIC_RANGES[col][1]}" if col in NUMERIC_RANGES
            else ""
        ),
        "in_source_files": col in EXPECTED_COLUMNS,
    }
    for col in list(EXPECTED_COLUMNS)
])
display(data_dictionary)
data_dictionary.to_csv(PROCESSED_DIR / "data_dictionary.csv", index=False)
print("Saved:", PROCESSED_DIR / "data_dictionary.csv")
""")

md("""## 1. Load original datasets

Raw files are read from `data/raw/` only. Cleaning writes to `data/processed/`.
""")

code("""mat_raw = load_subject_csv(RAW_DIR / "student-mat.csv", "Math")
por_raw = load_subject_csv(RAW_DIR / "student-por.csv", "Portuguese")

print("Math shape:", mat_raw.shape)
print("Portuguese shape:", por_raw.shape)
print("\\nMath sample:")
display(mat_raw.head(3))
print("Portuguese sample:")
display(por_raw.head(3))
""")

code("""# Schema check and combine into one analysis table (student–subject records)
schema_issues = validate_schema(mat_raw, "Math") + validate_schema(por_raw, "Portuguese")
print("Schema issues:", schema_issues if schema_issues else "None")

students_raw = pd.concat([mat_raw, por_raw], ignore_index=True)
print("Combined raw records:", len(students_raw))
print("Columns:", list(students_raw.columns))
print("\\nData types:")
print(students_raw.dtypes)
""")

md("""## 2. Quality inspection (before cleaning)

Checks: missing values, duplicates, inconsistent categories, out-of-range numerics.
""")

code("""pre_mat = report_missing_and_duplicates(mat_raw, "Math raw")
pre_por = report_missing_and_duplicates(por_raw, "Portuguese raw")
pre_all = report_missing_and_duplicates(students_raw, "Combined raw")

invalid_cats = find_invalid_categories(students_raw)
oor = find_out_of_range(students_raw)

print("\\nInvalid category values:", len(invalid_cats))
display(invalid_cats.head() if len(invalid_cats) else "None")
print("\\nOut-of-range numeric values:", len(oor))
display(oor.head() if len(oor) else "None")

print("\\nDescriptive statistics (numeric):")
display(students_raw.describe(include="number").T)
""")

code("""# Exact duplicate rows across all attributes (excluding subject tag alone)
dupe_mask = students_raw.duplicated(keep=False)
print("Rows involved in exact duplicates:", int(dupe_mask.sum()))

# Potential same-person across subjects: match on non-grade demographic keys used by UCI note
MATCH_KEYS = [
    "school", "sex", "age", "address", "famsize", "Pstatus",
    "Medu", "Fedu", "Mjob", "Fjob", "reason", "nursery", "internet",
]
# Official merge uses a broader key set in student-merge.R; we report overlap size for transparency
overlap = (
    mat_raw[MATCH_KEYS]
    .merge(por_raw[MATCH_KEYS].drop_duplicates(), on=MATCH_KEYS, how="inner")
)
print("Approx. Math rows matching a Portuguese demographic key set:", len(overlap))
print("Note: UCI docs report 382 students in both files; we analyse student–SUBJECT records.")
""")

md("""## 3. Cleaning and transformations

**Rules applied (documented):**
1. Keep all rows (no fabricated removals); coerce grade/numeric fields to numeric.
2. Strip whitespace on categorical strings; standardise casing for yes/no fields if needed.
3. Add `subject`, `record_id`, grade bands, age groups, parental-education summary, period grade changes.
4. Flag `G3 == 0` as `zero_final_flag` for transparent interpretation (not removed).
5. Drop exact full-row duplicates if any appear after concat (report count).
6. Raw CSVs in `data/raw/` are never overwritten.
""")

code("""def clean_student_frame(frame: pd.DataFrame) -> pd.DataFrame:
    \"\"\"Apply documented cleaning rules; return a new DataFrame.\"\"\"
    df = frame.copy()

    # Ensure expected dtypes for numerics
    numeric_cols = list(NUMERIC_RANGES.keys())
    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # Trim categorical text
    for col in CATEGORY_VALUES:
        if col in df.columns:
            df[col] = df[col].astype(str).str.strip()

    # Record identifiers
    prefixes = {"Math": "MAT", "Portuguese": "POR"}
    record_ids = []
    for subject, group in df.groupby("subject", sort=False):
        prefix = prefixes.get(subject, "REC")
        ids = [f"{prefix}_{i:04d}" for i in range(1, len(group) + 1)]
        record_ids.extend(ids)
    # rebuild in original order
    df = df.sort_values(["subject"]).reset_index(drop=True)
    ordered_ids = []
    for subject, group in df.groupby("subject", sort=False):
        prefix = prefixes.get(subject, "REC")
        ordered_ids.extend([f"{prefix}_{i:04d}" for i in range(1, len(group) + 1)])
    df["record_id"] = ordered_ids

    # Derived fields
    df["grade_band"] = df["G3"].map(grade_band)
    df["age_group"] = df["age"].map(age_group)
    df["parent_edu_max"] = df[["Medu", "Fedu"]].max(axis=1)
    df["parent_edu_avg"] = df[["Medu", "Fedu"]].mean(axis=1)
    df["grade_change_g1_g3"] = df["G3"] - df["G1"]
    df["grade_change_g2_g3"] = df["G3"] - df["G2"]
    df["grade_change_g1_g2"] = df["G2"] - df["G1"]
    df["lower_grade_flag"] = df["G3"] <= LOWER_GRADE_THRESHOLD
    df["zero_final_flag"] = df["G3"] == 0

    # Study-time / travel-time readable labels (keep numeric codes too)
    study_map = {1: "<2h", 2: "2-5h", 3: "5-10h", 4: ">10h"}
    travel_map = {1: "<15min", 2: "15-30min", 3: "30-60min", 4: ">1h"}
    df["studytime_label"] = df["studytime"].map(study_map)
    df["traveltime_label"] = df["traveltime"].map(travel_map)

    before_dupes = len(df)
    df = df.drop_duplicates().reset_index(drop=True)
    removed = before_dupes - len(df)
    df.attrs["duplicates_removed"] = removed
    return df


students = clean_student_frame(students_raw)

print("Records before cleaning (combined):", len(students_raw))
print("Records after cleaning:", len(students))
print("Exact duplicates removed:", students.attrs.get("duplicates_removed", 0))
print("Zero G3 finals:", int(students["zero_final_flag"].sum()))
print("Lower-grade share (G3<=10):", f"{students['lower_grade_flag'].mean():.1%}")

# Before/after key totals
summary_compare = pd.DataFrame({
    "metric": ["n_records", "mean_G3", "median_G3", "mean_absences", "mean_G1", "mean_G2"],
    "before": [
        len(students_raw),
        students_raw["G3"].astype(float).mean(),
        students_raw["G3"].astype(float).median(),
        students_raw["absences"].astype(float).mean(),
        students_raw["G1"].astype(float).mean(),
        students_raw["G2"].astype(float).mean(),
    ],
    "after": [
        len(students),
        students["G3"].mean(),
        students["G3"].median(),
        students["absences"].mean(),
        students["G1"].mean(),
        students["G2"].mean(),
    ],
})
display(summary_compare)

print(
    "\\nInterpretation: Counts/totals are essentially unchanged because the source files "
    "had no missing values and no exact duplicates; cleaning mainly standardises types and adds derived fields."
)
""")

code("""# Optional lookup merge (real relationship): subject metadata table
subject_lookup = pd.DataFrame({
    "subject": ["Math", "Portuguese"],
    "subject_code": ["MAT", "POR"],
    "file_name": ["student-mat.csv", "student-por.csv"],
    "uci_note": [
        "Mathematics course grades G1-G3",
        "Portuguese language course grades G1-G3",
    ],
})

students = students.merge(subject_lookup, on="subject", how="left")
print("After lookup merge, columns include:", [c for c in students.columns if c.startswith("subject") or c in ("file_name", "uci_note")])
display(students[["record_id", "subject", "subject_code", "G3"]].head())
""")

code("""# Save processed dataset for SQL / Power BI / Streamlit
out_path = PROCESSED_DIR / "students_clean.csv"
students.to_csv(out_path, index=False)
print("Wrote:", out_path)
print("Processed shape:", students.shape)
""")

md("""## 4. NumPy calculations

Convert key numeric fields to NumPy arrays, compute descriptive stats, and use vectorised operations.
""")

code("""# Convert at least two numerical fields / derived measures to NumPy arrays
g3_arr = students["G3"].to_numpy(dtype=float)
absences_arr = students["absences"].to_numpy(dtype=float)
g1_arr = students["G1"].to_numpy(dtype=float)
change_arr = students["grade_change_g1_g3"].to_numpy(dtype=float)

# Transparent NaN handling before stats
def nan_report(name, arr):
    n_nan = int(np.isnan(arr).sum())
    print(f"{name}: NaN count = {n_nan}")

nan_report("G3", g3_arr)
nan_report("absences", absences_arr)
nan_report("G1->G3 change", change_arr)

stats_g3 = describe_numpy(g3_arr, "Final grade G3")
stats_abs = describe_numpy(absences_arr, "Absences")
stats_change = describe_numpy(change_arr, "Grade change G3-G1")
""")

code("""# Vectorised operation 1: z-scores for G3 (suitable because same formula applies element-wise)
g3_clean = g3_arr[~np.isnan(g3_arr)]
g3_z = (g3_arr - np.nanmean(g3_arr)) / np.nanstd(g3_arr, ddof=1)
print("Vectorised z-score sample (first 5):", np.round(g3_z[:5], 3))
print("Why suitable: mean/std broadcast across the whole array without Python loops.")

# Vectorised operation 2: flag high-absence & low-grade screening indicator (descriptive only)
high_absence = absences_arr >= np.nanpercentile(absences_arr, 75)
low_grade = g3_arr <= LOWER_GRADE_THRESHOLD
support_screen = high_absence & low_grade  # element-wise AND
print("Records with high absences (Q3+) AND low G3:", int(np.nansum(support_screen)))
print("Why suitable: boolean masks combine with vectorised logic on aligned arrays.")

# Loop example (assignment requirement): per-subject mean via explicit iteration
subject_means = {}
for subj in students["subject"].unique():
    mask = students["subject"] == subj
    subject_means[subj] = float(students.loc[mask, "G3"].mean())
print("Mean G3 by subject (loop):", subject_means)

# Condition example
if subject_means["Math"] < subject_means["Portuguese"]:
    print("Condition result: Math mean final grade is lower than Portuguese in this dataset.")
else:
    print("Condition result: Math mean final grade is not lower than Portuguese in this dataset.")
""")

md("""## 5. Pandas exploration: filter, groupby, pivot, value_counts""")

code("""# Filtering: low-grade Math students with above-median absences
abs_med = students["absences"].median()
low_math = students[
    (students["subject"] == "Math")
    & (students["lower_grade_flag"])
    & (students["absences"] > abs_med)
].sort_values(["absences", "G3"], ascending=[False, True])

print(f"Filtered low-grade Math records with absences > median ({abs_med}): {len(low_math)}")
display(low_math[["record_id", "school", "sex", "age", "studytime_label", "failures", "absences", "G1", "G2", "G3"]].head(10))
""")

code("""# GroupBy aggregations answering several analytical questions
by_subject = (
    students.groupby("subject", as_index=False)
    .agg(
        n=("record_id", "count"),
        mean_G3=("G3", "mean"),
        median_G3=("G3", "median"),
        mean_absences=("absences", "mean"),
        mean_change=("grade_change_g1_g3", "mean"),
    )
)
print("Q2 — Average final grades by subject:")
display(by_subject)

by_study = (
    students.groupby(["studytime", "studytime_label"], as_index=False)
    .agg(n=("record_id", "count"), mean_G3=("G3", "mean"), median_G3=("G3", "median"))
    .sort_values("studytime")
)
print("Q3 — Study time vs final grade:")
display(by_study)

by_fail = (
    students.groupby("failures", as_index=False)
    .agg(n=("record_id", "count"), mean_G3=("G3", "mean"), lower_share=("lower_grade_flag", "mean"))
    .sort_values("failures")
)
print("Q4 — Past failures vs outcomes:")
display(by_fail)
""")

code("""# value_counts + pivot_table
print("Grade band distribution:")
display(students["grade_band"].value_counts())

print("\\nSchool support value counts:")
display(students["schoolsup"].value_counts())

pivot_school_sex = pd.pivot_table(
    students,
    values="G3",
    index="school",
    columns="sex",
    aggfunc=["mean", "count"],
)
print("\\nQ9 — Mean G3 (and counts) by school and sex:")
display(pivot_school_sex)

pivot_abs_band = pd.pivot_table(
    students,
    values="absences",
    index="grade_band",
    columns="subject",
    aggfunc="mean",
)
print("\\nQ5 — Mean absences by grade band and subject:")
display(pivot_abs_band.round(2))
""")

code("""# Family education, support flags, activities (Q6–Q8)
fam_edu = (
    students.groupby("parent_edu_max", as_index=False)
    .agg(n=("record_id", "count"), mean_G3=("G3", "mean"))
    .sort_values("parent_edu_max")
)
print("Q6 — Parent max education vs mean G3:")
display(fam_edu)

support_tbl = (
    students.groupby(["schoolsup", "famsup", "paid"], as_index=False)
    .agg(n=("record_id", "count"), mean_G3=("G3", "mean"))
    .sort_values("mean_G3")
)
print("Q7 — Support flags vs mean G3 (association only; support may target struggling students):")
display(support_tbl)

acts = (
    students.groupby(["grade_band", "activities"], as_index=False)
    .agg(n=("record_id", "count"), mean_freetime=("freetime", "mean"), mean_goout=("goout", "mean"))
)
print("Q8 — Activities / free-time patterns by grade band:")
display(acts)
""")

code("""# Q10 — Common indicator combinations in the lower grade range
low = students[students["lower_grade_flag"]].copy()
combo = (
    low.groupby(["failures", "studytime_label", "schoolsup", "internet"], as_index=False)
    .size()
    .rename(columns={"size": "n"})
    .sort_values("n", ascending=False)
)
print("Q10 — Top combinations among lower-grade records:")
display(combo.head(10))

# Q11 — Period grade changes
period_summary = pd.DataFrame({
    "period": ["G1", "G2", "G3"],
    "mean": [students["G1"].mean(), students["G2"].mean(), students["G3"].mean()],
    "median": [students["G1"].median(), students["G2"].median(), students["G3"].median()],
})
print("Q11 — Period grade summary:")
display(period_summary)
print("Mean change G1→G3:", students["grade_change_g1_g3"].mean().round(3))
print("Mean change G2→G3:", students["grade_change_g2_g3"].mean().round(3))
""")

md("""## 6. Exploratory visuals (≥10 charts)

Each chart addresses at least one analytical question.
""")

code("""# Chart 1–3: Distributions of G1, G2, G3 (Q1)
fig, axes = plt.subplots(1, 3, figsize=(14, 4), sharey=True)
for ax, col, title in zip(axes, ["G1", "G2", "G3"], ["First period (G1)", "Second period (G2)", "Final (G3)"]):
    sns.histplot(students[col], bins=21, kde=True, ax=ax, color="#2c7fb8")
    ax.set_title(title)
    ax.set_xlabel("Grade (0-20)")
fig.suptitle("Q1 — Distributions of period and final grades", y=1.02)
plt.tight_layout()
plt.show()
""")

code("""# Chart 4: Subject comparison of final grades (Q2)
fig, ax = plt.subplots(figsize=(7, 4))
sns.boxplot(data=students, x="subject", y="G3", hue="subject", palette="Set2", legend=False, ax=ax)
sns.stripplot(data=students, x="subject", y="G3", color="black", alpha=0.15, size=2, ax=ax)
ax.set_title("Q2 — Final grade (G3) by subject")
ax.set_ylabel("Final grade G3")
plt.tight_layout()
plt.show()
""")

code("""# Chart 5: Study time vs G3 (Q3)
fig, ax = plt.subplots(figsize=(8, 4))
order = ["<2h", "2-5h", "5-10h", ">10h"]
sns.barplot(
    data=students, x="studytime_label", y="G3", order=order,
    estimator=np.mean, errorbar=("ci", 95), color="#41ab5d", ax=ax,
)
ax.set_title("Q3 — Mean final grade by weekly study-time band")
ax.set_xlabel("Weekly study time")
ax.set_ylabel("Mean G3")
plt.tight_layout()
plt.show()
""")

code("""# Chart 6: Past failures vs G3 (Q4)
fig, ax = plt.subplots(figsize=(8, 4))
sns.boxplot(data=students, x="failures", y="G3", color="#fdae61", ax=ax)
ax.set_title("Q4 — Final grade by number of past failures")
ax.set_xlabel("Past failures (coded)")
ax.set_ylabel("G3")
plt.tight_layout()
plt.show()
""")

code("""# Chart 7: Absences across grade bands (Q5)
fig, ax = plt.subplots(figsize=(8, 4))
band_order = ["Low (G3<=10)", "Mid (11-15)", "High (16-20)"]
sns.boxplot(data=students, x="grade_band", y="absences", order=band_order, palette="pastel", ax=ax)
ax.set_title("Q5 — Absences by final-grade band")
ax.set_xlabel("Grade band")
ax.set_ylabel("Absences")
plt.tight_layout()
plt.show()
""")

code("""# Chart 8: Parental education vs G3 (Q6)
fig, ax = plt.subplots(figsize=(8, 4))
sns.pointplot(
    data=students, x="parent_edu_max", y="G3", hue="subject",
    errorbar=("ci", 95), ax=ax,
)
ax.set_title("Q6 — Mean G3 by max parental education and subject")
ax.set_xlabel("Max(Medu, Fedu)")
ax.set_ylabel("Mean G3")
plt.tight_layout()
plt.show()
""")

code("""# Chart 9: School support vs outcomes (Q7) — association only
fig, axes = plt.subplots(1, 2, figsize=(12, 4))
sns.barplot(data=students, x="schoolsup", y="G3", hue="subject", ax=axes[0])
axes[0].set_title("School support vs mean G3")
sns.barplot(data=students, x="paid", y="G3", hue="subject", ax=axes[1])
axes[1].set_title("Paid extra classes vs mean G3")
fig.suptitle("Q7 — Support indicators and final grades (not causal)", y=1.02)
plt.tight_layout()
plt.show()
""")

code("""# Chart 10: Activities and free time by grade band (Q8)
fig, axes = plt.subplots(1, 2, figsize=(12, 4))
sns.countplot(data=students, x="grade_band", hue="activities", order=band_order, ax=axes[0])
axes[0].set_title("Extracurricular activities by grade band")
axes[0].tick_params(axis="x", rotation=15)
sns.boxplot(data=students, x="grade_band", y="freetime", order=band_order, ax=axes[1], color="#9e9ac8")
axes[1].set_title("Free time by grade band")
axes[1].tick_params(axis="x", rotation=15)
fig.suptitle("Q8 — Activities and free-time patterns", y=1.02)
plt.tight_layout()
plt.show()
""")

code("""# Chart 11: Outcomes by school / sex / age group with sample sizes (Q9)
fig, axes = plt.subplots(1, 3, figsize=(14, 4))

for ax, col, title in zip(
    axes,
    ["school", "sex", "age_group"],
    ["By school", "By sex", "By age group"],
):
    order = sorted(students[col].unique())
    sns.barplot(data=students, x=col, y="G3", order=order, color="#6baed6", ax=ax)
    counts = students[col].value_counts()
    ax.set_title(title)
    # annotate counts
    for i, key in enumerate(order):
        ax.text(i, 1, f"n={counts[key]}", ha="center", va="bottom", fontsize=8)
fig.suptitle("Q9 — Mean G3 by school, sex and age group (n annotated)", y=1.05)
plt.tight_layout()
plt.show()
""")

code("""# Chart 12: Period progression (Q11)
period_long = students.melt(
    id_vars=["record_id", "subject"],
    value_vars=["G1", "G2", "G3"],
    var_name="period",
    value_name="grade",
)
fig, ax = plt.subplots(figsize=(8, 4))
sns.lineplot(data=period_long, x="period", y="grade", hue="subject", marker="o", errorbar=("ci", 95), ax=ax)
ax.set_title("Q11 — Mean grade progression G1 → G2 → G3 by subject")
ax.set_ylabel("Mean grade")
plt.tight_layout()
plt.show()
""")

code("""# Chart 13 (extra): Correlation heatmap of key numerics
num_cols = ["age", "Medu", "Fedu", "studytime", "failures", "absences", "G1", "G2", "G3", "grade_change_g1_g3"]
corr = students[num_cols].corr(numeric_only=True)
fig, ax = plt.subplots(figsize=(9, 7))
sns.heatmap(corr, annot=True, fmt=".2f", cmap="RdBu_r", center=0, ax=ax)
ax.set_title("Correlation heatmap — key numeric fields")
plt.tight_layout()
plt.show()
""")

md("""## 7. High-level analytics depth (beyond checklist)

Professional descriptive work adds: distribution shape, outlier audit, effect sizes with **n**, zero-final sensitivity, and a ranked insight backlog for the coordination office.
""")

code("""# --- Distribution shape & outlier audit (IQR) ---
def iqr_outlier_summary(series: pd.Series, name: str) -> dict:
    x = series.dropna().astype(float)
    q1, q3 = x.quantile(0.25), x.quantile(0.75)
    iqr = q3 - q1
    low, high = q1 - 1.5 * iqr, q3 + 1.5 * iqr
    mask = (x < low) | (x > high)
    return {
        "field": name,
        "skew": float(x.skew()),
        "kurtosis": float(x.kurtosis()),
        "q1": float(q1),
        "q3": float(q3),
        "iqr_low": float(low),
        "iqr_high": float(high),
        "n_outliers_iqr": int(mask.sum()),
        "outlier_share": float(mask.mean()),
        "max": float(x.max()),
        "min": float(x.min()),
    }

profile_fields = ["G3", "G1", "G2", "absences", "age", "failures", "grade_change_g1_g3"]
outlier_profile = pd.DataFrame([iqr_outlier_summary(students[c], c) for c in profile_fields])
print("Shape / IQR outlier profile (not removed — documented only):")
display(outlier_profile.round(3))

# Zero-final deep dive (institutional / non-sitting risk)
zero = students[students["zero_final_flag"]]
print(f"\\nG3==0 records: {len(zero)} ({len(zero)/len(students):.1%})")
display(
    zero.groupby("subject")
    .agg(n=("record_id", "count"), mean_G1=("G1", "mean"), mean_G2=("G2", "mean"), mean_absences=("absences", "mean"))
    .round(2)
)
""")

code("""# --- Effect sizes (Cohen's d) for key group contrasts ---
def cohens_d(a: pd.Series, b: pd.Series) -> float:
    a, b = a.dropna().astype(float), b.dropna().astype(float)
    if len(a) < 2 or len(b) < 2:
        return float("nan")
    pooled = np.sqrt(((len(a) - 1) * a.std(ddof=1) ** 2 + (len(b) - 1) * b.std(ddof=1) ** 2) / (len(a) + len(b) - 2))
    if pooled == 0:
        return float("nan")
    return float((a.mean() - b.mean()) / pooled)


contrasts = []
pairs = [
    ("subject", "Portuguese", "Math", "G3"),
    ("schoolsup", "no", "yes", "G3"),
    ("failures_any", None, None, "G3"),  # special
    ("sex", "F", "M", "G3"),
    ("address", "U", "R", "G3"),
]

# failures: 0 vs >=1
fail0 = students.loc[students["failures"] == 0, "G3"]
fail1 = students.loc[students["failures"] >= 1, "G3"]
contrasts.append({
    "contrast": "G3 | failures==0 vs failures>=1",
    "n_a": len(fail0),
    "n_b": len(fail1),
    "mean_a": fail0.mean(),
    "mean_b": fail1.mean(),
    "diff": fail0.mean() - fail1.mean(),
    "cohens_d": cohens_d(fail0, fail1),
})

for col, a_level, b_level, metric in pairs:
    if col == "failures_any":
        continue
    a = students.loc[students[col] == a_level, metric]
    b = students.loc[students[col] == b_level, metric]
    contrasts.append({
        "contrast": f"{metric} | {col}={a_level} vs {b_level}",
        "n_a": len(a),
        "n_b": len(b),
        "mean_a": a.mean(),
        "mean_b": b.mean(),
        "diff": a.mean() - b.mean(),
        "cohens_d": cohens_d(a, b),
    })

effect_table = pd.DataFrame(contrasts).round(3)
print("Group contrasts with n, mean difference, and Cohen's d (|d|~0.2 small, 0.5 medium, 0.8 large):")
display(effect_table)
""")

code("""# --- Small-cell discipline: crosstab with counts + row %% ---
ct = pd.crosstab(
    students["grade_band"],
    students["failures"],
    margins=True,
)
ct_pct = pd.crosstab(
    students["grade_band"],
    students["failures"],
    normalize="index",
).mul(100).round(1)
print("Counts: grade_band x failures")
display(ct)
print("Row % within grade band:")
display(ct_pct)

# Flag rare category levels (< 2% of records)
rare_report = []
for col in ["Mjob", "Fjob", "reason", "guardian", "traveltime_label", "studytime_label"]:
    vc = students[col].value_counts(normalize=True)
    for level, share in vc.items():
        if share < 0.02:
            rare_report.append({"field": col, "level": level, "share": share, "n": int((students[col] == level).sum())})
rare_df = pd.DataFrame(rare_report)
print("\\nRare levels (<2%) — avoid over-interpreting in dashboards:")
display(rare_df if len(rare_df) else "None under 2%")
""")

code("""# --- Sensitivity: key KPIs with vs without G3==0 ---
def kpi_block(df: pd.DataFrame, label: str) -> dict:
    return {
        "slice": label,
        "n": len(df),
        "mean_G3": df["G3"].mean(),
        "median_G3": df["G3"].median(),
        "lower_share": df["lower_grade_flag"].mean(),
        "mean_absences": df["absences"].mean(),
        "mean_change_g1_g3": df["grade_change_g1_g3"].mean(),
        "mean_G3_math": df.loc[df["subject"] == "Math", "G3"].mean(),
        "mean_G3_por": df.loc[df["subject"] == "Portuguese", "G3"].mean(),
    }

sensitivity = pd.DataFrame([
    kpi_block(students, "All records"),
    kpi_block(students.loc[~students["zero_final_flag"]], "Excluding G3==0"),
])
print("Sensitivity of headline KPIs:")
display(sensitivity.round(3))
print(
    "Interpretation: if excluding zero finals changes the story a lot, dashboards should offer a "
    "'exclude G3=0' filter and footnote the definition."
)
""")

code("""# --- Descriptive support-screen segments (NOT a prediction model) ---
# Transparent rule for discussion: low grade band AND (high absences OR any past failure)
abs_q3 = students["absences"].quantile(0.75)
students["support_screen_flag"] = (
    students["lower_grade_flag"]
    & ((students["absences"] >= abs_q3) | (students["failures"] >= 1))
)
screen_rows = []
for subj, g in students.groupby("subject"):
    screened = g.loc[g["support_screen_flag"], "G3"]
    screen_rows.append({
        "subject": subj,
        "n": len(g),
        "screen_n": int(g["support_screen_flag"].sum()),
        "screen_rate": float(g["support_screen_flag"].mean()),
        "mean_G3_all": float(g["G3"].mean()),
        "mean_G3_screened": float(screened.mean()) if len(screened) else np.nan,
    })
screen_summary = pd.DataFrame(screen_rows)
print(f"Support-screen rule: lower_grade_flag AND (absences>=Q3={abs_q3:.0f} OR failures>=1)")
print("Label as screening indicator for discussion — not diagnosis/prediction.")
display(screen_summary.round(3))
""")

code("""# --- Metric dictionary (single source of truth for SQL / Power BI / Streamlit) ---
metric_dictionary = pd.DataFrame([
    {"metric": "n_records", "definition": "Count of student–subject rows after cleaning", "grain": "record", "formula": "COUNT(*)"},
    {"metric": "avg_final_grade", "definition": "Mean of G3 on 0-20 scale", "grain": "record", "formula": "AVG(G3)"},
    {"metric": "median_final_grade", "definition": "Median of G3", "grain": "record", "formula": "MEDIAN(G3)"},
    {"metric": "lower_grade_share", "definition": "Share of records with G3 <= 10", "grain": "record", "formula": "AVG(G3<=10)"},
    {"metric": "avg_absences", "definition": "Mean absences", "grain": "record", "formula": "AVG(absences)"},
    {"metric": "avg_grade_change_g1_g3", "definition": "Mean of G3-G1", "grain": "record", "formula": "AVG(G3-G1)"},
    {"metric": "support_screen_rate", "definition": "Share flagged by transparent support-screen rule", "grain": "record", "formula": "AVG(support_screen_flag)"},
    {"metric": "zero_final_share", "definition": "Share with G3==0", "grain": "record", "formula": "AVG(G3==0)"},
])
dict_path = PROCESSED_DIR / "metric_dictionary.csv"
metric_dictionary.to_csv(dict_path, index=False)
print("Wrote metric dictionary:", dict_path)
display(metric_dictionary)

# Persist updated processed file (includes support_screen_flag)
students.to_csv(PROCESSED_DIR / "students_clean.csv", index=False)

# Ranked insight backlog for stakeholders
insight_backlog = pd.DataFrame([
    {"priority": 1, "finding": "Past failures strongly align with lower G3 (large effect)", "evidence": "Cohen d + Chart 6", "action_discussion": "Early case review for failures>=1", "caveat": "Association; coding capped"},
    {"priority": 2, "finding": "Subject gap: Portuguese mean G3 > Math", "evidence": "by_subject + Chart 4", "action_discussion": "Plan support capacity by subject", "caveat": "Different courses/tests"},
    {"priority": 3, "finding": "High absence + low grade co-occur", "evidence": "Chart 7 + support_screen", "action_discussion": "Attendance outreach pilot", "caveat": "Not causal; check G3==0"},
    {"priority": 4, "finding": "schoolsup=yes shows lower mean G3", "evidence": "effect_table + Chart 9", "action_discussion": "Audit targeting vs programme quality", "caveat": "Likely confounding by need"},
    {"priority": 5, "finding": "Parent education tracks with grades", "evidence": "Chart 8 + group means", "action_discussion": "Accessible study resources", "caveat": "Avoid family stigma"},
])
backlog_path = PROCESSED_DIR / "insight_backlog.csv"
insight_backlog.to_csv(backlog_path, index=False)
print("Wrote insight backlog:", backlog_path)
display(insight_backlog)
""")

code("""# Chart 14: Sensitivity visual — G3 distribution with/without zeros
fig, axes = plt.subplots(1, 2, figsize=(12, 4), sharey=True)
sns.kdeplot(students["G3"], ax=axes[0], fill=True, color="#2c7fb8")
axes[0].set_title(f"All records (n={len(students)})")
sns.kdeplot(students.loc[~students["zero_final_flag"], "G3"], ax=axes[1], fill=True, color="#41ab5d")
axes[1].set_title(f"Excluding G3==0 (n={(~students['zero_final_flag']).sum()})")
fig.suptitle("Sensitivity — final-grade distribution with vs without zero finals", y=1.02)
plt.tight_layout()
plt.show()
""")

md("""## 8. Evidence-based findings (≥5)

Each finding is tied to a calculation or figure above, including magnitude and caveat where relevant.
""")

code("""# Compute evidence numbers used in the findings narrative
finding_metrics = {
    "n_records": len(students),
    "n_math": int((students["subject"] == "Math").sum()),
    "n_por": int((students["subject"] == "Portuguese").sum()),
    "mean_g3_math": students.loc[students["subject"] == "Math", "G3"].mean(),
    "mean_g3_por": students.loc[students["subject"] == "Portuguese", "G3"].mean(),
    "corr_fail_g3": students["failures"].corr(students["G3"]),
    "corr_study_g3": students["studytime"].corr(students["G3"]),
    "mean_abs_low": students.loc[students["grade_band"] == "Low (G3<=10)", "absences"].mean(),
    "mean_abs_high": students.loc[students["grade_band"] == "High (16-20)", "absences"].mean(),
    "mean_change": students["grade_change_g1_g3"].mean(),
    "schoolsup_yes_mean": students.loc[students["schoolsup"] == "yes", "G3"].mean(),
    "schoolsup_no_mean": students.loc[students["schoolsup"] == "no", "G3"].mean(),
    "parent4_mean": students.loc[students["parent_edu_max"] == 4, "G3"].mean(),
    "parent0_1_mean": students.loc[students["parent_edu_max"] <= 1, "G3"].mean(),
}
display(pd.Series(finding_metrics).round(3))
""")

md("""### Finding 1 — Grade distributions centre in the mid-teens (Q1)
Histograms for G1/G2/G3 show mass roughly between 10 and 15 on the 0–20 scale, with a visible spike at 0 for some finals. **Implication:** averages alone can hide a zero-final subgroup that needs separate inspection before support discussions.

### Finding 2 — Portuguese records show higher average finals than Math (Q2)
Grouped means differ by subject (see `by_subject` and Chart 4). **Implication:** subject context matters; stacking files without a `subject` dimension would blur this gap.

### Finding 3 — More past failures align with lower current G3 (Q4)
Boxplots and correlation show a clear negative association between `failures` and `G3`. **Implication:** prior failure history is a strong descriptive marker for lower current outcomes — useful for screening discussions, not proof of future failure.

### Finding 4 — Study-time bands show modest positive association with G3 (Q3)
Mean G3 tends to rise across higher `studytime` bands, though within-band spread remains large (Chart 5). **Implication:** study time is relevant but not deterministic; many other factors co-vary.

### Finding 5 — Lower grade bands show different absence patterns (Q5)
Absence distributions differ across Low/Mid/High `G3` bands (Chart 7). **Implication:** attendance and achievement co-occur in the data; coordination teams can review high-absence + low-grade combinations as support candidates (extension screening flag), without claiming absences *cause* low grades.

### Finding 6 — Parental education tracks with higher mean grades (Q6)
Point estimates for `parent_edu_max` rise toward higher education codes (Chart 8). **Implication:** family-education context is associated with outcomes; interventions should avoid stigmatising individual families and focus on equitable academic support.

### Finding 7 — School-support flag is associated with *lower* mean G3 (Q7)
Students with `schoolsup = yes` often have lower average G3 than those without. **Implication:** this likely reflects **targeting** (support assigned to students already struggling), not that support harms grades. Do not invert this association into a causal story.

### Finding 8 — Grades are relatively stable across periods, with small average G1→G3 change (Q11)
Mean progression G1→G2→G3 is gradual (Chart 12). **Implication:** early-period grades already carry a lot of signal for final standing — early review may be more actionable than waiting for G3 alone.
""")

md("""## 9. Support-oriented recommendations (Q12) — non-causal

Prioritised for the academic coordination office (see also `insight_backlog.csv`):

1. **Early-period review:** Use G1/G2 together with absences and past failures as a **discussion screen** for academic support meetings.  
2. **Attendance + low-grade combo:** Prioritise outreach where high absences and low grade bands co-occur; investigate barriers rather than assume motivation.  
3. **Subject-specific planning:** Math and Portuguese show different grade profiles — support capacity should be planned by subject, not only by headcount.  
4. **Interpret support flags carefully:** Lower grades among `schoolsup`/`paid` students are consistent with need-based assignment; evaluate support *quality* with before/after designs the current dataset cannot provide.  
5. **Family-education context:** Offer accessible study resources that do not assume high parental academic capital, while protecting privacy and avoiding deficit framing.  
6. **Dashboard filter for G3==0:** Offer an exclude-zero-finals toggle after sensitivity review.  
7. **Privacy:** Report aggregates only; these schools are small enough that rare attribute combinations can re-identify students.
""")

md("""## 10. Data-quality notes carried from Part A

- Unit of analysis = **student–subject record** (1044 rows after combine: 395 Math + 649 Portuguese).  
- ~382 students appear in both subject files (UCI); do not treat stacked rows as unique people.  
- Ordinal codes (`studytime`, Likert scales) are labelled in charts; means are interpretive aids only.  
- No date fields — “trend” means period grades G1–G3, not calendar time.  
- Raw files preserved under `data/raw/`; analysis file: `data/processed/students_clean.csv`.  
- Metric definitions: `data/processed/metric_dictionary.csv`.
""")

md("""## 11. Export check""")

code("""print("Processed file exists:", (PROCESSED_DIR / "students_clean.csv").exists())
print("Metric dictionary exists:", (PROCESSED_DIR / "metric_dictionary.csv").exists())
print("Insight backlog exists:", (PROCESSED_DIR / "insight_backlog.csv").exists())
print("Final columns:")
print(list(students.columns))
print("Saved artefacts in data/processed/:")
for name in [
    "students_clean.csv",
    "data_dictionary.csv",
    "metric_dictionary.csv",
    "insight_backlog.csv",
]:
    p = PROCESSED_DIR / name
    print(f"  - {name}: {'OK' if p.exists() else 'MISSING'}")
print("Final columns:", list(students.columns))
print("\\nNotebook complete: Part A + Part B + high-level analytics (same project folder structure).")
""")

nb = {
    "nbformat": 4,
    "nbformat_minor": 5,
    "metadata": {
        "kernelspec": {
            "display_name": "Python 3",
            "language": "python",
            "name": "python3",
        },
        "language_info": {
            "name": "python",
            "pygments_lexer": "ipython3",
        },
    },
    "cells": cells,
}

out = Path(__file__).resolve().parent / "Project_Analysis.ipynb"
out.write_text(json.dumps(nb, indent=1), encoding="utf-8")
print(f"Wrote {out} with {len(cells)} cells")
