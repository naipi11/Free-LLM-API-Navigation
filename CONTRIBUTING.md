# Contributing

Open an issue or pull request to add a provider or report a free allowance change, model removal, or migration. Include the provider name, a current official pricing or offer link, model IDs, the API base URL, quotas, account requirements, eligible regions, and the date you checked. For API test evidence, share the timestamp, HTTP status, and public error description. Remove API keys, account identifiers, and request contents before posting.

The directory covers hosted LLM inference APIs that developers can access for free in at least one region. Eligible offers include ongoing free plans, developer trials, and limited-time promotions. The scope excludes local inference, downloadable weights, web-only chat, client-exclusive access, and offers that require an upfront payment. For promotions, record who qualifies and when the offer ends. Remove an active listing once reliable evidence confirms the offer ended or its price changed.

## Updating a provider

1. Edit [provider data](data/providers.json). Use `recurring` for ongoing free plans, `evaluation` for developer access and trial credits, or `promotion` for limited-time offers and public betas. Set `verified_on` to the date you checked the official sources in UTC+08:00.
2. When the provider publishes a deadline, add an `expires_at` timestamp with a time zone, such as `2027-01-01T00:00:00+08:00`. The generated directory hides the entry at that time. If the provider gives no exact deadline, keep the official link and explain the limited availability in `offer` so it can be reviewed later.
3. Use Python 3.12 to regenerate and check the directory.

```bash
python scripts/refresh.py --render
python -m unittest discover -s tests -v
python scripts/refresh.py --check
```

Run `python scripts/refresh.py` without arguments to fetch the public official model catalogs. These requests require no API keys. The script generates the model catalog in JSON and Markdown and renders the provider tables from the provider data. Update `verified_on` after rechecking the official evidence. A timeout or unexpected response preserves that provider's last successful snapshot and original date. Successful sources can still update independently. The generated model catalog covers the providers with machine-readable sources configured in the script.

To add a logo, use a recognizable mark from the provider or its model developer. Save a small square PNG in the corresponding `assets` directory and record the local filename and original download URL in the manifest. For a new model family, add its recognized ID pattern to `MODEL_FAMILIES` in the refresh script. Listings can appear with text alone while a mark is being sourced. [Brand asset sources](docs/brand-assets.md)
