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

    def test_print_layout_has_no_clipping_containers(self):
        page = (ROOT / "docs/use-cases-slides.html").read_text(encoding="utf-8")
        self.assertRegex(page, r"@page\s*\{\s*size:\s*A4 landscape;")
        print_rules = page.split("@media print", 1)[1].split("@media", 1)[0]
        for selector in (".deck", "main"):
            with self.subTest(selector=selector):
                block = re.search(re.escape(selector) + r"\s*\{([^}]*)\}", print_rules)
                self.assertIsNotNone(block)
                self.assertRegex(block.group(1), r"height:\s*auto\s*;")
                self.assertRegex(block.group(1), r"overflow:\s*visible\s*[;}]?")
        self.assertIn("max-height:none", print_rules.replace(" ", ""))

    def test_mobile_controls_and_content_remain_reachable(self):
        page = (ROOT / "docs/use-cases-slides.html").read_text(encoding="utf-8")
        self.assertIn("@media screen and (max-width:900px)", page)
        self.assertIn("grid-template-rows:auto minmax(0,1fr) 64px", page)
        self.assertIn("grid-template-columns:minmax(0,1fr) auto", page)
        self.assertIn("align-content:safe center", page)
        self.assertRegex(page, r"\.footer\s*\{[^}]*position:\s*static")

    def test_shortcuts_preserve_native_control_and_browser_keys(self):
        page = (ROOT / "docs/use-cases-slides.html").read_text(encoding="utf-8")
        self.assertIn("e.defaultPrevented || e.ctrlKey || e.metaKey || e.altKey", page)
        self.assertRegex(page, r"e\.target\.closest\('[^']*\bselect\b[^']*'\)")
        self.assertIn("e.key === ' ' || e.key === 'Enter'", page)
        self.assertIn("e.target.closest('button,a')", page)


if __name__ == "__main__":
    unittest.main()
