# Part A — Dataset Understanding and Problem Definition

**Project:** Student Performance & Academic Outcomes Analytics System  
**Course:** Data Visualization | Semester 5 | Group 3  
**Role:** Junior data analyst team supporting a school academic coordination office

---

## 1. Real-world context

A school academic coordination office needs **descriptive analytics** on student achievement. Records include demographic, family, school, lifestyle and academic attributes, plus period and final grades. The goal is to explore **which factors are associated with academic outcomes** and where **additional academic support may be worth considering**.

This project turns the UCI Student Performance dataset into a reproducible analytical solution (Python/Pandas, SQL, Power BI, Streamlit) and explains what the evidence means for the organization — **without claiming causation**.

---

## 2. Dataset source and files used

| Item | Detail |
|------|--------|
| Official name | Student Performance Dataset |
| Source | [UCI Machine Learning Repository — Student Performance](https://archive.ics.uci.edu/dataset/320/student+performance) |
| Original paper | P. Cortez and A. Silva, “Using Data Mining to Predict Secondary School Student Performance,” 2008 |
| Files used | `student-mat.csv` (Mathematics), `student-por.csv` (Portuguese language) |
| Separator | Semicolon (`;`) |
| Encoding | Standard CSV text; quoted string fields |
| Local path | `data/raw/` |
| Dataset note date | Documentation packaged with UCI download (attributes in `student.txt`) |
| Download / project setup date | 2026-11-30 |

### Files used in this project

| File | Subject | Rows (incl. header) | Student records |
|------|---------|---------------------|-----------------|
| `student-mat.csv` | Mathematics | 396 | **395** |
| `student-por.csv` | Portuguese | 650 | **649** |

Both files share the **same 33 attributes**. A note in the official documentation states that **382 students appear in both subject files**; they can be matched via identical demographic/family attributes (see `student-merge.R`). For combined analysis we will:

1. Keep a `subject` field (`Math` / `Portuguese`).
2. Treat each row as a **student–subject enrolment record** (not a unique person across subjects unless explicitly matched).
3. When comparing subjects or reporting unique students, state clearly whether counts are **records** or **matched individuals**.

---

## 3. Observation unit, geography and coverage

| Dimension | Description |
|-----------|-------------|
| **Observation unit** | One secondary-school student enrolment in a **specific course subject** (Math or Portuguese), with attributes measured for that course context (e.g. `paid` refers to paid classes in that subject). |
| **Geographic coverage** | Two public secondary schools in **Portugal**: Gabriel Pereira (`GP`) and Mousinho da Silveira (`MS`). |
| **Time coverage** | Cross-sectional / short multi-period grading within a course: **G1** (1st period), **G2** (2nd period), **G3** (final). Not a multi-year longitudinal panel. Exact academic year is not stored as a field in the CSV. |
| **Population** | Portuguese secondary-school students in these two schools for Math and/or Portuguese courses. Results should **not** be generalised to other countries, school systems or age groups without caution. |
| **Target outcome** | `G3` — final grade (0–20), with intermediate grades `G1` and `G2`. |

---

## 4. Problem definition (analytical scope)

**In scope**

- Descriptive distributions of grades and absences  
- Associations between study habits, past failures, family education, support flags, activities/free time and grades  
- Comparisons by school, sex, age band and subject (with sample-size awareness)  
- Period-to-period grade change (G1 → G2 → G3)  
- Support-oriented **recommendations framed as associations / screening discussion**, not diagnosis or prediction certainty  

**Out of scope**

- Causal claims (“X causes low grades”)  
- Certainty that any student will fail  
- Inventing geographic, temporal or demographic fields not present in the data  
- Using personal identifiers beyond the attribute set (none exist; privacy is protected by design)

---

## 5. Field classification

### 5.1 Identifier / key fields

There is **no explicit student ID**. For analysis we will create:

| Field (derived) | Role |
|-----------------|------|
| `record_id` | Surrogate key per row after load (e.g. `MAT_001`) |
| `subject` | Distinguishes Math vs Portuguese records |
| Matching attribute set (for optional person-level merge) | Attributes listed in `student-merge.R` / documentation note |

### 5.2 Numerical fields

| Field | Nature |
|-------|--------|
| `age` | Continuous-ish integer (15–22) |
| `Medu`, `Fedu` | Ordinal coded 0–4 (often analysed as numeric or ordered category) |
| `traveltime`, `studytime` | Ordinal bands coded 1–4 |
| `failures` | Count-like (0–3; 4 means ≥3 in documentation coding) |
| `famrel`, `freetime`, `goout`, `Dalc`, `Walc`, `health` | Likert-style ordinal 1–5 |
| `absences` | Count (0–93) |
| `G1`, `G2`, `G3` | Grades 0–20 |

### 5.3 Categorical fields

| Field | Type |
|-------|------|
| `school`, `sex`, `address`, `famsize`, `Pstatus` | Binary categorical |
| `Mjob`, `Fjob`, `reason`, `guardian` | Nominal multi-category |
| `schoolsup`, `famsup`, `paid`, `activities`, `nursery`, `higher`, `internet`, `romantic` | Binary yes/no |

### 5.4 Date / time fields

**None present.** Period structure is represented only by grade columns G1, G2, G3 — not calendar dates.

---

## 6. Data dictionary (all fields used)

Analytical roles: **Dimension** (slice/filter), **Measure** (aggregate), **Target** (outcome), **Derived** (created later), **Context** (descriptive only).

| # | Field | Data type | Meaning | Allowed / coded values | Analytical role |
|---|-------|-----------|---------|------------------------|-----------------|
| 1 | `school` | categorical (binary) | Student’s school | `GP` = Gabriel Pereira; `MS` = Mousinho da Silveira | Dimension |
| 2 | `sex` | categorical (binary) | Student’s sex | `F` = female; `M` = male | Dimension |
| 3 | `age` | numeric (integer) | Student’s age | 15–22 | Dimension / Measure |
| 4 | `address` | categorical (binary) | Home address type | `U` = urban; `R` = rural | Dimension |
| 5 | `famsize` | categorical (binary) | Family size | `LE3` ≤3; `GT3` >3 | Dimension |
| 6 | `Pstatus` | categorical (binary) | Parents’ cohabitation | `T` = together; `A` = apart | Dimension |
| 7 | `Medu` | ordinal numeric | Mother’s education | 0 none; 1 primary (4th); 2 5th–9th; 3 secondary; 4 higher | Dimension / Measure |
| 8 | `Fedu` | ordinal numeric | Father’s education | Same coding as `Medu` | Dimension / Measure |
| 9 | `Mjob` | categorical (nominal) | Mother’s job | `teacher`, `health`, `services`, `at_home`, `other` | Dimension |
| 10 | `Fjob` | categorical (nominal) | Father’s job | Same categories as `Mjob` | Dimension |
| 11 | `reason` | categorical (nominal) | Reason for choosing school | `home`, `reputation`, `course`, `other` | Dimension |
| 12 | `guardian` | categorical (nominal) | Student’s guardian | `mother`, `father`, `other` | Dimension |
| 13 | `traveltime` | ordinal numeric | Home-to-school travel time | 1 &lt;15 min; 2 15–30; 3 30–60; 4 &gt;1 hour | Dimension / Measure |
| 14 | `studytime` | ordinal numeric | Weekly study time | 1 &lt;2 h; 2 2–5 h; 3 5–10 h; 4 &gt;10 h | Dimension / Measure |
| 15 | `failures` | numeric (coded count) | Past class failures | `n` if 1≤n&lt;3, else coded as 4 for higher counts; 0 = none | Dimension / Measure |
| 16 | `schoolsup` | categorical (binary) | Extra educational support (school) | `yes` / `no` | Dimension |
| 17 | `famsup` | categorical (binary) | Family educational support | `yes` / `no` | Dimension |
| 18 | `paid` | categorical (binary) | Extra paid classes in **this subject** | `yes` / `no` | Dimension |
| 19 | `activities` | categorical (binary) | Extra-curricular activities | `yes` / `no` | Dimension |
| 20 | `nursery` | categorical (binary) | Attended nursery school | `yes` / `no` | Context / Dimension |
| 21 | `higher` | categorical (binary) | Wants higher education | `yes` / `no` | Dimension |
| 22 | `internet` | categorical (binary) | Internet access at home | `yes` / `no` | Dimension |
| 23 | `romantic` | categorical (binary) | In a romantic relationship | `yes` / `no` | Context / Dimension |
| 24 | `famrel` | ordinal numeric | Quality of family relationships | 1 very bad … 5 excellent | Dimension / Measure |
| 25 | `freetime` | ordinal numeric | Free time after school | 1 very low … 5 very high | Dimension / Measure |
| 26 | `goout` | ordinal numeric | Going out with friends | 1 very low … 5 very high | Dimension / Measure |
| 27 | `Dalc` | ordinal numeric | Workday alcohol consumption | 1 very low … 5 very high | Context / Dimension |
| 28 | `Walc` | ordinal numeric | Weekend alcohol consumption | 1 very low … 5 very high | Context / Dimension |
| 29 | `health` | ordinal numeric | Current health status | 1 very bad … 5 very good | Dimension / Measure |
| 30 | `absences` | numeric (count) | Number of school absences | 0–93 | Measure |
| 31 | `G1` | numeric | First-period grade | 0–20 | Measure / Target (interim) |
| 32 | `G2` | numeric | Second-period grade | 0–20 | Measure / Target (interim) |
| 33 | `G3` | numeric | Final grade | 0–20 | **Primary target / Measure** |

### Planned derived fields (later modules)

| Derived field | Meaning | Analytical role |
|---------------|---------|-----------------|
| `subject` | `Math` or `Portuguese` | Dimension |
| `source_row` | Original CSV line number (header is line 1) | Traceability |
| `record_id` | Stable subject-prefixed row ID assigned in raw-file order | Identifier |
| `grade_band` | Bands of `G3` (e.g. low / mid / high) | Dimension |
| `age_group` | Age bands for comparison | Dimension |
| `parent_edu_max` / `parent_edu_avg` | Combined parental education indicator | Dimension / Measure |
| `parent_edu_max_band` | Chart grouping that combines `parent_edu_max` 0 and 1; source values remain unchanged | Dimension |
| `grade_change_g1_g3` | `G3 - G1` | Measure |
| `grade_change_g2_g3` | `G3 - G2` | Measure |
| `zero_after_nonzero_G2` | `G3 = 0` and `G2 > 0` | Quality / interpretation flag |
| `lower_grade_flag` | Indicator for defined lower `G3` band (screening discussion only) | Dimension (optional extension) |

---

## 7. Project-specific analytical questions

These include all Section 5 required questions plus project framing. Each will be answered with Python/Pandas and SQL where appropriate.

1. **What are the distributions of first, second and final-period grades (`G1`, `G2`, `G3`)?**
2. **How do average final grades differ between the Mathematics and Portuguese subject datasets?**
3. **How is study time (`studytime`) associated with final grade (`G3`)?**
4. **How do past failures (`failures`) relate to current academic outcomes (`G3` and grade bands)?**
5. **How do absences vary across grade bands of `G3`?**
6. **How are family education indicators (`Medu`, `Fedu`) associated with student grades?**
7. **How do school support (`schoolsup`) and extra educational support / paid classes (`paid`, `famsup`) relate to outcomes?**
8. **How do extracurricular activities (`activities`) and free-time patterns (`freetime`, `goout`) compare across grade groups?**
9. **How do outcomes differ by school (`school`), sex (`sex`) or age group, while considering sample sizes?**
10. **Which combinations of descriptive indicators are common among students in the lower grade range?**
11. **How much do grades change between the first, second and final periods (`G1` → `G2` → `G3`)?**
12. **What support-oriented recommendations can be made without making causal claims?**

---

## 8. Data-quality and interpretation risks (≥5)

| # | Risk | How it may affect results |
|---|------|---------------------------|
| 1 | **No unique student ID; 382 students in both subjects** | Double-counting people if Math and Portuguese are stacked without a `subject` flag or person-level match. Inflates “student” counts and can bias combined averages. |
| 2 | **Ordinal codes look numeric** (`studytime`, `Medu`, `traveltime`, Likert scales) | Treating band codes as equal-interval continuous variables can overstate precision (e.g. mean studytime). Prefer group comparisons and clear labels for bands. |
| 3 | **`failures` coding is capped/special** | Documentation: values reflect counts with a special coding for higher failures. Means and correlations may understate severe failure history. |
| 4 | **Selection / school coverage bias** | Only two Portuguese schools. Patterns may reflect local policy, grading or demographics — not national or international norms. |
| 5 | **Association ≠ causation** | Support flags (`schoolsup`, `paid`) may be **assigned because** a student already struggles. Naïve comparisons can reverse-interpret “support linked to lower grades.” |
| 6 | **Self-reported lifestyle and family fields** | Alcohol, free time, health, relationships may have social-desirability or recall bias, weakening reliability of associations. |
| 7 | **Grade scale and zero finals** | Grades are 0–20; some students may have `G3 = 0` for institutional reasons (e.g. not sitting exam) rather than measured performance — can skew means and “lower band” shares if not inspected. Of 53 zero finals, 33 had `G2 > 0`; this is consistent with, but does not establish, a missed final or dropout. |
| 8 | **Imbalanced categories / small cells** | Subgroup splits (e.g. school × sex × low grade) may yield tiny samples; percentages become unstable and misleading without showing counts. |
| 9 | **Missing calendar time** | No date field; “trends” are period-grade progression within course, not multi-year time series. Mislabeling G1–G3 as calendar trends would overclaim. |
| 10 | **Privacy and sensitive attributes** | Even without names, combinations of attributes can be identifying in small schools. Reports should aggregate; avoid publishing row-level PII-like profiles. |

The support-screen absence cutoff is the pooled 75th percentile (6 absences) across Math and Portuguese. Math records have more absences, so a shared cutoff may affect the subjects differently; interpret each subject's screen rate with that limitation in mind.

### Mitigation principles (for later modules)

- Preserve raw files unchanged; document every cleaning rule.  
- Always report **record counts** vs **matched students** when combining subjects.  
- Label ordinal axes with band meanings.  
- Show sample sizes on every subgroup comparison.  
- Phrase findings as associations; recommendations as **areas for discussion / support review**, not predictions.

---

## 9. Consistency definitions (shared across Python, SQL, Power BI, Streamlit)

| Metric / term | Definition |
|---------------|------------|
| Student record | One row = one subject enrolment (Math or Portuguese) |
| Final grade | `G3` (0–20) |
| Average final grade | Mean of `G3` over the filtered record set |
| Median final grade | Median of `G3` |
| Lower-grade band | To be fixed in cleaning/EDA (e.g. `G3` ≤ 9 or ≤ 10); documented once and reused |
| Average absences | Mean of `absences` |
| Grade change (overall) | `G3 - G1` (primary); also track `G2 - G1` and `G3 - G2` |
| Subject comparison | Separate or faceted by `subject`; do not mix without stating unit |

---

## 10. Part A completion checklist

- [x] Official documentation reviewed (`student.txt` + UCI source)  
- [x] Real-world context, observation unit, geography/time coverage stated  
- [x] Files used explicitly named (Math + Portuguese)  
- [x] Data dictionary for every field (type, meaning, analytical role)  
- [x] Numerical / categorical / date-time / identifier fields identified  
- [x] ≥10 analytical questions (12 listed; includes Section 5 set)  
- [x] ≥5 data-quality / interpretation risks with impact explained  
- [x] Causation and privacy cautions recorded  

**Analytics bar:** Assignment tasks are the minimum. All modules also follow `docs/High_Level_Analytics_Practices.md` (profiling, effect sizes, sensitivity, metric dictionary, decision-oriented insights).

**Next module:** Part B — Python, NumPy and Pandas: Data Preparation and EDA (`notebooks/Project_Analysis.ipynb`).
