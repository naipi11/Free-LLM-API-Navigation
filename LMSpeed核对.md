# LMSpeed 免费大模型 API 核查

更新日期为 2026 年 12 月 4 日（北京时间）。核对依据包括 LMSpeed 公共页面、运营方公开定价和 API 文档，以及可匿名读取的模型目录。模型目录读取只查询元数据，未注册、绑定支付方式或调用推理接口。地区没有公开证据时记为待确认。

## LMSpeed 的实际覆盖

[LMSpeed 免费模型目录](https://lmspeed.net/zh/free) 当天显示 **2,718 个模型、151 家服务商、7,606 个模型与服务商组合**。读取页面公开 HTML 中实际绑定给前端的 `FreeModelsPage` 数据，得到总目录首页和 11 个家族页首页。用服务商页面标识与模型标识去重，得到 **612 个条目、103 家服务商、1,216 对组合**。这些标识含服务商自己的版本名、转发别名和技能端点，不能据此统计 612 个独立的原厂模型。

| 公开入口 | 抓取到的目录条目 | 页面标示总条目 |
| --- | ---: | ---: |
| 免费目录首页 | 60 | 2,718 |
| Claude | 60 | 144 |
| GPT | 60 | 158 |
| Gemini | 60 | 200 |
| DeepSeek | 60 | 107 |
| Qwen | 60 | 579 |
| Llama | 60 | 132 |
| Kimi | 40 | 40 |
| Mistral | 60 | 97 |
| GLM | 60 | 89 |
| Phi | 13 | 13 |
| Gemma | 53 | 53 |

总目录公开分页标示 46 页。当日直接打开第 2 页及测试的其他分页返回 HTTP 403 或 502。检索能发现搜索引擎保留的不同日期分页快照，粒度和数字随时间变化，故未计入当日快照。官方 [LMSpeed 公共数据 API](https://docs.lmspeed.net/public-api) 提供目录和基准元数据，需要自有 `x-api-key`，公开文档限额为 1,000 次/日。匿名 `/api/v1/models` 返回 HTTP 401。基准、模型和价格 API 的文档没有承诺返回这 151 家以及全部免费组合。

额外读取了 [公益站](https://lmspeed.net/zh/provider/category/free) 首页 40/56 家、[官方 API](https://lmspeed.net/zh/provider/category/official) 24/24 家、[推理云](https://lmspeed.net/zh/provider/category/inference) 34/34 家，以及[新用户优惠](https://lmspeed.net/zh/free/offers) 5/5 家。前三类与免费模型样本合并共 185 家，再纳入仅在新用户优惠中出现的条目后共 188 家目录候选。这组数字包括付费服务、分类重叠和赠金活动，来源目录的 151 家免费服务商仍有 48 家未从免费模型页确认。

网站把输入、输出都被标为零价的组合放入免费目录，条目还可能有余额门槛、限时活动、邀请码或实名验证。目录首页 `gemini-9-dragon`、`gpt-7-astra` 等只由某个渠道展示，`claude-fake-4-flash` 甚至是渠道自定义标识。模型开发商一栏只描述目录中的归类。社区转发如兔子 API、DMXAPI、Xinjianya、AI Claw、S3AI 和 DeadlySignal 等缺少可核实的原厂授权、模型身份或持续免费规则时，保留为发现线索。`new-api.koyeb.app` 在 LMSpeed 被描述为部署到 Koyeb 的兼容网关，Koyeb 官网介绍的是免费 Web 实例和另计费的硬件服务。共享密钥和社区兑换码属于短期凭据，未纳入。广告位同样未作证据。[LMSpeed 的 Koyeb 网关详情](https://lmspeed.net/zh/provider/new-api-koyeb-app) · [Koyeb 官方定价](https://www.koyeb.com/docs/faqs/pricing)

## 官方确认的免费渠道

这里的「运营方」指直接运营该接口的主体。推理云可托管外部模型，聚合器会路由到多个后端。RPM 为每分钟请求数，RPD 为每日请求数，TPM 为每分钟 token 数，TPD 为每日 token 数。

| 渠道及类型 | 免费额度与资格 | OpenAI 兼容 Base URL | 模型 ID 示例 | 运营方证据 |
| --- | --- | --- | --- | --- |
| Google Gemini Developer API · 原厂 | 选定模型的输入输出免费。RPM、TPM、RPD 按项目和模型，登录 AI Studio 可查看当前限额。中国大陆未列入支持列表。免费项目可用于改进产品，具体适用条款见官网。 | `https://generativelanguage.googleapis.com/v1beta/openai/` | `gemini-4-hydrogen`（定价表的标准请求输入输出均免费） | [定价](https://aistudio.google.com/docs/pricing#gemini-4-hydrogen) · [兼容文档](https://aistudio.google.com/docs/openai) · [限速](https://aistudio.google.com/docs/rate-limits) · [地区](https://aistudio.google.com/docs/available-regions) |
| Z.ai 国际平台 · 原厂 | 指定 Flash 模型输入、输出价格均为零。并发以账号控制台、地区及条款以国际平台为准。`GLM-5.3-Flash` 的限时免费项为缓存存储。 | `https://api.z.ai/api/paas/v4` | `glm-4.7-flash`、`glm-4.5-flash`、`glm-4.6v-flash` | [定价](https://docs.z.ai/guides/overview/pricing) · [使用指南](https://docs.z.ai/guides/capabilities/mcp-call) |
| NVIDIA NIM · 原厂与托管推理 | 开发者计划的指定端点免费供原型验证。配额、地区与模型可用性按开发者计划和模型卡。官方综合 FAQ 未给统一 token 或请求额度。 | `https://integrate.api.nvidia.com/v1` | `nvidia/nemotron-3.5-lightning-30b-a3b`、`nvidia/nemotron-3.5-super-vl-120b-a12b` | [NIM FAQ](https://docs.api.nvidia.com/nim/docs/product) · [模型与接入](https://build.nvidia.com/nvidia/nemotron-3.5-super-vl-120b-a12b/build) |
| GroqCloud · 托管推理 | 免费计划无须添加支付方式，升级 Developer 时才需支付方式。示例模型各 30 RPM、1,000 RPD、8,000 TPM、200,000 TPD，以账户控制台为准。 | `https://api.groq.com/openai/v1` | `openai/gpt-oss-120b`、`openai/gpt-oss-20b`、`qwen/qwen3.8-27b` | [限额](https://console.groq.com/docs/rate-limits) · [账单](https://console.groq.com/docs/billing-faqs) · [兼容文档](https://console.groq.com/docs/openai) |
| Cloudflare Workers AI · 托管推理 | 10,000 Neurons/日。Neurons 是计算单位，模型的换算率不同。超出免费额度需 Workers Paid，部分重型模型限付费计划。 | `https://api.cloudflare.com/client/v4/accounts/{ACCOUNT_ID}/ai/v1` | `@cf/google/gemma-4-26b-a4b-it`、`@cf/openai/gpt-oss-20b` | [Gemma 模型卡](https://developers.cloudflare.com/workers-ai/models/gemma-4-26b-a4b-it/) · [定价](https://developers.cloudflare.com/workers-ai/platform/pricing/) · [兼容文档](https://developers.cloudflare.com/workers-ai/configuration/open-ai-compatibility/) · [变更日志](https://developers.cloudflare.com/changelog/product/workers-ai/) |
| SambaNova Cloud · 托管推理 | 不绑支付方式时适用。两款当日明列的模型各 20 RPM、20 RPD、200,000 TPD，官方标为预览评估用途。 | `https://api.sambanova.ai/v1` | `gpt-oss-120b`、`gemma-4-31B-it` | [免费计划](https://cloud.sambanova.ai/plans) · [模型限额](https://docs.sambanova.ai/docs/en/models/rate-limits) · [模型目录](https://api.sambanova.ai/v1/models) |
| Cohere · 原厂 | 免费评估密钥，每月 1,000 次 API 调用，列出的 Chat 模型各 20 RPM。生产密钥另计。地区和绑卡尚未通过注册验证。 | `https://api.cohere.ai/compatibility/v1` | `command-a-plus-05-2026` | [评估密钥和限额](https://docs.cohere.com/docs/rate-limits) · [兼容文档](https://docs.cohere.com/docs/compatibility-api) |
| OpenTyphoon（泰国 SCB 10X）· 原厂研究服务 | 官方研究展示免费，注册领 Key。示例模型均 5 RPS、200 RPM，地区及其他账号门槛尚未通过注册验证。 | `https://api.opentyphoon.ai/v1` | `typhoon-v2.5-30b-a3b-instruct`、`typhoon-v2.1-12b-instruct` | [免费说明](https://docs.opentyphoon.ai/en/faq/) · [限额](https://docs.opentyphoon.ai/en/rate-limits/) · [接入](https://docs.opentyphoon.ai/en/quickstart/) |
| Aion Labs · 自营模型 API | 新账户需用 Stripe 验证支付卡，官方称验证不扣款。Free 档 15 RPM、20,000 TPM、20,000 TPD。目录列出的单价对应按量用量，免费规则见限额文档。 | `https://api.aionlabs.ai/v1` | `aion-labs/aion-3.5-mini`、`aion-labs/aion-3.0-mini` | [免费及验卡条款](https://www.aionlabs.ai/docs/rate-limits/) · [型号](https://www.aionlabs.ai/docs/models/) · [API 文档](https://www.aionlabs.ai/docs/) |
| OpenRouter · 商业聚合 | 免费账号 `:free` 为 20 RPM、50 RPD。一次性购买达到门槛后提高至 1,000 RPD，官方将门槛说明为购买 10 美元、实际计入阈值 9 美元。模型与后端可变，地区按渠道条款和具体模型限制。当前公开文字模型目录可直接读到 12 个 `:free` 模型加 1 个免费路由。 | `https://openrouter.ai/api/v1` | `nvidia/nemotron-3.5-lightning:free`、`google/gemma-4-31b-it:free`、`openrouter/free` | [免费规则](https://openrouter.ai/collections/free-models/) · [免费路由](https://openrouter.ai/openrouter/free) · [当前模型目录](https://openrouter.ai/api/v1/models) · [条款](https://openrouter.ai/terms/) |
| Kilo Gateway · 商业聚合 | 只允许免费模型匿名使用。免费请求（匿名和已登录）合计按 IP 每小时 200 次。公开模型目录当天列出 11 个免费后缀或免费路由。 | `https://ai-gateway.kilo.ai/api/v1` | `kilo-auto/free`、`nvidia/nemotron-3.5-lightning:free`、`baidu/ernie-5.5-flash-preview:free` | [身份认证](https://kilo.ai/docs/gateway/authentication) · [限额](https://kilo.ai/docs/gateway/usage-and-billing) · [当前模型目录](https://ai-gateway.kilo.ai/api/v1/models) |
| ExosAI · 商业聚合（LMSpeed 公益分类） | 注册领自有 Key，四个明确标 `free` 且输入、输出均为零的模型免预充值。公开目录标示限额各 15 RPM/账户，公开目录对 DeepSeek 1017 Fast 未列 token 限制，其他三个各 500,000 TPM/账户。`deepseek-v4.1-flash:free` 实际按量收费。 | `https://api.exosai.tech/v1` | `deepseek-4.1-flash-1017-fast:free`、`moonshotai/kimi-k3.1-pro:free`、`qwen/qwen3.8-27b:free`、`z-ai/glm-5.3:free` | [免费说明](https://exosai.tech/free-ai-api) · [限额](https://docs.exosai.tech/rate-limits) · [当前公开目录](https://api.exosai.tech/v1/catalog) |

## 官方一次性试用及受条件约束的额度

| 渠道 | 可确认资格及额度 | 接口与例子 | 运营方证据 |
| --- | --- | --- | --- |
| Cerebras Inference | 新账号添加并验证支付方式得 5 美元，30 天有效。额度用尽或过期后停止试用，官方称需主动购额才收费。`gpt-oss-120b` 试用档为 5 RPM、未缓存 30K TPM、总量 90K TPM、1M TPH 和 1M TPD。 | `https://api.cerebras.ai/v1`，`gpt-oss-120b`、`qwen-3.8-27b` | [试用与限额](https://inference-docs.cerebras.ai/support/rate-limits) |
| Nebius Token Factory | AI Builder 计划注册并通过验证后得 25 美元 Token Factory 促销码，签发起 90 天有效。需要验证邮箱并通过地区/制裁筛查。支付方式要求未通过注册核验。 | `https://api.tokenfactory.nebius.com/v1/`，文档示例 `deepseek-ai/DeepSeek-R1-0528` | [计划条款](https://nebius.com/builders-terms-and-conditions) · [接入文档](https://docs.tokenfactory.nebius.com/quickstart) |
| MN API · 聚合中转 | 运营方首页称注册赠 1 美元，LMSpeed 促销页显示 0.50 美元。有效期、领取流程和实际到账未验证。 | `https://api.mnapi.com/` 是运营方网站，兼容基地址未核实。 | [运营方首页](https://api.mnapi.com/) · [LMSpeed 促销](https://lmspeed.net/zh/free/offers) |
| OpenAI 数据共享激励 · 原厂 | 符合条件的 API 组织需要正余额、主动授权共享相应项目的输入和输出。Build 档两组模型每日最高分别为 25 万与 250 万 token，Launch 与 Grow 档分别为 100 万与 1,000 万 token。工具使用与微调不计入赠额。 | `https://api.openai.com/v1`，如 `gpt-6.1-sol`、`gpt-6-luna`、`gpt-5.6-luna`。 | [数据共享政策](https://help.openai.com/en/articles/10306912-sharing-feedback-evaluation-and-fine-tuning-data-and-api-inputs-and-outputs-with-openai) |
| OpenAI 订阅附赠 · 原厂 | 合格的付费 Pro 或 Business 订阅适用，按地区和开通批次。Pro 按档位每个计费周期 100、200 或 500 美元。Business 账户按席位计，工作区每月封顶 500 美元。首次领取按当期剩余天数折算。不另要求 API 支付方式。 | `https://api.openai.com/v1`，覆盖符合条件的模型和 Responses、Chat Completions 等 API。 | [订阅附赠规则](https://help.openai.com/en/articles/20001626-api-credits-benefit-for-eligible-chatgpt-subscriptions) |
| FreeModel（freemodel.dev） · 商业聚合 | 注册赠 5 美元，官网定价页的中英界面文案均称无需信用卡。公开模型目录与定价宣传所列型号不同，免费账号的可用模型及有效期待核。 | `https://api.freemodel.dev/v1`，运营方概览提供 `auto` 示例。 | [定价界面](https://freemodel.dev/pricing) · [当前公开模型目录](https://api.freemodel.dev/v1/models) |
| Openference · 商业聚合（LMSpeed 公益分类） | 限时免用量费，需要已有计划或账户中至少 1 美元余额。官方未给固定免费日配额，启用流式输出并受日额度和并发限制。GLM 至 12 月 4 日 UTC（含当日），DeepSeek 至 12 月 31 日 UTC（含当日）。 | `https://api.openference.com/v1`，`GLM-5.3-Flash-Free`、`DeepSeek-V4.1-Flash-1017-Free`。 | [免费模型及生效条件](https://openference.com/free-ai-api) |

LMSpeed 其余四个历史促销为 TokenGo 5 美元、共绩算力（算了么 API）1.48 美元、V-API 0.30 美元、iTokens 5 美元。TokenGo、iTokens 运营方有公开接入文档，但本次未独立找到足以确认当期赠额和资格的官方页面。LMSpeed 活动列表注明更新于 2026 年 8 月 18 日，故四项均标待核。[LMSpeed 促销](https://lmspeed.net/zh/free/offers) · [TokenGo 接入](https://tokengo.com/docs/documentation/getting-started/quickstart) · [TokenGo 账单](https://tokengo.com/docs/guides/billing) · [共绩算力协议](https://suanli.cn/docs/platform/service-agreement/lwn8wf6roieikykilircqh6nnkg/) · [iTokens](https://itokens.io/)

## 旧清单和未能证实的项目

- **Anthropic Claude API** 的现行官方定价明确无免费档、自助试用或新账户赠额，最低自行充值 5 美元。Max、Ultra、Team 订阅包含的 API 额度按其付费计划统计。LMSpeed 上的 Claude 零价标只对具体中转渠道生效。[官方定价](https://platform.claude.com/docs/en/about-claude/pricing#are-there-free-tiers-or-trials)
- **OpenAI API** 限速文档中 Free 行的 `100 美元/月` 是用量上限，官方同页注明档位不保证模型访问权限。各正式模型按定价页计费，GPT-OSS 由外部推理云提供的免费额度属于各自的云。[档位与用量上限](https://developers.openai.com/api/docs/guides/rate-limits#usage-tiers) · [模型](https://developers.openai.com/api/docs/models)
- **DeepSeek 官方 API** 现行 `deepseek-flash` 与 `deepseek-v4-pro` 的输入、输出均按 token 收费。OpenAI 兼容基地址为 `https://api.deepseek.com`，网页或 App 的免费访问不能推定到 API。[官方定价](https://api-docs.deepseek.com/zh-cn/quick_start/pricing/)
- **GitHub Models** 自 2026 年 7 月 30 日全面退役，涵盖 Playground、模型目录、推理 API 与 BYOK。[官方退役公告](https://docs.github.com/en/github-models)
- **Hugging Face Inference Providers** 当前免费账户月额度为 None，需购额或升级 PRO。旧索引还可能显示每月 0.10 美元。[现行文档](https://huggingface.co/docs/inference-providers/main/pricing) · [当前计划](https://huggingface.co/pricing)
- **Mistral Studio** 2024 年的 API 免费公告已有政策变化。现行 Free mode 的配额适用于 Vibe/Studio，计费页明确 API 需要按量方案。[现行免费使用规则](https://docs.mistral.ai/admin/billing-usage/usage-limits/) · [旧公告](https://docs.mistral.ai/resources/release-notes/2024-09-17-mistral-large-2-price-reduction-and-free-api-tier)
- **Ollama Cloud** 云方案免订阅月费，模型逐 token 付费。免费本机运行属于本地环境。[现行定价](https://ollama.com/pricing)
- **Chutes** 当前官网明确没有免费档。[官方定价](https://www.chutes.ai/pricing)
- **Morse** 官方说明 API 的每个请求都从余额扣除，Free 是账户或 App 档位。首充加赠是需要支出的活动。[官方 FAQ](https://trymorse.ai/inference/docs/faq)
- **LLM7.io** 当前首页和近期条款以余额、可用模型、限流和令牌为准。旧限额不可从当前官网确认，免费 Token 能调用哪些模型也缺少可核实的公开目录，因此保留为待核。[运营方首页](https://llm7.io/) · [运营方条款](https://github.com/chigwell/llm7.io/blob/main/TERMS.md)
- **OVHcloud AI Endpoints** 公共云 Discovery 项目的无支付方式 Key 无法调用。官网另有特定批量 API 测试期免用量费说明，须已有可用的 API Key，因此不列为通用免费接口。[接入门槛](https://docs.ovhcloud.com/en/guides/public-cloud/ai-machine-learning/ai-endpoints-getting-started) · [Batch Beta](https://labs.ovhcloud.com/en/ai-endpoint-batch-api/)
- **AkashChat API** 官方历史文章称 API 免费，现行网页聊天也有免费功能。近期公开模型卡中多款 API 模型标示不可用，尚缺当前 API 免费模型和限额佐证。[官方历史公告](https://akash.network/blog/scaling-the-supercloud/) · [DeepSeek V4 Flash 模型卡](https://chat.akash.network/models/DeepSeek-V4-Flash)

- **xAI Grok API** 现行 API 定价按模型和工具计费。Grok Build 的免费档属于独立产品，LMSpeed 列出的中转别名也无法证明原厂公共 API 免费。[官方 API 定价](https://docs.grok.com/developers/pricing)
- **Together AI** 现行账单在首次购买至少 15 美元前停用 Playground 和 Key 创建，促销额不计入门槛。较早支持页提到的 5 美元已与当前账单规则不符。[账单规则](https://docs.together.ai/docs/billing-credits#free-trial-and-access-requirements)
- **Fireworks AI** 公开计费 FAQ 仍描述 1 美元试用额用完时的行为，当前定价页只描述预付制，未确认向所有新账号发放。故标「历史额度存在，新发放待核」。[计费 FAQ](https://docs.fireworks.ai/faq-new/billing-pricing/what-happens-when-i-finish-my-1-dollar-credit) · [现行定价](https://fireworks.ai/pricing)

## 补充线索来源

参考多份独立目录发现 LMSpeed 首页容易漏掉的服务商，再逐项打开上文所列的运营方文档。独立目录中的额度和退役状态存在时间差。[FreeLLM.today](https://freellm.today/) · [Free Token Radar](https://freetokenradar.com/) · [免费 API 资源列表](https://github.com/raullenchai/free-llm-api-resources) · [Free LLM API Hub](https://github.com/SidSharma010/free-llm-api-hub)
