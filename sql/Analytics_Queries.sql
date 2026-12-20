/* ============================================================================
   Student Performance & Academic Outcomes Analytics System  -  Group 3
   Part C : SQL Database and Analytical Queries           (SQLite)
   ----------------------------------------------------------------------------
   FILE LAYOUT
     PART 1  Schema (tables, PK/FK, CHECKs, lookup data, view, indexes)
     PART 2  Loading instructions
     PART 3  Verification queries  (V01-V05)  - SQL vs Pandas vs reconciliation
     PART 4  Analytical queries    (Q01-Q24)  - answer the project questions
     PART 5  Non-causal recommendation notes (Q12), tied to the query evidence

   DATA USED
     data/processed/students_math_clean.csv        (Math,       395 records)
     data/processed/students_portuguese_clean.csv  (Portuguese, 649 records)
     Source: UCI Student Performance dataset (ID 320), Cortez & Silva (2008)

   DESIGN DECISIONS (same as Part A / Part B)
     * Math and Portuguese are kept SEPARATE: one table, a subject_id column.
       No person-level matching (the dataset has no reliable student ID).
     * One row = one student-subject RECORD (record_id MAT_0001 / POR_0001).
     * Grade bands, lower-grade rule (G3 <= 9) and the support-screen rule are
       the same definitions used in Python / Power BI / Streamlit.
     * Every comparison shows n.  Groups with n < 30 are flagged as unstable.
     * All results are ASSOCIATIONS, not causes.

   HOW TO RUN  (from the project root, PowerShell)
       python sql/load_db.py         -> builds sql/student_performance.db and
                                        runs the verification
       python sql/run_queries.py     -> runs every query, saves CSVs in
                                        sql/query_results/
   ============================================================================ */


/* ============================================================================
   PART 1 : SCHEMA
   ============================================================================ */
-- @@SCHEMA_START
PRAGMA foreign_keys = ON;

DROP VIEW  IF EXISTS v_records_full;
DROP TABLE IF EXISTS records;
DROP TABLE IF EXISTS studytime_levels;
DROP TABLE IF EXISTS education_levels;
DROP TABLE IF EXISTS grade_bands;
DROP TABLE IF EXISTS schools;
DROP TABLE IF EXISTS subjects;

-- ---------- lookup tables (documented codes only, nothing invented) ---------
CREATE TABLE subjects (
    subject_id    INTEGER PRIMARY KEY,
    subject_name  TEXT NOT NULL UNIQUE,
    source_file   TEXT NOT NULL
);
INSERT INTO subjects VALUES
    (1, 'Math',       'student-mat.csv'),
    (2, 'Portuguese', 'student-por.csv');

CREATE TABLE schools (
    school_code  TEXT PRIMARY KEY,
    school_name  TEXT NOT NULL UNIQUE
);
INSERT INTO schools VALUES
    ('GP', 'Gabriel Pereira'),
    ('MS', 'Mousinho da Silveira');

CREATE TABLE grade_bands (
    grade_band  TEXT    PRIMARY KEY,
    min_g3      INTEGER NOT NULL,
    max_g3      INTEGER NOT NULL,
    band_order  INTEGER NOT NULL UNIQUE,
    CHECK (min_g3 <= max_g3)
);
INSERT INTO grade_bands VALUES
    ('Fail (0-9)',           0,  9, 1),
    ('Sufficient (10-11)',  10, 11, 2),
    ('Satisfactory (12-13)',12, 13, 3),
    ('Good (14-15)',        14, 15, 4),
    ('Excellent (16-20)',   16, 20, 5);

CREATE TABLE education_levels (          -- Medu / Fedu coding (UCI documentation)
    level_code   INTEGER PRIMARY KEY,
    description  TEXT NOT NULL
);
INSERT INTO education_levels VALUES
    (0, 'None'),
    (1, 'Primary education (4th grade)'),
    (2, '5th to 9th grade'),
    (3, 'Secondary education'),
    (4, 'Higher education');

CREATE TABLE studytime_levels (          -- studytime coding (UCI documentation)
    studytime        INTEGER PRIMARY KEY,
    studytime_label  TEXT NOT NULL UNIQUE,
    description      TEXT NOT NULL
);
INSERT INTO studytime_levels VALUES
    (1, '<2h',   'Less than 2 hours per week'),
    (2, '2-5h',  '2 to 5 hours per week'),
    (3, '5-10h', '5 to 10 hours per week'),
    (4, '>10h',  'More than 10 hours per week');

