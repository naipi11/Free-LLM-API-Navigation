import unittest
from datetime import datetime, timezone

from scripts.refresh import KILO_SOLAR_ID, collect_models, keep_active, model_document, navigation, refresh_one


NOW = datetime(2026, 12, 4, tzinfo=timezone.utc)


def openrouter_row(model, prompt="0", completion="0", **extra):
    return {
        "id": model,
        "architecture": {"output_modalities": ["text"]},
        "pricing": {"prompt": prompt, "completion": completion},
        **extra,
    }


def solar_row():
    return openrouter_row(
        KILO_SOLAR_ID, isFree=True, canonical_slug=KILO_SOLAR_ID, inference_provider_ids=["upstage"],
        architecture={"input_modalities": ["text"], "output_modalities": ["text"]},
        pricing={"prompt": "0", "completion": "0", "request": "0", "input_cache_read": "0"},
    )


class RefreshTests(unittest.TestCase):
    def test_generated_catalog_links_back_to_the_root_readme(self):
        document = model_document({}, ["openrouter"], {}, {})
        self.assertIn("](../README.md)", document)

    def test_navigation_distinguishes_provider_icons_from_model_family_icons(self):
        channel = {
            "id": "groq", "name": "GroqCloud", "group": "recurring", "offer": "Free tier",
            "models": ["@cf/google/gemma-4-31b-it", "openai/gpt-oss-20b", "stealth/glyph-cluster"],
            "sources": {"Docs": "https://example.test/docs"}, "base_url": "https://example.test/v1",
            "access": "API key", "verified_on": "2026-12-04",
        }
        providers = {"groq": {"file": "groq.png"}}
        models = {"gemma": {"file": "gemma.png"}, "openai": {"file": "openai.png"}}
        document = navigation([channel], {}, NOW, providers, models)
        self.assertIn('assets/provider-icons/groq.png', document)
        self.assertIn('assets/model-icons/gemma.png', document)
        self.assertIn('assets/model-icons/openai.png', document)
        self.assertIn('`stealth/glyph-cluster`', document)
        self.assertEqual(document.count('assets/model-icons/'), 2)

    def test_catalog_uses_relative_links_for_logos_and_preserves_model_ids(self):
        snapshot = {"openrouter": {"checked_on": "2026-12-04", "models": [
            {"id": "z-ai/glm-5.3:free"}, {"id": "unknown/experimental:free"},
        ]}}
        providers = {"openrouter": {"file": "openrouter.png"}}
        models = {"glm": {"file": "glm.png"}}
        document = model_document(snapshot, ["openrouter"], providers, models)
        self.assertIn('../assets/provider-icons/openrouter.png', document)
        self.assertIn('../assets/model-icons/glm.png', document)
        self.assertIn('`z-ai/glm-5.3:free`', document)
        self.assertIn('\n- `unknown/experimental:free`', document)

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

    def test_solar_requires_exact_kilo_route_and_upstage_text_only(self):
        row = solar_row()
        self.assertEqual(collect_models("openrouter", {"data": [row]}, NOW), [])
        for edit in (
            {"id": "upstage/solar-mini-4-5"}, {"id": "other/solar-mini-4-5-free"},
            {"canonical_slug": "upstage/solar-mini-4-5"}, {"autoRouting": {"models": ["other"]}},
            {"inference_provider_ids": ["upstage", "other"]}, {"isAlias": True}, {"alias_target": "upstage/solar-mini-4-5"}, {"isFree": False},
            {"architecture": {"input_modalities": ["text"], "output_modalities": ["image"]}},
        ):
            with self.subTest(edit=edit):
                self.assertEqual(collect_models("kilo", {"data": [{**row, **edit}]}, NOW), [])

    def test_solar_promotion_uses_earliest_expiry_including_exact_boundary(self):
        before = datetime.fromisoformat("2026-12-21T07:59:59+08:00")
        end = datetime.fromisoformat("2026-12-21T08:00:00+08:00")
        for upstream in (None, "2027-01-01", "2026-12-20T23:59:59Z"):
            data = {"data": [{**solar_row(), "expiration_date": upstream}]}
            with self.subTest(upstream=upstream):
                expected = [] if upstream == "2026-12-20T23:59:59Z" else [
                    {"id": "upstage/solar-mini-4-5-free", "expires_at": "2026-12-21T00:00:00Z"},
                ]
                self.assertEqual(collect_models("kilo", data, before), expected)
                self.assertEqual(collect_models("kilo", data, end), [])
                self.assertEqual(keep_active(expected, end), [])

    def test_solar_is_removed_if_prices_change_or_cannot_be_confirmed(self):
        row = solar_row()
        valid = openrouter_row("vendor/yes:free", isFree=True)
        previous = {"checked_on": "2026-12-03", "models": collect_models("kilo", {"data": [row, valid]}, NOW)}
        for change in ({"prompt": "1"}, {"completion": "0.01"}, {"request": "1"}, {"image": "0.01"},
                       {"input_cache_read": "0.1"}, {"request": False}, {"request": None}):
            paid = {**row, "pricing": {**row["pricing"], **change}}
            for rows in ([paid, valid], [row, paid, valid]):
                with self.subTest(change=change, duplicate=len(rows) > 2):
                    snapshot, error = refresh_one("kilo", previous, NOW, lambda url: {"data": rows})
                    self.assertIsNone(error)
                    self.assertEqual(snapshot["models"], [{"id": valid["id"]}])
        del row["pricing"]["request"]
        self.assertEqual(collect_models("kilo", {"data": [row]}, NOW), [])
        snapshot, error = refresh_one("kilo", previous, NOW, lambda url: {"data": []})
        self.assertTrue(error)
        self.assertEqual(snapshot["models"], [{"id": valid["id"]}])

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

    def test_exosai_requires_explicit_free_chat_routes_and_excludes_community_hosts(self):
        row = {
            "deprecated": False,
            "maintenance": False,
            "coding_only": False,
            "access": {"billing_mode": "free"},
            "rate_group": "free",
            "capabilities": {"chat": True},
            "pricing": {
                "inputPer1M": 0,
                "outputPer1M": 0,
                "basis": "explicit",
                "known": True,
            },
        }
        rows = [
            {**row, "id": "ready-unsuffixed"},
            {**row, "id": "ready:free"},
            {**row, "id": "paid", "access": {"billing_mode": "metered"}},
            {**row, "id": "no-access", "access": None},
            {**row, "id": "paid-group", "rate_group": "paid"},
            {**row, "id": "paid-input", "pricing": {**row["pricing"], "inputPer1M": 0.1}},
            {**row, "id": "unknown-price", "pricing": {**row["pricing"], "known": False}},
            {**row, "id": "derived-price", "pricing": {**row["pricing"], "basis": "derived"}},
            {**row, "id": "deprecated", "deprecated": True},
            {**row, "id": "maintenance", "maintenance": True},
            {**row, "id": "coding-only", "coding_only": True},
            {**row, "id": "not-chat", "capabilities": {"chat": False}},
            {
                **row,
                "id": "community/private-host",
                "community": {"warning": "Prompts are sent to the contributor endpoint."},
            },
        ]
        payload = {"object": "list", "pricingEnabled": True, "data": rows}
        self.assertEqual(collect_models("exosai", payload, NOW), [
            {"id": "ready-unsuffixed"},
            {"id": "ready:free"},
        ])
        for malformed in (
            {"pricingEnabled": False},
            {"pricingEnabled": "true"},
            {"object": "catalog"},
        ):
            with self.subTest(fields=malformed), self.assertRaises(ValueError):
                collect_models("exosai", {**payload, **malformed}, NOW)

    def test_exosai_invalid_catalog_preserves_snapshot_but_valid_paid_catalog_clears_it(self):
        previous = {"checked_on": "2026-12-03", "models": [{"id": "model:free"}]}
        paid = {
            "id": "model:free",
            "deprecated": False,
            "maintenance": False,
            "coding_only": False,
            "access": {"billing_mode": "metered"},
            "rate_group": "paid",
            "capabilities": {"chat": True},
            "pricing": {
                "inputPer1M": 1,
                "outputPer1M": 1,
                "basis": "explicit",
                "known": True,
            },
        }
        payload = {"object": "list", "pricingEnabled": True}
        for malformed in ({"pricing": None}, {"pricing": {"inputPer1M": 0}}):
            with self.subTest(fields=malformed):
                snapshot, error = refresh_one("exosai", previous, NOW, lambda _url: {
                    **payload, "data": [{**paid, **malformed}],
                })
                self.assertEqual(snapshot, previous)
                self.assertTrue(error)
        snapshot, error = refresh_one("exosai", previous, NOW, lambda _url: {**payload, "data": [paid]})
        self.assertEqual(snapshot, {"checked_on": "2026-12-04", "models": []})
        self.assertIsNone(error)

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
