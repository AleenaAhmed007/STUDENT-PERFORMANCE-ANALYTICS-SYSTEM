# Part A – Dataset Understanding and Problem Definition

**Project:** Student Performance & Academic Outcomes Analytics System (Group 03, Data Visualization, 5th semester)

**Dataset:** Student Performance (UCI Machine Learning Repository, dataset 320) – https://archive.ics.uci.edu/dataset/320/student+performance

**Files used:** student-mat.csv (Mathematics, 395 rows), student-por.csv (Portuguese language, 649 rows), student.txt (attribute dictionary), student-merge.R (reference matching script). Delimiter `;`. Project copy date: 2026-11-30. Raw files stay unchanged; cleaned outputs go to data/processed/.

**Citation:** P. Cortez and A. Silva. Using Data Mining to Predict Secondary School Student Performance. In A. Brito and J. Teixeira (Eds.), Proceedings of 5th FUture BUsiness TEChnology Conference (FUBUTEC 2008), pp. 5–12, Porto, Portugal, April 2008, EUROSIS.

## 1. Real-World Context

**Introduction:**

The Student Performance dataset was collected to study the factors affecting students' academic performance in secondary education in Portugal. It considers demographic, social, emotional, and school-related factors such as mother's education, family income, alcohol consumption, previous class failures, and school absences. Students are evaluated using a 20-point grading scale, where 0 represents the lowest grade and 20 represents the highest grade. Academic performance is assessed over three evaluation periods, with G3 representing the final grade.

**Observation Unit:**

The observation unit is an individual secondary school student *within one subject file*. Each record represents one student in that subject and contains information about their demographic background, social conditions, school activities, and academic performance. When Math and Portuguese are both used, results are reported as **records**, not unique people, because some students appear in both files.

**Time Coverage:**

The data was collected during the 2005–2006 academic year.

**Geographic Coverage:**

The study covers two public secondary schools located in the Alentejo region of Portugal.

**Data Collection:**

Data was collected from two sources: school reports and student questionnaires. School reports provided academic grades and attendance information, while questionnaires collected demographic, social, emotional, and school-related information. The final dataset contains 395 Mathematics observations and 649 Portuguese Language observations.

**Business use:**

The academic coordination office wants a descriptive view of which factors are associated with grades and where extra support may be worth discussing. No prediction of failure and no causal claims.

## 2. Data Dictionary (all 33 fields)

Role key: **Outcome** = grade measures we analyze; **Context** = demographic, family or school descriptors; **Behavior** = habits and lifestyle; **Support** = educational support indicators. All fields are present in both files, with no missing values in either.

