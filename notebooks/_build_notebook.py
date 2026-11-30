"""Build a simple, complete Project_Analysis.ipynb."""
import json
from pathlib import Path

cells = []


def md(text):
    cells.append({"cell_type": "markdown", "metadata": {}, "source": text.splitlines(keepends=True)})


def code(text):
    cells.append({
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": text.splitlines(keepends=True),
    })


md("""# Student Performance Analytics
## Part A + Part B (simple code, complete work)

**Group 3 | Data Visualization | Semester 5**

This notebook does three things in plain steps:
1. **Part A** — what the data is, data dictionary, questions, and risks
2. **Part B** — load, check, clean, NumPy, Pandas, charts, findings
3. **Extra checks** — outliers, mean differences, sensitivity (with/without G3 = 0), support screen

**Source:** https://archive.ics.uci.edu/dataset/320/student+performance  
**Files:** `student-mat.csv` (Math, 395) and `student-por.csv` (Portuguese, 649)  
**Rule:** We describe associations. We do not say one thing *causes* low grades.
""")

md("""## Part A — Understand the data

### Scenario
A school office wants to see which student factors go together with grades, and where extra academic support may be worth discussing.

### Observation unit
- One row = one student in **one subject** (Math or Portuguese).
- Schools: **GP** (Gabriel Pereira) and **MS** (Mousinho da Silveira), Portugal.
- Grades: **G1** (period 1), **G2** (period 2), **G3** (final, 0–20). There is no date column.
- About 382 students appear in both files. If we stack the files, we count **records**, not unique people.

### Field types
- **No student id** in the raw files. We will make `record_id`.
- **Numbers:** age, education codes, study time, failures, absences, G1, G2, G3, and 1–5 scales.
- **Categories:** school, sex, address, jobs, yes/no flags (support, activities, internet, …).
- **Dates:** none.

### Questions we will answer
1. How are G1, G2, and G3 spread out?
2. Is the average final grade different for Math and Portuguese?
3. How does study time relate to G3?
4. How do past failures relate to G3?
5. How do absences differ by grade band?
6. How does parent education relate to G3?
7. How do school support and paid classes relate to G3?
8. How do activities and free time look across grade bands?
9. How does G3 differ by school, sex, and age group (and how big is each group)?
10. Which simple combinations are common in the lower grade band?
11. How much do grades change from G1 to G3?
12. What support ideas can we suggest without claiming causes?

### Risks (why results can mislead)
1. No student id, and many students are in both subjects — easy to double-count people.
2. Codes like study time (1–4) are bands, not exact hours.
3. `failures` is capped in the original coding.
4. Only two schools in Portugal — do not generalise too far.
5. Students with school support may already be struggling (support is not a cause of low grades).
6. Lifestyle answers are self-reported.
7. `G3 = 0` may mean the student did not sit the final, not a measured score of 0 skill.
8. Very small groups make percentages unstable.
9. G1–G2–G3 is not a calendar time series.
10. Small schools: rare combinations can identify a student. Share aggregates only.

### Data dictionary (source fields)

| Field | Type | Meaning | Role |
|-------|------|---------|------|
| school | category | GP or MS | group |
| sex | category | F or M | group |
| age | number | 15 to 22 | group |
| address | category | U urban, R rural | group |
| famsize | category | LE3 or GT3 | group |
| Pstatus | category | T together, A apart | group |
| Medu, Fedu | 0–4 | mother / father education | group |
| Mjob, Fjob | category | parent job | group |
| reason | category | why this school | group |
| guardian | category | mother, father, other | group |
| traveltime | 1–4 | travel band | group |
| studytime | 1–4 | weekly study band | group |
| failures | number | past class failures | group |
| schoolsup, famsup, paid | yes/no | extra support / paid classes | group |
| activities, nursery, higher, internet, romantic | yes/no | other flags | group |
| famrel, freetime, goout, Dalc, Walc, health | 1–5 | family / lifestyle scales | group |
| absences | number | 0 to 93 | measure |
| G1, G2, G3 | number | grades 0 to 20 | outcome |

**Shared definitions used later:** lower grade band = `G3 <= 10`. Grade change = `G3 - G1`. One row = one subject record.
""")

md("""## 1. Setup

Import libraries and set folder paths. Raw files stay in `data/raw`. Clean file goes to `data/processed`.
""")

