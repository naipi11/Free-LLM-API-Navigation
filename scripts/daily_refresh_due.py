"""Check whether all active feeds have a successful snapshot for today."""

from datetime import datetime, timezone

from scripts.refresh import BEIJING, CHANNELS, FEEDS, SNAPSHOT, keep_active, read_json


def snapshot_is_current(channels, snapshot, now):
    today = now.astimezone(BEIJING).date().isoformat()
    active_ids = {provider["id"] for provider in keep_active(channels, now)}
    active_feeds = active_ids.intersection(FEEDS)
    return all(
        isinstance(snapshot.get(feed), dict)
        and snapshot[feed].get("checked_on") == today
        and isinstance(snapshot[feed].get("models"), list)
        for feed in active_feeds
    )


if __name__ == "__main__":
    try:
        current = snapshot_is_current(read_json(CHANNELS), read_json(SNAPSHOT), datetime.now(timezone.utc))
    except (KeyError, OSError, TypeError, ValueError, AttributeError):
        current = False
    print("current" if current else "due")