-- ---------- main fact table : one row = one student-subject record ----------
CREATE TABLE records (
    record_id        TEXT    PRIMARY KEY,                       -- MAT_0001 / POR_0001
    subject_id       INTEGER NOT NULL REFERENCES subjects(subject_id),
    school_code      TEXT    NOT NULL REFERENCES schools(school_code),
    source_row       INTEGER NOT NULL,                          -- row no. in the raw file
    -- demographics / family context
    sex              TEXT    NOT NULL CHECK (sex IN ('F','M')),
    age              INTEGER NOT NULL CHECK (age BETWEEN 15 AND 22),
    age_group        TEXT    NOT NULL,                          -- 15-16 / 17-18 / 19+
    address          TEXT    NOT NULL CHECK (address IN ('U','R')),
    famsize          TEXT    NOT NULL CHECK (famsize IN ('LE3','GT3')),
    Pstatus          TEXT    NOT NULL CHECK (Pstatus IN ('T','A')),
    Medu             INTEGER NOT NULL REFERENCES education_levels(level_code),
    Fedu             INTEGER NOT NULL REFERENCES education_levels(level_code),
    parent_edu_max   INTEGER NOT NULL REFERENCES education_levels(level_code),
    Mjob             TEXT    NOT NULL,
    Fjob             TEXT    NOT NULL,
    reason           TEXT    NOT NULL,
    guardian         TEXT    NOT NULL,
    traveltime       INTEGER NOT NULL CHECK (traveltime BETWEEN 1 AND 4),
    -- behaviour / support
    studytime        INTEGER NOT NULL REFERENCES studytime_levels(studytime),
    failures         INTEGER NOT NULL CHECK (failures BETWEEN 0 AND 3),
    schoolsup        TEXT    NOT NULL CHECK (schoolsup  IN ('yes','no')),
    famsup           TEXT    NOT NULL CHECK (famsup     IN ('yes','no')),
    paid             TEXT    NOT NULL CHECK (paid       IN ('yes','no')),
    activities       TEXT    NOT NULL CHECK (activities IN ('yes','no')),
    nursery          TEXT    NOT NULL CHECK (nursery    IN ('yes','no')),
    higher           TEXT    NOT NULL CHECK (higher     IN ('yes','no')),
    internet         TEXT    NOT NULL CHECK (internet   IN ('yes','no')),
    romantic         TEXT    NOT NULL CHECK (romantic   IN ('yes','no')),
    famrel           INTEGER NOT NULL CHECK (famrel   BETWEEN 1 AND 5),
    freetime         INTEGER NOT NULL CHECK (freetime BETWEEN 1 AND 5),
    goout            INTEGER NOT NULL CHECK (goout    BETWEEN 1 AND 5),
    Dalc             INTEGER NOT NULL CHECK (Dalc     BETWEEN 1 AND 5),
    Walc             INTEGER NOT NULL CHECK (Walc     BETWEEN 1 AND 5),
    health           INTEGER NOT NULL CHECK (health   BETWEEN 1 AND 5),
    absences         INTEGER NOT NULL CHECK (absences >= 0),
    -- grades (0-20 scale)
    G1               INTEGER NOT NULL CHECK (G1 BETWEEN 0 AND 20),
    G2               INTEGER NOT NULL CHECK (G2 BETWEEN 0 AND 20),
    G3               INTEGER NOT NULL CHECK (G3 BETWEEN 0 AND 20),
    -- derived fields created in Part B (stored as 0/1 flags)
    grade_band       TEXT    NOT NULL REFERENCES grade_bands(grade_band),
    grade_change     INTEGER NOT NULL,                          -- G3 - G1
    lower_grade      INTEGER NOT NULL CHECK (lower_grade IN (0,1)),   -- G3 <= 9
    zero_final       INTEGER NOT NULL CHECK (zero_final  IN (0,1)),   -- G3 = 0
    zero_after_nonzero_G2 INTEGER NOT NULL CHECK (zero_after_nonzero_G2 IN (0,1)),
    support_screen   INTEGER NOT NULL CHECK (support_screen IN (0,1)),
    -- integrity rules: derived columns must agree with the base columns
    CHECK (grade_change    = G3 - G1),
    CHECK (lower_grade     = (G3 <= 9)),
    CHECK (zero_final      = (G3 = 0)),
    CHECK (zero_after_nonzero_G2 = (G3 = 0 AND G2 > 0)),
    CHECK (parent_edu_max  = MAX(Medu, Fedu))
);

CREATE INDEX idx_records_subject   ON records(subject_id);
CREATE INDEX idx_records_school    ON records(school_code);
CREATE INDEX idx_records_band      ON records(grade_band);
CREATE INDEX idx_records_studytime ON records(studytime);
CREATE INDEX idx_records_failures  ON records(failures);

-- ---------- convenience view : records joined with every lookup -------------
CREATE VIEW v_records_full AS
SELECT  r.*,
        s.subject_name,
        sc.school_name,
        gb.band_order,
        st.studytime_label,
        el.description AS parent_edu_max_desc
FROM    records r
JOIN    subjects          s  ON s.subject_id    = r.subject_id
JOIN    schools           sc ON sc.school_code  = r.school_code
JOIN    grade_bands       gb ON gb.grade_band   = r.grade_band
JOIN    studytime_levels  st ON st.studytime    = r.studytime
JOIN    education_levels  el ON el.level_code   = r.parent_edu_max;
-- @@SCHEMA_END


/* ============================================================================
   PART 2 : LOADING INSTRUCTIONS
   ----------------------------------------------------------------------------
   1. Keep the raw files untouched (data/raw/).  Only the cleaned CSVs from
      Part B are loaded.
   2. Run   python sql/load_db.py   from the project root.  The script:
        a) creates sql/student_performance.db and executes PART 1 above;
        b) reads both cleaned CSVs and adds subject_id (Math=1, Portuguese=2);
        c) checks that school_name and studytime_label in the CSV agree with
           the lookup tables, then drops those two text columns (they are
           looked up through the foreign keys instead - no duplicated text);
        d) converts True/False flags to 1/0, renames school -> school_code;
        e) inserts all rows into `records` (foreign keys ON, CHECKs active);
        f) runs PART 3 and compares SQL results with Pandas and with
           data/processed/reconciliation_checks.csv, then writes
           sql/verification_report.csv.
   3. Run   python sql/run_queries.py   to execute PART 4 and save each result
      as a CSV in sql/query_results/ (used for the report tables).
   ============================================================================ */


/* ============================================================================
   PART 3 : VERIFICATION QUERIES  (SQL result must equal Pandas result)
   ============================================================================ */