code("""from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

sns.set_theme(style="whitegrid")

# Works if we run from the project folder OR from the notebooks folder
if Path("data/raw").exists():
    ROOT = Path(".")
else:
    ROOT = Path("..")

RAW = ROOT / "data" / "raw"
OUT = ROOT / "data" / "processed"
OUT.mkdir(parents=True, exist_ok=True)

LOW_GRADE = 10  # G3 <= 10 is the lower grade band

print("Project folder:", ROOT.resolve())
print("pandas", pd.__version__, "| numpy", np.__version__)
""")

md("""## 2. Small helper functions

These functions are reused for checks and cleaning.
""")

code("""def load_csv(file_name, subject_name):
    \"\"\"Read one subject file and add a subject column.\"\"\"
    data = pd.read_csv(RAW / file_name, sep=";")
    data["source_row"] = data.index + 2
    data["subject"] = subject_name
    return data


def grade_band(score):
    \"\"\"Turn a final grade into Low, Mid, or High.\"\"\"
    if score <= 10:
        return "Low (G3<=10)"
    if score <= 15:
        return "Mid (11-15)"
    return "High (16-20)"


def age_group(age):
    \"\"\"Turn age into a simple group.\"\"\"
    if age <= 16:
        return "15-16"
    if age <= 18:
        return "17-18"
    return "19+"


def numpy_summary(values, name):
    \"\"\"Mean, median, min, max, and std for a NumPy array. Skip missing values.\"\"\"
    clean = values[~np.isnan(values)]
    print(name)
    print("  n     =", clean.size)
    print("  mean  =", round(float(np.mean(clean)), 2))
    print("  median=", round(float(np.median(clean)), 2))
    print("  min   =", round(float(np.min(clean)), 2))
    print("  max   =", round(float(np.max(clean)), 2))
    print("  std   =", round(float(np.std(clean, ddof=1)), 2))


print("Helpers ready.")
""")

md("""## 3. Load the original files

We do not change the raw CSVs.
""")

code("""math_raw = load_csv("student-mat.csv", "Math")
port_raw = load_csv("student-por.csv", "Portuguese")

print("Math shape:", math_raw.shape)
print("Portuguese shape:", port_raw.shape)

raw = pd.concat([math_raw, port_raw], ignore_index=True)
print("Combined rows:", len(raw))
print("Columns:", list(raw.columns))
display(raw.head(3))
print(raw.dtypes)
""")

md("""## 4. Check data quality

Look for missing values, duplicate rows, bad categories, and numbers outside the documented range.
""")

code("""print("Missing values:", int(raw.isna().sum().sum()))
print("Duplicate rows:", int(raw.duplicated().sum()))

# Allowed category values from the dataset documentation
allowed = {
    "school": ["GP", "MS"],
    "sex": ["F", "M"],
    "address": ["U", "R"],
    "famsize": ["LE3", "GT3"],
    "Pstatus": ["T", "A"],
    "schoolsup": ["yes", "no"],
    "famsup": ["yes", "no"],
    "paid": ["yes", "no"],
    "activities": ["yes", "no"],
}

bad_category_count = 0
for column, ok_values in allowed.items():
    bad_rows = ~raw[column].isin(ok_values)
    bad_category_count += int(bad_rows.sum())
print("Bad category values:", bad_category_count)

# Simple range checks
range_checks = {
    "age": (15, 22),
    "G1": (0, 20),
    "G2": (0, 20),
    "G3": (0, 20),
    "absences": (0, 93),
    "studytime": (1, 4),
    "failures": (0, 4),
}
out_of_range = 0
for column, (low, high) in range_checks.items():
    values = pd.to_numeric(raw[column], errors="coerce")
    out_of_range += int(((values < low) | (values > high)).sum())
print("Out-of-range values:", out_of_range)

print("\\nNumber summary:")
display(raw.describe().T)
""")

md("""## 5. Clean and add useful columns

Rules:
1. Keep every row (nothing is deleted just to look nicer).
2. Make sure grade and count columns are numbers.
3. Add labels and simple calculated columns.
4. Save the result. Leave `data/raw` unchanged.
""")

