"""Build the public GitHub Pages directory from the repository catalog."""

import argparse
import json
import re
from datetime import datetime, timezone
from html import escape
from pathlib import Path
from shutil import copyfile
from xml.etree import ElementTree

from .i18n import GROUP_TITLES, RESOURCE_CATEGORY_TITLES, STRINGS, translated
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
LANGUAGE_PREFIX = {"en": "", "zh": "zh/"}
PAGE_SPECS = (
    ("", "home_title", "home_description"),
    ("free-models/", "models_title", "models_description"),
    ("no-api-key/", "anon_title", "anon_description"),
    ("free-ai-resources/", "resources_title", "resources_description"),
)
PLACEHOLDER = re.compile(r"(\{[a-z_]+\})")


def prose(text):
    return re.sub(r"`([^`]+)`", r"<code>\1</code>", escape(text))


def interpolate(template, **values):
    """Escape the literal template text and insert pre-rendered HTML values."""
    output = []
    for piece in PLACEHOLDER.split(template):
        if not piece:
            continue
        if piece.startswith("{") and piece.endswith("}"):
            output.append(str(values[piece[1:-1]]))
        else:
            output.append(escape(piece))
    return "".join(output)


def relative_href(page_path, target_path):
    """Return the relative href from a page directory to a site-root target."""
    up = "../" * page_path.count("/")
    if up:
        return f"{up}{target_path}"
    return target_path or "./"


class Context:
    """Language state for one generated page: strings and relative prefixes."""

    def __init__(self, language, page_path):
        self.language = language
        self.path = page_path
        self.text = STRINGS[language]
        self.base_path = LANGUAGE_PREFIX[language]
        self.root_prefix = relative_href(page_path, "")
        self.lang_prefix = "./" if page_path == self.base_path else "../"

    def entry(self, kind, entry_id, field, fallback):
        if self.language == "en":
            return fallback
        return translated(kind, entry_id, field, fallback=fallback)

    def label(self, kind, entry_id, field, label):
        if self.language == "en":
            return label
        return translated(kind, entry_id, field, label=label)


def html_page(context, title, description, content):
    text = context.text
    english_path = context.path.removeprefix(context.base_path)
    canonical = SITE_URL + context.path
    alternates = "".join(
        f'\n  <link rel="alternate" hreflang="{code}" href="{SITE_URL}{path}">'
        for code, path in (
            ("en", english_path),
            ("zh-Hans", f"zh/{english_path}"),
            ("x-default", english_path),
        )
    )
    if context.language == "en":
        switch_href = relative_href(context.path, f"zh/{english_path}")
    else:
        switch_href = relative_href(context.path, english_path)
    return f"""<!doctype html>
<html lang="{text['lang']}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{escape(title)}</title>
  <meta name="description" content="{escape(description)}">
  <link rel="canonical" href="{canonical}">{alternates}
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="{escape(text['brand'])}">
  <meta property="og:title" content="{escape(title)}">
  <meta property="og:description" content="{escape(description)}">
  <meta property="og:url" content="{canonical}">
  <meta property="og:image" content="{SITE_URL}assets/{HERO_IMAGE}">
  <meta property="og:image:alt" content="{escape(text['hero_alt'])}">
  <meta name="twitter:card" content="summary_large_image">
  <link rel="stylesheet" href="{context.root_prefix}catalog.css">
</head>
<body>
  <a class="skip-link" href="#main">{escape(text['skip'])}</a>
  <header class="site-header">
    <div class="shell">
      <a class="brand" href="{context.lang_prefix}">{escape(text['brand'])}</a>
      <nav aria-label="{escape(text['nav_label'])}">
        <a href="{context.lang_prefix}#providers">{escape(text['nav_providers'])}</a>
        <a href="{context.lang_prefix}free-models/">{escape(text['nav_models'])}</a>
        <a href="{context.lang_prefix}no-api-key/">{escape(text['nav_anonymous'])}</a>
        <a href="{context.lang_prefix}free-ai-resources/">{escape(text['nav_resources'])}</a>
        <a href="{REPO_URL}">GitHub</a>
      </nav>
      <a class="lang-switch" href="{switch_href}" lang="{text['switch_lang']}" hreflang="{text['switch_lang']}">{escape(text['switch_text'])}</a>
    </div>
  </header>
  <main class="shell" id="main">
{content}
  </main>
  <footer class="site-footer">
    <div class="shell">
      <a href="{REPO_URL}">{escape(text['footer_source'])}</a>
      <a href="{REPO_URL}/blob/main/docs/source-audit.md">{escape(text['footer_audit'])}</a>
      <a href="{REPO_URL}/blob/main/CONTRIBUTING.md">{escape(text['footer_contribute'])}</a>
    </div>
  </footer>
</body>
</html>
"""


