"""同步官方公开模型目录并生成中文导航。"""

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
CHANNELS = ROOT / "数据" / "渠道.json"
SNAPSHOT = ROOT / "数据" / "模型目录.json"
BEIJING = timezone(timedelta(hours=8))
MAX_BYTES = 8 * 1024 * 1024
MODEL_ID = re.compile(r"[A-Za-z0-9_~@][A-Za-z0-9/_.:+@~-]{0,159}\Z")
FEEDS = {
    "openrouter": ("OpenRouter", "https://openrouter.ai/api/v1/models", "[免费路由规则](https://openrouter.ai/collections/free-models/)"),
    "kilo": ("Kilo Gateway", "https://ai-gateway.kilo.ai/api/v1/models", "[免费路由规则](https://kilo.ai/docs/gateway/usage-and-billing)"),
    "bazaarlink": ("BazaarLink", "https://api.bazaarlink.ai/v1/models", "[免费路由规则](https://bazaarlink.ai/en/docs)"),
    "vercel": ("Vercel AI Gateway", "https://ai-gateway.vercel.sh/v1/models", "[零价促销](https://vercel.com/ai-gateway/models?features=free)"),
    "requesty": ("Requesty", "https://router.requesty.ai/v1/models", "[免费路由规则](https://www.requesty.ai/models/free)"),
    "xkiro": ("xKiro", "https://api.xkiro.com/v1/models", "[免费档价格](https://docs.xkiro.com/models/pricing/)"),
    "exosai": ("ExosAI", "https://api.exosai.tech/v1/catalog", "[免费路由规则](https://exosai.tech/free-ai-api)"),
}
GROUPS = {
    "recurring": "常设免费",
    "evaluation": "开发与试用额度",
    "promotion": "当前限时与公测",
}


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def fetch_json(url):
    request = Request(url, headers={"Accept": "application/json", "User-Agent": "Free-LLM-API-Navigation/1.0"})
    with urlopen(request, timeout=20) as response:
        if response.headers.get_content_type() != "application/json":
            raise ValueError("API 返回非 JSON 内容")
        if urlsplit(response.url).hostname != urlsplit(url).hostname:
            raise ValueError("API 重定向至其他主机")
        body = response.read(MAX_BYTES + 1)
    if len(body) > MAX_BYTES:
        raise ValueError("API 响应超出读取上限")
    return json.loads(body)


def parse_expiry(value):
    if not isinstance(value, str):
        raise ValueError("截止时间须为带时区的 ISO 时间")
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        return datetime.fromisoformat(value).replace(tzinfo=timezone.utc)
    instant = datetime.fromisoformat(value)
    if instant.utcoffset() is None:
        raise ValueError("截止时间缺少时区")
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
    if feed == "exosai":
        access = row.get("access") or {}
        pricing = row.get("pricing") or {}
        return (
            (row.get("capabilities") or {}).get("chat") is True
            and row.get("deprecated") is False
            and row.get("maintenance") is False
            and access.get("billing_mode") == "free"
            and zero(access.get("min_balance_usd"))
            and pricing.get("known") is True
            and pricing.get("basis") == "explicit"
        )

    output = (row.get("architecture") or {}).get("output_modalities") or []
    free_alias = {"openrouter": "openrouter/free", "kilo": "kilo-auto/free", "bazaarlink": "auto:free"}[feed]
    model = row["id"]
    if "text" not in output or not (model.endswith(":free") or model == free_alias):
        return False
    return feed != "kilo" or row.get("isFree") is True


def collect_models(feed, payload, now):
    rows = payload.get("data") if isinstance(payload, dict) else None
    if not isinstance(rows, list) or not rows:
        raise ValueError("目录为空或缺少 data 数组")

    input_key, output_key = {
        "requesty": ("input_price", "output_price"),
        "exosai": ("inputPer1M", "outputPer1M"),
        "vercel": ("input", "output"),
        "xkiro": ("input", "output"),
    }.get(feed, ("prompt", "completion"))
    if not all(isinstance(row, dict) and isinstance(row.get("id"), str) for row in rows):
        raise ValueError("目录条目缺少模型 ID")
    if not any(input_key in price and output_key in price for row in rows for price in price_bands(feed, row)):
        raise ValueError("目录缺少已知输入或输出价格字段")
    route_fields = {
        "openrouter": "architecture", "kilo": "isFree", "bazaarlink": "architecture",
        "xkiro": "access_tier", "requesty": "api", "vercel": "type", "exosai": "access",
    }
    if not any(route_fields[feed] in row for row in rows):
        raise ValueError("目录缺少已知路由类型字段")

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
            raise ValueError("同一模型含有冲突的截止时间")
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
            raise ValueError(f"渠道 ID 无效或重复：{item['id']}")
        known.add(item["id"])
        if item["group"] not in GROUPS or not item["sources"]:
            raise ValueError(f"渠道缺少有效分组或官方链接：{item['id']}")
        for model in item["models"]:
            if not MODEL_ID.fullmatch(model):
                raise ValueError(f"无效的模型 ID：{model}")
        for url in (item["base_url"], *item["sources"].values()):
            if urlsplit(url).scheme != "https" or not urlsplit(url).hostname:
                raise ValueError(f"渠道链接必须为 HTTPS：{item['id']}")
        if item.get("expires_at"):
            parse_expiry(item["expires_at"])


