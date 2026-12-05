"""Sync official public model catalogs and generate the API directory."""

import argparse
import json
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation
from pathlib import Path
from urllib.error import URLError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen


ROOT = Path(__file__).resolve().parents[1]
CHANNELS = ROOT / "data" / "providers.json"
SNAPSHOT = ROOT / "data" / "model-catalog.json"
BEIJING = timezone(timedelta(hours=8))
MAX_BYTES = 8 * 1024 * 1024
MODEL_ID = re.compile(r"[A-Za-z0-9_~@][A-Za-z0-9/_.:+@~-]{0,159}\Z")
FEEDS = {
    "openrouter": ("OpenRouter", "https://openrouter.ai/api/v1/models", "[Free routes](https://openrouter.ai/collections/free-models/)"),
    "kilo": ("Kilo Gateway", "https://ai-gateway.kilo.ai/api/v1/models", "[Free routes](https://kilo.ai/docs/gateway/usage-and-billing)"),
    "bazaarlink": ("BazaarLink", "https://api.bazaarlink.ai/v1/models", "[Free routes](https://bazaarlink.ai/en/docs)"),
    "vercel": ("Vercel AI Gateway", "https://ai-gateway.vercel.sh/v1/models", "[Zero-price promotions](https://vercel.com/ai-gateway/models?features=free)"),
    "requesty": ("Requesty", "https://router.requesty.ai/v1/models", "[Free routes](https://www.requesty.ai/models/free)"),
    "xkiro": ("xKiro", "https://api.xkiro.com/v1/models", "[Free-tier pricing](https://docs.xkiro.com/models/pricing/)"),
    "exosai": ("ExosAI", "https://api.exosai.tech/api/pricing", "[Free billing](https://docs.exosai.tech/credits-and-billing)"),
}
GROUPS = {
    "recurring": "Ongoing free plans",
    "evaluation": "Developer access and trial credits",
    "promotion": "Limited-time offers and public betas",
}
MODEL_FAMILIES = {
    "aion": r"aion-",
    "claude": r"claude-",
    "cohere": r"command(?:-|$)|(?:tiny-)?aya-|north-",
    "deepseek": r"deepseek-",
    "doubao": r"doubao-",
    "ernie": r"ernie-",
    "gemini": r"gemini-",
    "gemma": r"gemma-",
    "glm": r"glm-",
    "grok": r"grok-",
    "hunyuan": r"hunyuan(?:-|$)|hy\d+(?:[-.:]|$)",
    "internai": r"intern(?:lm|-[a-z0-9])",
    "kimi": r"kimi-|moonshot-",
    "liquid": r"lfm-?\d",
    "llama": r"llama-",
    "minimax": r"minimax-",
    "mistral": r"mistral-|ministral-|mixtral-|codestral-",
    "nvidia": r"nemotron-",
    "openai": r"(?:openai\.)?gpt-|o[134](?:[-:.]|$)",
    "particle": r"particle-",
    "perplexity": r"sonar(?:[-:.]|$)",
    "qwen": r"qwen(?:\d|-)",
    "recursive": r"flint(?:[-:.]|$)",
    "reflection": r"beam(?:[-:.]|$)",
    "sensenova": r"sensenova-",
    "spark": r"spark-",
    "typhoon": r"typhoon-",
    "xing": r"xing\d",
}
MODEL_ALIASES = {
    "openrouter/free": "openrouter",
    "kilo-auto/free": "kilo",
    "scaledown/toolcall": "scaledown",
}


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def fetch_json(url):
    request = Request(url, headers={"Accept": "application/json", "User-Agent": "Free-LLM-API-Navigation/1.0"})
    with urlopen(request, timeout=20) as response:
        if response.headers.get_content_type() != "application/json":
            raise ValueError("The API response was not JSON")
        if urlsplit(response.url).hostname != urlsplit(url).hostname:
            raise ValueError("The API redirected to a different host")
        body = response.read(MAX_BYTES + 1)
    if len(body) > MAX_BYTES:
        raise ValueError("The API response exceeded the size limit")
    return json.loads(body)


def parse_expiry(value):
    if not isinstance(value, str):
        raise ValueError("The expiration must be an ISO date or a timestamp with a time zone")
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        return datetime.fromisoformat(value).replace(tzinfo=timezone.utc)
    instant = datetime.fromisoformat(value)
    if instant.utcoffset() is None:
        raise ValueError("The expiration timestamp is missing a time zone")
    return instant


