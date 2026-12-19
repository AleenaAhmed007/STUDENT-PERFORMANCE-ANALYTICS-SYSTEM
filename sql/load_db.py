"""
Part C - build the SQLite database and verify it against Pandas.

Run from the project root:
    python sql/load_db.py

What it does
  1. Creates sql/student_performance.db and runs the schema in Analytics_Queries.sql
  2. Loads data/processed/students_math_clean.csv and students_portuguese_clean.csv
  3. Verifies: SQL results  ==  Pandas results  ==  data/processed/reconciliation_checks.csv
  4. Writes sql/verification_report.csv
Exit code is 1 if anything does not match.
"""
import sqlite3
import sys
from pathlib import Path

import pandas as pd

import sqlfile

ROOT = Path(__file__).resolve().parent.parent
PROCESSED = ROOT / "data" / "processed"
DB_PATH = ROOT / "sql" / "student_performance.db"
REPORT_PATH = ROOT / "sql" / "verification_report.csv"

FILES = {                                   # subject label in CSV -> (file, subject_id)
    "Math": ("students_math_clean.csv", 1),
    "Portuguese": ("students_portuguese_clean.csv", 2),
}
FLAG_COLS = ["lower_grade", "zero_final", "zero_after_nonzero_G2", "support_screen"]
TOLERANCE = 1e-4


def fail(msg):
    print(f"\nERROR: {msg}")
    sys.exit(1)


# ----------------------------------------------------------------------------
def read_clean_csvs():
    frames = []
    for subject, (fname, sid) in FILES.items():
        path = PROCESSED / fname
        if not path.exists():
            fail(f"missing file: {path}")
        df = pd.read_csv(path)
        if set(df["subject"].unique()) != {subject}:
            fail(f"{fname}: 'subject' column should contain only '{subject}'")
        df["subject_id"] = sid
        frames.append(df)
        print(f"  read {fname:<34} {len(df):>5} rows")
    df = pd.concat(frames, ignore_index=True)
    if df["record_id"].duplicated().any():
        fail("record_id is not unique across the two files")
    return df


def prepare_for_sql(df, conn):
    """Check CSV text columns against the lookup tables, then shape the frame for `records`."""
    schools = dict(conn.execute("SELECT school_code, school_name FROM schools"))
    bad = df[df["school"].map(schools) != df["school_name"]]
    if len(bad):
        fail(f"{len(bad)} rows where school / school_name disagree with the schools lookup")

    study = dict(conn.execute("SELECT studytime, studytime_label FROM studytime_levels"))
    bad = df[df["studytime"].map(study) != df["studytime_label"]]
    if len(bad):
        labels = sorted(df["studytime_label"].unique())
        fail(f"{len(bad)} rows where studytime_label disagrees with studytime_levels. "
             f"Labels in CSV: {labels} - edit studytime_levels in Analytics_Queries.sql to match.")

    out = df.copy()
    for col in FLAG_COLS:
        out[col] = out[col].astype(str).str.lower().map({"true": 1, "false": 0})
        if out[col].isna().any():
            fail(f"column {col} has values other than True/False")
        out[col] = out[col].astype(int)

    out = out.rename(columns={"school": "school_code"})
    return out.drop(columns=["school_name", "studytime_label", "subject"])


# ----------------------------------------------------------------------------
def run_block(conn, qid):
    _, sql = sqlfile.queries()[qid]
    return pd.read_sql_query(sql, conn)


def pandas_metrics(df):
    """Independent calculation straight from the CSV data (no SQL)."""
    rows = {}
    for subject, g in df.groupby("subject"):
        m = {
            "n_records": len(g),
            "avg_final_grade": g["G3"].mean(),
            "median_final_grade": g["G3"].median(),
            "fail_band_share": (g["G3"] <= 9).mean(),
            "avg_absences": g["absences"].mean(),
            "avg_grade_change": (g["G3"] - g["G1"]).mean(),
            "zero_final_n": int((g["G3"] == 0).sum()),
            "zero_after_nonzero_G2_n": int(((g["G3"] == 0) & (g["G2"] > 0)).sum()),
            "support_screen_n": int(g["support_screen"].sum()),
        }
        for band, n in g["grade_band"].value_counts().items():
            m[f"band_{band}"] = int(n)
        rows[subject] = m
    return rows