code("""clean = raw.copy()

number_columns = ["age", "Medu", "Fedu", "traveltime", "studytime", "failures",
                  "famrel", "freetime", "goout", "Dalc", "Walc", "health",
                  "absences", "G1", "G2", "G3"]
for column in number_columns:
    clean[column] = pd.to_numeric(clean[column], errors="coerce")

# Stable subject sort preserves each raw file's source-row order for traceability.
clean = clean.sort_values("subject", kind="stable").reset_index(drop=True)
ids = []
for subject_name, group in clean.groupby("subject", sort=False):
    prefix = "MAT" if subject_name == "Math" else "POR"
    for number in range(1, len(group) + 1):
        ids.append(f"{prefix}_{number:04d}")
clean["record_id"] = ids

clean["grade_band"] = clean["G3"].apply(grade_band)
clean["age_group"] = clean["age"].apply(age_group)
clean["parent_edu_max"] = clean[["Medu", "Fedu"]].max(axis=1)
clean["grade_change"] = clean["G3"] - clean["G1"]  # final minus first period
clean["lower_grade"] = clean["G3"] <= LOW_GRADE
clean["zero_final"] = clean["G3"] == 0
clean["zero_after_nonzero_G2"] = (clean["G3"] == 0) & (clean["G2"] > 0)
clean["parent_edu_max_band"] = clean["parent_edu_max"].map({
    0: "0-1", 1: "0-1", 2: "2", 3: "3", 4: "4"
})

study_labels = {1: "<2h", 2: "2-5h", 3: "5-10h", 4: ">10h"}
clean["studytime_label"] = clean["studytime"].map(study_labels)

# Small lookup table (real merge, not a made-up relationship)
subject_info = pd.DataFrame({
    "subject": ["Math", "Portuguese"],
    "subject_code": ["MAT", "POR"],
    "source_file": ["student-mat.csv", "student-por.csv"],
})
clean = clean.merge(subject_info, on="subject", how="left")

print("Rows before:", len(raw))
print("Rows after:", len(clean))
print("Duplicates removed: 0 (none were found)")
print("Mean G3 before:", round(raw["G3"].astype(float).mean(), 3))
print("Mean G3 after:", round(clean["G3"].mean(), 3))
print("Zero finals (G3=0):", int(clean["zero_final"].sum()))
print("Zero finals after nonzero G2:", int(clean["zero_after_nonzero_G2"].sum()))
print("Lower-grade share:", round(clean["lower_grade"].mean(), 3))

display(clean[["record_id", "subject", "G1", "G2", "G3", "grade_band", "grade_change"]].head())
""")

md("""## 6. NumPy

Turn key columns into arrays. Use vectorised math (no row-by-row loop) because every row uses the same formula.
""")

code("""g3 = clean["G3"].to_numpy(dtype=float)
g1 = clean["G1"].to_numpy(dtype=float)
absences = clean["absences"].to_numpy(dtype=float)
change = clean["grade_change"].to_numpy(dtype=float)

print("Missing in G3:", int(np.isnan(g3).sum()))
print("Missing in absences:", int(np.isnan(absences).sum()))

numpy_summary(g3, "Final grade G3")
numpy_summary(absences, "Absences")
numpy_summary(change, "Grade change G3-G1")

# Vectorised 1: z-score = how far each grade is from the average, in std units
g3_z = (g3 - np.mean(g3)) / np.std(g3, ddof=1)
print("\\nFirst 5 z-scores:", np.round(g3_z[:5], 2))

# Vectorised 2: high absence (top 25%) AND low final grade
high_absence = absences >= np.percentile(absences, 75)
low_grade = g3 <= LOW_GRADE
both = high_absence & low_grade
print("High absence AND low grade:", int(both.sum()))

# Loop + if: average G3 for each subject
print("\\nMean G3 by subject:")
for subject_name in clean["subject"].unique():
    subject_mean = clean.loc[clean["subject"] == subject_name, "G3"].mean()
    print(" ", subject_name, round(subject_mean, 2))

if clean.loc[clean["subject"] == "Math", "G3"].mean() < clean.loc[clean["subject"] == "Portuguese", "G3"].mean():
    print("Math average is lower than Portuguese in this dataset.")
""")

md("""## 7. Pandas answers

Filter, sort, group, count, and pivot. Every table shows the group size `n` next to the average.
""")

