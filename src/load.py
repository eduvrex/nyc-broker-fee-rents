"""Load the saved Zillow files into data/rents.db.

With blind=True every rent after May 2025 is dropped before it reaches the database,
so the whole study can be tested without seeing a result.
"""
import csv, gzip, hashlib, io, math, sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
DB = ROOT / "data" / "rents.db"
LAST_MONTH_BEFORE_LAW = "2025-05"
FILES = {"city": "City_zori_uc_sfrcondomfr_sm_month.csv", "zip": "Zip_zori_uc_sfrcondomfr_sm_month.csv"}


def read_checked(name):
    """Unzip a saved file and check it is the exact version the memo used."""
    data = gzip.decompress((RAW / f"{name}.gz").read_bytes())
    expected = dict(reversed(line.split()) for line in (RAW / "SHA256SUMS").read_text().splitlines())
    if hashlib.sha256(data).hexdigest() != expected[name]:
        raise SystemExit(f"{name} is not the version this study used")
    return csv.DictReader(io.StringIO(data.decode("utf-8")))


def run_sql(con, name):
    con.executescript((ROOT / "sql" / name).read_text())


def query(con, name):
    cur = con.execute((ROOT / "sql" / name).read_text())
    return [d[0] for d in cur.description], cur.fetchall()


def build(blind):
    DB.unlink(missing_ok=True)
    con = sqlite3.connect(DB)
    con.create_function("LN", 1, math.log)     # some Python builds ship SQLite without these two
    con.create_function("SQRT", 1, math.sqrt)
    run_sql(con, "01_tables.sql")
    for level, name in FILES.items():
        regions, rents = [], []
        for row in read_checked(name):
            rid = int(row["RegionID"])
            regions.append((rid, level, row["RegionName"], row.get("City", row["RegionName"]),
                            row["State"], row["Metro"], row["CountyName"], int(row["SizeRank"])))
            for col, value in row.items():
                if col[:2] == "20" and value and not (blind and col[:7] > LAST_MONTH_BEFORE_LAW):
                    rents.append((rid, col[:7], float(value)))
        con.executemany("INSERT INTO regions VALUES (?,?,?,?,?,?,?,?)", regions)
        con.executemany("INSERT INTO rents VALUES (?,?,?)", rents)
    con.commit()
    run_sql(con, "02_groups.sql")
    run_sql(con, "04_changes.sql")
    con.commit()
    return con
