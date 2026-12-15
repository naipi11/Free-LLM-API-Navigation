from copy import deepcopy
from datetime import datetime, timezone
import unittest

from scripts.refresh import KILO_SOLAR_ID, KILO_SOLAR_OFFER
from scripts.verify_starnav import CheckError, approval_routes, candidates_at, check_chat, check_directory


NOW = datetime(2026, 12, 7, 2, 30, tzinfo=timezone.utc)
COMMIT = "a" * 40
APPROVED = "kilo:qwen/chat-example:free"
ADDITIONAL = "kilo:kilo-auto/free"
NO_CAPABILITIES = {"file": False, "image": False, "audio": False}


def model_entry(model, *, enabled):
    return {
        "id": model, "name": "Example", "provider": "Kilo", "capabilities": dict(NO_CAPABILITIES),
        "status": "available" if enabled else "unavailable", **({} if enabled else {"reason": "Pending review"}),
    }


class IntegrationCheckTests(unittest.TestCase):
    def setUp(self):
        self.providers = [
            {"id": "kilo", "group": "recurring", "verified_on": "2026-12-06", "models": [], "use_live_examples": True},
            {"id": "demo-trial", "group": "evaluation", "verified_on": "2026-12-06", "models": ["free-with-credit"]},
            {"id": "expired", "group": "recurring", "verified_on": "2026-12-06", "models": ["old"], "expires_at": "2026-12-07"},
        ]
        self.feeds = {"kilo": {"checked_on": "2026-12-07", "models": [
            {"id": "qwen/chat-example:free"}, {"id": "kilo-auto/free"},
            {"id": "qwen/removed:free", "expires_at": "2026-12-07T02:00:00Z"},
        ]}}
        self.directory = {"commit": COMMIT, "commitAt": "2026-12-07T02:25:00Z", "checkedAt": "2026-12-07T02:28:00Z",
                          "refreshFailed": False, "providers": deepcopy(self.providers), "feeds": deepcopy(self.feeds)}
        self.manifest = {"version": 1, "routes": [
            {"id": "qwen/chat-example:free", "reviewed_on": "2026-12-07", "evidence": ["https://kilo.ai/models/example"],
             "public_use": True, "zero_cost": True, "no_paid_fallback": True, "max_tokens": 512,
             "capabilities": dict(NO_CAPABILITIES)},
        ]}
        self.approvals = approval_routes(self.manifest, NOW)
        self.candidates = candidates_at(self.providers, self.feeds, NOW)

    def test_directory_matches_every_route_and_review_date(self):
        self.assertEqual(check_directory(self.directory, COMMIT, self.providers, self.feeds, NOW), ({"kilo": "2026-12-07"}, 3))
        self.directory["feeds"]["kilo"]["models"][0]["id"] = "qwen/new:free"
        with self.assertRaisesRegex(CheckError, "model feed data differ"):
            check_directory(self.directory, COMMIT, self.providers, self.feeds, NOW)
        self.directory["feeds"] = deepcopy(self.feeds)
        self.directory["providers"][0]["verified_on"] = "2026-12-05"
        with self.assertRaisesRegex(CheckError, "provider data differ"):
            check_directory(self.directory, COMMIT, self.providers, self.feeds, NOW)

    def test_stale_fetch_and_stale_matched_feed_are_distinct_failures(self):
        self.directory["checkedAt"] = "2026-12-07T02:10:00Z"
        with self.assertRaisesRegex(CheckError, "last fetch timestamp is stale"):
            check_directory(self.directory, COMMIT, self.providers, self.feeds, NOW)
        self.directory["checkedAt"] = "2026-12-07T02:29:00Z"
        self.feeds["kilo"]["checked_on"] = self.directory["feeds"]["kilo"]["checked_on"] = "2026-12-05"
        with self.assertRaisesRegex(CheckError, "snapshot is older than yesterday"):
            check_directory(self.directory, COMMIT, self.providers, self.feeds, NOW)

    def test_migrated_chat_covers_only_active_recurring_models(self):
        self.assertEqual(self.candidates, {APPROVED, ADDITIONAL})
        chat = {"commit": COMMIT, "approvalVersion": 1,
                "models": [model_entry(APPROVED, enabled=True), model_entry(ADDITIONAL, enabled=False)]}
        self.assertEqual(check_chat(chat, COMMIT, self.candidates, self.approvals, require_policy=True), (1, 1, 1, 0))
        chat["models"].append(model_entry("kilo:qwen/removed:free", enabled=False))
        with self.assertRaisesRegex(CheckError, "outside the current recurring directory"):
            check_chat(chat, COMMIT, self.candidates, self.approvals)

    def test_migration_requires_review_and_limits_advertised_capabilities(self):
        chat = {"commit": COMMIT, "approvalVersion": 1,
                "models": [model_entry(APPROVED, enabled=True), model_entry(ADDITIONAL, enabled=True)]}
        with self.assertRaisesRegex(CheckError, "unapproved"):
            check_chat(chat, COMMIT, self.candidates, self.approvals)
        chat["models"][1] = model_entry(ADDITIONAL, enabled=False)
        chat["models"][0]["capabilities"]["image"] = True
        with self.assertRaisesRegex(CheckError, "unapproved capabilities"):
            check_chat(chat, COMMIT, self.candidates, self.approvals)

    def test_legacy_transition_is_nonblocking_until_required(self):
        chat = {"commit": COMMIT, "models": [model_entry(APPROVED, enabled=True), model_entry(ADDITIONAL, enabled=True)]}
        self.assertEqual(check_chat(chat, COMMIT, self.candidates, self.approvals), (2, 0, None, 1))
        with self.assertRaisesRegex(CheckError, "expected approval schema"):
            check_chat(chat, COMMIT, self.candidates, self.approvals, require_policy=True)
        chat["approvalVersion"] = None
        with self.assertRaisesRegex(CheckError, "expected approval schema"):
            check_chat(chat, COMMIT, self.candidates, self.approvals)

    def test_empty_published_approvals_require_all_routes_to_be_unavailable(self):
        approvals = approval_routes({"version": 1, "routes": []}, NOW)
        chat = {"commit": COMMIT, "approvalVersion": 1,
                "models": [model_entry(APPROVED, enabled=False), model_entry(ADDITIONAL, enabled=False)]}
        self.assertEqual(check_chat(chat, COMMIT, self.candidates, approvals, require_policy=True), (0, 2, 1, 0))
        with self.assertRaisesRegex(CheckError, "No approved chat route is available"):
            check_chat(chat, COMMIT, self.candidates, self.approvals, require_policy=True)
        chat["models"][0] = model_entry(APPROVED, enabled=True)
        with self.assertRaisesRegex(CheckError, "unapproved"):
            check_chat(chat, COMMIT, self.candidates, approvals, require_policy=True)

    def test_manifest_rejects_unofficial_evidence_and_tool_only_routes(self):
        self.manifest["routes"][0]["evidence"] = ["https://kilo.ai.example.org/models/example"]
        with self.assertRaisesRegex(CheckError, "official Kilo HTTPS"):
            approval_routes(self.manifest, NOW)
        self.manifest["routes"][0]["evidence"] = ["https://kilo.ai/models/example"]
        self.manifest["routes"][0]["id"] = "scaledown/toolcall:free"
        with self.assertRaisesRegex(CheckError, "does not support direct chat"):
            approval_routes(self.manifest, NOW)

    def test_reviewed_solar_is_text_only_and_stops_at_the_cutoff(self):
        route = self.manifest["routes"][0]
        route.update(id=KILO_SOLAR_ID, evidence=[KILO_SOLAR_OFFER])
        entry = {"id": KILO_SOLAR_ID, "expires_at": "2026-12-21T00:00:00Z"}
        feed = {"kilo": {"models": [entry]}}
        before = datetime.fromisoformat("2026-12-20T23:59:59+00:00")
        end = datetime.fromisoformat("2026-12-21T00:00:00+00:00")
        chat = {"commit": COMMIT, "approvalVersion": 1, "models": [model_entry(f"kilo:{KILO_SOLAR_ID}", enabled=True)]}
        candidates = candidates_at(self.providers, feed, before)
        self.assertEqual(check_chat(chat, COMMIT, candidates, approval_routes(self.manifest, before)), (1, 0, 1, 0))
        self.assertEqual(candidates_at(self.providers, feed, end), set())
        self.assertEqual(approval_routes(self.manifest, end), {})
        empty = {**chat, "models": []}
        self.assertEqual(check_chat(empty, COMMIT, set(), approval_routes(self.manifest, before)), (0, 0, 1, 0))
        with self.assertRaisesRegex(CheckError, "unapproved"):
            check_chat(chat, COMMIT, candidates, approval_routes(self.manifest, end))
        for field in ("audio", "image"):
            route["capabilities"][field] = True
            with self.assertRaisesRegex(CheckError, "text only"):
                approval_routes(self.manifest, before)
            route["capabilities"][field] = False
        for wrong in ("upstage/solar-mini-4-5", "vendor/free-free", "other/solar-mini-4-5-free"):
            route["id"] = wrong
            with self.assertRaisesRegex(CheckError, "Invalid or duplicate"):
                approval_routes(self.manifest, before)

    def test_solar_snapshot_needs_a_bounded_expiration(self):
        for expiry in (None, "2026-12-21T00:00:01Z"):
            self.feeds["kilo"]["models"] = [{"id": KILO_SOLAR_ID, "expires_at": expiry}]
            self.directory["feeds"] = deepcopy(self.feeds)
            with self.assertRaisesRegex(CheckError, "Solar promotion"):
                check_directory(self.directory, COMMIT, self.providers, self.feeds, NOW)