def provider_card(context, provider, snapshots, icons):
    text = context.text
    key = provider["id"]
    icon = icons.get(key)
    image = ""
    if icon:
        image = (
            f'<img class="provider-icon" src="{context.root_prefix}assets/provider-icons/{icon["file"]}"'
            ' width="28" height="28" alt="" loading="lazy">'
        )
    models = provider["models"]
    if provider.get("use_live_examples"):
        models = [row["id"] for row in snapshots.get(key, {}).get("models", [])[:3]]
    examples = " ".join(f"<code>{escape(model)}</code>" for model in models) or escape(text["card_no_models"])
    sources = " ".join(
        f'<a href="{escape(url)}">{escape(context.label("providers", key, "sources", label))}</a>'
        for label, url in provider["sources"].items()
    )
    deadline = ""
    if provider.get("expires_at"):
        end = parse_expiry(provider["expires_at"]).astimezone(BEIJING)
        stamp = f"<time datetime=\"{end.isoformat()}\">{end:%Y-%m-%d %H:%M}</time>"
        deadline = f'<p class="verified">{interpolate(text["card_offer_ends"], when=stamp)}</p>'
    checked = provider["verified_on"]
    return f"""<article class="provider-card" id="{key}">
  <h3>{image}{escape(context.entry('providers', key, 'name', provider['name']))}</h3>
  <p class="offer">{prose(context.entry('providers', key, 'offer', provider['offer']))}</p>
  <dl>
    <dt>{escape(text['card_models'])}</dt><dd class="model-list">{examples}</dd>
    <dt>{escape(text['card_base_url'])}</dt><dd><code>{escape(provider['base_url'])}</code></dd>
    <dt>{escape(text['card_access'])}</dt><dd>{prose(context.entry('providers', key, 'access', provider['access']))}</dd>
  </dl>
  <div class="source-links">{sources}</div>
  <p class="verified">{interpolate(text['card_offer_checked'], when=f'<time datetime="{checked}">{checked}</time>')}</p>
  {deadline}
</article>"""


def home(context, providers, snapshots, icons):
    text = context.text
    titles = GROUPS if context.language == "en" else GROUP_TITLES
    sections = []
    for group in GROUPS:
        cards = "\n".join(
            provider_card(context, item, snapshots, icons)
            for item in providers
            if item["group"] == group
        )
        if cards:
            sections.append(
                f'<section class="directory-section" id="{group}"><h2>{escape(titles[group])}</h2>'
                f'<div class="directory-grid">\n{cards}\n</div></section>'
            )
    links = " ".join(
        f'<a href="#{group}">{escape(titles[group])}</a>'
        for group in GROUPS
        if any(item["group"] == group for item in providers)
    )
    count = sum(len(snapshot["models"]) for snapshot in snapshots.values())
    return f"""
    <section class="hero">
      <div class="hero-copy">
        <h1>{escape(text['home_h1'])}</h1>
        <p class="lede">{escape(text['home_lede'])}</p>
        <div class="actions"><a href="#providers">{escape(text['home_compare'])}</a><a href="{context.lang_prefix}no-api-key/">{escape(text['home_anonymous'])}</a></div>
      </div>
    </section>
    <p class="summary"><strong>{escape(text['home_providers'].format(count=len(providers)))}</strong> · <a href="{context.lang_prefix}free-models/">{escape(text['home_routes'].format(count=count))}</a> · <a href="{context.root_prefix}data/providers.json">{escape(text['home_data'])}</a></p>
    <section class="guide" id="providers" aria-labelledby="compare-heading">
      <h2 id="compare-heading">{escape(text['home_guide_h2'])}</h2>
      <p>{escape(text['home_guide_p'])}</p>
      <nav class="jump-links" aria-label="{escape(text['home_jump_label'])}">{links}</nav>
    </section>
    {''.join(sections)}"""


