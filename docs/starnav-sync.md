# StarNav sync and chat route review

The free model directory on [StarNav](https://starnav.naipi11.xyz/) uses `data/providers.json` and `data/model-catalog.json` from one commit on this repository's `main` branch. A route can appear in the directory without being available for public chat on StarNav.

## Daily refresh

- **Primary:** 01:17 UTC (09:17 UTC+08:00).
- **Backup:** 06:43 UTC (14:43 UTC+08:00).

GitHub Actions can start a scheduled run later than its configured time. The refresh jobs are serialized. A scheduled run checks the current committed data and skips if every active official feed already has a successful snapshot for the current UTC+08:00 date and the generated files are current. A failed feed keeps its last valid snapshot and original date, so the later run can retry feeds that have not been updated for the day. To force a refresh, run **Refresh free model catalog** manually on `main`.

## Read-only production check

**Verify StarNav catalog integration** runs after a successful refresh, on relevant pushes to `main`, and on manual dispatch. It looks up the current GitHub commit instead of using the commit that started the refresh. It checks the complete provider and feed data, their dates and the published version, and verifies that chat availability and capability flags match the directory and, after migration, the reviewed chat routes. The check retries for up to six minutes to allow the public endpoints to catch up. It uses public GET requests only: it sends no messages, runs no models, consumes no chat quota and cannot verify runtime quota enforcement.

A failed **Refresh free model catalog** run means the source refresh or publication needs inspection; affected feeds retain their last successful dates. A failed **Verify StarNav catalog integration** run points to a mismatch, stale snapshot, unavailable endpoint or chat policy issue; the job log gives the reason. GitHub shows both statuses under **Actions**. Failed run notifications follow the repository and account's GitHub Actions notification settings.

The verifier accepts the legacy chat response during rollout and reports enabled routes outside the new approval list. Once the new endpoint is live, set the repository Actions variable `STARNAV_REQUIRE_CHAT_POLICY` to `true` to require version 1 in subsequent checks. The same requirement can be enabled for a single manual run. Any endpoint already advertising `approvalVersion` must meet the new policy regardless of the variable.

## Approving a new chat route

Keep new discoveries in the directory until reviewed for public chat. Add an entry to `data/starnav-chat-approved.json` only for a Kilo route with current official evidence that permits the intended public use, confirms zero cost, and rules out a paid fallback. Check whether a free offer is limited to trial or evaluation use and whether the route supports text chat. Record the bare Kilo ID, UTC+08:00 review date, official HTTPS evidence, output token cap, and verified file, image and audio capability flags. Directory membership, a `:free` suffix or an upstream alias alone does not grant approval. Remove routes when eligibility or public-use terms change. The published chat list must use the approval record from the same commit as the model directory.

Review on 2026-12-07 (UTC+08:00): Kilo's official catalog lists Liquid LFM, Particle-1 and Flint 1.1 with zero prompt and completion prices. The exact `:free` routes use the documented anonymous tier, and StarNav requires visitors to accept the Kilo terms before sending. The four NVIDIA routes are excluded from public chat because Kilo documents its NVIDIA free endpoints as trial-only; Auto Free is also excluded because it may select those endpoints. The removed ERNIE route is absent from the current free catalog, and ScaleDown is a tool selector rather than a text-chat model. These exclusions do not hide valid reference listings in the directory. [Official catalog](https://api.kilo.ai/api/gateway/models) · [Authentication](https://kilo.ai/docs/gateway/authentication) · [Trial and Auto Free details](https://kilo.ai/docs/getting-started/using-kilo-for-free) · [Terms](https://kilo.ai/terms)

Review on 2026-12-08 (UTC+08:00): `google/gemma-4-31b-it:free` remains outside the approved public-chat routes. Kilo lists it at zero prompt and completion prices with text output, but its Google AI Studio backend has professional and business-use, age, region, and downstream-use restrictions. No current official evidence establishes that Kilo grants broader public rights for this route. The three approved routes are unchanged. [Kilo catalog](https://api.kilo.ai/api/gateway/models) · [Kilo trial and Auto Free details](https://kilo.ai/docs/getting-started/using-kilo-for-free) · [Google AI Studio terms](https://ai.google.dev/gemini-api/terms)
