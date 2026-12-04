import json
import re
import unittest
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]


class WorkshopDocsTests(unittest.TestCase):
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
            self.assertEqual(guide.count("```mermaid"), guide.count("```") // 2)
        self.assertIn("non testé", prep)
        self.assertIn("aucun", prep.lower())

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
                self.assertTrue({"assets/Fabric-official.svg", "assets/Snowflake-official.png",
                                 "docs/assets/Fabric-official.svg", "docs/assets/Snowflake-official.png"} <= entries)
                participant = archive.read("participant.md").decode("utf-8")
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
                prep = archive.read("preparation-snowflake.md").decode("utf-8")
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


if __name__ == "__main__":
    unittest.main()