def keep_active(entries, now):
    return [entry for entry in entries if not entry.get("expires_at") or parse_expiry(entry["expires_at"]) > now]


def zero(value):
    if value is None or isinstance(value, bool):
        return False
    try:
        return Decimal(str(value)) == 0
    except InvalidOperation:
        return False


def price_bands(feed, row):
    pricing = row.get("pricing")
    if feed == "requesty":
        if isinstance(pricing, list) and pricing and all(isinstance(band, dict) for band in pricing):
            return [row, *pricing]
        return []
    return [pricing] if isinstance(pricing, dict) else []


def free_route(feed, row):
    if feed == "vercel":
        return row.get("type") == "language"
    if feed == "xkiro":
        return row.get("modality") == "chat" and row.get("access_tier") == "free"
    if feed == "requesty":
        return row.get("api") == "chat" and row.get("supports_output_text") is True
    output = (row.get("architecture") or {}).get("output_modalities") or []
    free_alias = {"openrouter": "openrouter/free", "kilo": "kilo-auto/free", "bazaarlink": "auto:free"}[feed]
    model = row["id"]
    if "text" not in output or not (model.endswith(":free") or model == free_alias):
        return False
    return feed != "kilo" or row.get("isFree") is True


def collect_exosai_models(rows):
    required = {"model_name", "quota_type", "model_price", "enable_groups", "supported_endpoint_types"}
    models = set()
    for row in rows:
        if (
            not isinstance(row, dict)
            or not required <= row.keys()
            or not isinstance(row["model_name"], str)
            or type(row["quota_type"]) is not int
            or type(row["model_price"]) not in (int, float)
            or not isinstance(row["enable_groups"], list)
            or not isinstance(row["supported_endpoint_types"], list)
        ):
            raise ValueError("The ExosAI public pricing catalog is missing expected model fields")
        model = row["model_name"]
        # Fixed request prices use quota_type 1. Billing expressions can override model_price.
        if (
            MODEL_ID.fullmatch(model)
            and row["quota_type"] == 1
            and zero(row["model_price"])
            and row.get("billing_mode", "") in ("", "ratio")
            and not row.get("billing_expr")
            and "default" in row["enable_groups"]
            and "openai" in row["supported_endpoint_types"]
        ):
            models.add(model)
    return [{"id": model} for model in sorted(models, key=str.casefold)]


def collect_models(feed, payload, now):
    rows = payload.get("data") if isinstance(payload, dict) else None
    if not isinstance(rows, list) or not rows:
        raise ValueError("The catalog data array is empty or missing")
    if feed == "exosai":
        if payload.get("success") is not True:
            raise ValueError("The ExosAI pricing catalog reported an error")
        groups = payload.get("usable_group")
        if not isinstance(groups, dict) or not isinstance(groups.get("default"), str) or not groups["default"].strip():
            raise ValueError("The ExosAI pricing catalog is missing the default group")
        return collect_exosai_models(rows)

    input_key, output_key = {
        "requesty": ("input_price", "output_price"),
        "vercel": ("input", "output"),
        "xkiro": ("input", "output"),
    }.get(feed, ("prompt", "completion"))
    if not all(isinstance(row, dict) and isinstance(row.get("id"), str) for row in rows):
        raise ValueError("A catalog entry is missing a model ID")
    if not any(input_key in price and output_key in price for row in rows for price in price_bands(feed, row)):
        raise ValueError("The catalog is missing recognized input or output pricing fields")
    route_fields = {
        "openrouter": "architecture", "kilo": "isFree", "bazaarlink": "architecture",
        "xkiro": "access_tier", "requesty": "api", "vercel": "type",
    }
    if not any(route_fields[feed] in row for row in rows):
        raise ValueError("The catalog is missing the expected route type field")

    models = {}
    for row in rows:
        model = row["id"]
        if not MODEL_ID.fullmatch(model):
            continue
        limits = price_bands(feed, row)
        if not free_route(feed, row) or not limits:
            continue
        if not all(zero(price.get(input_key)) and zero(price.get(output_key)) for price in limits):
            continue
        entry = {"id": model}
        if row.get("expiration_date"):
            expiry = parse_expiry(row["expiration_date"])
            entry["expires_at"] = expiry.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")
        if model in models and models[model] != entry:
            raise ValueError("A model has conflicting expiration dates")
        models[model] = entry
    return keep_active([models[model] for model in sorted(models, key=str.casefold)], now)