code("""# Q2 — subject comparison
by_subject = clean.groupby("subject").agg(
    n=("record_id", "count"),
    mean_G3=("G3", "mean"),
    median_G3=("G3", "median"),
    mean_absences=("absences", "mean"),
    mean_change=("grade_change", "mean"),
).round(2)
print("Q2 — Final grade by subject")
display(by_subject)

# Q3 — study time
by_study = clean.groupby(["studytime", "studytime_label"]).agg(
    n=("record_id", "count"),
    mean_G3=("G3", "mean"),
    median_G3=("G3", "median"),
).round(2)
print("Q3 — Study time and final grade")
display(by_study)

# Q4 — past failures
by_failures = clean.groupby("failures").agg(
    n=("record_id", "count"),
    mean_G3=("G3", "mean"),
    lower_share=("lower_grade", "mean"),
).round(2)
print("Q4 — Past failures and outcomes")
display(by_failures)
""")

code("""# Filter example: low-grade Math rows with absences above the median
median_absences = clean["absences"].median()
low_math = clean[
    (clean["subject"] == "Math")
    & (clean["lower_grade"])
    & (clean["absences"] > median_absences)
].sort_values(["absences", "G3"], ascending=[False, True])

print("Low-grade Math rows with absences above", median_absences, ":", len(low_math))
display(low_math[["record_id", "school", "sex", "age", "failures", "absences", "G1", "G2", "G3"]].head(8))

print("\\nGrade band counts")
display(clean["grade_band"].value_counts())

print("School x sex: mean G3 and count")
display(pd.pivot_table(clean, values="G3", index="school", columns="sex", aggfunc=["mean", "count"]).round(2))

print("Mean absences by grade band and subject")
display(pd.pivot_table(clean, values="absences", index="grade_band", columns="subject", aggfunc="mean").round(2))
""")

code("""# Q6 parent education, Q7 support, Q8 activities
by_parent = clean.groupby("parent_edu_max").agg(
    n=("record_id", "count"),
    mean_G3=("G3", "mean"),
).round(2)
print("Q6 — Highest parent education and mean G3")
display(by_parent)

by_support = clean.groupby(["schoolsup", "paid"]).agg(
    n=("record_id", "count"),
    mean_G3=("G3", "mean"),
).round(2)
print("Q7 — School support and paid classes (association only)")
display(by_support)

by_activities = clean.groupby(["grade_band", "activities"]).agg(
    n=("record_id", "count"),
    mean_freetime=("freetime", "mean"),
    mean_goout=("goout", "mean"),
).round(2)
print("Q8 — Activities and free time by grade band")
display(by_activities)

# Q9 school, sex, age — means with n
for column in ["school", "sex", "age_group"]:
    table = clean.groupby(column).agg(n=("record_id", "count"), mean_G3=("G3", "mean")).round(2)
    print("Q9 —", column)
    display(table)

# Q10 common combinations in the lower grade band
low_only = clean[clean["lower_grade"]]
combos = (
    low_only.groupby(["failures", "studytime_label", "schoolsup"])
    .size()
    .reset_index(name="n")
    .sort_values("n", ascending=False)
)
print("Q10 — Common combinations in the lower grade band")
display(combos.head(8))

# Q11 period change
print("Q11 — Average grades")
print("  G1", round(clean["G1"].mean(), 2))
print("  G2", round(clean["G2"].mean(), 2))
print("  G3", round(clean["G3"].mean(), 2))
print("  Mean change G3-G1", round(clean["grade_change"].mean(), 2))
""")

md("""## 8. Charts

Each chart answers one question. Titles say what to look at.
""")

code("""# Chart 1-3: grade distributions (Q1)
fig, axes = plt.subplots(1, 3, figsize=(12, 3.5), sharey=True)
for axis, column in zip(axes, ["G1", "G2", "G3"]):
    sns.histplot(clean[column], bins=21, ax=axis, color="#4C78A8")
    axis.set_title(column + " distribution")
    axis.set_xlabel("Grade (0-20)")
fig.suptitle("Q1 — How period grades are spread", y=1.05)
plt.tight_layout()
plt.show()
""")

code("""# Chart 4: subject (Q2)
plt.figure(figsize=(6, 4))
sns.boxplot(data=clean, x="subject", y="G3", color="#72B7B2")
plt.title("Q2 — Final grade by subject")
plt.ylabel("G3")
plt.show()
""")

code("""# Chart 5: study time (Q3)
order = ["<2h", "2-5h", "5-10h", ">10h"]
plt.figure(figsize=(7, 4))
sns.barplot(data=clean, x="studytime_label", y="G3", order=order, color="#54A24B", errorbar=("ci", 95))
plt.title("Q3 — Mean final grade by study-time band")
plt.xlabel("Weekly study time")
plt.ylabel("Mean G3")
plt.show()
""")

