"""Build the public GitHub Pages directory from the repository catalog."""

import argparse
import json
import re
from datetime import datetime, timezone
from html import escape
from pathlib import Path
from shutil import copyfile
from xml.etree import ElementTree

from .refresh import (
    BEIJING,
    CHANNELS,
    FEEDS,
    GROUPS,
    RESOURCE_CATEGORIES,
    RESOURCES,
    ROOT,
    SNAPSHOT,
    keep_active,
    parse_expiry,
    read_icons,
    read_json,
    validate_channels,
    validate_resources,
)


SITE_URL = "https://naipi11.github.io/Free-LLM-API-Navigation/"
REPO_URL = "https://github.com/naipi11/Free-LLM-API-Navigation"
HERO_IMAGE = "global-api-network-brands.jpg"


def prose(text):
    return re.sub(r"`([^`]+)`", r"<code>\1</code>", escape(text))


def html_page(path, title, description, content):
    prefix = "../" if path else "./"
    canonical = SITE_URL + path
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{escape(title)}</title>
  <meta name="description" content="{escape(description)}">
  <link rel="canonical" href="{canonical}">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="Free LLM API Navigation">
  <meta property="og:title" content="{escape(title)}">
  <meta property="og:description" content="{escape(description)}">
  <meta property="og:url" content="{canonical}">
  <meta property="og:image" content="{SITE_URL}assets/{HERO_IMAGE}">
  <meta property="og:image:alt" content="A globe surrounded by AI model and developer marks">
  <meta name="twitter:card" content="summary_large_image">
  <link rel="stylesheet" href="{prefix}catalog.css">
</head>
<body>
  <a class="skip-link" href="#main">Skip to content</a>
  <header class="site-header">
    <div class="shell">
      <a class="brand" href="{prefix}">Free LLM API Navigation</a>
      <nav aria-label="Main navigation">
        <a href="{prefix}#providers">Providers</a>
        <a href="{prefix}free-models/">Zero-price models</a>
        <a href="{prefix}no-api-key/">No API key</a>
        <a href="{prefix}free-ai-resources/">Free AI resources</a>
        <a href="{REPO_URL}">GitHub</a>
      </nav>
    </div>
  </header>
  <main class="shell" id="main">
{content}
  </main>
  <footer class="site-footer">
    <div class="shell">
      <a href="{REPO_URL}">Source on GitHub</a>
      <a href="{REPO_URL}/blob/main/docs/source-audit.md">Verification sources</a>
      <a href="{REPO_URL}/blob/main/CONTRIBUTING.md">Contribute an update</a>
    </div>
  </footer>
</body>
</html>
"""


def provider_card(provider, snapshots, icons):
    key = provider["id"]
    icon = icons.get(key)
    image = f'<img class="provider-icon" src="assets/provider-icons/{icon["file"]}" width="28" height="28" alt="" loading="lazy">' if icon else ""
    models = provider["models"]
    if provider.get("use_live_examples"):
        models = [row["id"] for row in snapshots.get(key, {}).get("models", [])[:3]]
    examples = " ".join(f"<code>{escape(model)}</code>" for model in models) or "See the official model catalog."
    sources = " ".join(f'<a href="{escape(url)}">{escape(label)}</a>' for label, url in provider["sources"].items())
    deadline = ""
    if provider.get("expires_at"):
        end = parse_expiry(provider["expires_at"]).astimezone(BEIJING)
        deadline = f'<p class="verified">Offer ends <time datetime="{end.isoformat()}">{end:%Y-%m-%d %H:%M}</time> (UTC+08:00).</p>'
    checked = provider["verified_on"]
    return f"""<article class="provider-card" id="{key}">
  <h3>{image}{escape(provider['name'])}</h3>
  <p class="offer">{prose(provider['offer'])}</p>
  <dl>
    <dt>Example model IDs</dt><dd class="model-list">{examples}</dd>
    <dt>API base URL</dt><dd><code>{escape(provider['base_url'])}</code></dd>
    <dt>Access</dt><dd>{prose(provider['access'])}</dd>
  </dl>
  <div class="source-links">{sources}</div>
  <p class="verified">Offer checked <time datetime="{checked}">{checked}</time> (UTC+08:00).</p>
  {deadline}