def model_catalog(context, snapshots):
    text = context.text
    sections = []
    for key, (name, url, _) in FEEDS.items():
        if key not in snapshots:
            continue
        snapshot = snapshots[key]
        checked = snapshot["checked_on"]
        rows = []
        for route in snapshot["models"]:
            expiry = ""
            if route.get("expires_at"):
                stamp = f'<time>{escape(route["expires_at"])}</time>'
                expiry = f' <span>{interpolate(text["models_expires"], when=stamp)}</span>'
            rows.append(f'<li><code>{escape(route["id"])}</code>{expiry}</li>')
        if rows:
            routes = f'<ul class="route-list">{"".join(rows)}</ul>'
        else:
            routes = f'<p>{escape(text["models_empty"])}</p>'
        sections.append(f"""<section class="route-section" id="{key}">
          <h2>{escape(name)}</h2>
          <p><a href="{escape(url)}">{escape(text['models_feed_api'])}</a> · <a href="{context.lang_prefix}#{key}">{escape(text['models_feed_plan'])}</a></p>
          <p class="verified">{interpolate(text['models_sync'], when=f'<time datetime="{checked}">{checked}</time>', count=len(rows))}</p>
          {routes}
        </section>""")
    return f"""
    <section class="guide">
      <h1>{escape(text['models_h1'])}</h1>
      <p class="lede">{escape(text['models_lede'])}</p>
      <p>{escape(text['models_note'])}</p>
      <p><a href="{context.root_prefix}data/model-catalog.json">{escape(text['models_download'])}</a> · <a href="{context.lang_prefix}#providers">{escape(text['models_compare'])}</a></p>
    </section>
    {''.join(sections)}"""


def anonymous_guide(context, providers):
    text = context.text
    entries = {item["id"]: item for item in providers}
    examples = []
    if "pollinations" in entries:
        endpoint = entries["pollinations"]["base_url"] + "/chat/completions"
        payload = json.dumps({"model": "openai-fast", "messages": [{"role": "user", "content": "Reply with exactly OK."}]})
        command = f"curl '{endpoint}' \\\n  -H 'Content-Type: application/json' \\\n  -d '{payload}'"
        offer = context.entry("providers", "pollinations", "offer", entries["pollinations"]["offer"])
        examples.append(f"""<section class="guide">
      <h2>Pollinations Classic</h2>
      <p>{prose(offer)}</p>
      <pre class="snippet"><code>{escape(command)}</code></pre>
      <p><a href="{context.lang_prefix}#pollinations">{escape(text['anon_pollinations_link'])}</a></p>
    </section>""")
    if "kilo" in entries:
        examples.append(f"""<section class="guide">
      <h2>Kilo Gateway</h2>
      <p>{escape(text['anon_kilo_p'])}</p>
      <p><a href="{context.lang_prefix}#kilo">{escape(text['anon_kilo_link'])}</a></p>
    </section>""")
    note = interpolate(
        text["anon_note"],
        link=f'<a href="{context.lang_prefix}#providers">{escape(text["anon_note_link"])}</a>',
    )
    return f"""
    <section class="guide">
      <h1>{escape(text['anon_h1'])}</h1>
      <p class="lede">{escape(text['anon_lede'])}</p>
      <p>{note}</p>
    </section>
    {''.join(examples)}"""