code("""# Chart 6: failures (Q4)
plt.figure(figsize=(7, 4))
sns.boxplot(data=clean, x="failures", y="G3", color="#F58518")
plt.title("Q4 — Final grade by past failures")
plt.xlabel("Past failures")
plt.ylabel("G3")
plt.show()
""")

code("""# Chart 7: absences (Q5)
band_order = ["Low (G3<=10)", "Mid (11-15)", "High (16-20)"]
plt.figure(figsize=(7, 4))
sns.boxplot(data=clean, x="grade_band", y="absences", order=band_order, color="#E45756")
plt.title("Q5 — Absences by final-grade band")
plt.xlabel("Grade band")
plt.ylabel("Absences")
plt.show()
""")

code("""# Chart 8: parent education (Q6)
plt.figure(figsize=(7, 4))
sns.pointplot(data=clean, x="parent_edu_max_band", y="G3", hue="subject",
              order=["0-1", "2", "3", "4"], errorbar=("ci", 95))
plt.title("Q6 — Mean G3 by highest parent education")
plt.xlabel("Max of mother and father education (0-1 combined; then 2-4)")
plt.ylabel("Mean G3")
plt.show()
""")

code("""# Chart 9: support flags (Q7)
fig, axes = plt.subplots(1, 2, figsize=(10, 4))
sns.barplot(data=clean, x="schoolsup", y="G3", hue="subject", ax=axes[0])
axes[0].set_title("School support vs mean G3")
sns.barplot(data=clean, x="paid", y="G3", hue="subject", ax=axes[1])
axes[1].set_title("Paid classes vs mean G3")
fig.suptitle("Q7 — Support flags (not a cause)", y=1.03)
plt.tight_layout()
plt.show()
""")

code("""# Chart 10: activities and free time (Q8)
fig, axes = plt.subplots(1, 2, figsize=(11, 4))
sns.countplot(data=clean, x="grade_band", hue="activities", order=band_order, ax=axes[0])
axes[0].set_title("Activities by grade band")
axes[0].tick_params(axis="x", rotation=15)
sns.boxplot(data=clean, x="grade_band", y="freetime", order=band_order, ax=axes[1], color="#B279A2")
axes[1].set_title("Free time by grade band")
axes[1].tick_params(axis="x", rotation=15)
fig.suptitle("Q8 — Activities and free time", y=1.03)
plt.tight_layout()
plt.show()
""")

code("""# Chart 11: school, sex, age with group size (Q9)
fig, axes = plt.subplots(1, 3, figsize=(12, 4))
for axis, column in zip(axes, ["school", "sex", "age_group"]):
    sns.barplot(data=clean, x=column, y="G3", color="#4C78A8", ax=axis, errorbar=None)
    counts = clean[column].value_counts()
    axis.set_title(column)
    for index, level in enumerate(axis.get_xticklabels()):
        name = level.get_text()
        axis.text(index, 0.4, "n=" + str(int(counts[name])), ha="center", color="white", fontsize=8)
fig.suptitle("Q9 — Mean G3 by school, sex, and age group", y=1.03)
plt.tight_layout()
plt.show()
""")

code("""# Chart 12: period progression (Q11)
long_grades = clean.melt(
    id_vars=["record_id", "subject"],
    value_vars=["G1", "G2", "G3"],
    var_name="period",
    value_name="grade",
)
plt.figure(figsize=(7, 4))
sns.lineplot(data=long_grades, x="period", y="grade", hue="subject", marker="o", errorbar=("ci", 95))
plt.title("Q11 — Mean grade from G1 to G3")
plt.ylabel("Mean grade")
plt.show()
""")

code("""# Chart 13: which numeric columns move together
number_cols = ["studytime", "failures", "absences", "Medu", "Fedu", "G1", "G2", "G3", "grade_change"]
plt.figure(figsize=(8, 6))
sns.heatmap(clean[number_cols].corr(), annot=True, fmt=".2f", cmap="RdBu_r", center=0)
plt.title("Correlation of key numbers\\nNote: grade_change = G3 - G1 is mathematically linked to both")
plt.tight_layout()
plt.show()
""")

