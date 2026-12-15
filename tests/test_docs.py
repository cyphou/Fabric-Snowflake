import csv
import importlib.util
import io
import json
import re
import struct
import unittest
from collections import defaultdict
from decimal import Decimal
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("package_docs", ROOT / "scripts/package_docs.py")
package_docs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(package_docs)


class WorkshopDocsTests(unittest.TestCase):
    def test_cover_page_links_to_all_workshop_resources(self):
        page = (ROOT / "index.html").read_text(encoding="utf-8")
        for text in (
            "Fabric × Snowflake — Ateliers Finance et Industry",
            "docs/participant-finance.html",
            "docs/participant-industry.html",
            "https://marc-hadjeje.github.io/lab-snowflake/participant.html",
            "kits/CrossLab-Finance-Snowflake.zip",
            "kits/CrossLab-Industry-Snowflake.zip",
            "docs/use-cases-slides.html",
            "docs/preparation-snowflake.html",
            "docs/scenario-finance.html",
            "docs/scenario-industry.html",
            "synthétiques",
        ):
            with self.subTest(reference=text):
                self.assertIn(text, page)
        for href in re.findall(r'href="([^"#][^"]*)"', page):
            if href.startswith(("https://", "mailto:")):
                continue
            target = ROOT / href
            if not target.is_file() and target.suffix == ".html":
                target = target.with_suffix(".md")
            self.assertTrue(target.is_file(), href)
        for source in re.findall(r'<img[^>]+src="([^"]+)"', page):
            if not source.startswith("https://"):
                self.assertTrue((ROOT / source).is_file(), source)

    def test_readme_prominently_links_the_rendered_user_guide(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        participant = (ROOT / "docs/participant.md").read_text(encoding="utf-8")
        self.assertIn("## Guide utilisateur", readme)
        self.assertLess(readme.index("## Guide utilisateur"), readme.index("## Kits"))
        self.assertIn("https://cyphou.github.io/Fabric-Snowflake/docs/participant.html", readme)
        self.assertIn("https://cyphou.github.io/Fabric-Snowflake/docs/participant-finance.html", readme)
        self.assertIn("https://cyphou.github.io/Fabric-Snowflake/docs/participant-industry.html", readme)
        self.assertIn("https://cyphou.github.io/Fabric-Snowflake/docs/preparation-snowflake.html", readme)
        self.assertIn("participant-finance.html", participant)
        self.assertIn("participant-industry.html", participant)

    def test_scenario_distinctions_and_sources(self):
        retail = (ROOT / "docs/scenario-retail.md").read_text(encoding="utf-8")
        industry = (ROOT / "docs/scenario-industry.md").read_text(encoding="utf-8")
        finance = (ROOT / "docs/scenario-finance.md").read_text(encoding="utf-8")
        participant = (ROOT / "docs/participant.md").read_text(encoding="utf-8")
        finance_guide = (ROOT / "docs/participant-finance.md").read_text(encoding="utf-8")
        industry_guide = (ROOT / "docs/participant-industry.md").read_text(encoding="utf-8")
        prep = (ROOT / "docs/preparation-snowflake.md").read_text(encoding="utf-8")
        self.assertIn("SALES_TARGET_RATE", retail)
        self.assertIn("Mirrored", retail)
        self.assertIn("Foundry", retail)
        self.assertIn("DemoShiftPerformance", industry)
        self.assertIn("P02-L03", industry)
        self.assertIn("Snowflake lit les tables opérationnelles Fabric", industry)
        self.assertIn("majorité des données opérationnelles Industry est dans Fabric", industry)
        self.assertIn("CRM est dans Snowflake", industry)
        self.assertIn("système maître Finance est Snowflake", finance)
        self.assertIn("SharePoint", finance)
        self.assertIn("ne contient pas les données SharePoint", finance)
        self.assertIn("Retail officiel", participant)
        self.assertIn("SharePoint", finance_guide)
        self.assertIn("rapport Power BI", finance_guide)
        self.assertIn("wks_finance_group_01", finance_guide)
        self.assertIn("3 511 274,32", finance_guide)
        self.assertIn("finance-taskflow.png", finance_guide)
        self.assertIn("finance-report-overview.png", finance_guide)
        self.assertEqual(finance_guide.count('loading="eager"'), 2)
        self.assertIn("13 818", industry_guide)
        self.assertIn("P02-L03", industry_guide)
        self.assertIn("industry-taskflow.png", industry_guide)
        self.assertIn("industry-report-overview.png", industry_guide)
        self.assertEqual(industry_guide.count('loading="eager"'), 2)
        for guide in (retail, industry, finance, prep, finance_guide, industry_guide):
            self.assertIn("Snowflake-official.png", guide)
            self.assertIn("Fabric-official.svg", guide)
            self.assertIn("```mermaid", guide)
            self.assertNotIn("''", guide)
            fences = re.findall(r"(?m)^```([^\r\n]*)$", guide)
            self.assertEqual(len(fences) % 2, 0)
            self.assertEqual(fences.count("mermaid"), 1)
        self.assertIn("non testé", prep)
        self.assertIn("aucun", prep.lower())
        self.assertIn("scenario-industry.html", industry_guide)
        self.assertIn("scenario-finance.html", finance_guide)
        for image in (
            "finance-taskflow.png", "finance-report-overview.png",
            "industry-taskflow.png", "industry-report-overview.png",
        ):
            with self.subTest(image=image):
                content = (ROOT / "docs/assets/workshop" / image).read_bytes()
                self.assertEqual(content[:8], b"\x89PNG\r\n\x1a\n")
                width, height = struct.unpack(">II", content[16:24])
                self.assertGreaterEqual(width, 1200)
                self.assertGreaterEqual(height, 250)

    def test_published_report_snapshots_match_packaged_csvs(self):
        with ZipFile(ROOT / "kits/CrossLab-Finance-Snowflake.zip") as archive:
            rows = csv.DictReader(io.StringIO(archive.read("data/DemoOperatingSpend.csv").decode("utf-8")))
            selected = [row for row in rows if "2026-07-01" <= row["MonthStart"] < "2026-10-01" and row["CurrencyCode"] == "USD"]
            budget = sum(Decimal(row["BudgetAmount"]) for row in selected)
            actual = sum(Decimal(row["ActualAmount"]) for row in selected)
            self.assertEqual(budget, Decimal("3391222.50"))
            self.assertEqual(actual, Decimal("3511274.32"))
            self.assertEqual(actual - budget, Decimal("120051.82"))
        with ZipFile(ROOT / "kits/CrossLab-Industry-Snowflake.zip") as archive:
            rows = csv.DictReader(io.StringIO(archive.read("data/DemoShiftPerformance.csv").decode("utf-8")))
            selected = [row for row in rows if "2026-11-23" <= row["ProductionDate"] < "2026-11-30"]
            planned = sum(int(row["PlannedUnits"]) for row in selected)
            produced = sum(int(row["ProducedUnits"]) for row in selected)
            rejected = sum(int(row["RejectedUnits"]) for row in selected)
            self.assertEqual((planned, produced, rejected), (133376, 124058, 4500))
            self.assertEqual(produced - rejected, 119558)
            self.assertEqual(planned - produced + rejected, 13818)

    def test_both_archives_contain_both_scenario_runbooks(self):
        for name in ("CrossLab-Finance-Snowflake.zip", "CrossLab-Industry-Snowflake.zip"):
            with self.subTest(archive=name), ZipFile(ROOT / "kits" / name) as archive:
                self.assertIsNone(archive.testzip())
                entries = set(archive.namelist())
                self.assertTrue({"preparation-snowflake.md", "participant.md",
                         "docs/scenario-retail.md", "docs/scenario-industry.md",
                         "docs/scenario-finance.md"} <= entries)
                self.assertTrue({"assets/Fabric-official.svg", "assets/Snowflake-official.png",
                                 "docs/assets/Fabric-official.svg", "docs/assets/Snowflake-official.png"} <= entries)
                expected_domain = "Finance" if name.startswith("CrossLab-Finance") else "Industry"
                expected_screens = ("finance-taskflow.png", "finance-report-overview.png") if expected_domain == "Finance" else (
                    "industry-taskflow.png", "industry-report-overview.png")
                other_screens = ("industry-taskflow.png", "industry-report-overview.png") if expected_domain == "Finance" else (
                    "finance-taskflow.png", "finance-report-overview.png")
                for screen in expected_screens:
                    with self.subTest(archive=name, screen=screen):
                        self.assertIn(f"assets/workshop/{screen}", entries)
                        self.assertEqual(archive.read(f"assets/workshop/{screen}"),
                                         (ROOT / "docs/assets/workshop" / screen).read_bytes())
                for screen in other_screens:
                    self.assertNotIn(f"assets/workshop/{screen}", entries)
                participant = archive.read("participant.md").decode("utf-8")
                self.assertIn(f"# Guide participant {expected_domain}", participant)
                self.assertIn("Power BI", participant)
                scenario = "industry" if expected_domain == "Industry" else "finance"
                self.assertIn(f"(docs/scenario-{scenario}.md)", participant)
                for screen in expected_screens:
                    self.assertIn(f"assets/workshop/{screen}", entries)
                    self.assertIn(f"assets/workshop/{screen}", participant)
                for screen in other_screens:
                    self.assertNotIn(f"assets/workshop/{screen}", entries)
                for guide in ("preparation-snowflake.md", "participant.md", "docs/scenario-industry.md",
                              "docs/scenario-retail.md", "docs/scenario-finance.md"):
                    text = archive.read(guide).decode("utf-8")
                    self.assertNotIn("../kits/", text)
                    self.assertNotIn("../docs/", text)
                    self.assertIn("```mermaid", text)
                    self.assertIn("Fabric-official.svg", text)
                    self.assertIn("Snowflake-official.png", text)
                prep = archive.read("preparation-snowflake.md").decode("utf-8")
                for path in package_docs.files_for_archive(name):
                    with self.subTest(archive=name, path=path):
                        self.assertEqual(archive.read(path), package_docs.content_for_archive(path, name))
                industry = archive.read("docs/scenario-industry.md").decode("utf-8")
                finance = archive.read("docs/scenario-finance.md").decode("utf-8")
                self.assertIn("un environnement Snowflake dédiés par industrie", prep)
                self.assertIn("CRM est dans Snowflake", industry)
                self.assertIn("self-service est dans Fabric", finance)
                self.assertIn('src="assets/Fabric-official.svg"', prep)
                self.assertIn('src="assets/Fabric-official.svg"', participant)
                self.assertIn('src="assets/Fabric-official.svg"', industry)
                manifest = json.loads(archive.read("manifest.json"))
                setup = archive.read("sql/01_setup.sql").decode("utf-8")
                semantic_sql = archive.read("sql/04_semantic_view.sql").decode("utf-8")
                agent_sql = archive.read("sql/05_cortex.sql").decode("utf-8")
                validation_sql = archive.read("sql/06_validate_cortex.sql").decode("utf-8")
                for table, spec in manifest["tables"].items():
                    with self.subTest(archive=name, table=table):
                        expected_pk = f"PRIMARY KEY ({', '.join(spec['keys'])})"
                        self.assertEqual(setup.count(expected_pk), 1)
                        statement = re.search(rf"CREATE TABLE [^;]*?{re.escape(table)} \((.*?)\);", setup, re.S)
                        self.assertIsNotNone(statement)
                        self.assertIn(expected_pk, statement.group(1))
                self.assertIn("query_timeout: 60", agent_sql)
                self.assertIn("DESCRIBE AGENT", validation_sql)
                self.assertEqual(len(re.findall(r"REFERENCES d\d+ \([A-Za-z]\w*\)", semantic_sql)), 4)
                if manifest["group"].startswith("wks_refinery_"):
                    for column in ("f.planned", "f.good", "f.shortfall", "f.output_gap", "f.rejected", "d2.x_LineId"):
                        self.assertIn(column, validation_sql)
                    self.assertIn("2026-11-23", validation_sql)
                    self.assertIn("2026-11-30", validation_sql)
                    self.assertIn("P02-L03", validation_sql)
                else:
                    self.assertIn("d2.x_LocationId", validation_sql)
                    self.assertIn("d3.x_SpendCategory", validation_sql)
                    self.assertIn("LO04", validation_sql)
                    self.assertIn("Energy & Utilities", validation_sql)

    def test_reference_answers_match_packaged_data(self):
        finance = ROOT / "kits/CrossLab-Finance-Snowflake.zip"
        with ZipFile(finance) as archive:
            expected = json.loads(archive.read("manifest.json"))["expected"]
            rows = csv.DictReader(io.StringIO(archive.read("data/DemoOperatingSpend.csv").decode("utf-8")))
            locations, categories = defaultdict(Decimal), defaultdict(Decimal)
            for row in rows:
                if "2026-07-01" <= row["MonthStart"] < "2026-10-01" and row["CurrencyCode"] == "USD":
                    gap = Decimal(row["ActualAmount"]) - Decimal(row["BudgetAmount"])
                    locations[row["LocationId"]] += gap
                    if row["LocationId"] == expected["location"]:
                        categories[row["SpendCategory"]] += gap
            self.assertEqual(max(locations, key=locations.get), expected["location"])
            self.assertEqual(locations[expected["location"]], Decimal(expected["overspend"]))
            self.assertEqual(max(categories, key=categories.get), expected["category"])
            self.assertEqual(categories[expected["category"]], Decimal(expected["category_gap"]))
        industry = ROOT / "kits/CrossLab-Industry-Snowflake.zip"
        with ZipFile(industry) as archive:
            expected = json.loads(archive.read("manifest.json"))["expected"]
            rows = csv.DictReader(io.StringIO(archive.read("data/DemoShiftPerformance.csv").decode("utf-8")))
            totals = defaultdict(lambda: [0, 0, 0])
            for row in rows:
                if "2026-11-23" <= row["ProductionDate"] < "2026-11-30":
                    values = totals[row["LineId"]]
                    for index, field in enumerate(("PlannedUnits", "ProducedUnits", "RejectedUnits")):
                        values[index] += int(row[field])
            self.assertEqual(max(totals, key=lambda line: totals[line][0] - totals[line][1] + totals[line][2]), expected["line"])
            planned, produced, rejected = totals[expected["line"]]
            self.assertEqual((planned, produced - rejected, planned - produced + rejected, planned - produced, rejected),
                             (expected["planned"], expected["good"], expected["shortfall"], expected["output_gap"], expected["rejected"]))


if __name__ == "__main__":
    unittest.main()
