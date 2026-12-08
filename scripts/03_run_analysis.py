"""Run every query in 05_SQL/02_analysis_queries.sql and save outputs as CSV."""
import re
import sqlite3
import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "05_SQL" / "query_outputs"
sql = (ROOT / "05_SQL" / "02_analysis_queries.sql").read_text()
con = sqlite3.connect(ROOT / "05_SQL" / "returns_rca.db")

for block in re.split(r"^-- @name: ", sql, flags=re.M)[1:]:
    name, body = block.split("\n", 1)
    df = pd.read_sql_query(body.strip().rstrip(";"), con)
    df.to_csv(OUT / f"{name.strip()}.csv", index=False)
    print(f"\n=== {name.strip()} ({len(df)} rows)")
    print(df.head(20).to_string(index=False))