</article>"""


def home(providers, snapshots, icons):
    sections = []
    for group, title in GROUPS.items():
        cards = "\n".join(provider_card(item, snapshots, icons) for item in providers if item["group"] == group)
        if cards:
            sections.append(f'<section class="directory-section" id="{group}"><h2>{title}</h2><div class="directory-grid">\n{cards}\n</div></section>')
    links = " ".join(f'<a href="#{group}">{title}</a>' for group, title in GROUPS.items() if any(item["group"] == group for item in providers))
    count = sum(len(snapshot["models"]) for snapshot in snapshots.values())
    return f"""
    <section class="hero">
      <div class="hero-copy">
        <h1>Free LLM API Directory</h1>
        <p class="lede">Compare hosted large language model APIs by free allowance, model ID, API base URL, and account requirements.</p>
        <div class="actions"><a href="#providers">Compare APIs</a><a href="no-api-key/">Try an API without a key</a></div>
      </div>
    </section>
    <p class="summary"><strong>{len(providers)} providers</strong> · <a href="free-models/">{count} zero-price routes in public catalogs</a> · <a href="data/providers.json">Provider data (JSON)</a></p>
    <section class="guide" id="providers" aria-labelledby="compare-heading">
      <h2 id="compare-heading">Compare free plans and trial credits</h2>
      <p>Start with ongoing free plans for a recurring quota. Check developer trials for one-time credits and limited offers for expiration dates. Review each provider's region, signup, and payment requirements before making a request.</p>
      <nav class="jump-links" aria-label="Offer types">{links}</nav>
    </section>
    {''.join(sections)}"""


def model_catalog(snapshots):
    sections = []
    for key, (name, url, _) in FEEDS.items():
        if key not in snapshots:
            continue
        snapshot = snapshots[key]
        checked = snapshot["checked_on"]
        rows = []
        for route in snapshot["models"]:
            expiry = f' <span>Expires <time>{escape(route["expires_at"])}</time></span>' if route.get("expires_at") else ""
            rows.append(f'<li><code>{escape(route["id"])}</code>{expiry}</li>')
        routes = f'<ul class="route-list">{"".join(rows)}</ul>' if rows else '<p>No qualifying routes in this snapshot.</p>'
        sections.append(f"""<section class="route-section" id="{key}">
          <h2>{escape(name)}</h2>
          <p><a href="{escape(url)}">Official catalog API</a> · <a href="../#{key}">Free plan and access requirements</a></p>
          <p class="verified">Last successful sync <time datetime="{checked}">{checked}</time> (UTC+08:00). {len(rows)} routes.</p>
          {routes}
        </section>""")
    return f"""
    <section class="guide">
      <h1>Zero-price LLM API Models</h1>
      <p class="lede">Find exact model IDs from public AI provider catalogs. Entries have zero token prices or a zero per-request price and meet the provider's published free-route rules.</p>
      <p>Free routes can still require an account or API key. A model can appear through multiple providers, and availability is subject to provider limits.</p>
      <p><a href="../data/model-catalog.json">Download the model catalog (JSON)</a> · <a href="../#providers">Compare provider allowances</a></p>
    </section>
    {''.join(sections)}"""


def anonymous_guide(providers):
    entries = {item["id"]: item for item in providers}
    examples = []
    if "pollinations" in entries:
        endpoint = entries["pollinations"]["base_url"] + "/chat/completions"
        payload = json.dumps({"model": "openai-fast", "messages": [{"role": "user", "content": "Reply with exactly OK."}]})
        command = f"curl '{endpoint}' \\\n  -H 'Content-Type: application/json' \\\n  -d '{payload}'"
        examples.append(f"""<section class="guide">
      <h2>Pollinations Classic</h2>
      <p>{prose(entries['pollinations']['offer'])}</p>
      <pre class="snippet"><code>{escape(command)}</code></pre>
      <p><a href="../#pollinations">Pollinations limits and official sources</a></p>
    </section>""")
    if "kilo" in entries:
        examples.append("""<section class="guide">
      <h2>Kilo Gateway</h2>
      <p>Use a documented free model with Kilo Gateway's OpenAI-compatible Chat Completions endpoint. The provider applies a shared per-IP hourly limit to free requests.</p>
      <p><a href="../#kilo">Kilo model examples and official access rules</a></p>
    </section>""")
    return f"""
    <section class="guide">
      <h1>Free LLM APIs Without an API Key</h1>
      <p class="lede">Try a hosted language model through an anonymous Chat Completions endpoint. These providers document free public access within their rate limits.</p>
      <p>For an ongoing project, check the full <a href="../#providers">free API provider directory</a> for authenticated tiers and higher quotas.</p>
    </section>
    {''.join(examples)}"""


def resource_card(resource):
    sources = " ".join(
        f'<a href="{escape(url)}">{escape(label)}</a>'
        for label, url in resource["official_sources"].items()
    )
    deadline = ""
    if resource.get("expires_at"):
        end = parse_expiry(resource["expires_at"]).astimezone(BEIJING)
        deadline = f'<p class="verified">Offer ends <time datetime="{end.isoformat()}">{end:%Y-%m-%d %H:%M}</time> (UTC+08:00).</p>'
    return f"""<article class="provider-card resource-card" id="{resource['id']}">
  <h3>{escape(resource['name'])}</h3>
  <p class="offer">{prose(resource['offer'])}</p>
  <dl>
    <dt>Eligibility</dt><dd>{prose(resource['eligibility'])}</dd>
    <dt>Account, card, and region requirements</dt><dd>{prose(resource['requirements'])}</dd>
  </dl>
  <h4>Official sources</h4>
  <div class="source-links">{sources}</div>
  <p class="verified">Discovery source: <a href="{escape(resource['discovery_source'])}">VibeFather free AI list</a></p>
  <p class="verified">Offer checked <time datetime="{resource['verified_on']}">{resource['verified_on']}</time> (UTC+08:00).</p>
  {deadline}
