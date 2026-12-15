import csv
import importlib.util
import io
import json
import re
import unittest
from collections import defaultdict
from decimal import Decimal
from pathlib import Path
from xml.etree import ElementTree
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("package_docs", ROOT / "scripts/package_docs.py")
package_docs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(package_docs)


class WorkshopDocsTests(unittest.TestCase):
    def test_readme_prominently_links_the_rendered_user_guide(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        participant = (ROOT / "docs/participant.md").read_text(encoding="utf-8")
        self.assertIn("## Guide utilisateur", readme)
        self.assertLess(readme.index("## Guide utilisateur"), readme.index("## Kits"))
        self.assertIn("https://cyphou.github.io/Fabric-Snowflake/docs/participant.html", readme)
        self.assertIn("https://cyphou.github.io/Fabric-Snowflake/docs/preparation-snowflake.html", readme)
        self.assertIn("# Guide utilisateur", participant)

    def test_scenario_distinctions_and_sources(self):
        retail = (ROOT / "docs/scenario-retail.md").read_text(encoding="utf-8")
        industry = (ROOT / "docs/scenario-industry.md").read_text(encoding="utf-8")
        finance = (ROOT / "docs/scenario-finance.md").read_text(encoding="utf-8")
        participant = (ROOT / "docs/participant.md").read_text(encoding="utf-8")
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
        self.assertIn("Data Agent publié", participant)
        self.assertIn("SharePoint", participant)
        for guide in (retail, industry, finance, prep, participant):
            self.assertIn("Snowflake-official.png", guide)
            self.assertIn("Fabric-official.svg", guide)
            self.assertIn("```mermaid", guide)
            self.assertNotIn("''", guide)
            fences = re.findall(r"(?m)^```([^\r\n]*)$", guide)
            self.assertEqual(len(fences) % 2, 0)
            self.assertEqual(fences.count("mermaid"), 1)
        self.assertIn("non testé", prep)
        self.assertIn("aucun", prep.lower())
        self.assertIn("scenario-industry.html", participant)
        self.assertIn("scenario-finance.html", participant)
        self.assertIn("scenario-retail.html", participant)
        self.assertEqual(participant.count('loading="eager"'), 4)
        self.assertEqual(participant.count("max-width:100%;height:auto"), 4)
        for screen in ("finance-report", "finance-proof", "industry-report", "industry-proof"):
            with self.subTest(screen=screen):
                self.assertIn(f"assets/workshop/{screen}.svg", participant)
                image_path = ROOT / f"docs/assets/workshop/{screen}.svg"
                image = image_path.read_text(encoding="utf-8")
                self.assertIn("ILLUSTRATION", image)
                self.assertRegex(image.lower(), r"synth[ée]t")
                ElementTree.parse(image_path)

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
                for screen in ("finance-report", "finance-proof", "industry-report", "industry-proof"):
                    with self.subTest(archive=name, screen=screen):
                        self.assertIn(f"assets/workshop/{screen}.svg", entries)
                        self.assertIn(f"docs/assets/workshop/{screen}.svg", entries)
                        self.assertEqual(archive.read(f"assets/workshop/{screen}.svg"),
                                         archive.read(f"docs/assets/workshop/{screen}.svg"))
                        self.assertIn(b"ILLUSTRATION", archive.read(f"assets/workshop/{screen}.svg"))
                participant = archive.read("participant.md").decode("utf-8")
                self.assertIn("# Guide utilisateur", participant)
                self.assertTrue("archive Industry extraite" in participant
                                or "CrossLab Industry Snowflake archive" in participant)
                self.assertIn("Retail", participant)
                for guide in ("preparation-snowflake.md", "participant.md", "docs/scenario-industry.md",
                              "docs/scenario-retail.md", "docs/scenario-finance.md"):
                    text = archive.read(guide).decode("utf-8")
                    self.assertNotIn("../kits/", text)
                    self.assertNotIn("../docs/", text)
                    self.assertIn("```mermaid", text)
                    self.assertIn("Fabric-official.svg", text)
                    self.assertIn("Snowflake-official.png", text)
                packaged_participant = archive.read("participant.md").decode("utf-8")
                for screen in ("finance-report", "finance-proof", "industry-report", "industry-proof"):
                    self.assertIn(f"assets/workshop/{screen}.svg", packaged_participant)
                prep = archive.read("preparation-snowflake.md").decode("utf-8")
                for path in package_docs.INJECT:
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
                for scenario in ("scenario-retail.md", "scenario-industry.md", "scenario-finance.md"):
                    with self.subTest(archive=name, scenario=scenario):
                        self.assertIn(f"(docs/{scenario})", participant)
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
