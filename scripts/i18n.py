"""Chinese translation layer for the public directory site.

The English catalog files stay authoritative. This module adds the Simplified
Chinese interface strings and the per-entry Chinese prose that the site
generator uses when it renders the ``zh`` mirror of the directory.
"""

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
TRANSLATIONS_FILE = ROOT / "data" / "translations-zh-hans.json"
TRANSLATIONS = json.loads(TRANSLATIONS_FILE.read_text(encoding="utf-8"))

GROUP_TITLES = {
    "recurring": "持续免费套餐",
    "evaluation": "开发者试用与赠送额度",
    "promotion": "限时优惠与公测",
}

RESOURCE_CATEGORY_TITLES = {
    "coding": "AI 编程工具",
    "chat": "AI 对话与检索",
    "creative": "AI 创作工具",
    "compute": "云服务与算力",
    "grants": "初创与学生资助",
}

STRINGS = {
    "en": {
        "lang": "en",
        "brand": "Free LLM API Navigation",
        "skip": "Skip to content",
        "nav_label": "Main navigation",
        "nav_providers": "Providers",
        "nav_models": "Zero-price models",
        "nav_anonymous": "No API key",
        "nav_resources": "Free AI resources",
        "switch_text": "中文",
        "switch_lang": "zh-Hans",
        "footer_source": "Source on GitHub",
        "footer_audit": "Verification sources",
        "footer_contribute": "Contribute an update",
        "hero_alt": "A globe surrounded by AI model and developer marks",
        "card_models": "Example model IDs",
        "card_base_url": "API base URL",
        "card_access": "Access",
        "card_no_models": "See the official model catalog.",
        "card_offer_ends": "Offer ends {when} (UTC+08:00).",
        "card_offer_checked": "Offer checked {when} (UTC+08:00).",
        "home_title": "Free LLM API Directory | Quotas, Models and Access",
        "home_description": "Compare free LLM APIs, OpenAI-compatible endpoints, model IDs, rate limits, trial credits, and account requirements. Each offer links to official sources.",
        "home_h1": "Free LLM API Directory",
        "home_lede": "Compare hosted large language model APIs by free allowance, model ID, API base URL, and account requirements.",
        "home_compare": "Compare APIs",
        "home_anonymous": "Try an API without a key",
        "home_providers": "{count} providers",
        "home_routes": "{count} zero-price routes in public catalogs",
        "home_data": "Provider data (JSON)",
        "home_guide_h2": "Compare free plans and trial credits",
        "home_guide_p": "Start with ongoing free plans for a recurring quota. Check developer trials for one-time credits and limited offers for expiration dates. Review each provider's region, signup, and payment requirements before making a request.",
        "home_jump_label": "Offer types",
        "models_title": "Zero-Price LLM API Models | Free LLM API Navigation",
        "models_description": "Browse zero-price LLM API routes with exact model IDs, official catalogs, access requirements, and downloadable JSON.",
        "models_h1": "Zero-price LLM API Models",
        "models_lede": "Find exact model IDs from public AI provider catalogs. Entries have zero token prices or a zero per-request price and meet the provider's published free-route rules.",
        "models_note": "Free routes can still require an account or API key. A model can appear through multiple providers, and availability is subject to provider limits.",
        "models_download": "Download the model catalog (JSON)",
        "models_compare": "Compare provider allowances",
        "models_feed_api": "Official catalog API",
        "models_feed_plan": "Free plan and access requirements",
        "models_sync": "Last successful sync {when} (UTC+08:00). {count} routes.",
        "models_empty": "No qualifying routes in this snapshot.",
        "models_expires": "Expires {when}",
        "anon_title": "Free LLM APIs Without an API Key | Free LLM API Navigation",
        "anon_description": "Try an anonymous free LLM API without signing up or adding a payment card. Compare limits and run an OpenAI-compatible Chat Completions example.",
        "anon_h1": "Free LLM APIs Without an API Key",
        "anon_lede": "Try a hosted language model through an anonymous Chat Completions endpoint. These providers document free public access within their rate limits.",
        "anon_note": "For an ongoing project, check the full {link} for authenticated tiers and higher quotas.",
        "anon_note_link": "free API provider directory",
        "anon_pollinations_link": "Pollinations limits and official sources",
        "anon_kilo_p": "Use a documented free model with Kilo Gateway's OpenAI-compatible Chat Completions endpoint. The provider applies a shared per-IP hourly limit to free requests.",
        "anon_kilo_link": "Kilo model examples and official access rules",
        "resources_title": "Free AI Resources | Free LLM API Navigation",
        "resources_description": "Browse verified free AI coding tools, chat products, creative tools, cloud compute, and startup or student grants.",
        "resources_h1": "Free AI Resources",
        "resources_lede": "Find free AI coding tools, chat products, creative tools, cloud compute, and startup or student grants. These offers are separate from the hosted LLM API directory.",
        "resources_note": "Every entry links to current official sources. Quotas can change by account, region, or promotion. This page records public offers and does not establish account entitlement.",
        "resources_download": "Download the resource directory (JSON)",
        "resources_browse": "Browse hosted LLM APIs",
        "resources_jump_label": "Resource categories",
        "resource_eligibility": "Eligibility",
        "resource_requirements": "Account, card, and region requirements",
        "resource_sources": "Official sources",
        "resource_discovery": "Discovery source: {link}",
        "resource_discovery_link": "VibeFather free AI list",
    },
    "zh": {
        "lang": "zh-Hans",
        "brand": "免费大模型 API 导航",
        "skip": "跳到主要内容",
        "nav_label": "主导航",
        "nav_providers": "供应商",
        "nav_models": "零价模型",
        "nav_anonymous": "免密钥",
        "nav_resources": "免费 AI 资源",
        "switch_text": "English",
        "switch_lang": "en",
        "footer_source": "GitHub 源码",
        "footer_audit": "核验来源",
        "footer_contribute": "参与更新",
        "hero_alt": "被 AI 模型与开发者标志环绕的地球",
        "card_models": "示例模型 ID",
        "card_base_url": "API 基础地址",
        "card_access": "接入方式",
        "card_no_models": "请查看官方模型目录。",
        "card_offer_ends": "优惠截止 {when}（UTC+08:00）。",
        "card_offer_checked": "优惠核验于 {when}（UTC+08:00）。",
        "home_title": "免费大模型 API 目录 | 额度、模型与接入方式",
        "home_description": "对比免费大模型 API、OpenAI 兼容接口、模型 ID、速率限制、试用额度与账号要求，每条优惠都附官方来源。",
        "home_h1": "免费大模型 API 目录",
        "home_lede": "按免费额度、模型 ID、API 基础地址和账号要求，对比托管大模型 API。",
        "home_compare": "对比 API",
        "home_anonymous": "免密钥试用 API",
        "home_providers": "{count} 家供应商",
        "home_routes": "公开目录中 {count} 条零价路由",
        "home_data": "供应商数据（JSON）",
        "home_guide_h2": "对比免费套餐与试用额度",
        "home_guide_p": "需要长期额度时，先看持续免费套餐。一次性额度看开发者试用，限时优惠要看截止时间。发起请求前，请确认各家的地区、注册和付款要求。",
        "home_jump_label": "优惠类型",
        "models_title": "零价大模型 API 模型 | 免费大模型 API 导航",
        "models_description": "浏览零价大模型 API 路由，包含精确模型 ID、官方目录、接入要求和可下载的 JSON 数据。",
        "models_h1": "零价大模型 API 模型",
        "models_lede": "从公开的 AI 供应商目录中查找精确模型 ID。收录的条目按 token 计价为零，或按次计价为零，并符合该供应商公布的免费路由规则。",
        "models_note": "免费路由仍可能需要账号或 API 密钥。同一个模型可能出现在多家供应商，可用性受供应商限制约束。",
        "models_download": "下载模型目录（JSON）",
        "models_compare": "对比供应商额度",
        "models_feed_api": "官方目录 API",
        "models_feed_plan": "免费套餐与接入要求",
        "models_sync": "最近一次成功同步 {when}（UTC+08:00），共 {count} 条路由。",
        "models_empty": "本次快照没有符合条件的路由。",
        "models_expires": "到期 {when}",
        "anon_title": "免 API 密钥的免费大模型 API | 免费大模型 API 导航",
        "anon_description": "无需注册或绑定银行卡，试用匿名的免费大模型 API。对比限制并运行 OpenAI 兼容的 Chat Completions 示例。",
        "anon_h1": "免 API 密钥的免费大模型 API",
        "anon_lede": "通过匿名的 Chat Completions 接口试用托管大模型。这些供应商在速率限制内公开提供免费访问。",
        "anon_note": "长期项目请查看完整的{link}，了解需要认证的档位和更高额度。",
        "anon_note_link": "免费 API 供应商目录",
        "anon_pollinations_link": "Pollinations 限制与官方来源",
        "anon_kilo_p": "使用 Kilo Gateway 的 OpenAI 兼容 Chat Completions 接口调用已公布的免费模型。该供应商对免费请求按 IP 施加共享的每小时限制。",
        "anon_kilo_link": "Kilo 模型示例与官方接入规则",
        "resources_title": "免费 AI 资源 | 免费大模型 API 导航",
        "resources_description": "浏览已核验的免费 AI 编程工具、对话产品、创作工具、云算力，以及初创和学生资助。",
        "resources_h1": "免费 AI 资源",
        "resources_lede": "查找免费的 AI 编程工具、对话产品、创作工具、云算力，以及初创和学生资助。这些优惠与托管大模型 API 目录分开收录。",
        "resources_note": "每条记录都链接到当前的官方来源。额度可能因账号、地区或促销活动而变化。本页只记录公开的优惠，不代表你的账号一定能获得该权益。",
        "resources_download": "下载资源目录（JSON）",
        "resources_browse": "浏览托管大模型 API",
        "resources_jump_label": "资源分类",
        "resource_eligibility": "适用资格",
        "resource_requirements": "账号、银行卡与地区要求",
        "resource_sources": "官方来源",
        "resource_discovery": "发现来源：{link}",
        "resource_discovery_link": "VibeFather 免费 AI 列表",
    },
}


def translated(kind, entry_id, field, label=None, fallback=None):
    """Return the Chinese text for one catalog field or one source label.

    ``kind`` is ``providers`` or ``resources``. When ``label`` is given the
    value is looked up inside the source-label mapping. Missing entries fall
    back to ``fallback`` so a new catalog row never breaks the site build.
    """
    entry = TRANSLATIONS.get(kind, {}).get(entry_id, {})
    value = entry.get(field)
    if label is not None:
        return (value or {}).get(label, label)
    return value or fallback
