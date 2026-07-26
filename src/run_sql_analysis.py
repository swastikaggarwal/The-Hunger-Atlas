"""
Step 4b - apply views and execute the analysis queries against SQL Server.
Saves every result set to outputs/tables/ so the findings are reproducible.
"""

from __future__ import annotations

import re
from pathlib import Path

import pandas as pd
import pyodbc
from sqlalchemy import create_engine

from build_sql import DATABASE, DRIVER, ENGINE_URL, SERVER, SQLDIR

ROOT = Path(__file__).resolve().parents[1]
TABLES = ROOT / "outputs" / "tables"

QUERY_NAMES = {
    1: "q1_world_undernourished_trend",
    2: "q2_ghi_rank_vs_undernourishment",
    3: "q3_most_improved",
    4: "q4_the_paradox",
    5: "q5_wasting_by_gdp_decile",
    6: "q6_india_vs_peers",
    7: "q7_gender_gap",
    8: "q8_price_seasonality",
    9: "q9_data_freshness",
    10: "q10_correlation_with_wasting",
}


def apply_views() -> None:
    conn_str = (
        f"DRIVER={{{DRIVER}}};SERVER={SERVER};DATABASE={DATABASE};"
        "Trusted_Connection=yes;TrustServerCertificate=yes;"
    )
    ddl = (SQLDIR / "02_views.sql").read_text(encoding="utf-8")
    batches = [b.strip() for b in re.split(r"^\s*GO\s*$", ddl, flags=re.MULTILINE) if b.strip()]

    cn = pyodbc.connect(conn_str, autocommit=True)
    cur = cn.cursor()
    for i, b in enumerate(batches, 1):
        try:
            cur.execute(b)
        except Exception as exc:  # noqa: BLE001
            raise SystemExit(f"view batch {i} failed:\n{b[:400]}\n\n{exc}") from exc
    cn.close()
    print(f"views applied ({len(batches)} batches)\n")


def split_queries(sql_text: str) -> list[str]:
    """Split the analysis file into individual queries on its separator comments."""
    parts = re.split(r"/\* -{10,}", sql_text)[1:]  # drop the file header
    queries = []
    for p in parts:
        body = p.split("*/", 1)[1] if "*/" in p else p
        body = re.sub(r"^\s*--.*$", "", body, flags=re.MULTILINE)  # strip trailing note lines
        body = body.strip().rstrip(";").strip()
        if body:
            queries.append(body)
    return queries


def main() -> None:
    TABLES.mkdir(parents=True, exist_ok=True)
    apply_views()

    engine = create_engine(ENGINE_URL)
    queries = split_queries((SQLDIR / "03_analysis_queries.sql").read_text(encoding="utf-8"))
    print(f"found {len(queries)} queries\n")

    pd.set_option("display.width", 200)
    pd.set_option("display.max_columns", 30)

    for n, q in enumerate(queries, 1):
        name = QUERY_NAMES.get(n, f"q{n}")
        try:
            df = pd.read_sql(q, engine)
        except Exception as exc:  # noqa: BLE001
            print(f"### Q{n} {name} FAILED: {str(exc)[:300]}\n")
            continue

        df.to_csv(TABLES / f"{name}.csv", index=False)
        print("=" * 100)
        print(f"Q{n}  {name}   ({len(df)} rows)")
        print("=" * 100)
        show = df.head(16)
        print(show.to_string(index=False))
        print()


if __name__ == "__main__":
    main()