-- @@QUERY V01 | Core metrics per subject (compare: reconciliation_checks.csv)
SELECT  s.subject_name                                   AS subject,
        COUNT(*)                                         AS n_records,
        ROUND(AVG(r.G3), 4)                              AS avg_final_grade,
        ROUND(AVG(r.G3 <= 9), 4)                         AS fail_band_share,
        ROUND(AVG(r.absences), 4)                        AS avg_absences,
        ROUND(AVG(r.G3 - r.G1), 4)                       AS avg_grade_change,
        SUM(r.G3 = 0)                                    AS zero_final_n,
        SUM(r.G3 = 0 AND r.G2 > 0)                       AS zero_after_nonzero_G2_n,
        SUM(r.support_screen)                            AS support_screen_n
FROM    records r
JOIN    subjects s ON s.subject_id = r.subject_id
GROUP BY s.subject_id, s.subject_name
ORDER BY s.subject_id;

-- @@QUERY V02 | Median final grade per subject (SQLite has no MEDIAN function)
WITH ranked AS (
    SELECT  subject_id, G3,
            ROW_NUMBER() OVER (PARTITION BY subject_id ORDER BY G3) AS rn,
            COUNT(*)     OVER (PARTITION BY subject_id)             AS n
    FROM    records
)
SELECT  s.subject_name AS subject,
        AVG(ranked.G3) AS median_final_grade
FROM    ranked
JOIN    subjects s ON s.subject_id = ranked.subject_id
WHERE   ranked.rn IN ((ranked.n + 1) / 2, (ranked.n + 2) / 2)
GROUP BY s.subject_id, s.subject_name
ORDER BY s.subject_id;

-- @@QUERY V03 | Records per grade band per subject
SELECT  s.subject_name AS subject,
        gb.grade_band  AS grade_band,
        COUNT(*)       AS n_records
FROM    records r
JOIN    subjects    s  ON s.subject_id  = r.subject_id
JOIN    grade_bands gb ON gb.grade_band = r.grade_band
GROUP BY s.subject_id, s.subject_name, gb.band_order, gb.grade_band
ORDER BY s.subject_id, gb.band_order;

-- @@QUERY V04 | Support-screen rule recomputed in SQL (subquery/CTE) vs stored flag
-- Rule (metric_dictionary.csv): G3 <= 9 AND (absences >= subject 75th percentile
-- OR failures >= 1).  75th percentile uses linear interpolation, exactly like
-- pandas .quantile(0.75):  value = v[lo] + frac * (v[lo+1] - v[lo]),  pos = 0.75*(n-1)
WITH ranked AS (
    SELECT  subject_id, absences,
            ROW_NUMBER() OVER (PARTITION BY subject_id ORDER BY absences) AS rn,
            COUNT(*)     OVER (PARTITION BY subject_id)                   AS n
    FROM    records
),
pos AS (
    SELECT  subject_id, n,
            0.75 * (n - 1)                   AS p,
            CAST(0.75 * (n - 1) AS INTEGER)  AS lo
    FROM    ranked
    GROUP BY subject_id, n
),
p75 AS (
    SELECT  pos.subject_id,
            a.absences + (pos.p - pos.lo) * (b.absences - a.absences) AS p75_absences
    FROM    pos
    JOIN    ranked a ON a.subject_id = pos.subject_id AND a.rn = pos.lo + 1
    JOIN    ranked b ON b.subject_id = pos.subject_id AND b.rn = MIN(pos.lo + 2, pos.n)
),
flagged AS (
    SELECT  r.subject_id, r.support_screen,
            CASE WHEN r.G3 <= 9 AND (r.absences >= p75.p75_absences OR r.failures >= 1)
                 THEN 1 ELSE 0 END AS screen_recomputed
    FROM    records r
    JOIN    p75 ON p75.subject_id = r.subject_id
)
SELECT  s.subject_name                              AS subject,
        MAX(p75.p75_absences)                       AS p75_absences,
        SUM(f.screen_recomputed)                    AS screen_recomputed_n,
        SUM(f.support_screen)                       AS screen_stored_n,
        SUM(f.screen_recomputed <> f.support_screen) AS disagreeing_rows
FROM    flagged f
JOIN    subjects s ON s.subject_id = f.subject_id
JOIN    p75        ON p75.subject_id = f.subject_id
GROUP BY s.subject_id, s.subject_name
ORDER BY s.subject_id;