| # | Field | Type | Meaning | Values / range | Role |
| --- | --- | --- | --- | --- | --- |
| 1 | school | Categorical (binary) | Student's school | GP, MS | Context |
| 2 | sex | Categorical (binary) | Student's sex | F, M | Context |
| 3 | age | Numerical (discrete) | Age in years | 15–22 | Context |
| 4 | address | Categorical (binary) | Home address type | U urban, R rural | Context |
| 5 | famsize | Categorical (binary) | Family size | LE3 (≤3), GT3 (>3) | Context |
| 6 | Pstatus | Categorical (binary) | Parents' cohabitation | T together, A apart | Context |
| 7 | Medu | Ordinal (0–4) | Mother's education | 0 none, 1 primary, 2 5th–9th grade, 3 secondary, 4 higher | Context |
| 8 | Fedu | Ordinal (0–4) | Father's education | same scale as Medu | Context |
| 9 | Mjob | Categorical (nominal) | Mother's job | teacher, health, services, at_home, other | Context |
| 10 | Fjob | Categorical (nominal) | Father's job | same categories as Mjob | Context |
| 11 | reason | Categorical (nominal) | Reason for choosing the school | home, reputation, course, other | Context |
| 12 | guardian | Categorical (nominal) | Student's guardian | mother, father, other | Context |
| 13 | traveltime | Ordinal (1–4) | Home-to-school travel time | 1 <15 min, 2 15–30, 3 30–60, 4 >1 h | Context |
| 14 | studytime | Ordinal (1–4) | Weekly study time | 1 <2 h, 2 2–5 h, 3 5–10 h, 4 >10 h | Behavior |
| 15 | failures | Numerical (count) | Past class failures | observed 0–3 (UCI coding can cap higher counts) | Behavior / history |
| 16 | schoolsup | Categorical (binary) | Extra educational support from school | yes, no | Support |
| 17 | famsup | Categorical (binary) | Family educational support | yes, no | Support |
| 18 | paid | Categorical (binary) | Extra paid classes in the subject | yes, no | Support |
| 19 | activities | Categorical (binary) | Extra-curricular activities | yes, no | Behavior |
| 20 | nursery | Categorical (binary) | Attended nursery school | yes, no | Context |
| 21 | higher | Categorical (binary) | Wants higher education | yes, no | Behavior / aspiration |
| 22 | internet | Categorical (binary) | Internet access at home | yes, no | Context |
| 23 | romantic | Categorical (binary) | In a romantic relationship | yes, no | Behavior |
| 24 | famrel | Ordinal (1–5) | Quality of family relationships | 1 very bad – 5 excellent | Context |
| 25 | freetime | Ordinal (1–5) | Free time after school | 1 very low – 5 very high | Behavior |
| 26 | goout | Ordinal (1–5) | Going out with friends | 1 very low – 5 very high | Behavior |
| 27 | Dalc | Ordinal (1–5) | Workday alcohol consumption | 1 very low – 5 very high | Behavior |
| 28 | Walc | Ordinal (1–5) | Weekend alcohol consumption | 1 very low – 5 very high | Behavior |
| 29 | health | Ordinal (1–5) | Current health status (self-reported) | 1 very bad – 5 very good | Context |
| 30 | absences | Numerical (count) | Number of school absences | Math 0–75, Portuguese 0–32 | Behavior |
| 31 | G1 | Numerical (discrete) | First-period grade | 0–20 | Outcome |
| 32 | G2 | Numerical (discrete) | Second-period grade | 0–20 | Outcome |
| 33 | G3 | Numerical (discrete) | Final grade | 0–20 | Outcome (primary) |

## 3. Field Type Classification

- **Numerical:** age, failures, absences, G1, G2, G3 (all discrete counts or scores).
- **Ordinal:** Medu, Fedu, traveltime, studytime, famrel, freetime, goout, Dalc, Walc, health.
- **Categorical, binary:** school, sex, address, famsize, Pstatus, schoolsup, famsup, paid, activities, nursery, higher, internet, romantic.
- **Categorical, nominal:** Mjob, Fjob, reason, guardian.
- **Date/time fields:** none. The dataset has no dates, so no time-series trend is possible.
- **Identifier fields:** none. There is no student ID, which matters for matching the two files. This also helps privacy, since no names or IDs are stored.

## 4. Analytical Questions

### 4.1 Required Analytical Questions

| # | Analytical Question | Fields | Planned Method |
| --- | --- | --- | --- |
| Q1 | What are the distributions of first, second and final-period grades? | G1, G2, G3 | Histograms, `describe()`, NumPy statistics |
| Q2 | How do average final grades differ between the two subject datasets, if both are used? | G3, subject | Group mean, box plot; descriptive comparison only |
| Q3 | How is study time associated with final grade? | studytime, G3 | `groupby()` mean/median, box plot with counts |
| Q4 | How do past failures relate to current academic outcomes? | failures, G3 | `groupby()`, bar chart with counts |
| Q5 | How do absences vary across grade bands? | absences, grade_band | `groupby()`, box plot, SQL `AVG()` per band |
| Q6 | How are family education indicators associated with student grades? | Medu, Fedu, G3 | `pivot_table()`, heatmap |
| Q7 | How do school support and extra educational support relate to outcomes? | schoolsup, famsup, paid, G3 | `groupby()`, grouped bar charts with counts |
| Q8 | How do extracurricular activities and free-time patterns compare across grade groups? | activities, freetime, grade_band | `crosstab()`, stacked bar chart |
| Q9 | How do outcomes differ by school, sex or age group, while considering sample sizes? | school, sex, age_group, G3 | `groupby()` with counts; flag small groups |
| Q10 | Which combinations of descriptive indicators are common among students in the lower grade range? | grade_band, failures, absences, studytime, higher, other relevant fields | Filter lower-grade group, `value_counts()` on combinations, compare with overall proportions |
| Q11 | How much do grades change between the first, second and final periods? | G1, G2, G3 | Difference fields, line/slope chart, histogram of grade changes |
| Q12 | What support-oriented recommendations can be made without making causal claims? | All relevant findings | Written interpretation based on Q1–Q11 evidence, using association-based wording |

