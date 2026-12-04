import unittest
from datetime import datetime, timezone

from scripts.refresh import collect_models, keep_active, model_document, refresh_one


NOW = datetime(2026, 12, 4, tzinfo=timezone.utc)


def openrouter_row(model, prompt="0", completion="0", **extra):
    return {
        "id": model,
        "architecture": {"output_modalities": ["text"]},
        "pricing": {"prompt": prompt, "completion": completion},
        **extra,
    }


class RefreshTests(unittest.TestCase):
    def test_generated_catalog_links_back_to_the_root_readme(self):
        document = model_document({}, ["openrouter"])
        self.assertIn("](../README.md)", document)

    def test_openrouter_requires_the_documented_free_route_and_both_zero_prices(self):
        rows = [
            openrouter_row("vendor/valid:free"),
            openrouter_row("vendor/funded-account-required"),
            openrouter_row("vendor/paid:free", completion="0.0001"),
            openrouter_row("vendor/no-price:free", completion=None),
            openrouter_row("vendor/other:free", architecture={"output_modalities": ["audio"]}),
        ]
        self.assertEqual(collect_models("openrouter", {"data": rows}, NOW), [{"id": "vendor/valid:free"}])

    def test_kilo_requires_explicit_free_flag(self):
        rows = [
            openrouter_row("vendor/yes:free", isFree=True),
            openrouter_row("vendor/no:free", isFree=False),
            openrouter_row("vendor/paid:free", prompt="1", isFree=True),
        ]
        self.assertEqual(collect_models("kilo", {"data": rows}, NOW), [{"id": "vendor/yes:free"}])

    def test_vercel_catalog_ignores_audio_and_credit_only_routes(self):
        rows = [
            {"id": "a/chat-free", "type": "language", "pricing": {"input": "0", "output": "0"}},
            {"id": "b/audio-free", "type": "speech", "pricing": {"input": "0", "output": "0"}},
            {"id": "c/chat", "type": "language", "pricing": {"input": "0", "output": "0"}},
            {"id": "d/chat-with-credit", "type": "language", "pricing": {"input": "0.0001", "output": "0"}},
        ]
        self.assertEqual(collect_models("vercel", {"data": rows}, NOW), [{"id": "a/chat-free"}, {"id": "c/chat"}])

    def test_xkiro_excludes_zero_prices_without_free_access_tier(self):
        price = {"input": 0, "output": 0}
        rows = [
            {"id": "a/free", "modality": "chat", "access_tier": "free", "pricing": price},
            {"id": "b/other", "modality": "chat", "access_tier": "paid", "pricing": price},
        ]
        self.assertEqual(collect_models("xkiro", {"data": rows}, NOW), [{"id": "a/free"}])

    def test_requesty_excludes_routes_with_paid_long_context_bands(self):
        zero = {"input_price": 0, "output_price": 0}
        rows = [
            {"id": "a/free", "api": "chat", "supports_output_text": True, **zero, "pricing": [zero]},
            {"id": "b/paid-band", "api": "chat", "supports_output_text": True, **zero,
             "pricing": [zero, {"input_price": 0, "output_price": 1}]},
        ]
        self.assertEqual(collect_models("requesty", {"data": rows}, NOW), [{"id": "a/free"}])

    def test_exosai_excludes_metered_free_suffix_and_maintenance(self):
        row = {
            "capabilities": {"chat": True}, "access": {"billing_mode": "free", "min_balance_usd": 0},
            "deprecated": False, "maintenance": False,
            "pricing": {"inputPer1M": 0, "outputPer1M": 0, "known": True, "basis": "explicit"},
        }
        rows = [
            {**row, "id": "ready:free"},
            {**row, "id": "down:free", "maintenance": True},
            {**row, "id": "metered:free", "access": {"billing_mode": "metered", "min_balance_usd": 0}},
        ]
        self.assertEqual(collect_models("exosai", {"data": rows}, NOW), [{"id": "ready:free"}])

    def test_expiration_boundary_is_inclusive(self):
        rows = [
            openrouter_row("a/ended:free", expiration_date="2026-12-04T00:00:00Z"),
            openrouter_row("b/active:free", expiration_date="2026-12-04T00:00:01Z"),
        ]
        self.assertEqual(collect_models("openrouter", {"data": rows}, NOW), [
            {"id": "b/active:free", "expires_at": "2026-12-04T00:00:01Z"},
        ])

    def test_invalid_feed_preserves_last_valid_snapshot(self):
        previous = {"checked_on": "2026-12-03", "models": [{"id": "vendor/yesterday:free"}]}
        for malformed in ({"data": []}, {"data": [{"id": "bad"}]}, {"error": "rate limited"}):
            with self.subTest(payload=malformed):
                snapshot, error = refresh_one("openrouter", previous, NOW, lambda _url: malformed)
                self.assertEqual(snapshot, previous)
                self.assertTrue(error)

    def test_valid_catalog_can_remove_every_previous_free_route(self):
        previous = {"checked_on": "2026-12-03", "models": [{"id": "vendor/expired:free"}]}
        snapshot, error = refresh_one("openrouter", previous, NOW, lambda _url: {
            "data": [openrouter_row("vendor/expired:free", completion="1")],
        })
        self.assertEqual(snapshot, {"checked_on": "2026-12-04", "models": []})
        self.assertIsNone(error)

    def test_offline_mode_can_hide_known_ended_entries(self):
        rows = [
            {"id": "active"},
            {"id": "ended", "expires_at": "2026-12-04T08:00:00+08:00"},
        ]
        self.assertEqual(keep_active(rows, NOW), [{"id": "active"}])


if __name__ == "__main__":
    unittest.main()
