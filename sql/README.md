# Part C - SQL Database (SQLite)

## Files
| File | Purpose |
|---|---|
| `Analytics_Queries.sql` | Main deliverable: schema, loading instructions, verification queries V01-V05, analytical queries Q01-Q24, Q12 recommendation notes |
| `load_db.py` | Builds `student_performance.db`, loads both cleaned CSVs, verifies SQL = Pandas = reconciliation_checks.csv |
| `run_queries.py` | Runs all queries, saves each result to `query_results/*.csv` |
| `sqlfile.py` | Helper used by both scripts |
| `student_performance.db` | Generated database (submit this too) |
| `verification_report.csv` | Generated proof table (SQL vs Pandas vs reconciliation) |

## Run (PowerShell, project root)
```powershell
python sql/load_db.py
python sql/run_queries.py
```
Requires only Python + pandas. SQLite is built into Python.

## ERD
```mermaid
erDiagram
    subjects ||--o{ records : "subject_id"
    schools ||--o{ records : "school_code"
    grade_bands ||--o{ records : "grade_band"
    education_levels ||--o{ records : "Medu / Fedu / parent_edu_max"
    studytime_levels ||--o{ records : "studytime"
    records {
        TEXT record_id PK
        INT subject_id FK
        TEXT school_code FK
        TEXT grade_band FK
        INT studytime FK
        INT Medu FK
        INT Fedu FK
        INT parent_edu_max FK
        INT G1_G2_G3
        INT absences
        INT failures
    }
```

## Design notes
- Math and Portuguese stay separate (subject_id); no person-level matching.
- `school_name` and `studytime_label` are not stored in `records`; they come from lookup tables via foreign keys.
- CHECK constraints make derived columns (grade_change, lower_grade, zero_final, parent_edu_max) agree with their base columns.
- Median and 75th percentile are written in plain SQL (window functions), because SQLite has no MEDIAN/PERCENTILE.
- Q18-Q19 cover G1/G2/G3 distributions; Q20-Q22 cover Medu and Fedu separately and together; Q23 covers G1→G2, G2→G3 and G1→G3 change.
- PART 5 of the `.sql` file holds Q12 recommendation notes. They are discussion points from associations, not causal claims.
