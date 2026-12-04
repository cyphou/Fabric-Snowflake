"""Add explicit Snowflake primary-key metadata to the distributable kit tables."""

import json
import re
from pathlib import Path
from tempfile import NamedTemporaryFile
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
KITS = ROOT / "kits"
ARCHIVES = ("CrossLab-Finance-Snowflake.zip", "CrossLab-Industry-Snowflake.zip")


def update(archive: Path) -> None:
    with ZipFile(archive, "r") as source:
        manifest = json.loads(source.read("manifest.json"))
        sql = source.read("sql/01_setup.sql").decode("utf-8")
        semantic = source.read("sql/04_semantic_view.sql").decode("utf-8")
        parts = []
        for info in source.infolist():
            if info.filename in ("sql/01_setup.sql", "sql/04_semantic_view.sql", "sql/05_cortex.sql", "sql/06_validate_cortex.sql"):
                continue
            parts.append((info, source.read(info.filename)))
        cortex = source.read("sql/05_cortex.sql").decode("utf-8")
        validation = source.read("sql/06_validate_cortex.sql").decode("utf-8")
        for table, spec in manifest["tables"].items():
            target = f"{manifest['database']}.KIT.{table}"
            pattern = re.compile(rf"(CREATE TABLE {re.escape(target)} \()(.*?)(\);)", re.DOTALL)
            sql, count = pattern.subn(lambda match: add_pk(match, spec["keys"]), sql)
            if count != 1:
                raise ValueError(f"Expected exactly one CREATE TABLE for {target}, found {count}")
        referenced_keys = {
            alias: key.strip()
            for alias, key in re.findall(r"\b(d\d+) AS [\w.]+ PRIMARY KEY \(([^)]*)\)", semantic)
        }
        semantic = re.sub(
            r"\bREFERENCES (d\d+)(?!\s*\()",
            lambda match: f"REFERENCES {match.group(1)} ({referenced_keys[match.group(1)]})",
            semantic,
        )
        warehouse = manifest["warehouse"]
        warehouse_line = f'      warehouse: "{warehouse}"'
        count = cortex.count(warehouse_line)
        if count != 1:
            raise ValueError("Expected one Cortex Analyst warehouse binding")
        if "query_timeout:" not in cortex:
            cortex = cortex.replace(warehouse_line, warehouse_line + "\n      query_timeout: 60")
        if "query_timeout: 60" not in cortex:
            raise ValueError("Cortex Analyst query timeout was not set")
        agent = f"{manifest['database']}.KIT.NATIVE_CORTEX"
        validation = f"""USE WAREHOUSE {warehouse};
SHOW SEMANTIC VIEWS IN SCHEMA {manifest['database']}.KIT;
DESCRIBE AGENT {agent};
-- Semantic-view oracle for the Industry question; expected top line P02-L03.
-- Expected: 14103 planned, 10259 good, 3844 shortfall, 3259 output gap, 585 rejected.
SELECT * FROM SEMANTIC_VIEW(
    {manifest['database']}.KIT.NATIVE_STAR
    METRICS f.planned, f.good, f.shortfall, f.output_gap, f.rejected
    DIMENSIONS d2.x_LineId
    WHERE d1.x_ProductionDate >= DATE '2026-11-23'
        AND d1.x_ProductionDate < DATE '2026-11-30'
)
ORDER BY shortfall DESC
LIMIT 3;
-- Then use the Snowsight agent playground under the participant role and compare to 03_validate_native.sql.
""" if manifest["group"].startswith("wks_refinery_") else f"""USE WAREHOUSE {warehouse};
SHOW SEMANTIC VIEWS IN SCHEMA {manifest['database']}.KIT;
DESCRIBE AGENT {agent};
-- First rank locations over Q3 2026 in USD; expected top location LO04, overspend 40369.14.
SELECT * FROM SEMANTIC_VIEW(
    {manifest['database']}.KIT.NATIVE_STAR
    METRICS f.overspend
    DIMENSIONS d2.x_LocationId
    WHERE d1.x_MonthStart >= DATE '2026-07-01'
        AND d1.x_MonthStart < DATE '2026-10-01'
        AND d4.x_CurrencyCode = 'USD'
)
ORDER BY overspend DESC
LIMIT 3;
-- At the winning location, expected leading category Energy & Utilities, overspend 26048.51.
SELECT * FROM SEMANTIC_VIEW(
    {manifest['database']}.KIT.NATIVE_STAR
    METRICS f.overspend
    DIMENSIONS d3.x_SpendCategory
    WHERE d1.x_MonthStart >= DATE '2026-07-01'
        AND d1.x_MonthStart < DATE '2026-10-01'
        AND d2.x_LocationId = 'LO04'
        AND d4.x_CurrencyCode = 'USD'
)
ORDER BY overspend DESC
LIMIT 3;
-- Then use the Snowsight agent playground under the participant role and compare to 03_validate_native.sql.
"""
    temp_name = None
    with NamedTemporaryFile(prefix=archive.stem, suffix=".zip", dir=archive.parent, delete=False) as handle:
        temp_name = Path(handle.name)
    try:
        with ZipFile(temp_name, "w", ZIP_DEFLATED) as target_zip:
            target_zip.writestr("sql/01_setup.sql", sql.encode("utf-8"), compress_type=ZIP_DEFLATED)
            target_zip.writestr("sql/04_semantic_view.sql", semantic.encode("utf-8"), compress_type=ZIP_DEFLATED)
            target_zip.writestr("sql/05_cortex.sql", cortex.encode("utf-8"), compress_type=ZIP_DEFLATED)
            target_zip.writestr("sql/06_validate_cortex.sql", validation.encode("utf-8"), compress_type=ZIP_DEFLATED)
            for info, data in parts:
                target_zip.writestr(ZipInfo(info.filename), data, compress_type=ZIP_DEFLATED)
        archive.unlink()
        temp_name.replace(archive)
    except Exception:
        temp_name.unlink(missing_ok=True)
        raise


def add_pk(match, keys):
    body = match.group(2).rstrip()
    pk = f"PRIMARY KEY ({', '.join(keys)})"
    existing = re.findall(r"PRIMARY\s+KEY\s*\(([^)]*)\)", body, re.IGNORECASE)
    for constraint in existing:
        actual = [value.strip() for value in constraint.split(",")]
        if actual != keys:
            raise ValueError(f"Existing primary key {actual} differs from manifest {keys}")
    body = re.sub(r",?\s*PRIMARY\s+KEY\s*\([^)]*\)", "", body, flags=re.IGNORECASE).rstrip().rstrip(",")
    return match.group(1) + body + ", " + pk + match.group(3)


if __name__ == "__main__":
    for filename in ARCHIVES:
        update(KITS / filename)
        print(f"Declared source keys in {filename}")