</article>"""


def resources_page(resources):
    sections = []
    for category, title in RESOURCE_CATEGORIES.items():
        cards = "\n".join(resource_card(item) for item in resources if item["category"] == category)
        if cards:
            sections.append(
                f'<section class="directory-section" id="{category}"><h2>{title}</h2>'
                f'<div class="directory-grid">\n{cards}\n</div></section>'
            )
    links = " ".join(
        f'<a href="#{category}">{title}</a>'
        for category, title in RESOURCE_CATEGORIES.items()
        if any(item["category"] == category for item in resources)
    )
    return f"""
    <section class="hero">
      <div class="hero-copy">
        <h1>Free AI Resources</h1>
        <p class="lede">Find free AI coding tools, chat products, creative tools, cloud compute, and startup or student grants. These offers are separate from the hosted LLM API directory.</p>
      </div>
    </section>
    <section class="guide">
      <p>Every entry links to current official sources. Quotas can change by account, region, or promotion. This page records public offers and does not establish account entitlement.</p>
      <p><a href="../data/free-ai-resources.json">Download the resource directory (JSON)</a> · <a href="../">Browse hosted LLM APIs</a></p>
      <nav class="jump-links" aria-label="Resource categories">{links}</nav>
    </section>
    {''.join(sections)}"""


def build(output, now):
    providers = read_json(CHANNELS)
    validate_channels(providers)
    providers = keep_active(providers, now)
    resources = keep_active(validate_resources(read_json(RESOURCES)), now)
    active = {item["id"] for item in providers}
    snapshots = {
        key: {**snapshot, "models": keep_active(snapshot["models"], now)}
        for key, snapshot in read_json(SNAPSHOT).items() if key in active and key in FEEDS
    }
    icons = read_icons("provider")
    pages = {
        "": ("Free LLM API Directory | Quotas, Models and Access", "Compare free LLM APIs, OpenAI-compatible endpoints, model IDs, rate limits, trial credits, and account requirements. Each offer links to official sources.", home(providers, snapshots, icons)),
        "free-models/": ("Zero-Price LLM API Models | Free LLM API Navigation", "Browse zero-price LLM API routes with exact model IDs, official catalogs, access requirements, and downloadable JSON.", model_catalog(snapshots)),
        "no-api-key/": ("Free LLM APIs Without an API Key | Free LLM API Navigation", "Try an anonymous free LLM API without signing up or adding a payment card. Compare limits and run an OpenAI-compatible Chat Completions example.", anonymous_guide(providers)),
        "free-ai-resources/": ("Free AI Resources | Free LLM API Navigation", "Browse verified free AI coding tools, chat products, creative tools, cloud compute, and startup or student grants.", resources_page(resources)),
    }
    sitemap = ElementTree.Element("urlset", xmlns="http://www.sitemaps.org/schemas/sitemap/0.9")
    for path, page in pages.items():
        folder = output / path
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "index.html").write_text(html_page(path, *page), encoding="utf-8", newline="\n")
        ElementTree.SubElement(ElementTree.SubElement(sitemap, "url"), "loc").text = SITE_URL + path
    ElementTree.indent(sitemap, space="  ")
    ElementTree.ElementTree(sitemap).write(output / "sitemap.xml", encoding="utf-8", xml_declaration=True)

    (output / "data").mkdir(exist_ok=True)
    for name, data in {
        "providers": providers,
        "model-catalog": snapshots,
        "free-ai-resources": resources,
    }.items():
        (output / "data" / f"{name}.json").write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    (output / "assets" / "provider-icons").mkdir(parents=True, exist_ok=True)
    for filename in (
        "catalog.css",
        "60ed19b7dc6443cf93b25e1fa1611490.txt",
        "google8a818d879b347e83.html",
    ):
        copyfile(ROOT / "site" / filename, output / filename)
    copyfile(ROOT / "assets" / HERO_IMAGE, output / "assets" / HERO_IMAGE)
    for key in active & icons.keys():
        asset = Path("assets/provider-icons") / icons[key]["file"]
        copyfile(ROOT / asset, output / asset)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    build(args.output, datetime.now(timezone.utc))


if __name__ == "__main__":
    main()