def sql_metrics(conn):
    v1 = run_block(conn, "V01").set_index("subject")
    v2 = run_block(conn, "V02").set_index("subject")
    v3 = run_block(conn, "V03")
    rows = {}
    for subject in v1.index:
        m = v1.loc[subject].to_dict()
        m["median_final_grade"] = float(v2.loc[subject, "median_final_grade"])
        for _, r in v3[v3["subject"] == subject].iterrows():
            m[f"band_{r['grade_band']}"] = int(r["n_records"])
        rows[subject] = m
    return rows


def verify(conn, df):
    recon = pd.read_csv(PROCESSED / "reconciliation_checks.csv").set_index("subject")
    pm, sm = pandas_metrics(df), sql_metrics(conn)

    report, all_ok = [], True
    for subject in ["Math", "Portuguese"]:
        for metric in sm[subject]:
            p, s = pm[subject].get(metric), sm[subject][metric]
            r = recon.loc[subject, metric] if metric in recon.columns else None
            ok = (p is not None and abs(float(p) - float(s)) <= TOLERANCE and
                  (r is None or abs(float(r) - float(s)) <= TOLERANCE))
            all_ok &= ok
            report.append({"subject": subject, "metric": metric, "pandas": p, "sql": s,
                           "reconciliation_csv": r, "match": "OK" if ok else "MISMATCH"})
    rep = pd.DataFrame(report)

    print("\nVERIFICATION  (SQL vs Pandas vs reconciliation_checks.csv)")
    print("-" * 92)
    print(rep.to_string(index=False, float_format=lambda x: f"{x:.4f}"))

    # support-screen rule recomputed inside SQL
    v4 = run_block(conn, "V04")
    print("\nSUPPORT-SCREEN RULE recomputed in SQL (V04)")
    print(v4.to_string(index=False))
    if (v4["disagreeing_rows"] != 0).any():
        all_ok = False
        print("  -> MISMATCH: the stored support_screen flag differs from the rule in "
              "metric_dictionary.csv. Check how it was computed in the notebook "
              "(percentile method, >= vs >).")

    # integrity checks
    v5 = run_block(conn, "V05")
    print("\nINTEGRITY CHECKS (V05) - every count must be 0")
    print(v5.to_string(index=False))
    if (v5["issue_count"] != 0).any():
        all_ok = False

    rep.to_csv(REPORT_PATH, index=False)
    print(f"\nsaved {REPORT_PATH.relative_to(ROOT)}")
    return all_ok


# ----------------------------------------------------------------------------
def main():
    print("1) reading cleaned CSV files")
    df = read_clean_csvs()

    print("\n2) creating database and schema")
    if DB_PATH.exists():
        DB_PATH.unlink()
    conn = sqlite3.connect(DB_PATH)
    conn.executescript(sqlfile.schema_script())
    conn.execute("PRAGMA foreign_keys = ON")

    print("3) loading records")
    to_load = prepare_for_sql(df, conn)
    try:
        to_load.to_sql("records", conn, if_exists="append", index=False)
    except sqlite3.IntegrityError as e:
        fail(f"database rejected the data ({e}). A CHECK or FOREIGN KEY rule was broken.")
    conn.commit()
    n = conn.execute("SELECT COUNT(*) FROM records").fetchone()[0]
    print(f"  records table now holds {n} rows (expected {len(df)})")
    if n != len(df):
        fail("row count in database differs from the CSV files")

    print("\n4) verifying")
    ok = verify(conn, df)
    conn.close()
    print("\nRESULT:", "ALL CHECKS PASSED" if ok else "SOME CHECKS FAILED - see above")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
