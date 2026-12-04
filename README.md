# Free LLM API Navigation

面向开发者的中文免费大模型 API 导航。每条渠道记录免费额度、可用模型示例、API Base URL、注册或支付验证要求和官方证据。

- [零价模型目录](模型目录.md)汇总从官方 API 每日同步的模型 ID。
- [历史来源核对](历史来源核对.md)逐条记录旧导航的复核结论。
- [参考网站核对](参考网站核对.md)记录 AIMap、LMSpeed 及公开搜索的覆盖范围与处理结果。
- [贡献指南](贡献指南.md)说明如何提交新渠道或报告变价、停服和下架。

**快速选择**：想先接入一个低门槛的 OpenAI 兼容 API，可以看 OpenRouter 或 Groq。需要国内服务，可以从智谱 BigModel 和硅基流动开始。想要省去挑选模型，使用渠道官方标注的免费自动路由，例如 `openrouter/free`。

**核对口径**：以开放平台当前官方定价、套餐、模型目录和停服公告为准。目录核对指读取公开信息。需要账号的渠道还受地区、账户资格、剩余额度和并发影响。联网搜索、第三方工具、付费回退和充值后的超额用量可能另计费。

<!-- 渠道目录开始 -->

当前收录 **44 个渠道**。各行标注官方条款的最近核对日期（北京时间）。

## 常设免费

