import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class SlidesTests(unittest.TestCase):
    def test_fourteen_slide_deck_and_use_cases(self):
        page = (ROOT / "docs/use-cases-slides.html").read_text(encoding="utf-8")
        slides = re.findall(r'<section class="slide" data-title="([^"]+)"', page)
        self.assertEqual(len(slides), 14)
        self.assertIn("Retail · scénario de référence", slides)
        self.assertIn("Industry · Fabric opérations + Snowflake CRM", slides)
        self.assertIn("Finance · Snowflake core + Fabric self-service", slides)
        self.assertIn("Les kits CrossLab sont des démos synthétiques", page)
        self.assertIn("Microsoft-Snowflake-Cross-Lab.html", page)
        self.assertIn("PageDown", page)
        self.assertIn("MCP", page)
        self.assertIn("requestFullscreen", page)
        self.assertIn("window.print()", page)
        self.assertIn("assets/Fabric-official.svg", page)
        self.assertIn("assets/Snowflake-official.png", page)
        self.assertIn("<div class=\"brand-logos\"", page)
        self.assertIn('alt="Snowflake"', page)
        self.assertIn('alt="Microsoft Fabric"', page)
        self.assertIn('node-logo fabric', page)
        self.assertIn('node-logo snow', page)
        self.assertTrue((ROOT / "docs/assets/Fabric-official.svg").is_file())
        self.assertTrue((ROOT / "docs/assets/Snowflake-official.png").is_file())
        credits = (ROOT / "docs/assets/README.md").read_text(encoding="utf-8")
        self.assertIn("fabric-toolbox", credits)
        self.assertIn("docs.snowflake.com", credits)

    def test_readme_links_to_slides(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn("docs/use-cases-slides.html", readme)


if __name__ == "__main__":
    unittest.main()
