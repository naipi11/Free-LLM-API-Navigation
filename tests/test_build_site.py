import tempfile
import unittest
from datetime import datetime, timezone
import json
from pathlib import Path
from xml.etree import ElementTree

from scripts.build_site import SITE_URL, build
from scripts.refresh import RESOURCES, keep_active, read_json, validate_resources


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
                "free-ai-resources/": "Free AI Resources",
            }
            self.assertEqual(locations, {f"{SITE_URL}{path}" for path in expected})
            for path, visible_text in expected.items():
                page = (output / path / "index.html").read_text(encoding="utf-8")
                prefix = "../" if path else "./"
                self.assertIn(f'<link rel="canonical" href="{SITE_URL}{path}">', page)
                self.assertIn(visible_text, page)
                self.assertIn(f'href="{prefix}free-ai-resources/"', page)
            self.assertTrue((output / "data" / "model-catalog.json").is_file())
            verification = "google8a818d879b347e83.html"
            self.assertEqual(
                (output / verification).read_text(encoding="utf-8").strip(),
                f"google-site-verification: {verification}",
            )

    def test_resource_page_and_download_use_the_validated_active_data(self):
        now = datetime(2026, 12, 8, tzinfo=timezone.utc)
        resources = keep_active(validate_resources(read_json(RESOURCES)), now)
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            build(output, now)

            page = (output / "free-ai-resources" / "index.html").read_text(encoding="utf-8")
            download = json.loads(
                (output / "data" / "free-ai-resources.json").read_text(encoding="utf-8")
            )
            self.assertEqual(download, resources)
            self.assertIn('<section class="hero">', page)
            self.assertIn('<div class="hero-copy">', page)
            self.assertIn('href="../data/free-ai-resources.json"', page)
            self.assertIn("Official sources", page)
            self.assertIn("Discovery source", page)
            for entry in resources:
                self.assertIn(f'id="{entry["id"]}"', page)
                self.assertIn(entry["name"], page)
                for url in entry["official_sources"].values():
                    self.assertIn(f'href="{url}"', page)

    def test_expired_resource_is_hidden_from_the_public_page_and_download(self):
        now = datetime(2027, 1, 1, tzinfo=timezone.utc)
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            build(output, now)

            page = (output / "free-ai-resources" / "index.html").read_text(encoding="utf-8")
            download = json.loads(
                (output / "data" / "free-ai-resources.json").read_text(encoding="utf-8")
            )
            self.assertEqual(download, keep_active(read_json(RESOURCES), now))
            for entry in download:
                self.assertIn(f'id="{entry["id"]}"', page)

    def test_expired_promotion_is_hidden_from_the_public_directory(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            build(output, datetime(2027, 1, 1, tzinfo=timezone.utc))
            page = (output / "index.html").read_text(encoding="utf-8")
            self.assertNotIn('id="tencent-tokenhub"', page)
            self.assertIn('id="openrouter"', page)


if __name__ == "__main__":
    unittest.main()
