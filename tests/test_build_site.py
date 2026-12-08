import tempfile
import unittest
from datetime import datetime, timezone
import json
from pathlib import Path
from xml.etree import ElementTree

from scripts.build_site import SITE_URL, build, prose
from scripts.i18n import TRANSLATIONS, translated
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
            self.assertEqual(
                locations,
                {f"{SITE_URL}{prefix}{path}" for prefix in ("", "zh/") for path in expected},
            )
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


class ChineseSiteTests(unittest.TestCase):
    def test_english_pages_default_to_english_and_link_to_the_chinese_mirror(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            build(output, datetime(2026, 12, 8, tzinfo=timezone.utc))

            for path in ("", "free-models/", "no-api-key/", "free-ai-resources/"):
                page = (output / path / "index.html").read_text(encoding="utf-8")
                up = "../" * path.count("/")
                with self.subTest(path=path):
                    self.assertIn('<html lang="en">', page)
                    self.assertIn(f'<link rel="alternate" hreflang="zh-Hans" href="{SITE_URL}zh/{path}">', page)
                    self.assertIn(f'<link rel="alternate" hreflang="en" href="{SITE_URL}{path}">', page)
                    self.assertIn(f'<a class="lang-switch" href="{up}zh/{path}"', page)
                    self.assertIn('lang="zh-Hans" hreflang="zh-Hans">中文</a>', page)

    def test_chinese_pages_use_translated_chrome_and_point_back_to_english(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            build(output, datetime(2026, 12, 8, tzinfo=timezone.utc))

            page = (output / "zh" / "index.html").read_text(encoding="utf-8")
            self.assertIn('<html lang="zh-Hans">', page)
            self.assertIn(f'<link rel="canonical" href="{SITE_URL}zh/">', page)
            self.assertIn(f'<link rel="alternate" hreflang="en" href="{SITE_URL}">', page)
            self.assertIn('<a class="lang-switch" href="../"', page)
            self.assertIn("免费大模型 API 导航", page)
            self.assertIn("供应商", page)
            self.assertIn("持续免费套餐", page)
            self.assertIn('href="../catalog.css"', page)

    def test_chinese_pages_translate_provider_and_resource_prose(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            build(output, datetime(2026, 12, 8, tzinfo=timezone.utc))

            providers = json.loads((output / "data" / "providers.json").read_text(encoding="utf-8"))
            english = {item["id"]: item for item in providers}
            chinese_page = (output / "zh" / "index.html").read_text(encoding="utf-8")
            for provider_id in ("groq", "openrouter", "gemini"):
                with self.subTest(provider=provider_id):
                    self.assertIn(prose(translated("providers", provider_id, "offer")), chinese_page)
                    self.assertNotIn(english[provider_id]["offer"], chinese_page)

            resources = json.loads((output / "data" / "free-ai-resources.json").read_text(encoding="utf-8"))
            english_resources = {item["id"]: item for item in resources}
            chinese_resources = (output / "zh" / "free-ai-resources" / "index.html").read_text(encoding="utf-8")
            for resource_id in ("github-copilot-free", "google-colab"):
                with self.subTest(resource=resource_id):
                    self.assertIn(prose(translated("resources", resource_id, "offer")), chinese_resources)
                    self.assertNotIn(english_resources[resource_id]["offer"], chinese_resources)

    def test_chinese_pages_translate_source_labels_and_keep_model_ids(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            build(output, datetime(2026, 12, 8, tzinfo=timezone.utc))

            page = (output / "zh" / "index.html").read_text(encoding="utf-8")
            self.assertIn(translated("providers", "groq", "sources", "Rate limits"), page)
            self.assertIn("<code>openai/gpt-oss-120b</code>", page)
            self.assertIn("<code>https://api.groq.com/openai/v1</code>", page)

    def test_every_active_entry_has_a_complete_chinese_translation(self):
        now = datetime(2026, 12, 8, tzinfo=timezone.utc)
        providers = keep_active(read_json(Path("data/providers.json")), now)
        resources = keep_active(validate_resources(read_json(RESOURCES)), now)

        self.assertEqual(set(TRANSLATIONS["providers"]), {item["id"] for item in providers})
        self.assertEqual(set(TRANSLATIONS["resources"]), {item["id"] for item in resources})
        for item in providers:
            entry = TRANSLATIONS["providers"][item["id"]]
            with self.subTest(provider=item["id"]):
                for field in ("name", "offer", "access"):
                    self.assertTrue(entry[field].strip(), field)
                self.assertEqual(list(entry["sources"]), list(item["sources"]))
        for item in resources:
            entry = TRANSLATIONS["resources"][item["id"]]
            with self.subTest(resource=item["id"]):
                for field in ("name", "offer", "eligibility", "requirements"):
                    self.assertTrue(entry[field].strip(), field)
                self.assertEqual(list(entry["official_sources"]), list(item["official_sources"]))

    def test_chinese_pages_are_listed_in_the_sitemap(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            build(output, datetime(2026, 12, 8, tzinfo=timezone.utc))

            sitemap = ElementTree.parse(output / "sitemap.xml")
            locations = {element.text for element in sitemap.findall("{*}url/{*}loc")}
            for path in ("", "free-models/", "no-api-key/", "free-ai-resources/"):
                self.assertIn(f"{SITE_URL}zh/{path}", locations)


if __name__ == "__main__":
    unittest.main()