def refresh_one(feed, previous, now, fetch=fetch_json):
    _, url, _ = FEEDS[feed]
    try:
        models = collect_models(feed, fetch(url), now)
    except (URLError, OSError, ValueError, TypeError, AttributeError) as error:
        if not previous:
            return None, str(error)
        return {**previous, "models": keep_active(previous["models"], now)}, str(error)
    return {"checked_on": now.astimezone(BEIJING).date().isoformat(), "models": models}, None


def validate_channels(channels):
    known = set()
    for item in channels:
        if not re.fullmatch(r"[a-z0-9-]+", item["id"]) or item["id"] in known:
            raise ValueError(f"Invalid or duplicate provider ID {item['id']}")
        known.add(item["id"])
        if item["group"] not in GROUPS or not item["sources"]:
            raise ValueError(f"Provider {item['id']} is missing a valid group or official source links")
        for model in item["models"]:
            if not MODEL_ID.fullmatch(model):
                raise ValueError(f"Invalid model ID {model}")
        for url in (item["base_url"], *item["sources"].values()):
            if urlsplit(url).scheme != "https" or not urlsplit(url).hostname:
                raise ValueError(f"Links for provider {item['id']} must use HTTPS")
        if item.get("expires_at"):
            parse_expiry(item["expires_at"])


def cell(value):
    return str(value).replace("|", "\\|").replace("\n", " ")


def read_icons(kind):
    icons = read_json(ROOT / "data" / f"{kind}-icons.json")
    folder = ROOT / "assets" / f"{kind}-icons"
    for key, icon in icons.items():
        filename = icon["file"]
        if not re.fullmatch(r"[a-z0-9-]+\.png", filename) or not (folder / filename).is_file():
            raise ValueError(f"Missing or invalid {kind} icon for {key}")
    return icons


def icon_markup(icons, key, folder):
    icon = icons.get(key)
    if icon is None:
        return ""
    return f'<img src="{folder}/{icon["file"]}" width="18" height="18" alt=""> '


def model_markup(model, icons, folder, provider=None):
    normalized_id = model.casefold().split(":", 1)[0]
    name = normalized_id.rsplit("/", 1)[-1].removeprefix("coding-")
    family = MODEL_ALIASES.get(normalized_id)
    if provider == "spark" and name == "lite":
        family = "spark"
    elif family is None and not normalized_id.startswith("stealth/"):
        family = next((brand for brand, pattern in MODEL_FAMILIES.items() if re.match(pattern, name)), None)
    return icon_markup(icons, family, folder) + f"`{model}`"


def navigation(channels, snapshots, now, provider_icons, model_icons):
    active = keep_active(channels, now)
    parts = [
        f"The directory lists **{len(active)} providers**. Each row shows when the offer was last checked against official sources (UTC+08:00).",
        "",
    ]
    for group, title in GROUPS.items():
        parts.extend([f"## {title}", "", "| Provider | Free allowance and eligibility | Example model IDs | Official sources | Last checked |", "| --- | --- | --- | --- | --- |"])
        for item in (entry for entry in active if entry["group"] == group):
            models = list(item["models"])
            if item.get("use_live_examples"):
                live = snapshots.get(item["id"], {}).get("models", [])
                models = [entry["id"] for entry in live[:3]]
            display = ", ".join(model_markup(model, model_icons, "assets/model-icons", item["id"]) for model in models)
            display = display or "See the official catalog"
            quota = item["offer"]
            if item.get("expires_at"):
                deadline = parse_expiry(item["expires_at"]).astimezone(BEIJING)
                quota = f"{quota.rstrip('.')}. Offer ends {deadline:%Y-%m-%d %H:%M} (UTC+08:00)."
            links = " · ".join(f"[{label}]({url})" for label, url in item["sources"].items())
            icon = icon_markup(provider_icons, item["id"], "assets/provider-icons")
            columns = [f"{icon}[{item['name']}](#api-{item['id']})", quota, display, links, item["verified_on"]]
            parts.append("| " + " | ".join(map(cell, columns)) + " |")
        parts.append("")
    parts.extend(["## API endpoints", "", "| Provider | Base URL | Access requirements |", "| --- | --- | --- |"])
    for item in active:
        icon = icon_markup(provider_icons, item["id"], "assets/provider-icons")
        parts.append(f"| <a id=\"api-{item['id']}\"></a>{icon}{cell(item['name'])} | `{item['base_url']}` | {cell(item['access'])} |")
    return "\n".join(parts) + "\n"