md("""## 9. Extra checks (still simple)

These are the extra analytics steps: shape/outliers, size of differences, small groups, what happens if we drop G3 = 0, and a clear support-screen rule.
""")

code("""# Shape and simple outlier count (IQR rule). We do not delete these rows.
for column in ["G3", "absences", "grade_change"]:
    series = clean[column]
    q1 = series.quantile(0.25)
    q3 = series.quantile(0.75)
    iqr = q3 - q1
    low_cut = q1 - 1.5 * iqr
    high_cut = q3 + 1.5 * iqr
    outlier_n = int(((series < low_cut) | (series > high_cut)).sum())
    print(column, "| skew", round(series.skew(), 2), "| IQR outliers", outlier_n, "of", len(series))

print("\\nG3 = 0 rows:", int(clean["zero_final"].sum()))
display(clean.groupby("subject")["zero_final"].agg(["sum", "mean"]).round(3))
print("G3 = 0 with G2 > 0:", int(clean["zero_after_nonzero_G2"].sum()))
""")

code("""# Size of the difference: mean gap and a simple effect size (Cohen's d)
def cohens_d(group_a, group_b):
    \"\"\"How large is the gap compared with the spread? ~0.2 small, ~0.5 medium, ~0.8 large.\"\"\"
    pooled = np.sqrt((group_a.var(ddof=1) + group_b.var(ddof=1)) / 2)
    return (group_a.mean() - group_b.mean()) / pooled


comparisons = [
    ("Portuguese vs Math", clean.loc[clean["subject"] == "Portuguese", "G3"], clean.loc[clean["subject"] == "Math", "G3"]),
    ("No failure vs any failure", clean.loc[clean["failures"] == 0, "G3"], clean.loc[clean["failures"] >= 1, "G3"]),
    ("No school support vs support", clean.loc[clean["schoolsup"] == "no", "G3"], clean.loc[clean["schoolsup"] == "yes", "G3"]),
]

rows = []
for label, group_a, group_b in comparisons:
    rows.append({
        "comparison": label,
        "n_a": len(group_a),
        "n_b": len(group_b),
        "mean_a": round(group_a.mean(), 2),
        "mean_b": round(group_b.mean(), 2),
        "difference": round(group_a.mean() - group_b.mean(), 2),
        "cohens_d": round(cohens_d(group_a, group_b), 2),
    })
print("Mean gaps (difference) and effect size")
display(pd.DataFrame(rows))

# Small groups: grade band x failures
print("Counts: grade band x failures (watch cells with very small n)")
display(pd.crosstab(clean["grade_band"], clean["failures"], margins=True))
""")

code("""# Sensitivity: do the main numbers change if we drop G3 = 0?
def main_numbers(data, label):
    return {
        "slice": label,
        "n": len(data),
        "mean_G3": round(data["G3"].mean(), 2),
        "median_G3": round(data["G3"].median(), 2),
        "lower_share": round(data["lower_grade"].mean(), 3),
        "mean_absences": round(data["absences"].mean(), 2),
        "mean_G3_math": round(data.loc[data["subject"] == "Math", "G3"].mean(), 2),
        "mean_G3_portuguese": round(data.loc[data["subject"] == "Portuguese", "G3"].mean(), 2),
    }

sensitivity = pd.DataFrame([
    main_numbers(clean, "All rows"),
    main_numbers(clean[clean["zero_final"] == False], "Without G3=0"),
])
print("Same KPIs with and without zero finals")
display(sensitivity)

# Chart 14
fig, axes = plt.subplots(1, 2, figsize=(10, 3.5), sharey=True)
sns.histplot(clean["G3"], bins=21, ax=axes[0], color="#4C78A8")
axes[0].set_title("All rows (n=" + str(len(clean)) + ")")
kept = clean[clean["zero_final"] == False]
sns.histplot(kept["G3"], bins=21, ax=axes[1], color="#54A24B")
axes[1].set_title("Without G3=0 (n=" + str(len(kept)) + ")")
fig.suptitle("Sensitivity — final grade with and without zeros", y=1.05)
plt.tight_layout()
plt.show()
""")

