from datetime import datetime, timezone
import unittest

from scripts.daily_refresh_due import snapshot_is_current


class DailyRefreshTests(unittest.TestCase):
    def test_dedupe_uses_the_beijing_date_not_the_runner_date(self):
        now = datetime(2026, 12, 6, 17, tzinfo=timezone.utc)
        channels = [{"id": "kilo"}, {"id": "openrouter"}]
        snapshot = {feed: {"checked_on": "2026-12-07", "models": []} for feed in ("kilo", "openrouter")}
        self.assertTrue(snapshot_is_current(channels, snapshot, now))
        snapshot["kilo"]["checked_on"] = "2026-12-06"
        self.assertFalse(snapshot_is_current(channels, snapshot, now))
        del snapshot["kilo"]
        self.assertFalse(snapshot_is_current(channels, snapshot, now))

    def test_expired_providers_and_non_feed_examples_do_not_block_skip(self):
        now = datetime(2026, 12, 6, 17, tzinfo=timezone.utc)
        channels = [{"id": "kilo", "expires_at": "2026-12-07T01:00:00+08:00"}, {"id": "anthropic"}]
        self.assertTrue(snapshot_is_current(channels, {}, now))