def resource_card(context, resource):
    text = context.text
    key = resource["id"]
    sources = " ".join(
        f'<a href="{escape(url)}">{escape(context.label("resources", key, "official_sources", label))}</a>'
        for label, url in resource["official_sources"].items()
    )
    deadline = ""
    if resource.get("expires_at"):
        end = parse_expiry(resource["expires_at"]).astimezone(BEIJING)
        stamp = f"<time datetime=\"{end.isoformat()}\">{end:%Y-%m-%d %H:%M}</time>"
        deadline = f'<p class="verified">{interpolate(text["card_offer_ends"], when=stamp)}</p>'
    discovery = interpolate(
        text["resource_discovery"],
        link=f'<a href="{escape(resource["discovery_source"])}">{escape(text["resource_discovery_link"])}</a>',
    )
    checked = resource["verified_on"]
    return f"""<article class="provider-card resource-card" id="{key}">
  <h3>{escape(context.entry('resources', key, 'name', resource['name']))}</h3>
  <p class="offer">{prose(context.entry('resources', key, 'offer', resource['offer']))}</p>
  <dl>
    <dt>{escape(text['resource_eligibility'])}</dt><dd>{prose(context.entry('resources', key, 'eligibility', resource['eligibility']))}</dd>
    <dt>{escape(text['resource_requirements'])}</dt><dd>{prose(context.entry('resources', key, 'requirements', resource['requirements']))}</dd>
  </dl>
  <h4>{escape(text['resource_sources'])}</h4>
  <div class="source-links">{sources}</div>
  <p class="verified">{discovery}</p>
  <p class="verified">{interpolate(text['card_offer_checked'], when=f'<time datetime="{checked}">{checked}</time>')}</p>
  {deadline}
</article>"""


def resources_page(context, resources):
    text = context.text
    titles = RESOURCE_CATEGORIES if context.language == "en" else RESOURCE_CATEGORY_TITLES
    sections = []
    for category in RESOURCE_CATEGORIES:
        cards = "\n".join(
            resource_card(context, item) for item in resources if item["category"] == category
        )
        if cards:
            sections.append(
                f'<section class="directory-section" id="{category}"><h2>{escape(titles[category])}</h2>'
                f'<div class="directory-grid">\n{cards}\n</div></section>'
            )
    links = " ".join(
        f'<a href="#{category}">{escape(titles[category])}</a>'
        for category in RESOURCE_CATEGORIES
        if any(item["category"] == category for item in resources)
    )
    return f"""
    <section class="hero">
      <div class="hero-copy">
        <h1>{escape(text['resources_h1'])}</h1>
        <p class="lede">{escape(text['resources_lede'])}</p>
      </div>
    </section>
    <section class="guide">
      <p>{escape(text['resources_note'])}</p>
      <p><a href="{context.root_prefix}data/free-ai-resources.json">{escape(text['resources_download'])}</a> · <a href="{context.lang_prefix}">{escape(text['resources_browse'])}</a></p>
      <nav class="jump-links" aria-label="{escape(text['resources_jump_label'])}">{links}</nav>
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
    builders = {
        "": lambda context: home(context, providers, snapshots, icons),
        "free-models/": lambda context: model_catalog(context, snapshots),
        "no-api-key/": lambda context: anonymous_guide(context, providers),
        "free-ai-resources/": lambda context: resources_page(context, resources),
    }
    sitemap = ElementTree.Element("urlset", xmlns="http://www.sitemaps.org/schemas/sitemap/0.9")
    for path, title_key, description_key in PAGE_SPECS:
        for language, language_prefix in LANGUAGE_PREFIX.items():
            page_path = language_prefix + path
            context = Context(language, page_path)
            folder = output / page_path
            folder.mkdir(parents=True, exist_ok=True)
            page = html_page(
                context,
                context.text[title_key],
                context.text[description_key],
                builders[path](context),
            )
            (folder / "index.html").write_text(page, encoding="utf-8", newline="\n")
            ElementTree.SubElement(ElementTree.SubElement(sitemap, "url"), "loc").text = SITE_URL + page_path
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
