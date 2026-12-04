# Reference Sites and Inclusion Evidence

The initial review took place on December 4, 2026 (Beijing time). Public directories supplied candidate channels. Provider pricing, API documentation, shutdown notices, and public model catalogs determined current free eligibility.

| Source | Coverage | Audit |
| --- | --- | --- |
| awesome-free-llm-api | Reviewed the Chinese and English READMEs and the repository tree, then checked all 37 distinct channels | [Legacy source audit](legacy-source-audit.md) |
| AIMap | Checked 20 channels and 6 discontinued entries in the free API comparison, plus client promotions and 8 China-based leads | [AIMap audit](aimap-audit.md) |
| LMSpeed | The readable free sample contained 103 providers, 612 model identifiers, and 1,216 provider–model pairs. Combining the community, official API, inference cloud, and promotions directories yielded 188 candidates, including overlapping categories and paid services | [LMSpeed audit](lmspeed-audit.md) · [Candidate index](lmspeed-provider-index.md) |

LMSpeed listed 151 free providers. The public free-model pages accessible that day confirmed 103, leaving 48 unconfirmed. Standard pagination returned HTTP 403 or 502, and the public data API required a user-owned key. The pages that could be read also contained custom model names, sign-up credits, top-up requirements, and expired promotions. Entries with insufficient evidence remain research leads.

## Additional Public Search

Searches in Chinese and English covered free inference, daily and monthly allowances, sign-up trials, model API pricing, and retirement notices. Independent directories and developer lists were used for discovery, and inclusion decisions rely on provider evidence. New or rechecked examples include Thailand's SCB 10X Typhoon, Aion Labs, Requesty, Nebius Builders, Google Cloud express mode, SenseNova, and ExosAI. [FreeLLM.today](https://freellm.today/) · [LLM Latency](https://llmlatency.dev/free-llm-api) · [Free Token Radar](https://freetokenradar.com/) · [free-llm-list](https://github.com/aditya1271/free-llm-list)

- Tencent Yuanqi shut down all public APIs on November 9, 2026. [Service announcement](https://yuanqi.tencent.com/cl/service-discontinuation)
- A4F's old pricing page returned HTTP 404, and its public model catalog returned HTTP 521. Atria Dawn's own endpoint and documentation returned HTTP 503. Intern InkStone separately lists `Atria-Dawn-Preview` at an active free price. [A4F](https://www.a4f.co/pricing) · [Atria Dawn](https://api.atria-asi.ai/) · [Intern InkStone](https://discovery.intern-ai.org.cn/token-plan/home?dockey=04-model-limits-and-pricing.md&tabIndex=3)
- Sylph AdaL's model access comes through a client subscription or a user-supplied key. Sylphx is a separate product whose platform docs list a small free inference allowance. Public evidence has yet to confirm whether that allowance applies to the model store's separate API. [AdaL](https://docs.sylph.ai/getting-started/models/) · [Sylphx platform limits](https://sylphx.com/docs/platform/billing-and-limits) · [Sylphx model store](https://models.sylphx.ai/pricing)
- ExosAI's documented public `/v1/catalog` endpoint returned HTTP 404 on December 4, 2026. Its current pricing page uses `/api/pricing`, which lists five explicitly free chat routes at zero cost per request in the default group. The API model list and inference require an account key. [Endpoint docs](https://docs.exosai.tech/endpoints) · [Pricing](https://exosai.tech/pricing) · [Public pricing feed](https://api.exosai.tech/api/pricing)

## Inference Test Record

On December 4, 2026, a direct call to Kilo Gateway's `nvidia/nemotron-3.5-lightning:free` used its documented anonymous free access. A short text prompt returned HTTP 200 and the complete response `OK`. During the same session, `kilo-auto/free` returned HTTP 200 and a free backend model ID. The output cap was too low to verify a complete answer. Channels requiring sign-up or payment verification were reviewed through public terms and catalogs. Account entitlements and live inference on those channels were untested. [Kilo authentication and anonymous access](https://kilo.ai/docs/gateway/authentication)
