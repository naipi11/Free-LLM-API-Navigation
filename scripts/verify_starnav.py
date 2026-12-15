"""Verify the public StarNav catalog and chat metadata using GET requests only."""

import argparse
from datetime import date, datetime, timedelta, timezone
import json
import re
import subprocess
import sys
import time
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

from scripts.refresh import BEIJING, FEEDS, KILO_SOLAR_END, KILO_SOLAR_ID, KILO_SOLAR_OFFER, keep_active


ROOT = Path(__file__).resolve().parents[1]
REPOSITORY = "naipi11/Free-LLM-API-Navigation"
API = f"https://api.github.com/repos/{REPOSITORY}"
RAW = f"https://raw.githubusercontent.com/{REPOSITORY}"
STAR_NAV = "https://starnav.naipi11.xyz"
SHA = re.compile(r"[a-f0-9]{40}\Z")
CAPABILITIES = {"file", "image", "audio"}
APPROVAL_FILE = "data/starnav-chat-approved.json"
APPROVAL_FIELDS = {"id", "reviewed_on", "evidence", "public_use", "zero_cost", "no_paid_fallback", "max_tokens", "capabilities"}
KILO_EVIDENCE_HOSTS = {"kilo.ai", "www.kilo.ai", "docs.kilo.ai", "api.kilo.ai", "ai-gateway.kilo.ai"}
KILO_ID = re.compile(r"[a-z0-9._-]+/[a-z0-9._-]+:free\Z")
TOOL_ONLY = re.compile(r"(?:^|[._-])tool[._-]?(?:calls?|only)(?=$|[._-])")
MAX_BYTES = 2 * 1024 * 1024
MAX_CHECK_AGE = timedelta(minutes=15)
CLOCK_SKEW = timedelta(minutes=5)


class CheckError(ValueError):
    """A public endpoint has not caught up or failed the policy checks."""


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, request, fp, code, message, headers, newurl):
        return None


def require(condition, message):
    if not condition:
        raise CheckError(message)


def request_json(url, *, optional=False):
    request = Request(url, method="GET", headers={
        "Accept": "application/json",
        "Cache-Control": "no-cache",
        "User-Agent": "Free-LLM-API-Navigation-StarNav-Check/1.0",
    })
    try:
        with build_opener(NoRedirect).open(request, timeout=10) as response:
            body = response.read(MAX_BYTES + 1)
    except HTTPError as error:
        if optional and error.code == 404:
            return None
        raise CheckError(f"GET {urlsplit(url).path} returned HTTP {error.code}") from None
    except (TimeoutError, URLError, OSError):
        raise CheckError(f"GET {urlsplit(url).path} could not be completed") from None
    require(len(body) <= MAX_BYTES, f"GET {urlsplit(url).path} exceeded the response limit")
    try:
        return json.loads(body)
    except (UnicodeError, ValueError):
        raise CheckError(f"GET {urlsplit(url).path} did not return JSON") from None


def repository_head():
    ref = request_json(f"{API}/git/ref/heads/main")
    object_ = ref.get("object") if isinstance(ref, dict) and ref.get("ref") == "refs/heads/main" else None
    commit = object_.get("sha") if isinstance(object_, dict) and object_.get("type") == "commit" else None
    require(isinstance(commit, str) and SHA.fullmatch(commit), "GitHub returned an invalid main reference")
    return commit


def source_data(commit, checkout):
    if commit == checkout:
        parts = []
        for file in ("data/providers.json", "data/model-catalog.json", APPROVAL_FILE):
            result = subprocess.run(["git", "show", f"{commit}:{file}"], cwd=ROOT, capture_output=True, check=False)
            if result.returncode and file == APPROVAL_FILE:
                parts.append(None)
            else:
                require(result.returncode == 0, f"Missing pinned source data: {file}")
                parts.append(json.loads(result.stdout))
        return tuple(parts)
    # During a concurrent refresh, pin each read to the same new default-branch commit.
    prefix = f"{RAW}/{commit}"
    return (
        request_json(f"{prefix}/data/providers.json"),
        request_json(f"{prefix}/data/model-catalog.json"),
        request_json(f"{prefix}/{APPROVAL_FILE}", optional=True),
    )