def cell(value):
    return str(value).replace("|", "\\|").replace("\n", " ")


def navigation(channels, snapshots, now):
    active = keep_active(channels, now)
    parts = [f"当前收录 **{len(active)} 个渠道**。各行标注官方条款的最近核对日期（北京时间）。", ""]
    for group, title in GROUPS.items():
        parts.extend([f"## {title}", "", "| 渠道 | 免费条件与额度 | 模型 ID 示例 | 官方入口 | 核对日期 |", "| --- | --- | --- | --- | --- |"])
        for item in (entry for entry in active if entry["group"] == group):
            models = list(item["models"])
            if item.get("use_live_examples"):
                live = snapshots.get(item["id"], {}).get("models", [])
                models = [entry["id"] for entry in live[:3]]
            display = "、".join(f"`{model}`" for model in models) or "见官方目录"
            quota = item["offer"]
            if item.get("expires_at"):
                quota += "。截止 " + parse_expiry(item["expires_at"]).astimezone(BEIJING).strftime("%Y-%m-%d %H:%M 北京时间")
            links = " · ".join(f"[{label}]({url})" for label, url in item["sources"].items())
            columns = [f"[{item['name']}](#api-{item['id']})", quota, display, links, item["verified_on"]]
            parts.append("| " + " | ".join(map(cell, columns)) + " |")
        parts.append("")
    parts.extend(["## API 接入地址", "", "| 渠道 | Base URL | 接入方式 |", "| --- | --- | --- |"])
    for item in active:
        parts.append(f"| <a id=\"api-{item['id']}\"></a>{cell(item['name'])} | `{item['base_url']}` | {cell(item['access'])} |")
    return "\n".join(parts) + "\n"


def model_document(snapshots, active_feeds):
    parts = [
        "# 零价模型目录", "",
        "本页来自渠道公开的官方 API，按渠道列出符合免费路由规则、文本输出且输入和输出价格均为零的模型。",
        "免费档额度、接入方式和工具费用见[渠道导航](README.md)。同一模型由多个渠道提供时会分别列出。公开目录核对不代表已发起推理调用。", "",
    ]
    for key in active_feeds:
        name, url, rules = FEEDS[key]
        snapshot = snapshots.get(key)
        parts.extend([f"## {name}", "", f"[官方目录 API]({url}) · {rules}", ""])
        if snapshot is None:
            parts.extend(["暂无可用快照。", ""])
            continue
        models = snapshot["models"]
        parts.extend([f"最近一次成功读取于 {snapshot['checked_on']}（北京时间），匹配 {len(models)} 项。", ""])
        for entry in models:
            expiry = f" · 截止 {entry['expires_at']}" if entry.get("expires_at") else ""
            parts.append(f"- `{entry['id']}`{expiry}")
        if not models:
            parts.append("该次目录中没有符合条件的条目。")
        parts.append("")
    return "\n".join(parts)


def update_file(path, text, check):
    if path.exists() and path.read_text(encoding="utf-8") == text:
        return True
    if check:
        print(f"需重新生成：{path.relative_to(ROOT)}", file=sys.stderr)
        return False
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text(text, encoding="utf-8", newline="\n")
    temp.replace(path)
    return True


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--render", action="store_true", help="使用现有快照生成导航")
    mode.add_argument("--check", action="store_true", help="验证生成文件是否最新，不写入文件")
    args = parser.parse_args()
    now = datetime.now(timezone.utc)
    channels = read_json(CHANNELS)
    validate_channels(channels)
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
                    errors.append(f"{key}：{error}")
                if result is not None:
                    print(f"{key}：{len(result['models'])} 项，最近成功读取 {result['checked_on']}")

    readme = ROOT / "README.md"
    original = readme.read_text(encoding="utf-8")
    start, end = "<!-- 渠道目录开始 -->", "<!-- 渠道目录结束 -->"
    before, after_start = original.split(start)
    _, after = after_start.split(end)
    outputs = {
        SNAPSHOT: json.dumps(snapshots, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        ROOT / "模型目录.md": model_document(snapshots, active_feeds),
        readme: before + start + "\n\n" + navigation(channels, snapshots, now) + "\n" + end + after,
    }
    results = [update_file(path, text, args.check) for path, text in outputs.items()]
    for error in errors:
        print(f"目录读取失败，沿用上一份有效结果（如有）：{error}", file=sys.stderr)
    return int(not all(results) or bool(errors))


if __name__ == "__main__":
    sys.exit(main())
