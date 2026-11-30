# Student Performance & Academic Outcomes Analytics

**Course:** Data Visualization (5th Semester) · **Group 3** · Assignment 03

End-to-end descriptive analytics on the [UCI Student Performance](https://archive.ics.uci.edu/dataset/320/student+performance) dataset (Math + Portuguese secondary-school records from two schools in Portugal). The project turns raw student attributes and period grades into a reproducible pipeline: cleaning & EDA, SQL analytics, Power BI dashboards, and a Streamlit exploration app — with findings framed as **associations**, not causal claims.

## Short repo description (GitHub About)

```
Group 3 DV project: UCI student performance analytics — Python/Pandas EDA, SQL, Power BI, and Streamlit.
```

## What this repo contains

| Path | Purpose | Owner (DV split) |
|------|---------|------------------|
| `data/raw/` | Original UCI CSVs + source citation | Shared |
| `data/processed/` | Cleaned analysis table + metric dictionary | Aleena |
| `notebooks/Project_Analysis.ipynb` | Part A–B: understanding, cleaning, NumPy/Pandas EDA | Aleena |
| `sql/` | Schema, load scripts, analytical queries | Seerat |
| `powerbi/` | Interactive Power BI report (`.pbix`) | Amna |
| `streamlit_app/` | Interactive Streamlit app | Zartashia |
| `docs/` | Supporting write-ups / standards | Shared |
| `report/` · `presentation/` | Final report & slides | Everyone |

## Dataset

- **Source:** Cortez & Silva (2008), UCI Student Performance  
- **Files:** `student-mat.csv` (395), `student-por.csv` (649)  
- **Grain:** one row = one student–**subject** enrolment (not necessarily a unique person across subjects)  
- **Target:** final grade `G3` (0–20), with interim `G1` / `G2`

## Analytical focus

Distributions of period grades; subject, study time, failures, absences, parental education, support flags, and school/sex/age comparisons; period-to-period grade change; support-oriented recommendations **without** predicting failure or claiming causation.

## Current status

- [x] Part A — context, data dictionary, questions, risks  
- [x] Part B — Python / NumPy / Pandas notebook + cleaned CSV  
- [ ] Part C — SQL database & queries  
- [ ] Part D — Power BI dashboard & DAX  
- [ ] Part E — Streamlit app  
- [ ] Report, slides, demo / viva  

## Quick start (Part B)

```bash
# from repo root
py -3 -m pip install pandas numpy matplotlib seaborn jupyter
# open and Run All:
# notebooks/Project_Analysis.ipynb
```

Processed output: `data/processed/students_clean.csv` (shared input for SQL, Power BI, and Streamlit).

## Team

| Member | DV work |
|--------|---------|
| Aleena | Part A + Python/NumPy/Pandas + cleaned CSV |
| Seerat | SQL schema, load, analytical queries |
| Amna | Power BI dashboard & DAX |
| Zartashia | Streamlit app, requirements, README |
| All | Final report, slides, viva prep |

## Important cautions

- Do not invent values or geographic/time fields not in the data.  
- Distinguish **association** from **causation** (especially around support flags).  
- Protect privacy: report aggregates; avoid row-level student profiles in public materials.
