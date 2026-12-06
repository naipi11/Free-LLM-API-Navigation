import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from xml.etree import ElementTree

from scripts.build_site import SITE_URL, build


class SiteBuildTests(unittest.TestCase):
    def test_pages_have_crawlable_content_and_matching_canonical_urls(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            build(output, datetime(2026, 12, 6, tzinfo=timezone.utc))

            sitemap = ElementTree.parse(output / "sitemap.xml")
            locations = {
                element.text for element in sitemap.findall("{*}url/{*}loc")
            }
            expected = {
                "": "Ongoing free plans",
                "free-models/": "Official catalog API",
                "no-api-key/": "Chat Completions",
            }
            self.assertEqual(locations, {f"{SITE_URL}{path}" for path in expected})
            for path, visible_text in expected.items():
                page = (output / path / "index.html").read_text(encoding="utf-8")
                self.assertIn(f'<link rel="canonical" href="{SITE_URL}{path}">', page)
                self.assertIn(visible_text, page)
            self.assertTrue((output / "data" / "model-catalog.json").is_file())
            verification = "google8a818d879b347e83.html"
            self.assertEqual(
                (output / verification).read_text(encoding="utf-8").strip(),
                f"google-site-verification: {verification}",
            )

    def test_expired_promotion_is_hidden_from_the_public_directory(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            build(output, datetime(2027, 1, 1, tzinfo=timezone.utc))
            page = (output / "index.html").read_text(encoding="utf-8")
            self.assertNotIn('id="tencent-tokenhub"', page)
            self.assertIn('id="openrouter"', page)


if __name__ == "__main__":
    unittest.main()