### 4.2 Analytical Questions (Self-Designed)

| # | Analytical Question | Fields | Planned Method |
| --- | --- | --- | --- |
| Q13 | Do students who have internet access at home achieve higher final grades? | internet, G3 | `groupby()` mean, bar chart with counts |
| Q14 | Is there a relationship between going out with friends and study time? | goout, studytime | `crosstab()`, heatmap |
| Q15 | Do students with more free time have different absence patterns? | freetime, absences | `groupby()` mean/median, box plot |
| Q16 | Does travelling a longer distance to school relate to more absences? | traveltime, absences | `groupby()` mean, bar chart |
| Q17 | Do students who receive extra paid classes have different final grades? | paid, G3 | `groupby()` mean/median, box plot with counts |
| Q18 | Is family relationship quality associated with students' final grades? | famrel, G3 | `groupby()` mean, bar chart |
| Q19 | Do students with romantic relationships have different study-time patterns? | romantic, studytime | `crosstab()`, stacked bar chart |
| Q20 | Which age group has the highest average number of absences? | age_group, absences | `groupby()` mean, bar chart |
| Q21 | Are students who want to pursue higher education more likely to spend additional time studying? | higher, studytime | `crosstab()`, grouped bar chart |
| Q22 | Which factors show the strongest association with final grades? | G3 and numerical/ordinal fields | Correlation matrix, heatmap |
| Q23 | How does weekend alcohol consumption compare with workday alcohol consumption? | Dalc, Walc | Descriptive statistics, grouped bar chart |
| Q24 | Which parental occupation groups have the highest average student grades? | Mjob, Fjob, G3 | `groupby()` mean, comparison bar chart |
| Q25 | Do students who participate in extracurricular activities have different absence levels? | activities, absences | `groupby()` mean/median, box plot |

## 5. Data-Quality and Interpretation Risks

| #   | Risk                                                                                                                                        | How it may affect our results                                                                                        |
| --- | ------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------- |
| 1   | **No unique student ID**                                                                                                                    | Combining Math and Portuguese files may double-count students or create incorrect matches.                           |
| 2   | **Ordinal variables coded as numbers** (`studytime`, `Medu`, `Fedu`, `traveltime`, `famrel`, `freetime`, `goout`, `Dalc`, `Walc`, `health`) | Treating category codes as continuous values may produce misleading averages and correlations.                       |
| 3   | **Special coding of failures** (`failures`)                                                                                                 | Higher failure codes use special coding, so treating them as exact counts may misrepresent academic history.         |
| 4   | **Limited school coverage** (`school`: GP, MS)                                                                                              | Data from only two Portuguese schools may not represent other schools or countries.                                  |
| 5   | **Association does not mean causation** (`schoolsup`, `famsup`, `paid`)                                                                     | Support may be provided to students already struggling, so lower grades do not mean support causes poor performance. |
| 6   | **Self-reported information** (`studytime`, `Dalc`, `Walc`, `health`, `famrel`, `goout`)                                                    | Questionnaire responses may contain recall errors or reporting bias.                                                 |
| 7   | **Zero final grades** (`G3 = 0`)                                                                                                            | Zero grades may have different explanations and can affect averages and lower-grade percentages.                     |
| 8   | **Small sample groups** (`school`)                                                                                                          | Small categories may produce unstable averages and misleading percentages.                                           |
| 9   | **No calendar dates** (`G1`, `G2`, `G3`)                                                                                                    | These fields show academic-period progression, not long-term yearly trends.                                          |
| 10  | **Privacy concerns** (demographic, family and lifestyle fields)                                                                             | Combining personal attributes may make students recognizable, so we will present aggregated results.                 |

**Overall:** We will consider these limitations during data cleaning and analysis and avoid unsupported assumptions or causal claims.

### Decisions

1. **Subject files:** Keep Math and Portuguese as two separate analyses (no person-level merge). Compare them descriptively. Because some students appear in both files, results are reported as **records**, not unique students.
2. **Grade-band thresholds** (used everywhere):
   | Band | G3 range |
    | --- | --- |
    | Excellent / Very Good | 16–20 |
    | Good | 14–15 |
    | Satisfactory | 12–13 |
    | Sufficient (Pass) | 10–11 |
    | Fail | 0–9 |
3. **G3 = 0 rows:** Included in the main analysis with a flag, plus a comparison that excludes them (sensitivity check).