def model_document(snapshots, active_feeds, provider_icons, model_icons):
    parts = [
        "# Zero-price model catalog", "",
        "This catalog lists public text routes with documented free access and zero usage prices. Depending on the provider, both token prices or the per-request price must be zero.",
        "The [provider directory](../README.md) covers quotas, access requirements, and tool fees. The same model can appear under multiple providers. The sync checks public catalog data and records no inference results.", "",
    ]
    for key in active_feeds:
        name, url, rules = FEEDS[key]
        snapshot = snapshots.get(key)
        icon = icon_markup(provider_icons, key, "../assets/provider-icons")
        parts.extend([f"## {icon}{name}", "", f"[Official catalog API]({url}) · {rules}", ""])
        if snapshot is None:
            parts.extend(["No catalog snapshot is available yet.", ""])
            continue
        models = snapshot["models"]
        parts.extend([f"Last successful sync on {snapshot['checked_on']} (UTC+08:00). Matching routes: {len(models)}.", ""])
        for entry in models:
            expiry = f" · Expires {entry['expires_at']}" if entry.get("expires_at") else ""
            display = model_markup(entry["id"], model_icons, "../assets/model-icons", key)
            parts.append(f"- {display}{expiry}")
        if not models:
            parts.append("This snapshot has no qualifying routes.")
        parts.append("")
    return "\n".join(parts)


def update_file(path, text, check):
    if path.exists() and path.read_text(encoding="utf-8") == text:
        return True
    if check:
        print(f"Regenerate {path.relative_to(ROOT)}", file=sys.stderr)
        return False
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text(text, encoding="utf-8", newline="\n")
    temp.replace(path)
    return True


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--render", action="store_true", help="Generate the directory from the existing snapshot")
    mode.add_argument("--check", action="store_true", help="Check generated files without writing changes")
    args = parser.parse_args()
    now = datetime.now(timezone.utc)
    channels = read_json(CHANNELS)
    validate_channels(channels)
    provider_icons = read_icons("provider")
    model_icons = read_icons("model")
    active_channels = {entry["id"] for entry in keep_active(channels, now)}
    active_feeds = [key for key in FEEDS if key in active_channels]
    snapshots = read_json(SNAPSHOT) if SNAPSHOT.exists() else {}
    snapshots = {key: {**entry, "models": keep_active(entry["models"], now)} for key, entry in snapshots.items() if key in active_feeds}
    errors = []
    if active_feeds and not args.render and not args.check:
        with ThreadPoolExecutor(max_workers=len(active_feeds)) as pool:
            jobs = {key: pool.submit(refresh_one, key, snapshots.get(key), now) for key in active_feeds}
            for key, job in jobs.items():
                result, error = job.result()
                if result is not None:
                    snapshots[key] = result
                if error:
                    errors.append(f"{key} ({error})")
                if result is not None:
                    print(f"{key} has {len(result['models'])} routes as of the last successful sync on {result['checked_on']}")

    readme = ROOT / "README.md"
    original = readme.read_text(encoding="utf-8")
    start, end = "<!-- provider directory start -->", "<!-- provider directory end -->"
    before, after_start = original.split(start)
    _, after = after_start.split(end)
    outputs = {
        SNAPSHOT: json.dumps(snapshots, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        ROOT / "docs" / "model-catalog.md": model_document(snapshots, active_feeds, provider_icons, model_icons),
        readme: before + start + "\n\n" + navigation(channels, snapshots, now, provider_icons, model_icons) + "\n" + end + after,
    }
    results = [update_file(path, text, args.check) for path, text in outputs.items()]
    for error in errors:
        print(f"Catalog sync failed for {error}. Keeping the last valid snapshot if available.", file=sys.stderr)
    return int(not all(results) or bool(errors))


if __name__ == "__main__":
    sys.exit(main())
