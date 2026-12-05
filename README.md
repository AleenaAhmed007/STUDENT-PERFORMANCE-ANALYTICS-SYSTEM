# Student Performance & Academic Outcomes Analytics System

## Project details

**Course:** Data Visualization · **Semester:** 5th · **Group:** 3  
**Difficulty:** Intermediate–Advanced

A school academic coordination office needs descriptive analytics on student achievement. This project turns the UCI Student Performance dataset into an end-to-end solution: clean and explore the data, load it into a relational database, answer academic performance questions, and build interactive Power BI and Streamlit interfaces.

Findings must be framed as **associations**, not causes. Do not claim a student is certain to fail, and protect student privacy.

**Official dataset source:** https://archive.ics.uci.edu/dataset/320/student+performance

---

## Data details

| Item | Detail |
|------|--------|
| Dataset | Student Performance (UCI Machine Learning Repository) |
| Citation | P. Cortez and A. Silva, FUBUTEC 2008 |
| Files used | `student-mat.csv` (Mathematics, 395 records), `student-por.csv` (Portuguese, 649 records) |
| Delimiter | Semicolon (`;`) |
| Observation unit | One student–**subject** enrolment (Math or Portuguese row) |
| Geography | Two public secondary schools in Portugal: GP (Gabriel Pereira), MS (Mousinho da Silveira) |
| Time structure | Period grades G1 → G2 → G3 (no calendar date field) |
| Target | Final grade `G3` (0–20 scale) |
| Note | ~382 students appear in both subject files; stacked rows are records, not unique people unless matched |

**Main attribute groups:** school/demographics, family size and parental education/jobs, travel and study time, past failures, school/family/paid support, activities and lifestyle scales, absences, and period/final grades (G1, G2, G3).

Raw files live in `data/raw/` (unchanged). Cleaned outputs (Part A: subjects kept separate): `data/processed/students_math_clean.csv` and `data/processed/students_portuguese_clean.csv`.

---

## What to build (deliverables)

| Part | Deliverable | Contents |
|------|-------------|----------|
| **A** | Dataset understanding | `docs/Part_A_Dataset_Understanding_and_Problem_Definition.md` — context, data dictionary, field types, analytical questions, risks |
| **B** | Python notebook | NumPy/Pandas cleaning & EDA, reusable functions, ≥10 visuals, ≥5 evidence-based findings; export cleaned CSV |
| **C** | SQL work | Schema (PK/FK), load cleaned data, verification vs Pandas, ≥5 analytical queries, ≥2 subqueries, ≥3 JOINs |
| **D** | Power BI report | ≥3 pages, ≥5 KPI cards, ≥8 visuals, ≥3 slicers, ≥4 DAX measures, insight notes |
| **E** | Streamlit app | Home, data preview/quality, ≥4 KPIs, ≥3 filters, ≥5 charts, findings/limitations, CSV download; `app.py`, `requirements.txt`, README |
| **Report** | Final PDF | Scenario, methods, cleaning rules, analysis, findings, limitations, recommendations |
| **Presentation** | Slides + demo | Live demonstration and viva prep |

**Required analytical questions (minimum):** grade distributions (G1/G2/G3); Math vs Portuguese finals; study time vs G3; failures vs outcomes; absences by grade band; family education vs grades; support flags vs outcomes; activities/free time by grade group; school/sex/age comparisons (with sample sizes); common patterns in lower grades; period grade change; non-causal support recommendations.

---

## File structure

```
STUDENT-PERFORMANCE-ANALYTICS-SYSTEM/
├── data/
│   ├── raw/                 # Original UCI files + source citation
│   └── processed/           # students_math_clean.csv, students_portuguese_clean.csv, metric_dictionary.csv
├── notebooks/
│   └── Project_Analysis.ipynb   # Part B (Python / NumPy / Pandas)
├── docs/
│   └── Part_A_Dataset_Understanding_and_Problem_Definition.md
├── sql/
│   └── Analytics_Queries.sql
├── powerbi/
│   └── Project_Dashboard.pbix
├── streamlit_app/
│   ├── app.py
│   ├── requirements.txt
│   └── README.md
├── report/
│   └── Final_Project_Report.pdf
├── presentation/
│   └── Final_Presentation.pptx
└── README.md
```
