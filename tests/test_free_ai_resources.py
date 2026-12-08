import copy
import unittest
from datetime import datetime, timezone
from urllib.parse import urlsplit

from scripts import refresh


NOW = datetime(2026, 12, 8, tzinfo=timezone.utc)


def resource(**changes):
    entry = {
        "id": "example-tool",
        "name": "Example Tool",
        "category": "coding",
        "offer": "The free plan includes a published allowance.",
        "eligibility": "Anyone with an eligible account can use the free plan.",
        "requirements": "An account is required. No payment card is required.",
        "official_sources": {
            "Pricing": "https://docs.github.com/en/copilot/get-started/plans-for-github-copilot",
            "Terms": "https://docs.github.com/en/site-policy/github-terms/github-terms-of-service",
        },
        "discovery_source": "https://vibefather.ai/free-ai.md",
        "verification_status": "verified",
        "verified_on": "2026-12-08",
    }
    entry.update(changes)
    return entry


PLACEHOLDER_HOSTS = {"example.com", "www.example.com", "example.org", "www.example.org"}


class FreeAIResourceValidationTests(unittest.TestCase):
    def test_valid_resource_is_accepted(self):
        self.assertEqual(refresh.validate_resources([resource()]), [resource()])

    def test_duplicate_ids_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "duplicate resource ID"):
            refresh.validate_resources([resource(), resource(name="Duplicate")])

    def test_unknown_category_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "invalid category"):
            refresh.validate_resources([resource(category="miscellaneous")])

    def test_official_and_discovery_links_must_use_https(self):
        for field, value in (
            ("official_sources", {"Pricing": "http://docs.github.com/en/copilot"}),
            ("discovery_source", "http://vibefather.ai/free-ai.md"),
        ):
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, "must use HTTPS"):
                refresh.validate_resources([resource(**{field: value})])

    def test_discovery_page_cannot_be_used_as_official_evidence(self):
        with self.assertRaisesRegex(ValueError, "official source"):
            refresh.validate_resources([resource(official_sources={
                "Discovery page": "https://vibefather.ai/free-ai.md",
            })])

    def test_every_published_resource_has_required_evidence_and_date(self):
        for field in (
            "name",
            "offer",
            "eligibility",
            "requirements",
            "verification_status",
            "verified_on",
        ):
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, field):
                refresh.validate_resources([resource(**{field: ""})])
        with self.assertRaisesRegex(ValueError, "official source"):
            refresh.validate_resources([resource(official_sources={})])

    def test_only_verified_resources_can_be_published(self):
        with self.assertRaisesRegex(ValueError, "verification status"):
            refresh.validate_resources([resource(verification_status="hold")])

    def test_expired_resource_is_not_active(self):
        expired = resource(expires_at="2026-12-08T00:00:00Z")
        self.assertEqual(refresh.keep_active([expired], NOW), [])

    def test_repository_resource_data_is_valid(self):
        resources = refresh.read_json(refresh.RESOURCES)
        self.assertGreaterEqual(len(resources), 1)
        self.assertEqual(refresh.validate_resources(resources), resources)

    def test_placeholder_domains_cannot_be_published(self):
        for host in PLACEHOLDER_HOSTS:
            with self.subTest(host=host), self.assertRaisesRegex(ValueError, "placeholder"):
                refresh.validate_resources([resource(official_sources={
                    "Pricing": f"https://{host}/pricing",
                })])

    def test_repository_resource_data_has_no_placeholder_host(self):
        for entry in refresh.read_json(refresh.RESOURCES):
            hosts = {urlsplit(url).hostname for url in entry["official_sources"].values()}
            hosts.add(urlsplit(entry["discovery_source"]).hostname)
            self.assertFalse(hosts & PLACEHOLDER_HOSTS, entry["id"])


if __name__ == "__main__":
    unittest.main()
