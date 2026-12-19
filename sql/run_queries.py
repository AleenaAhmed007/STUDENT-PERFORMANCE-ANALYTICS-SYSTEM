"""
Run every analytical query (Q01-Q17) and verification query (V01-V05) in
Analytics_Queries.sql against sql/student_performance.db.
Results are printed and saved as CSV files in sql/query_results/.

    python sql/run_queries.py            # run everything
    python sql/run_queries.py Q05 Q09    # run selected queries only
"""
import sqlite3
import sys
from pathlib import Path

import pandas as pd

import sqlfile

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "sql" / "student_performance.db"
OUT_DIR = ROOT / "sql" / "query_results"


def main():
    if not DB_PATH.exists():
        sys.exit("Database not found. Run  python sql/load_db.py  first.")
    wanted = [a.upper() for a in sys.argv[1:]]
    OUT_DIR.mkdir(exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    pd.set_option("display.width", 200)
    pd.set_option("display.max_columns", 30)

    for qid, (title, sql) in sqlfile.queries().items():
        if wanted and qid not in wanted:
            continue
        df = pd.read_sql_query(sql, conn)
        df.to_csv(OUT_DIR / f"{qid}.csv", index=False)
        print(f"\n=== {qid} | {title}   ({len(df)} rows)")
        print(df.to_string(index=False))
    conn.close()
    print(f"\nCSV results saved in {OUT_DIR.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