code("""# Support screen for discussion only (not a prediction)
# Rule: lower grade AND (absences at/above the 75th percentile OR at least 1 past failure)
# The threshold is pooled across subjects; higher Math absence levels may affect subject comparisons.
absence_cut = clean["absences"].quantile(0.75)
clean["support_screen"] = clean["lower_grade"] & ((clean["absences"] >= absence_cut) | (clean["failures"] >= 1))

screen = clean.groupby("subject").agg(
    n=("record_id", "count"),
    screen_n=("support_screen", "sum"),
    screen_rate=("support_screen", "mean"),
).round(3)
print("Support screen: G3<=10 AND (absences >=", absence_cut, "OR failures >= 1)")
print("The 75th-percentile absence cut is pooled across both subjects; Math has more absences, so this may affect subject comparisons.")
print("This is a discussion list, not a diagnosis.")
display(screen)

# One definition list for SQL, Power BI, and Streamlit
metrics = pd.DataFrame([
    ["n_records", "Number of student-subject rows", "COUNT(*)"],
    ["avg_final_grade", "Average of G3", "AVG(G3)"],
    ["median_final_grade", "Median of G3", "MEDIAN(G3)"],
    ["lower_grade_share", "Share with G3 <= 10", "AVG(G3<=10)"],
    ["avg_absences", "Average absences", "AVG(absences)"],
    ["avg_grade_change", "Average of G3 - G1", "AVG(G3-G1)"],
    ["zero_final_share", "Share with G3 = 0", "AVG(G3=0)"],
], columns=["metric", "meaning", "formula"])
metrics.to_csv(OUT / "metric_dictionary.csv", index=False)
clean.to_csv(OUT / "students_clean.csv", index=False)
print("Updated cleaned file and metric dictionary in data/processed")
display(metrics)
""")

md("""## 10. Findings

Each finding has a result, a size, and a limit.

1. **Grades sit in the middle, with some zeros.** G1, G2, and G3 mostly fall around 10–15. There are 53 finals equal to 0; 33 of those records had G2 > 0 (`zero_after_nonzero_G2`). This is consistent with students not sitting the final or dropping out, rather than a measured final performance of zero, though the data cannot confirm why. Check zeros before using the mean alone.
2. **Portuguese records have a higher average final than Math.** Mean G3 is about 11.9 (Portuguese, n=649) vs 10.4 (Math, n=395). Plan support by subject. The tests are not the same exam.
3. **Past failures go with lower current grades.** Mean G3 is about 12.1 with 0 failures and about 8.4 with 1 failure. The correlation is about -0.38. This is a strong descriptive signal, not a promise that someone will fail again.
4. **More study time goes with a modestly higher mean G3.** From under 2 hours (mean about 10.6) to 5–10 hours (mean about 12.5). The spread inside each band is still large.
5. **Lower grade bands have higher average absences** than the high grade band (about 5.4 vs 3.1). Attendance and grades move together. That does not prove absences cause the grade.
6. **Higher parent education goes with a higher mean G3** (about 10.1 when max education is 0–1, about 12.4 when it is 4). Use this for resource planning, not to label families.
7. **School support = yes has a lower mean G3** (about 10.5 vs 11.5). The likely reading is that support was given to students who were already struggling.
8. **Grades barely move on average from G1 to G3** (mean change about +0.13). Early grades already show much of the final picture.

### Recommendations (not causes)
- Review students early using G1/G2, absences, and past failures.
- Look first at the support-screen group: low grade plus high absences or a past failure.
- Keep Math and Portuguese separate in plans and dashboards.
- Add a filter to exclude G3 = 0, because that changes the Math average more than the Portuguese average.
- Keep `zero_after_nonzero_G2` available in dashboards to distinguish zero finals following a nonzero second-period grade.
- Do not treat school support or paid classes as proof that support “lowers” grades.
- Publish group results only, and always show **n**.
""")

md("""## 11. Save check
""")

code("""print("Clean file:", (OUT / "students_clean.csv").exists(), "| rows", len(clean), "| columns", clean.shape[1])
print("Metric file:", (OUT / "metric_dictionary.csv").exists())
print("Done: Part A notes, cleaning, NumPy, Pandas, 14 charts, findings, and extra checks.")
""")

notebook = {
    "nbformat": 4,
    "nbformat_minor": 5,
    "metadata": {
        "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
        "language_info": {"name": "python", "pygments_lexer": "ipython3"},
    },
    "cells": cells,
}

out = Path(__file__).resolve().parent / "Project_Analysis.ipynb"
out.write_text(json.dumps(notebook, indent=1), encoding="utf-8")
print("Wrote", out, "with", len(cells), "cells")
