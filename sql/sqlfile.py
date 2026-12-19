"""Helpers that read the schema and the named query blocks out of Analytics_Queries.sql."""
import re
from pathlib import Path

SQL_FILE = Path(__file__).with_name("Analytics_Queries.sql")


def _text():
    return SQL_FILE.read_text(encoding="utf-8")


def schema_script():
    t = _text()
    a = t.index("-- @@SCHEMA_START")
    b = t.index("-- @@SCHEMA_END")
    return t[a:b]


def queries():
    """Return {query_id: (title, sql)} in file order."""
    t = _text().split("-- @@END_QUERIES")[0]
    parts = re.split(r"^-- @@QUERY\s+", t, flags=re.M)[1:]
    out = {}
    for p in parts:
        head, _, body = p.partition("\n")
        qid, _, title = head.partition("|")
        body = body.strip()
        body = body[: body.rindex(";")]          # drop trailing ';' and anything after
        out[qid.strip()] = (title.strip(), body)
    return out