-- @@QUERY V05 | Integrity checks (every issue_count must be 0)
SELECT 'records without a valid subject' AS check_name, COUNT(*) AS issue_count
FROM   records r LEFT JOIN subjects s ON s.subject_id = r.subject_id
WHERE  s.subject_id IS NULL
UNION ALL
SELECT 'records without a valid school', COUNT(*)
FROM   records r LEFT JOIN schools sc ON sc.school_code = r.school_code
WHERE  sc.school_code IS NULL
UNION ALL
SELECT 'records without a valid grade band', COUNT(*)
FROM   records r LEFT JOIN grade_bands gb ON gb.grade_band = r.grade_band
WHERE  gb.grade_band IS NULL
UNION ALL
SELECT 'grade_band disagrees with G3 range', COUNT(*)
FROM   records r JOIN grade_bands gb ON gb.grade_band = r.grade_band
WHERE  r.G3 NOT BETWEEN gb.min_g3 AND gb.max_g3
UNION ALL
SELECT 'record_id prefix disagrees with subject', COUNT(*)
FROM   records
WHERE  (subject_id = 1 AND record_id NOT LIKE 'MAT\_%' ESCAPE '\')
    OR (subject_id = 2 AND record_id NOT LIKE 'POR\_%' ESCAPE '\')
UNION ALL
SELECT 'age_group disagrees with age', COUNT(*)
FROM   records
WHERE  (age <= 16               AND age_group <> '15-16')
    OR (age BETWEEN 17 AND 18   AND age_group <> '17-18')
    OR (age >= 19               AND age_group <> '19+');


/* ============================================================================
   PART 4 : ANALYTICAL QUERIES
   Every query states the project question it answers (numbering = Part A).
   Reminder: these are descriptive ASSOCIATIONS, not causal effects.
   ============================================================================ */

-- @@QUERY Q01 | Q2 - Average final grade: Math vs Portuguese  (JOIN, GROUP BY)
SELECT  s.subject_name                  AS subject,
        COUNT(*)                        AS n_records,
        ROUND(AVG(r.G3), 2)             AS mean_g3,
        MIN(r.G3)                       AS min_g3,
        MAX(r.G3)                       AS max_g3,
        ROUND(AVG(r.absences), 2)       AS mean_absences
FROM    records r
JOIN    subjects s ON s.subject_id = r.subject_id
GROUP BY s.subject_id, s.subject_name
ORDER BY s.subject_id;

-- @@QUERY Q02 | Q1/Q11 - Mean G1, G2, G3 and grade change per subject
SELECT  s.subject_name                  AS subject,
        COUNT(*)                        AS n_records,
        ROUND(AVG(r.G1), 2)             AS mean_g1,
        ROUND(AVG(r.G2), 2)             AS mean_g2,
        ROUND(AVG(r.G3), 2)             AS mean_g3,
        ROUND(AVG(r.G2 - r.G1), 2)      AS mean_change_g1_to_g2,
        ROUND(AVG(r.G3 - r.G2), 2)      AS mean_change_g2_to_g3,
        ROUND(AVG(r.grade_change), 2)   AS mean_change_g1_to_g3,
        SUM(r.grade_change < 0)         AS n_dropped,
        SUM(r.grade_change = 0)         AS n_unchanged,
        SUM(r.grade_change > 0)         AS n_improved
FROM    records r
JOIN    subjects s ON s.subject_id = r.subject_id
GROUP BY s.subject_id, s.subject_name
ORDER BY s.subject_id;

-- @@QUERY Q03 | Q1/Q5 - Grade-band distribution with share of records (window function)
SELECT  s.subject_name                                                     AS subject,
        gb.grade_band                                                      AS grade_band,
        COUNT(*)                                                           AS n_records,
        ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (PARTITION BY s.subject_id), 1) AS share_pct
FROM    records r
JOIN    subjects    s  ON s.subject_id  = r.subject_id
JOIN    grade_bands gb ON gb.grade_band = r.grade_band
GROUP BY s.subject_id, s.subject_name, gb.band_order, gb.grade_band
ORDER BY s.subject_id, gb.band_order;

-- @@QUERY Q04 | Q3 - Study time vs final grade, with sample-size flag  (JOIN, GROUP BY)
SELECT  s.subject_name                                   AS subject,
        st.studytime_label                               AS weekly_study_time,
        COUNT(*)                                         AS n_records,
        ROUND(AVG(r.G3), 2)                              AS mean_g3,
        ROUND(100.0 * AVG(r.lower_grade), 1)             AS lower_grade_pct,
        CASE WHEN COUNT(*) < 30 THEN 'small group (n<30)' ELSE 'ok' END AS sample_flag
FROM    records r
JOIN    subjects         s  ON s.subject_id = r.subject_id
JOIN    studytime_levels st ON st.studytime = r.studytime
GROUP BY s.subject_id, s.subject_name, st.studytime, st.studytime_label
ORDER BY s.subject_id, st.studytime;

-- @@QUERY Q05 | Q4 - Past failures (0,1,2,3) vs final grade and lower-grade share
SELECT  s.subject_name                                   AS subject,
        r.failures                                       AS past_failures,
        COUNT(*)                                         AS n_records,
        ROUND(AVG(r.G3), 2)                              AS mean_g3,
        ROUND(100.0 * AVG(r.lower_grade), 1)             AS lower_grade_pct,
        CASE WHEN COUNT(*) < 30 THEN 'small group (n<30)' ELSE 'ok' END AS sample_flag
FROM    records r
JOIN    subjects s ON s.subject_id = r.subject_id
GROUP BY s.subject_id, s.subject_name, r.failures
ORDER BY s.subject_id, r.failures;

-- @@QUERY Q06 | Q4 - No failures vs one-or-more failures (HAVING keeps groups with n >= 30)
SELECT  s.subject_name                                        AS subject,
        CASE WHEN r.failures = 0 THEN 'no past failures'
             ELSE 'one or more past failures' END             AS failure_group,
        COUNT(*)                                              AS n_records,
        ROUND(AVG(r.G3), 2)                                   AS mean_g3,
        ROUND(100.0 * AVG(r.lower_grade), 1)                  AS lower_grade_pct
FROM    records r
JOIN    subjects s ON s.subject_id = r.subject_id
GROUP BY s.subject_id, s.subject_name, (r.failures = 0)
HAVING  COUNT(*) >= 30
ORDER BY s.subject_id, (r.failures = 0) DESC;

-- @@QUERY Q07 | Q5 - Absences by final-grade band (JOIN, AVG/MIN/MAX)
SELECT  s.subject_name                  AS subject,
        gb.grade_band                   AS grade_band,
        COUNT(*)                        AS n_records,
        ROUND(AVG(r.absences), 2)       AS mean_absences,
        MIN(r.absences)                 AS min_absences,
        MAX(r.absences)                 AS max_absences,
        CASE WHEN COUNT(*) < 30 THEN 'small group (n<30)' ELSE 'ok' END AS sample_flag
FROM    records r
JOIN    subjects    s  ON s.subject_id  = r.subject_id
JOIN    grade_bands gb ON gb.grade_band = r.grade_band
GROUP BY s.subject_id, s.subject_name, gb.band_order, gb.grade_band
ORDER BY s.subject_id, gb.band_order;

-- @@QUERY Q08 | Q6 - Highest parental education level vs final grade  (JOIN lookup)
SELECT  s.subject_name                  AS subject,
        el.level_code                   AS parent_edu_max,
        el.description                  AS education_level,
        COUNT(*)                        AS n_records,
        ROUND(AVG(r.G3), 2)             AS mean_g3,
        CASE WHEN COUNT(*) < 30 THEN 'small group (n<30)' ELSE 'ok' END AS sample_flag
FROM    records r
JOIN    subjects         s  ON s.subject_id  = r.subject_id
JOIN    education_levels el ON el.level_code = r.parent_edu_max
GROUP BY s.subject_id, s.subject_name, el.level_code, el.description
ORDER BY s.subject_id, el.level_code;

-- @@QUERY Q09 | Q7 - Support indicators (school / family / paid classes) vs final grade
-- Association only: students may receive support BECAUSE they already struggle.
SELECT  subject_name AS subject, 'schoolsup (school support)' AS indicator,
        schoolsup AS answer, COUNT(*) AS n_records, ROUND(AVG(G3), 2) AS mean_g3,
        ROUND(100.0 * AVG(lower_grade), 1) AS lower_grade_pct,
        CASE WHEN COUNT(*) < 30 THEN 'small group (n<30)' ELSE 'ok' END AS sample_flag
FROM    v_records_full GROUP BY subject_name, schoolsup
UNION ALL
SELECT  subject_name, 'famsup (family support)',
        famsup, COUNT(*), ROUND(AVG(G3), 2), ROUND(100.0 * AVG(lower_grade), 1),
        CASE WHEN COUNT(*) < 30 THEN 'small group (n<30)' ELSE 'ok' END
FROM    v_records_full GROUP BY subject_name, famsup
UNION ALL
SELECT  subject_name, 'paid (paid extra classes)',
        paid, COUNT(*), ROUND(AVG(G3), 2), ROUND(100.0 * AVG(lower_grade), 1),
        CASE WHEN COUNT(*) < 30 THEN 'small group (n<30)' ELSE 'ok' END
FROM    v_records_full GROUP BY subject_name, paid
ORDER BY 1 DESC, 2, 3;

-- @@QUERY Q10 | Q8 - Activities and free time across grade bands
SELECT  s.subject_name                                              AS subject,
        gb.grade_band                                               AS grade_band,
        COUNT(*)                                                    AS n_records,
        ROUND(100.0 * AVG(r.activities = 'yes'), 1)                 AS activities_yes_pct,
        ROUND(AVG(r.freetime), 2)                                   AS mean_freetime_1to5,
        ROUND(AVG(r.goout), 2)                                      AS mean_goout_1to5,
        CASE WHEN COUNT(*) < 30 THEN 'small group (n<30)' ELSE 'ok' END AS sample_flag
FROM    records r
JOIN    subjects    s  ON s.subject_id  = r.subject_id
JOIN    grade_bands gb ON gb.grade_band = r.grade_band
GROUP BY s.subject_id, s.subject_name, gb.band_order, gb.grade_band
ORDER BY s.subject_id, gb.band_order;

-- @@QUERY Q11 | Q9 - School, sex and age-group comparison, with n and small-group flag
SELECT  subject, dimension, grp, n_records, mean_g3,
        CASE WHEN n_records < 30 THEN 'small group (n<30)' ELSE 'ok' END AS sample_flag
FROM (
    SELECT  s.subject_name AS subject, 'school' AS dimension, sc.school_name AS grp,
            COUNT(*) AS n_records, ROUND(AVG(r.G3), 2) AS mean_g3
    FROM    records r
    JOIN    subjects s  ON s.subject_id   = r.subject_id
    JOIN    schools  sc ON sc.school_code = r.school_code
    GROUP BY s.subject_id, s.subject_name, sc.school_name
    UNION ALL
    SELECT  s.subject_name, 'sex', r.sex, COUNT(*), ROUND(AVG(r.G3), 2)
    FROM    records r JOIN subjects s ON s.subject_id = r.subject_id
    GROUP BY s.subject_id, s.subject_name, r.sex
    UNION ALL
    SELECT  s.subject_name, 'age_group', r.age_group, COUNT(*), ROUND(AVG(r.G3), 2)
    FROM    records r JOIN subjects s ON s.subject_id = r.subject_id
    GROUP BY s.subject_id, s.subject_name, r.age_group
)
ORDER BY subject DESC, dimension, grp;

-- @@QUERY Q12 | Q10 - Common indicator combinations among lower-grade records (G3 <= 9)
-- Scalar SUBQUERY gives the number of lower-grade records of the same subject.
SELECT  s.subject_name                                             AS subject,
        CASE WHEN r.failures >= 1 THEN 'past failure' ELSE 'no failure' END   AS failures_ind,
        CASE WHEN r.studytime = 1 THEN 'study <2h'    ELSE 'study >=2h' END   AS study_ind,
        CASE WHEN r.schoolsup = 'yes' THEN 'school support' ELSE 'no school support' END AS support_ind,
        CASE WHEN r.goout >= 4 THEN 'goes out often'  ELSE 'goes out less' END AS goout_ind,
        COUNT(*)                                                   AS n_records,
        ROUND(100.0 * COUNT(*) /
              (SELECT COUNT(*) FROM records x
               WHERE x.subject_id = r.subject_id AND x.lower_grade = 1), 1) AS pct_of_lower_grade_records,
        CASE WHEN COUNT(*) < 30 THEN 'small group (n<30)' ELSE 'ok' END AS sample_flag
FROM    records r
JOIN    subjects s ON s.subject_id = r.subject_id
WHERE   r.lower_grade = 1
GROUP BY s.subject_id, s.subject_name, failures_ind, study_ind, support_ind, goout_ind
HAVING  COUNT(*) >= 5
ORDER BY s.subject_id, n_records DESC;

-- @@QUERY Q13 | Sensitivity - Effect of zero final grades on the mean (CASE inside AVG)
SELECT  s.subject_name                                        AS subject,
        COUNT(*)                                              AS n_records,
        SUM(r.G3 = 0)                                         AS zero_final_n,
        ROUND(100.0 * AVG(r.G3 = 0), 1)                       AS zero_final_pct,
        ROUND(AVG(r.G3), 2)                                   AS mean_g3_all,
        ROUND(AVG(CASE WHEN r.G3 > 0 THEN r.G3 END), 2)       AS mean_g3_excluding_zero
FROM    records r
JOIN    subjects s ON s.subject_id = r.subject_id
GROUP BY s.subject_id, s.subject_name
ORDER BY s.subject_id;

-- @@QUERY Q14 | SUBQUERY 1 - Records below their own subject's average G3, by school
SELECT  s.subject_name                  AS subject,
        sc.school_name                  AS school,
        COUNT(*)                        AS n_school,
        SUM(r.G3 < (SELECT AVG(r2.G3)
                    FROM   records r2
                    WHERE  r2.subject_id = r.subject_id)) AS n_below_subject_average,
        ROUND(100.0 * AVG(r.G3 < (SELECT AVG(r2.G3)
                                  FROM   records r2
                                  WHERE  r2.subject_id = r.subject_id)), 1) AS below_avg_pct,
        CASE WHEN COUNT(*) < 30 THEN 'small group (n<30)' ELSE 'ok' END AS sample_flag
FROM    records r
JOIN    subjects s  ON s.subject_id   = r.subject_id
JOIN    schools  sc ON sc.school_code = r.school_code
GROUP BY s.subject_id, s.subject_name, sc.school_name
ORDER BY s.subject_id, sc.school_name;

-- @@QUERY Q15 | SUBQUERY 2 - Age groups whose mean G3 is below the subject mean (HAVING + subquery)
SELECT  s.subject_name                  AS subject,
        r.age_group                     AS age_group,
        COUNT(*)                        AS n_records,
        ROUND(AVG(r.G3), 2)             AS group_mean_g3,
        ROUND((SELECT AVG(r2.G3) FROM records r2
               WHERE r2.subject_id = r.subject_id), 2) AS subject_mean_g3,
        CASE WHEN COUNT(*) < 30 THEN 'small group (n<30)' ELSE 'ok' END AS sample_flag
FROM    records r
JOIN    subjects s ON s.subject_id = r.subject_id
GROUP BY s.subject_id, s.subject_name, r.age_group
HAVING  AVG(r.G3) < (SELECT AVG(r2.G3) FROM records r2
                     WHERE r2.subject_id = r.subject_id)
ORDER BY s.subject_id, r.age_group;

-- @@QUERY Q16 | Fairness review - Support-screen share by school and sex (n shown, descriptive only)
-- Screening = indicator for DISCUSSION only; not a prediction or diagnosis.
SELECT  s.subject_name                                      AS subject,
        sc.school_name                                      AS school,
        r.sex                                               AS sex,
        COUNT(*)                                            AS n_records,
        SUM(r.support_screen)                               AS screened_n,
        ROUND(100.0 * AVG(r.support_screen), 1)             AS screened_pct,
        CASE WHEN COUNT(*) < 30 THEN 'small group (n<30)' ELSE 'ok' END AS sample_flag
FROM    records r
JOIN    subjects s  ON s.subject_id   = r.subject_id
JOIN    schools  sc ON sc.school_code = r.school_code
GROUP BY s.subject_id, s.subject_name, sc.school_name, r.sex
ORDER BY s.subject_id, sc.school_name, r.sex;

-- @@QUERY Q17 | SUBQUERY 3 (NOT IN) - Lower-grade records that the screen does NOT flag
-- Shows a limitation of the screening rule: some G3 <= 9 records have no past failure
-- and absences below the subject's 75th percentile, so they are not on the list.
SELECT  s.subject_name                                      AS subject,
        COUNT(*)                                            AS lower_grade_not_screened_n,
        ROUND(AVG(r.G3), 2)                                 AS mean_g3,
        SUM(r.G3 = 0)                                       AS of_which_zero_final
FROM    records r
JOIN    subjects s ON s.subject_id = r.subject_id
WHERE   r.lower_grade = 1
  AND   r.record_id NOT IN (SELECT record_id FROM records WHERE support_screen = 1)
GROUP BY s.subject_id, s.subject_name
ORDER BY s.subject_id;

-- @@QUERY Q18 | Q1 - G1, G2 and G3 distribution summaries (mean, median, min, max, zeros)
-- Median uses the same even/odd midpoint rule as V02, because SQLite has no MEDIAN.
WITH long AS (
    SELECT subject_id, 'G1' AS period, 1 AS period_order, G1 AS grade FROM records
    UNION ALL
    SELECT subject_id, 'G2', 2, G2 FROM records
    UNION ALL
    SELECT subject_id, 'G3', 3, G3 FROM records
),
ranked AS (
    SELECT  subject_id, period, period_order, grade,
            ROW_NUMBER() OVER (PARTITION BY subject_id, period ORDER BY grade) AS rn,
            COUNT(*)     OVER (PARTITION BY subject_id, period)                 AS n
    FROM    long
),
med AS (
    SELECT  subject_id, period, period_order, AVG(grade) AS median_grade
    FROM    ranked
    WHERE   rn IN ((n + 1) / 2, (n + 2) / 2)
    GROUP BY subject_id, period, period_order
)
SELECT  s.subject_name                 AS subject,
        l.period                       AS period,
        COUNT(*)                       AS n_records,
        ROUND(AVG(l.grade), 2)         AS mean_grade,
        ROUND(m.median_grade, 2)       AS median_grade,
        MIN(l.grade)                   AS min_grade,
        MAX(l.grade)                   AS max_grade,
        SUM(l.grade = 0)               AS zero_n,
        ROUND(100.0 * AVG(l.grade = 0), 1) AS zero_pct
FROM    long l
JOIN    subjects s ON s.subject_id = l.subject_id
JOIN    med      m ON m.subject_id = l.subject_id AND m.period = l.period
GROUP BY s.subject_id, s.subject_name, l.period_order, l.period, m.median_grade
ORDER BY s.subject_id, l.period_order;

-- @@QUERY Q19 | Q1 - Score frequencies for G1, G2 and G3 (observed grades 0-20)
WITH long AS (
    SELECT subject_id, 'G1' AS period, 1 AS period_order, G1 AS grade FROM records
    UNION ALL
    SELECT subject_id, 'G2', 2, G2 FROM records
    UNION ALL
    SELECT subject_id, 'G3', 3, G3 FROM records
),
tot AS (
    SELECT subject_id, period, COUNT(*) AS n_period
    FROM   long
    GROUP BY subject_id, period
)
SELECT  s.subject_name                                           AS subject,
        l.period                                                 AS period,
        l.grade                                                  AS grade,
        COUNT(*)                                                 AS n_records,
        ROUND(100.0 * COUNT(*) / t.n_period, 1)                  AS share_pct
FROM    long l
JOIN    subjects s ON s.subject_id = l.subject_id
JOIN    tot      t ON t.subject_id = l.subject_id AND t.period = l.period
GROUP BY s.subject_id, s.subject_name, l.period_order, l.period, l.grade, t.n_period
ORDER BY s.subject_id, l.period_order, l.grade;

-- @@QUERY Q20 | Q6 - Mother's education (Medu) vs final grade
SELECT  s.subject_name                  AS subject,
        el.level_code                   AS Medu,
        el.description                  AS education_level,
        COUNT(*)                        AS n_records,
        ROUND(AVG(r.G3), 2)             AS mean_g3,
        CASE WHEN COUNT(*) < 30 THEN 'small group (n<30)' ELSE 'ok' END AS sample_flag
FROM    records r
JOIN    subjects         s  ON s.subject_id  = r.subject_id
JOIN    education_levels el ON el.level_code = r.Medu
GROUP BY s.subject_id, s.subject_name, el.level_code, el.description
ORDER BY s.subject_id, el.level_code;

-- @@QUERY Q21 | Q6 - Father's education (Fedu) vs final grade
SELECT  s.subject_name                  AS subject,
        el.level_code                   AS Fedu,
        el.description                  AS education_level,
        COUNT(*)                        AS n_records,
        ROUND(AVG(r.G3), 2)             AS mean_g3,
        CASE WHEN COUNT(*) < 30 THEN 'small group (n<30)' ELSE 'ok' END AS sample_flag
FROM    records r
JOIN    subjects         s  ON s.subject_id  = r.subject_id
JOIN    education_levels el ON el.level_code = r.Fedu
GROUP BY s.subject_id, s.subject_name, el.level_code, el.description
ORDER BY s.subject_id, el.level_code;

-- @@QUERY Q22 | Q6 - Mean G3 by Medu and Fedu together (long form of the Part B heatmap)
-- Level-0 cells are tiny; they are shown with n and flagged, never used as a targeting rule.
SELECT  s.subject_name                  AS subject,
        r.Medu                          AS Medu,
        r.Fedu                          AS Fedu,
        COUNT(*)                        AS n_records,
        ROUND(AVG(r.G3), 2)             AS mean_g3,
        CASE WHEN COUNT(*) < 30 THEN 'small group (n<30)' ELSE 'ok' END AS sample_flag
FROM    records r
JOIN    subjects s ON s.subject_id = r.subject_id
GROUP BY s.subject_id, s.subject_name, r.Medu, r.Fedu
ORDER BY s.subject_id, r.Medu, r.Fedu;

-- @@QUERY Q23 | Q11 - Period-to-period grade change: G1 to G2, G2 to G3, and G1 to G3
SELECT  s.subject_name                  AS subject,
        COUNT(*)                        AS n_records,
        ROUND(AVG(r.G1), 2)             AS mean_g1,
        ROUND(AVG(r.G2), 2)             AS mean_g2,
        ROUND(AVG(r.G3), 2)             AS mean_g3,
        ROUND(AVG(r.G2 - r.G1), 2)      AS mean_change_g1_to_g2,
        SUM(r.G2 < r.G1)                AS n_dropped_g1_to_g2,
        SUM(r.G2 = r.G1)                AS n_unchanged_g1_to_g2,
        SUM(r.G2 > r.G1)                AS n_improved_g1_to_g2,
        ROUND(AVG(r.G3 - r.G2), 2)      AS mean_change_g2_to_g3,
        SUM(r.G3 < r.G2)                AS n_dropped_g2_to_g3,
        SUM(r.G3 = r.G2)                AS n_unchanged_g2_to_g3,
        SUM(r.G3 > r.G2)                AS n_improved_g2_to_g3,
        ROUND(AVG(r.G3 - r.G1), 2)      AS mean_change_g1_to_g3,
        SUM(r.G3 < r.G1)                AS n_dropped_g1_to_g3,
        SUM(r.G3 = r.G1)                AS n_unchanged_g1_to_g3,
        SUM(r.G3 > r.G1)                AS n_improved_g1_to_g3
FROM    records r
JOIN    subjects s ON s.subject_id = r.subject_id
GROUP BY s.subject_id, s.subject_name
ORDER BY s.subject_id;

-- @@QUERY Q24 | Q12 - Evidence table for non-causal support discussion
-- Each row is an association for discussion. None of these numbers is a cause or a diagnosis.
-- value_label and share_label state what value and share_pct mean on that row.
SELECT  '1 past failures' AS discussion_topic,
        s.subject_name    AS subject,
        CASE WHEN r.failures = 0 THEN 'no past failures'
             ELSE 'one or more past failures' END AS grp,
        COUNT(*)          AS n_records,
        ROUND(AVG(r.G3), 2) AS value,
        'mean G3'         AS value_label,
        ROUND(100.0 * AVG(r.lower_grade), 1) AS share_pct,
        'lower-grade share' AS share_label,
        'Open a conversation; do not label the student.' AS discussion_note
FROM    records r
JOIN    subjects s ON s.subject_id = r.subject_id
GROUP BY s.subject_id, s.subject_name, (r.failures = 0)
UNION ALL
SELECT  '2 period progression',
        s.subject_name,
        'G1 to G3',
        COUNT(*),
        ROUND(AVG(r.grade_change), 2),
        'mean G3-G1',
        ROUND(100.0 * AVG(r.G3 < r.G1), 1),
        'share with G3 < G1',
        'Review after G1 and G2, not only at the final grade.'
FROM    records r
JOIN    subjects s ON s.subject_id = r.subject_id
GROUP BY s.subject_id, s.subject_name
UNION ALL
SELECT  '3 zero finals',
        s.subject_name,
        'G3 = 0',
        COUNT(*),
        ROUND(AVG(CASE WHEN r.G3 > 0 THEN r.G3 END), 2),
        'mean G3 excluding zeros',
        ROUND(100.0 * AVG(r.G3 = 0), 1),
        'zero-final share',
        'Ask why the final is zero before any conclusion.'
FROM    records r
JOIN    subjects s ON s.subject_id = r.subject_id
GROUP BY s.subject_id, s.subject_name
UNION ALL
SELECT  '4 study time 5-10h vs <2h',
        s.subject_name,
        st.studytime_label,
        COUNT(*),
        ROUND(AVG(r.G3), 2),
        'mean G3',
        ROUND(100.0 * AVG(r.lower_grade), 1),
        'lower-grade share',
        'Self-reported hours. Discuss study routine, not hours alone.'
FROM    records r
JOIN    subjects         s  ON s.subject_id = r.subject_id
JOIN    studytime_levels st ON st.studytime = r.studytime
WHERE   r.studytime IN (1, 3)
GROUP BY s.subject_id, s.subject_name, st.studytime, st.studytime_label
UNION ALL
SELECT  '5 support screen',
        s.subject_name,
        'support_screen = 1',
        COUNT(*),
        ROUND(AVG(CASE WHEN r.support_screen = 1 THEN r.G3 END), 2),
        'mean G3 among screened records',
        ROUND(100.0 * AVG(r.support_screen), 1),
        'screened share',
        'Discussion list only. Not a prediction or diagnosis.'
FROM    records r
JOIN    subjects s ON s.subject_id = r.subject_id
GROUP BY s.subject_id, s.subject_name
UNION ALL
SELECT  '6 school support',
        s.subject_name,
        'schoolsup = ' || r.schoolsup,
        COUNT(*),
        ROUND(AVG(r.G3), 2),
        'mean G3',
        ROUND(100.0 * AVG(r.lower_grade), 1),
        'lower-grade share',
        'Support may go to students who already struggle. Do not read as an effect of support.'
FROM    records r
JOIN    subjects s ON s.subject_id = r.subject_id
GROUP BY s.subject_id, s.subject_name, r.schoolsup
ORDER BY 1, 2, 3;
-- @@END_QUERIES


/* ============================================================================
   PART 5 : NON-CAUSAL RECOMMENDATION NOTES  (Section 5, Q12)
   ----------------------------------------------------------------------------
   Stakeholder: school academic coordination office.
   Decision: where an early-review conversation may be worth opening.
   Unit: student-subject RECORD. Math and Portuguese stay separate.
   These notes use Q04-Q07, Q09, Q13, Q16, Q17, Q23 and Q24.
   Re-run those queries after any data change; do not copy stale numbers.

   1. Past failures are the strongest descriptive gap in Q05/Q06/Q24.
      Use them to open a conversation. Never treat a failure code as a label.
   2. G1 and G2 already track G3 closely (Q02/Q23). Review records after each
      period, not only when G3 is known.
   3. Zero finals are common enough to move the mean (Q13/Q18/Q24), especially
      in Math. Ask the school why G3 is 0 before drawing a conclusion.
   4. Mean G3 is higher at 5-10h study time than at <2h (Q04/Q24). Hours are
      self-reported. Discuss routine; the >10h Math group is small (n<30).
   5. Absences are higher in the fail band on average (Q07), but the pattern is
      uneven and skewed. Treat absences as a secondary signal behind failures.
   6. support_screen (Q16/Q24) is a discussion list: fail band AND (absences at
      or above the subject 75th percentile OR failures >= 1). It is not a
      prediction. Q17 shows lower-grade records the rule does not flag.
   7. schoolsup / famsup / paid gaps (Q09/Q24) can run in either direction.
      Students may receive support because they already struggle. Do not read
      those gaps as proof that support helps or hurts.
   8. Parent education, school, sex and age (Q08, Q11, Q20-Q22) are context.
      Show n, flag n<30, and do not target groups or family background.
   9. Publish aggregates only. Match reconciliation_checks.csv before trusting
      any later dashboard number.
   ============================================================================ */
