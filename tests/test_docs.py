import unittest
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]


class WorkshopDocsTests(unittest.TestCase):
    def test_scenario_distinctions_and_sources(self):
        retail = (ROOT / "docs/scenario-retail.md").read_text(encoding="utf-8")
        industry = (ROOT / "docs/scenario-industry.md").read_text(encoding="utf-8")
        participant = (ROOT / "docs/participant.md").read_text(encoding="utf-8")
        prep = (ROOT / "docs/preparation-snowflake.md").read_text(encoding="utf-8")
        self.assertIn("SALES_TARGET_RATE", retail)
        self.assertIn("Mirrored", retail)
        self.assertIn("Foundry", retail)
        self.assertIn("DemoShiftPerformance", industry)
        self.assertIn("P02-L03", industry)
        self.assertIn("Snowflake lit Fabric via OneLake / Iceberg", industry)
        self.assertIn("Data Agent publié", participant)
        self.assertIn("non testés", prep)
        self.assertIn("aucun", prep.lower())

    def test_both_archives_contain_both_scenario_runbooks(self):
        for name in ("CrossLab-Finance-Snowflake.zip", "CrossLab-Industry-Snowflake.zip"):
            with self.subTest(archive=name), ZipFile(ROOT / "kits" / name) as archive:
                self.assertIsNone(archive.testzip())
                entries = set(archive.namelist())
                self.assertTrue({"preparation-snowflake.md", "participant.md",
                                 "docs/scenario-retail.md", "docs/scenario-industry.md"} <= entries)
                participant = archive.read("participant.md").decode("utf-8")
                self.assertTrue("archive Industry extraite" in participant
                                or "CrossLab Industry Snowflake archive" in participant)
                self.assertIn("Retail", participant)
                for guide in ("preparation-snowflake.md", "participant.md", "docs/scenario-industry.md", "docs/scenario-retail.md"):
                    text = archive.read(guide).decode("utf-8")
                    self.assertNotIn("../kits/", text)
                    self.assertNotIn("../docs/", text)


if __name__ == "__main__":
    unittest.main()