def checked_date(value, today, context):
    require(isinstance(value, str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}", value), f"Invalid {context} date")
    try:
        parsed = date.fromisoformat(value)
    except ValueError:
        raise CheckError(f"Invalid {context} date") from None
    require(parsed <= today, f"The {context} date is in the future")
    return parsed


def checked_instant(value, context):
    require(isinstance(value, str), f"Missing {context} timestamp")
    try:
        parsed = datetime.fromisoformat(value)
        require(parsed.utcoffset() is not None, f"Missing time zone in {context} timestamp")
        return parsed
    except ValueError:
        raise CheckError(f"Invalid {context} timestamp") from None


def same_json(actual, expected):
    return json.dumps(actual, sort_keys=True) == json.dumps(expected, sort_keys=True)


def check_directory(actual, commit, providers, feeds, now):
    require(isinstance(providers, list) and providers and isinstance(feeds, dict), "Invalid pinned GitHub data")
    require(isinstance(actual, dict) and actual.get("commit") == commit, "StarNav catalog has not reached the pinned main commit")
    require(actual.get("refreshFailed") is False, "StarNav reports a catalog refresh failure")
    checked = checked_instant(actual.get("checkedAt"), "StarNav last fetch")
    require(now - MAX_CHECK_AGE < checked <= now + CLOCK_SKEW, "StarNav last fetch timestamp is stale or in the future")
    if actual.get("commitAt") is not None:
        require(checked_instant(actual["commitAt"], "GitHub commit") <= now + CLOCK_SKEW, "GitHub commit timestamp is in the future")
    require(same_json(actual.get("providers"), providers), "StarNav provider data differ from GitHub at the same commit")
    require(same_json(actual.get("feeds"), feeds), "StarNav model feed data differ from GitHub at the same commit")
    today = now.astimezone(BEIJING).date()
    for provider in providers:
        checked_date(provider.get("verified_on"), today, "provider review")
    active_feeds = {provider["id"] for provider in keep_active(providers, now)}.intersection(FEEDS)
    require(active_feeds.issubset(feeds), "An active official feed has no snapshot in the source repository")
    status = {}
    for name, feed in feeds.items():
        feed_date = checked_date(feed.get("checked_on"), today, f"{name} feed")
        if name == "kilo":
            for row in feed["models"]:
                if row["id"] == KILO_SOLAR_ID:
                    require(checked_instant(row.get("expires_at"), "Solar promotion") <= KILO_SOLAR_END,
                            "Solar promotion exceeds the reviewed end date")
        if name in active_feeds:
            require(feed_date >= today - timedelta(days=1), f"The {name} feed snapshot is older than yesterday in UTC+08:00")
        status[name] = feed_date.isoformat()
    models = sum(len(feed["models"]) for feed in feeds.values())
    return status, models


def candidates_at(providers, feeds, now):
    candidates = set()
    for provider in keep_active(providers, now):
        if provider["group"] != "recurring":
            continue
        provider_id = provider["id"]
        if provider_id in feeds:
            model_ids = [row["id"] for row in keep_active(feeds[provider_id]["models"], now)]
        elif provider.get("use_live_examples"):
            model_ids = []
        else:
            model_ids = provider["models"]
        candidates.update(f"{provider_id}:{model_id}" for model_id in model_ids)
    return candidates


def official_evidence(url):
    if url == KILO_SOLAR_OFFER:
        return True
    if not isinstance(url, str) or not url.startswith("https://") or len(url) > 2048 or re.search(r"[\s\x00-\x1f\x7f\\]", url):
        return False
    try:
        parts = urlsplit(url)
        return parts.hostname in KILO_EVIDENCE_HOSTS and parts.username is None and parts.password is None and parts.port in (None, 443)
    except ValueError:
        return False


def approval_routes(manifest, now):
    if manifest is None:
        return None
    require(isinstance(manifest, dict) and set(manifest) == {"version", "routes"}
            and type(manifest["version"]) is int and manifest["version"] == 1
            and isinstance(manifest["routes"], list) and len(manifest["routes"]) <= 32, "Invalid StarNav approval schema in GitHub")
    routes = {}
    for route in manifest["routes"]:
        require(isinstance(route, dict) and set(route) == APPROVAL_FIELDS, "Invalid reviewed route")
        model = route["id"]
        require(isinstance(model, str) and len(model) <= 160 and
                (model in {"kilo-auto/free", KILO_SOLAR_ID} or KILO_ID.fullmatch(model)) and model not in routes,
                "Invalid or duplicate reviewed Kilo model ID")
        if model != "kilo-auto/free":
            owner, name = model.removesuffix(":free").split("/")
            require(owner not in {".", "..", "kilo-free"} and name not in {".", ".."} and not TOOL_ONLY.search(name),
                    "A reviewed Kilo route does not support direct chat")
        checked_date(route.get("reviewed_on"), now.astimezone(BEIJING).date(), "route review")
        require(all(route.get(flag) is True for flag in ("public_use", "zero_cost", "no_paid_fallback")),
                "A reviewed route is missing an approval flag")
        require(type(route.get("max_tokens")) is int and 16 <= route["max_tokens"] <= 2048, "Invalid reviewed output limit")
        evidence = route.get("evidence")
        require(isinstance(evidence, list) and 0 < len(evidence) <= 16 and all(map(official_evidence, evidence)),
                "A reviewed route is missing official Kilo HTTPS evidence")
        flags = route.get("capabilities")
        require(isinstance(flags, dict) and set(flags) == CAPABILITIES and all(type(value) is bool for value in flags.values()),
                "Invalid reviewed capability flags")
        if model == KILO_SOLAR_ID:
            require(not flags["image"] and not flags["audio"], "Solar Mini 4.5 supports text only")
        routes[model] = flags
    if now >= KILO_SOLAR_END:
        routes.pop(KILO_SOLAR_ID, None)
    return routes


def check_chat(actual, commit, candidates, approvals, *, require_policy=False):
    require(isinstance(actual, dict) and actual.get("commit") == commit, "StarNav chat has not reached the pinned main commit")
    approval_version = actual.get("approvalVersion")
    if "approvalVersion" in actual or require_policy:
        require(type(approval_version) is int and approval_version == 1 and approvals is not None, "StarNav did not report the expected approval schema")
    require(isinstance(actual.get("models"), list), "Missing public chat model list")
    available, unavailable = set(), set()
    for model in actual["models"]:
        require(isinstance(model, dict) and isinstance(model.get("id"), str), "Invalid public chat model")
        public_id = model["id"]
        require(public_id in candidates and public_id not in available and public_id not in unavailable,
                "StarNav lists a duplicate chat entry or a model outside the current recurring directory")
        require(isinstance(model.get("name"), str) and model["name"].strip() and isinstance(model.get("provider"), str)
                and model["provider"].strip(), "A public chat entry is missing a label")
        flags = model.get("capabilities")
        require(isinstance(flags, dict) and set(flags) == CAPABILITIES and all(type(value) is bool for value in flags.values()),
                "Invalid public chat capability flags")
        if model.get("status") == "available":
            require(public_id.startswith("kilo:"), "A chat route outside the approved gateway is enabled")
            require(not model.get("reason"), "An enabled chat route still has an unavailability reason")
            if approval_version is not None:
                reviewed_flags = approvals.get(public_id.removeprefix("kilo:"))
                require(reviewed_flags is not None and reviewed_flags == flags,
                        "An enabled chat route is unapproved or advertises unapproved capabilities")
            available.add(public_id)
        else:
            require(model.get("status") == "unavailable" and isinstance(model.get("reason"), str)
                    and model["reason"].strip() and not any(flags.values()), "Invalid unavailable chat status or reason")
            unavailable.add(public_id)
    require(available | unavailable == candidates, "The public chat list does not cover the recurring directory candidates")
    # An expired or removed promotion cannot be served, even before the next manual review.
    solar_removed = approvals is not None and set(approvals) == {KILO_SOLAR_ID} and f"kilo:{KILO_SOLAR_ID}" not in candidates
    require(available or (approval_version == 1 and (approvals == {} or solar_removed)), "No approved chat route is available")
    legacy_extra = 0
    if approvals is not None:
        expected = {f"kilo:{model}" for model in approvals}.intersection(candidates)
        legacy_extra = len(available - expected) if approval_version is None else 0
    if approval_version is not None:
        require(available == expected, "Active reviewed chat routes are unexpectedly unavailable")
    return len(available), len(unavailable), approval_version, legacy_extra


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--require-chat-policy", action="store_true", help="Fail if the migrated approval metadata is missing")
    parser.add_argument("--wait-seconds", type=int, default=0, help="Retry while the paths update to the pinned version")
    parser.add_argument("--interval-seconds", type=int, default=20, help="Retry interval")
    args = parser.parse_args()
    if args.wait_seconds < 0 or args.interval_seconds < 1:
        parser.error("wait must be nonnegative; interval must be positive")
    checkout = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    require(SHA.fullmatch(checkout), "Invalid checkout commit")
    pinned = checkout
    cache = {}
    deadline = time.monotonic() + args.wait_seconds
    attempt = 0
    while True:
        attempt += 1
        try:
            actual = request_json(f"{STAR_NAV}/api/free-models")
            require(isinstance(actual, dict), "StarNav catalog did not return a JSON object")
            if actual.get("commit") != pinned or attempt == 1:
                pinned = repository_head()
            if pinned not in cache:
                cache[pinned] = source_data(pinned, checkout)
            providers, feeds, manifest = cache[pinned]
            now = datetime.now(timezone.utc)
            dates, route_count = check_directory(actual, pinned, providers, feeds, now)
            chat = request_json(f"{STAR_NAV}/api/chat/models")
            require(isinstance(chat, dict), "StarNav chat did not return a JSON object")
            if "chatApproval" in actual or "approvalVersion" in chat or args.require_chat_policy:
                require(manifest is not None and same_json(actual.get("chatApproval"), manifest),
                        "StarNav approval data differ from GitHub at the same commit")
            available, unavailable, version, legacy_extra = check_chat(chat, pinned, candidates_at(providers, feeds, now),
                approval_routes(manifest, now), require_policy=args.require_chat_policy)
            print(f"Verified {pinned}: {len(providers)} providers and {route_count} public routes in {len(feeds)} feeds.")
            print("Upstream feed dates (UTC+08:00): " + ", ".join(f"{name}={value}" for name, value in sorted(dates.items())))
            print(f"Chat: {available} enabled, {unavailable} unavailable; approval schema: {version or 'not advertised by the legacy endpoint'}.")
            if legacy_extra:
                print(f"Legacy compatibility: {legacy_extra} enabled routes are outside the new approval manifest; migrate to enforce it.")
            print("Generation calls: 0; quota consumption and enforcement were not tested.")
            return 0
        except (CheckError, OSError, ValueError, KeyError, TypeError) as error:
            print(f"Attempt {attempt}: {error}", file=sys.stderr, flush=True)
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                return 1
            time.sleep(min(remaining, args.interval_seconds))


if __name__ == "__main__":
    sys.exit(main())