| 渠道 | 免费条件与额度 | 模型 ID 示例 | 官方入口 | 核对日期 |
| --- | --- | --- | --- | --- |
| [GroqCloud](#api-groq) | 所列三个聊天模型均为每分钟 30 次、每日 1,000 次，每分钟 8,000、每日 200,000 tokens（组织级） | `openai/gpt-oss-120b`、`openai/gpt-oss-20b`、`qwen/qwen3.8-27b` | [限流](https://console.groq.com/docs/rate-limits) · [快速开始](https://console.groq.com/docs/quickstart) | 2026-12-04 |
| [Google Gemini API](#api-gemini) | 部分模型的 Standard 文本输入和输出免费，项目实际额度见 AI Studio。免费档的数据条款按地区适用 | `gemini-4-hydrogen`、`gemini-3.8-flash`、`gemini-3.6-flash`、`gemini-3.5-flash-lite` | [定价](https://ai.google.dev/gemini-api/docs/pricing) · [限流](https://ai.google.dev/gemini-api/docs/rate-limits) · [支持地区](https://ai.google.dev/gemini-api/docs/available-regions) · [兼容接口](https://ai.google.dev/gemini-api/docs/openai) | 2026-12-04 |
| [OpenRouter](#api-openrouter) | 免费路由每分钟 20 次、未购额度账号每日 50 次。调用时使用 `:free` 变体或 `openrouter/free` | `openrouter/free` | [免费模型及规则](https://openrouter.ai/collections/free-models/) · [模型 API](https://openrouter.ai/api/v1/models) | 2026-12-04 |
| [Cloudflare Workers AI](#api-cloudflare) | Workers Free 每天共享 10,000 Neurons，UTC 00:00 重置。部分资源密集模型须 Workers Paid | `@cf/google/gemma-4-26b-a4b-it`、`@cf/openai/gpt-oss-20b`、`@cf/zai-org/glm-4.7-flash` | [价格](https://developers.cloudflare.com/workers-ai/platform/pricing/) · [免费档限制](https://developers.cloudflare.com/changelog/post/2026-07-28-models-require-workers-paid/) · [兼容接口](https://developers.cloudflare.com/workers-ai/configuration/open-ai-compatibility/) | 2026-12-04 |
| [智谱 BigModel（中国站）](#api-bigmodel) | 指定 Flash 型号输入和输出免费。较新的 Flash 型号仍需逐一查定价 | `glm-4.7-flash`、`glm-4.6v-flash`、`glm-z1-flash` | [模型价格](https://docs.bigmodel.cn/cn/guide/start/pricing) · [开发文档](https://docs.bigmodel.cn/cn/guide/develop/openai/introduction) | 2026-12-04 |
| [Z.ai（国际站）](#api-zai) | 三个示例型号输入、输出均为免费。GLM-5.3-Flash 的免费项目是缓存存储 | `glm-4.7-flash`、`glm-4.5-flash`、`glm-4.6v-flash` | [模型价格](https://docs.z.ai/guides/overview/pricing) · [开发文档](https://docs.z.ai/guides/overview/quick-start) | 2026-12-04 |
| [硅基流动 SiliconFlow（中国站）](#api-siliconflow) | 定价表标注免费的指定模型可用，其他模型按量计费。Xing 系列中的 Preview 可换档 | `XingChenAGI/Xing4.0-29B`、`XingChenAGI/Xing4.1-Preview`、`THUDM/GLM-Z1-9B-0414`、`tencent/Hunyuan-MT-7B` | [模型定价](https://siliconflow.cn/pricing) · [快速开始](https://docs.siliconflow.com/cn/userguide/quickstart) | 2026-12-04 |
| [SambaNova Cloud](#api-sambanova) | 官方免费表列两款 Preview，每款 20 次/分钟、20 次/日、20 万 tokens/日。官方限流表与注册计划页对支付门槛的措辞不同 | `gpt-oss-120b`、`gemma-4-31B-it` | [免费限流表](https://docs.sambanova.ai/docs/en/models/rate-limits) · [接入文档](https://docs.sambanova.ai/docs/en/get-started/overview) · [套餐页](https://cloud.sambanova.ai/plans) | 2026-12-04 |
| [Kilo Gateway](#api-kilo) | 官方允许匿名访问免费模型，200 次请求/小时/IP。指定免费模型或 `kilo-auto/free` | `kilo-auto/free` | [认证和匿名额度](https://kilo.ai/docs/gateway/authentication) · [计费](https://kilo.ai/docs/gateway/usage-and-billing) | 2026-12-04 |
| [Requesty](#api-requesty) | 免绑卡免费计划，每日 200 次、每分钟 20 次，具体免费模型档期随目录变动 | `google/gemma-4-31b-it`、`nvidia/nemotron-3-nano-omni-30b-a3b-reasoning`、`nvidia/nemotron-3-ultra-550b-a55b` | [实时免费模型](https://www.requesty.ai/models/free) · [免费条款](https://www.requesty.ai/terms) · [限流说明](https://www.requesty.ai/blog/openrouter-free-models) | 2026-12-04 |
| [BazaarLink](#api-bazaarlink) | 未充值账号共享每天 60 加权单位，默认 10 次/分钟。长上下文消耗更多单位，联网另计 | `auto:free` | [免费规则和接入](https://bazaarlink.ai/en/docs) · [免费模型入口](https://bazaarlink.ai/free) | 2026-12-04 |
| [Vercel AI Gateway](#api-vercel) | 每团队每月 $5 可用额度，只用于免费档资格模型。购买充值后转付费档。另有少量零价促销路由。团队需添加有效支付方式 | `nvidia/nemotron-3.5-lightning-free`、`recursive/flint-v1.1`、`reflection/beam-contributor` | [定价](https://vercel.com/docs/ai-gateway/pricing) · [免费档资格目录](https://vercel.com/ai-gateway/models?freeTier=true) · [零价模型](https://vercel.com/ai-gateway/models?features=free) · [开通要求](https://vercel.com/docs/ai-gateway/getting-started) | 2026-12-04 |
| [讯飞星火 Lite](#api-spark) | 领取后可使用 Lite 免费 API，实际并发以控制台为准 | `lite` | [HTTP 接口](https://www.xfyun.cn/doc/spark/HTTP%E8%B0%83%E7%94%A8%E6%96%87%E6%A1%A3.html) · [星火服务](https://www.xfyun.cn/services/sparkapi) | 2026-12-04 |
| [魔搭 ModelScope API-Inference](#api-modelscope) | 实名绑定账号可按登录任务每天领取 200 + 50 魔粒，每次调用按模型扣 0.5、1 或 2 魔粒，面向体验使用 | `Qwen/Qwen3.5-35B-A3B` | [额度限制](https://www.modelscope.cn/docs/model-service/API-Inference/limits) · [魔粒规则](https://www.modelscope.cn/docs/magicube/intro) · [接入文档](https://www.modelscope.cn/docs/model-service/API-Inference/intro) | 2026-12-04 |
| [Token Harbor](#api-tokenharbor) | 免费额度按首次调用起滚动 7 天计算。限 `:free` 路由，免费模型以现行目录为准 | 见官方目录 | [定价](https://tokenharbor.ai/pricing) · [免费额度规则](https://tokenharbor.ai/docs/billing/cashback) · [快速开始](https://tokenharbor.ai/docs/getting-started/quickstart) · [地区限制](https://tokenharbor.ai/faq) | 2026-12-04 |
| [Onomeo](#api-onomeo) | 免费模型按账号每日 10 次、同网络每日 20 次，独立于网页活动奖励 | 见官方目录 | [帮助与额度](https://onomeo.com/zh/help) · [模型目录](https://onomeo.com/zh/models) | 2026-12-04 |
| [CheapLLM](#api-cheapllm) | 免费账户按小时限量。当前接入页称 25,000 输入及 5,000 输出 tokens，条款保底 5,000 / 1,000 | `deepseek-v4.1-flash-1017` | [首页公告](https://cheapllm.shop/zh/) · [条款](https://cheapllm.shop/zh/terms/) · [接入与当前额度](https://cheapllm.shop/integrations) | 2026-12-04 |
| [Zro（MoonMath）](#api-zro) | DeepSeek V4.1 Flash 有每日免费用量。免费档可能保留请求内容和日志 | `deepseek-v4.1-flash` | [定价](https://zro.moonmath.ai/pricing) · [快速开始](https://zro.moonmath.ai/docs/quickstart) | 2026-12-04 |
| [Aion Labs](#api-aion) | 官方免费档验卡后为 15 次/分钟、20,000 tokens/分钟及 20,000 tokens/日 | `aion-labs/aion-3.5-mini` | [免费限流规则](https://www.aionlabs.ai/docs/rate-limits/) · [模型列表](https://www.aionlabs.ai/docs/models/) | 2026-12-04 |
| [Experiential Labs](#api-experiential) | 免费核心模型共享 10 次/分钟、25 万 tokens/分钟、每日 100 万输入和输出 tokens（UTC）。临时 $1 验卡，官方注明原路退回 | 见官方目录 | [最新开通与限额](https://www.experientiallabs.ai/setup) · [模型目录](https://platform.experientiallabs.ai/models) | 2026-12-04 |
| [OrcaRouter](#api-orcarouter) | 免费自动路由和可轮换免费模型，按平台资格解锁。新用户须查当前免费档的 GitHub 账号资格条件 | `orcarouter/free`、`deepseek/deepseek-v4.1-flash-free` | [免费模型与资格](https://www.orcarouter.ai/offers) · [服务主页](https://www.orcarouter.ai/) · [示例模型](https://www.orcarouter.ai/models/deepseek-v4.1-flash-free) | 2026-12-04 |
| [xKiro](#api-xkiro) | 免费账号每日 50 万 tokens，按官方规则验证后 100 万，UTC 00:00 重置 | `cohere/aya-expanse-32b`、`cohere/aya-vision-32b`、`cohere/command-a` | [套餐](https://docs.xkiro.com/guides/pricing/) · [额度](https://docs.xkiro.com/api/rate-limits/) · [模型资格](https://docs.xkiro.com/models/tiers/) | 2026-12-04 |
| [AMD Radeon Token Factory（中国站）](#api-amd-radeon) | 个人开发或试验免费，按账户每日点数限额，北京时间 00:00 重置。禁止向第三方经网关转供和合并多人密钥 | `DeepSeek-V4-Flash` | [免费规则及接口](https://amd-aim.github.io/radeon-cloud-docs/guides/token-factory/) · [中文模型接口](https://amd-aim.github.io/radeon-cloud-docs/zh-cn/guides/model-apis/) · [条款](https://amd-aim.github.io/radeon-cloud-docs/api/terms/) | 2026-12-04 |
| [ExosAI](#api-exosai) | 公开目录明确标为免费、两端零价且非维护的路由可用。当前已知免费聊天路由限 15 次/分钟，按模型另有 token 限制 | `deepseek-4.1-flash-1017-fast:free`、`moonshotai/kimi-k3.1-pro:free`、`qwen/qwen3.8-27b:free` | [免费政策](https://exosai.tech/free-ai-api) · [速率限制](https://docs.exosai.tech/rate-limits) · [机器目录](https://api.exosai.tech/v1/catalog) | 2026-12-04 |
| [TokenRouter](#api-tokenrouter) | 官方单模型卡标注当前输入及输出皆为 $0。配额和账户资格未公开，调用前按面板确认 | `deepseek/deepseek-v4.1-flash-1017-free` | [免费模型卡](https://www.tokenrouter.com/models/deepseek/deepseek-v4.1-flash-1017-free/) · [模型目录](https://www.tokenrouter.com/models/) | 2026-12-04 |
| [BeatAPI](#api-beatapi) | 三个专用 `-free` 文本 ID 不收 token 费。注册后默认可访问免费组的 Key 在零余额下每分钟可成功调用 1 次 | `deepseek-v4.1-flash-free`、`glm-5.3-flash-free`、`hy4-flash-free` | [当前免费模型](https://docs.beatapi.io/free-models) · [文本接口](https://docs.beatapi.io/text-api) · [公开目录](https://api.beatapi.io/v1/text/models) | 2026-12-04 |

## 开发与试用额度

| 渠道 | 免费条件与额度 | 模型 ID 示例 | 官方入口 | 核对日期 |
| --- | --- | --- | --- | --- |
| [SCB 10X Typhoon](#api-typhoon) | 面向研究的免费 API，官方限流 5 次/秒且 200 次/分钟 | `typhoon-v2.5-30b-a3b-instruct`、`typhoon-v2.1-12b-instruct` | [资格](https://docs.opentyphoon.ai/en/faq/) · [额度](https://docs.opentyphoon.ai/en/rate-limits/) · [快速开始](https://docs.opentyphoon.ai/en/quickstart/) | 2026-12-04 |
| [Cohere](#api-cohere) | 评估 Key 每月 1,000 次总调用，模型另设每分钟限制。生产用途另开生产 Key | `command-a-plus-05-2026`、`command-a-03-2025` | [额度与模型](https://docs.cohere.com/v1/docs/rate-limits) · [评估与生产](https://docs.cohere.com/docs/going-live) · [兼容接口](https://docs.cohere.com/docs/compatibility-api) | 2026-12-04 |
| [NVIDIA API Catalog / NIM](#api-nvidia) | NVIDIA Developer Program 成员可免费调用托管预览 API 作原型，具体额度和模型按账户面板 | `minimaxai/minimax-m3.1-flash`、`moonshotai/kimi-k3.1-pro`、`nvidia/nemotron-3.5-super-vl-120b-a12b` | [免费原型说明](https://docs.api.nvidia.com/nim/docs/run-anywhere) · [模型 API](https://docs.api.nvidia.com/nim/reference/llm-apis) · [预览模型卡](https://build.nvidia.com/minimaxai/minimax-m3.1-flash) | 2026-12-04 |
| [Cerebras Inference](#api-cerebras) | 新用户试用 $5，30 天有效，用完或到期后结束。须验证付款方式 | `gpt-oss-120b` | [试用限额](https://inference-docs.cerebras.ai/support/rate-limits) · [快速开始](https://inference-docs.cerebras.ai/quickstart) | 2026-12-04 |
| [百度飞桨 AI Studio 星河社区](#api-baidu-aistudio) | 每位开发者 100 万免费 tokens，不同模型扣减倍率不同。用完按平台规则付费补充 | `deepseek-v3`、`deepseek-r1` | [官方额度及接口](https://ai.baidu.com/ai-doc/AISTUDIO/rm344erns) | 2026-12-04 |
| [Google Cloud Gemini Enterprise Agent Platform 快速模式](#api-vertex-express) | 符合资格的新 Google Cloud 用户有 90 天免费快速模式，覆盖支持该模式且有配额的 API | 见官方目录 | [快速模式与免费资格](https://docs.cloud.google.com/gemini-enterprise-agent-platform/models/start/express-mode/overview?hl=en) | 2026-12-04 |
| [Nebius Token Factory Builders](#api-nebius-builder) | 通过 Builders 审核可获 $25 Token Factory 额度，发放后 90 天有效 | 见官方目录 | [申请条款](https://nebius.com/builders-terms-and-conditions) · [开发文档](https://docs.tokenfactory.nebius.com/quickstart) | 2026-12-04 |
| [模力方舟 Moark](#api-moark) | 默认免费体验访问令牌免购资源并按日限量。具体模型由账户控制台决定，面向体验 | 见官方目录 | [令牌与免费资格](https://www.moark.com/docs/account/access-token) · [接入说明](https://www.moark.com/docs/integrations/Development-Tools/Codex) | 2026-12-04 |
| [阿里云百炼（中国站）](#api-alibaba-cn) | 北京部署首次开通的实名用户可领指定模型 90 天额度，各模型单独核对。关闭超额计费请使用“免费额度用完即停” | `qwen-mt-uni`、`qwen-vl-ocr-2024-10-28` | [新人规则](https://help.aliyun.com/zh/model-studio/new-free-quota) · [示例模型额度](https://help.aliyun.com/zh/model-studio/qwen-mt-uni) · [模型价格](https://help.aliyun.com/zh/model-studio/model-pricing) | 2026-12-04 |
| [百度智能云千帆](#api-baidu-qianfan) | 新用户开通获指定模型各 100 万 tokens，3 个月有效，抵扣在线推理 | `ernie-4.5-turbo-128k` | [新人免费额度](https://cloud.baidu.com/doc/qianfan/s/Imi2rpirg) · [当前模型](https://cloud.baidu.com/doc/qianfan/s/rmh4stp0j) | 2026-12-04 |
| [火山引擎方舟](#api-volcengine-ark) | 平台赠送模型级免费推理额度，实际覆盖和余量见主账号控制台。安心体验模式只使用赠送额度 | 见官方目录 | [免费推理额度](https://docs.volcengine.com/docs/ark/free-inference-quota?lang=zh) · [安心体验](https://docs.volcengine.com/docs/ark/free-tokens-only-mode?lang=zh) | 2026-12-04 |
| [月之暗面 Kimi API（中国站）](#api-kimi-cn) | 首次注册平台并完成实名的境内手机号用户可领 ¥15 试用券，3 个月有效，Kimi K3 不适用 | 见官方目录 | [免费试用](https://www.kimi.com/help/kimi-api/api-free-trial) · [接入文档](https://platform.moonshot.cn/docs/guide/start-using-kimi-api) | 2026-12-04 |
| [AIHubMix](#api-aihubmix) | 新账号有 10 次免绑卡试用，指定免费模型共享。充值 $1 后有另一套每日限额 | `agents-a1-free`、`coding-glm-5.3-flash-free`、`coding-kimi-k3-free` | [免费计划与当前目录](https://aihubmix.com/models/free) · [官方文档](https://docs.aihubmix.com/) | 2026-12-04 |

## 当前限时与公测

| 渠道 | 免费条件与额度 | 模型 ID 示例 | 官方入口 | 核对日期 |
| --- | --- | --- | --- | --- |
| [腾讯云 TokenHub](#api-tencent-tokenhub) | 官方文档列语言/多模态模型 100 万 tokens 免费额度，1 年有效，按主账号维度与平台实际额度核对，未开后付费用尽即停。本期新人领取截至 2026-12-31，已到账额度的有效期另计。截止 2027-01-01 00:00 北京时间 | `hy3`、`hy4`、`hy4-flash` | [新人活动](https://cloud.tencent.com/document/product/1823/130053) · [接口与模型](https://cloud.tencent.com/document/product/1823/130079) | 2026-12-04 |
| [Reflection API](#api-reflection) | 官方公开公测免费，额度每天太平洋时间 00:00 重置，具体当日配额见账户 | `beam` | [公测价格](https://reflection.ai/legal/beta-pricing-information) · [开发文档](https://developers.reflection.ai/) | 2026-12-04 |
| [书生·端砚](#api-internai) | 官方计费文档列三款当前限时免费模型，活动变动以平台公告和控制台为准 | `intern-s2`、`Atria-Dawn-Preview`、`Agents-A1` | [模型限流与价格](https://discovery.intern-ai.org.cn/token-plan/home?dockey=04-model-limits-and-pricing.md&tabIndex=3) · [接入文档](https://discovery.intern-ai.org.cn/token-plan/home?dockey=07-agent-tools.md) | 2026-12-04 |
| [讯飞星辰 MaaS](#api-xfyun-maas) | 年终活动展示星火 X2.6 的 10 亿 tokens 领取额度。活动 2026-11-17 开始，领取资格及期限以活动页面为准 | `spark-x2.6` | [讯飞年终活动](https://www.xfyun.cn/activities/promotion) · [官方接入](https://maas.xfyun.cn/doc/) | 2026-12-04 |
| [商汤 SenseNova Token Plan（公测站）](#api-sensenova) | SenseNova 官网当前标明公测 $0/月，账户内的模型与用量限制以工作台为准。商汤国内另一个商业站的订阅是独立服务 | `sensenova-6.8-flash`、`sensenova-6.8-flash-lite` | [公测套餐](https://www.sensenova.ai/token-plan) · [官方开通](https://platform.sensenova.ai/) · [接入文档](https://github.com/OpenSenseNova/SenseNova-Skills/blob/main/INSTALL_CN.md) | 2026-12-04 |

## API 接入地址

| 渠道 | Base URL | 接入方式 |
| --- | --- | --- |
| <a id="api-groq"></a>GroqCloud | `https://api.groq.com/openai/v1` | OpenAI 兼容。注册获取 Key，Free Plan。 |
| <a id="api-gemini"></a>Google Gemini API | `https://generativelanguage.googleapis.com/v1beta/openai/` | OpenAI 兼容或 Google 原生 API。使用免费项目的 Key，须在官方支持地区。 |
| <a id="api-openrouter"></a>OpenRouter | `https://openrouter.ai/api/v1` | OpenAI 兼容。注册获取 Key。 |
| <a id="api-cloudflare"></a>Cloudflare Workers AI | `https://api.cloudflare.com/client/v4/accounts/{ACCOUNT_ID}/ai/v1` | OpenAI 兼容。需要 Cloudflare 账号 ID 和有 Workers AI 权限的 API Token。 |
| <a id="api-bigmodel"></a>智谱 BigModel（中国站） | `https://open.bigmodel.cn/api/paas/v4` | OpenAI 兼容。中国站账号与 API Key，按平台要求完成认证。 |
| <a id="api-zai"></a>Z.ai（国际站） | `https://api.z.ai/api/paas/v4` | OpenAI 兼容。国际站独立账号与 API Key。 |
| <a id="api-siliconflow"></a>硅基流动 SiliconFlow（中国站） | `https://api.siliconflow.cn/v1` | OpenAI 兼容。注册并创建 Key。 |
| <a id="api-sambanova"></a>SambaNova Cloud | `https://api.sambanova.ai/v1` | OpenAI 兼容。官方限流文档将未绑支付方式的账户归为 Free Tier，注册资格以控制台为准。 |
| <a id="api-kilo"></a>Kilo Gateway | `https://ai-gateway.kilo.ai/api/v1` | OpenAI 兼容。免费模型可按官方说明匿名调用，也可用账号 Key。已验证公开匿名路由能返回完整文本。 |
| <a id="api-requesty"></a>Requesty | `https://router.requesty.ai/v1` | OpenAI 兼容。注册获取 Key，在免费目录复制当前路由 ID。 |
| <a id="api-bazaarlink"></a>BazaarLink | `https://api.bazaarlink.ai/v1` | OpenAI 兼容。注册获取 Key，使用 `:free` 变体或 `auto:free`。有账户余额时核对付费回退设置，文本请求可设置 `X-Free-Fallback: false`。 |
| <a id="api-vercel"></a>Vercel AI Gateway | `https://ai-gateway.vercel.sh/v1` | OpenAI 兼容。使用免费点数前须为 Vercel 团队添加有效支付方式，再创建 API Key。 |
| <a id="api-spark"></a>讯飞星火 Lite | `https://spark-api-open.xf-yun.com/v1` | OpenAI 兼容。讯飞开放平台创建应用，并按文档配置 APIPassword。 |
| <a id="api-modelscope"></a>魔搭 ModelScope API-Inference | `https://api-inference.modelscope.cn/v1` | OpenAI 兼容。按平台要求绑定实名阿里云账号和邮箱，并使用访问令牌。 |
| <a id="api-tokenharbor"></a>Token Harbor | `https://tokenharbor.ai/v1` | OpenAI 兼容。注册取 Key，复制当前 Free 模型 ID。官方列有地区限制，包括中国大陆、香港及澳门。 |
| <a id="api-onomeo"></a>Onomeo | `https://onomeo.com/v1` | OpenAI 兼容。注册获取 Key，从模型页复制免费模型 ID。 |
| <a id="api-cheapllm"></a>CheapLLM | `https://cheapllm.shop/v1` | OpenAI 兼容。创建账户和 Key 后查看额度与模型列表。 |
| <a id="api-zro"></a>Zro（MoonMath） | `https://zro.moonmath.ai/v1` | OpenAI 兼容。注册创建 API Key，实际额度见账户。 |
| <a id="api-aion"></a>Aion Labs | `https://api.aionlabs.ai/v1` | OpenAI 兼容。免费档须验证银行卡，官方说明验证不收费。 |
| <a id="api-experiential"></a>Experiential Labs | `https://api.experientiallabs.ai/v1` | OpenAI 兼容。免费和促销模型须临时 $1 验卡，官方注明退回。 |
| <a id="api-orcarouter"></a>OrcaRouter | `https://api.orcarouter.ai/v1` | OpenAI 兼容。官方账户 API Key。 |
| <a id="api-typhoon"></a>SCB 10X Typhoon | `https://api.opentyphoon.ai/v1` | OpenAI 兼容。注册获取 Key，按研究用途条款使用。 |
| <a id="api-cohere"></a>Cohere | `https://api.cohere.ai/compatibility/v1` | 兼容端点或 Cohere 原生 API。注册取得 Evaluation Key。评估 Key 按官方评估许可使用。 |
| <a id="api-nvidia"></a>NVIDIA API Catalog / NIM | `https://integrate.api.nvidia.com/v1` | OpenAI 兼容。加入开发者计划，选择有 Hosted API 的模型并生成 Key。 |
| <a id="api-cerebras"></a>Cerebras Inference | `https://api.cerebras.ai/v1` | OpenAI 兼容。注册并核对试用方案。 |
| <a id="api-tencent-tokenhub"></a>腾讯云 TokenHub | `https://tokenhub.tencentmaas.com/v1` | OpenAI 兼容。开通 TokenHub 并创建 API Key，核对当前模型和余额。 |
| <a id="api-baidu-aistudio"></a>百度飞桨 AI Studio 星河社区 | `https://aistudio.baidu.com/llm/lmapi/v3` | OpenAI 兼容。个人访问令牌，当前可用 ID 可用账户查询 `/models`。 |
| <a id="api-vertex-express"></a>Google Cloud Gemini Enterprise Agent Platform 快速模式 | `https://aiplatform.googleapis.com/v1/publishers/google/models` | Google Cloud 原生 REST。按官方向导申请快速模式 Key。所列为 publisher 模型路径。 |
| <a id="api-nebius-builder"></a>Nebius Token Factory Builders | `https://api.tokenfactory.nebius.com/v1` | OpenAI 兼容。须申请并验证资格。按控制台的模型列表和额度调用。 |
| <a id="api-reflection"></a>Reflection API | `https://api.reflection.ai/openai/v1` | OpenAI 兼容。注册 Reflection 平台并生成 Key。 |
| <a id="api-internai"></a>书生·端砚 | `https://discovery-api.intern-ai.org.cn/v1` | 使用平台账户创建 Key，按书生·端砚接入文档切换对应模型。 |
| <a id="api-xkiro"></a>xKiro | `https://api.xkiro.com/v1` | OpenAI 兼容。注册创建 Key，按模型的 Free 资格筛选。 |
| <a id="api-amd-radeon"></a>AMD Radeon Token Factory（中国站） | `https://developer.amd.com.cn/radeon/api/v1` | OpenAI 兼容。注册 AMD 开发者账号并获取 Radeon Key。 |
| <a id="api-moark"></a>模力方舟 Moark | `https://moark.com/v1` | OpenAI 兼容。注册后选择免费体验访问令牌。 |
| <a id="api-xfyun-maas"></a>讯飞星辰 MaaS | `https://maas-api.cn-huabei-1.xf-yun.com/v2` | OpenAI Chat Completions。注册领取活动额度后创建 Key。 |
| <a id="api-exosai"></a>ExosAI | `https://api.exosai.tech/v1` | OpenAI 兼容。注册创建 Key，确认目录中的实际价格和计费字段。 |
| <a id="api-tokenrouter"></a>TokenRouter | `https://api.tokenrouter.com/v1` | OpenAI 兼容。注册获取平台 Key。 |
| <a id="api-alibaba-cn"></a>阿里云百炼（中国站） | `https://dashscope.aliyuncs.com/compatible-mode/v1` | OpenAI 兼容。开通百炼并创建北京地域 API Key，确认模型支持兼容端点。 |
| <a id="api-baidu-qianfan"></a>百度智能云千帆 | `https://qianfan.baidubce.com/v2` | OpenAI 兼容。开通千帆，按模型服务文档申请并使用 API Key。 |
| <a id="api-volcengine-ark"></a>火山引擎方舟 | `https://ark.cn-beijing.volces.com/api/v3` | OpenAI 兼容。注册火山引擎，按控制台设置 API Key 与模型或接入点 ID。 |
| <a id="api-kimi-cn"></a>月之暗面 Kimi API（中国站） | `https://api.moonshot.cn/v1` | OpenAI 兼容。注册并实名认证后创建 Key，先核对券的余额与适用模型。 |
| <a id="api-sensenova"></a>商汤 SenseNova Token Plan（公测站） | `https://token.sensenova.ai/v1` | OpenAI 兼容。使用公测站注册链接开通后创建 Key。 |
| <a id="api-beatapi"></a>BeatAPI | `https://direct.beatapi.io/v1` | OpenAI 兼容。注册并创建默认 auto 或有免费组权限的 API Key。 |
| <a id="api-aihubmix"></a>AIHubMix | `https://aihubmix.com/v1` | OpenAI 兼容。注册取 Key 并复制免费目录中的模型 ID。 |

<!-- 渠道目录结束 -->

## 更新与来源

GitHub Actions 每日北京时间 09:17 读取公开机器目录，按免费资格和价格增删模型，并隐藏已到截止时间的限免条目。抓取暂时失败时延用上一份成功结果和其核对日期。需通过公告、文档或新渠道检索才能判定的更新按日复核，依据核对结果提交。

初始线索来自三个参考目录，并通过其他公开目录和搜索补充。上游平台名称、模型名称和标识归原权利人所有。仓库原创内容与更新脚本采用 MIT 许可证。 [awesome-free-llm-api](https://github.com/peter123023/awesome-free-llm-api) · [AIMap 免费模型](https://aimap.page/zh-hans/free-models/) · [LMSpeed 免费模型](https://lmspeed.net/zh/free) · [MIT 许可证](MIT许可证.md)
