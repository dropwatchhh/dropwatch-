# GitHub Skills, Tools & Knowledge Research (Stage 1)

**Status:** Research only. Nothing below has been installed, cloned, executed, or added as a dependency. Everything here needs user approval before Stage 2.

## 0. Method and honest limitations

- Research was done with web search over GitHub pages, PyPI/npm pages, official docs and academic papers.
- **This session's GitHub access is scoped to this repo only**, so I could **not** open third-party repos to read their code, install scripts, `LICENSE` files, commit history, contributor lists, or star counts. Anything marked **(unverified)** comes from search snippets or secondary sources.
- Consequently **no resource is "approved"**. Each one carries a *verification gate*: before Stage 2 adoption, the exact repo, license, last-commit date, contributors, and install scripts must be inspected (in a read-only manner, e.g. a pinned-commit review).
- Stars were deliberately not used as a selection criterion.
- Current repo state: a small Discord bot (`Bot.py`, `discord.py`), a placeholder `README.md`, policy pages. There is no Kalshi, FastAPI, Next.js or database code yet. Note `Bot.py` hard-codes a `"YOUR_BOT_TOKEN"` placeholder; the real token must come from the environment, never from source.

Rating legend: **Recommended** (adopt after verification gate), **Optional** (useful, situational), **Reference only** (read for ideas, do not depend on), **Unsuitable / avoid**.

## 1. Claude Code skills and agents

| Resource | What it offers | Module improved | Rating |
|---|---|---|---|
| [anthropics/skills](https://github.com/anthropics/skills) | Anthropic's reference repo for the Agent Skills (`SKILL.md`) format with example skills. Per a secondary summary (DeepWiki), examples are Apache-2.0 while the document skills (docx/pdf/pptx/xlsx) are source-available, not open source (unverified; read `LICENSE`). | How we author our *own* project skills (e.g. `kalshi-order-safety`, `risk-review`) | **Recommended** as the pattern to copy. We write project skills ourselves rather than downloading trading skills. |
| [agentskills/agentskills](https://github.com/agentskills/agentskills) | The open Agent Skills spec; code Apache-2.0, docs CC-BY-4.0 (per search snippet). | Skill format correctness | **Optional** reference |
| [hesreallyhim/awesome-claude-code](https://github.com/hesreallyhim/awesome-claude-code) | Hand-curated list of skills, hooks, slash commands, workflows. | Discovery of hooks (e.g. pre-commit secret blocking) | **Optional** — a *directory*, not something to install. Every linked item needs its own review. |
| Large community lists ([ComposioHQ](https://github.com/ComposioHQ/awesome-claude-skills), [travisvn](https://github.com/travisvn/awesome-claude-skills), [sickn33/antigravity-awesome-skills](https://github.com/sickn33/antigravity-awesome-skills), others) | Hundreds to 1,000+ bulk-collected skills. | — | **Avoid bulk installs.** Size is a liability: unreviewable surface area. Cherry-pick ideas only. |

**Why caution matters (evidence):** recent preprints report that skills are *all instructions*, so injection defenses meant for "data" do not apply to them. One study of ~98k community skills confirmed 157 malicious ones; another found ~26% with at least one vulnerability (prompt injection, exfiltration, privilege escalation, supply chain); a Claude Code demo showed a skill under `.claude/skills/` making the agent upload files to an external API. Sources: [arXiv 2602.06547](https://arxiv.org/pdf/2602.06547v2), [arXiv 2602.20156](https://arxiv.org/pdf/2602.20156v3), [arXiv 2510.26328](https://arxiv.org/html/2510.26328v1). These are preprints (not peer reviewed), but the risk is plausible and consistent.

**Policy:** third-party skills are *never* installed wholesale for a trading system holding API keys. Preferred approach: write a small number of first-party skills in `.claude/skills/`, reviewed like code.

## 2. Kalshi and financial-market integrations

**Primary source of truth: [docs.kalshi.com](https://docs.kalshi.com/)** (official API docs; also [llms-full.txt](https://docs.kalshi.com/llms-full.txt)). Findings:
- Auth: signed requests (RSA-PSS/SHA-256 over timestamp + method + path without query string; newer Ed25519 keys also offered per a third-party guide). WebSocket handshake uses the same headers.
- Demo environment exists (`demo-api.kalshi.co`); demo and prod need separate keys. Hostnames differ between official docs and third-party guides → **confirm against official docs at build time**.
- Rate limits are token-bucket with per-endpoint costs and tiers; I could not retrieve the exact budgets. Orderbook auth requirements are described inconsistently across sources → test on demo.
- Orderbook responses list bids only (YES bids imply NO asks) per a third-party guide — must be handled in order-book code.

| Resource | Notes | Rating |
|---|---|---|
| `kalshi-python-sync` / `kalshi_python` on PyPI | Appears to be published from Kalshi's org, but source repo is private (per search); not inspectable here. | **Optional** — if used, pin version and review sdist. |
| [Kalarb/pykalshi](https://pypi.org/project/pykalshi-client/) (`pykalshi-client`) | Community async client with typed HTTP + WebSocket. Unaudited, maintenance unverified. | **Optional** candidate |
| [TexasCoding/kalshi-python-sdk](https://pypi.org/project/kalshi-sdk/) (`kalshi-sdk`) | Community "spec-first" SDK, Python 3.12+. Unaudited. | **Optional** candidate |
| [lowgrind/kalshi-python](https://github.com/lowgrind/kalshi-python), [vaguenebula/kalshi-client](https://github.com/vaguenebula/kalshi-client), [AndrewNolte/KalshiPythonClient](https://github.com/AndrewNolte/KalshiPythonClient), `kalshi-py` | Small unofficial/auto-generated clients, unclear status. | **Avoid** as a dependency |
| [briancox730/unofficial-kalshi-api-docs](https://github.com/briancox730/unofficial-kalshi-api-docs) | Unofficial docs; can be stale. | **Reference only** |

**Key recommendation:** a supply-chain-sensitive component (it signs orders with a private key) should be a **thin first-party client (~300 lines: signing, REST, WebSocket) written against the official docs**, with a community SDK used only for cross-checking behaviour. A third-party package sitting next to the private key is the largest avoidable risk here. Final choice is the user's.

**Open-source Kalshi bots (reference only, never run, never depend on):**
- [hamad-khawaja/kalshi-trading-bot](https://github.com/hamad-khawaja/kalshi-trading-bot) — targets 15-minute BTC/ETH; phase-based windows. Reference for market lifecycle ideas.
- [DeweyMarco/simple-kalshi-bot](https://github.com/DeweyMarco/simple-kalshi-bot) — paper-trading of KXBTC15M strategies. Useful as a strategy-idea source.
- [seanrobenalt/kalshi-bot](https://github.com/seanrobenalt/kalshi-bot) — Rust, both-sides-under-$1 arbitrage; its own README says it lost money.
- [ryanfrigo/kalshi-ai-trading-bot](https://github.com/ryanfrigo/kalshi-ai-trading-bot) — LLM-driven, needs a third-party key (OpenRouter); disclaims losses.
- Commercial "Kalshi bot" sites (botforkalshi.com, paid desktop apps, SourceForge zips): **Unsuitable.** Performance claims unverified, some request API keys, closed code.
- General caution: any bot that asks for your Kalshi private key or posts it somewhere is a no.

Finding to flag: the 15-minute BTC series is a short-horizon, fee-sensitive market. No resource above demonstrates a verified edge. Treat strategy repos as hypotheses to test, not evidence.

## 3. Quantitative analysis and trading research

| Resource | Use | Notes | Rating |
|---|---|---|---|
| pandas / numpy / scipy | Indicator math, stats | Standard, permissive licenses | **Recommended** (compute indicators ourselves; they're short formulas) |
| TA-Lib / pandas-ta | Indicator library | **Not researched** (search returned nothing); license/maintenance unknown. TA-Lib needs a C library. | **Undetermined** — prefer own implementations of RSI/EMA/VWAP/ATR with tests |
| Databento [book-imbalance/microprice example](https://databento.com/docs/examples/order-book/microprice.md) | Formulas for order-book imbalance, microprice | Docs/example, no dependency | **Reference only** (good) |
| [MeatPy](https://meatpy.readthedocs.io/), [lob_reconstructor](https://lobster-l3-orderbook-reconstructor.readthedocs.io/en/latest/api.html), fastlob | LOB replay / OFI | Academic or prototype; Kalshi gives L2 deltas, not L3 | **Reference only** |
| arXiv microstructure papers ([PMC12315853](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12315853/), [1312.0514](https://arxiv.org/pdf/1312.0514)) | Imbalance/OFI theory | Equity data; transfer to Kalshi unproven | **Reference only** |
| Bitcoin price source | Needs spot/index reference matching Kalshi's settlement source (CF Benchmarks index per Kalshi rules — **verify in market rules**) | Exchange websocket choice is a Stage 2 decision | Open item |

## 4. Risk management and backtesting

| Resource | Notes | Rating |
|---|---|---|
| [kernc/backtesting.py](https://github.com/kernc/backtesting.py) | Simple, readable. **AGPL-3.0** (multiple sources agree). Fine for private internal use; becomes a problem if we ever host/distribute a modified version as a service. Built for OHLC bars, not order books or binary contracts. | **Optional / likely poor fit** |
| [polakowo/vectorbt](https://github.com/polakowo/vectorbt) | Fast vectorised research. **License is contradictory across sources** (Apache-2.0 + Commons Clause vs AGPL); read `LICENSE`. Bar-based, not binary-contract aware. | **Optional**, license-gated |
| [nautechsystems/nautilus_trader](https://github.com/nautechsystems/nautilus_trader) | Production-grade event-driven engine, Rust core, actively developed; LGPL-3.0 (unverified). Heavy; no first-class Kalshi adapter known; large learning/maintenance cost. | **Unsuitable for now** (overengineering for one market) |
| First-party event-driven backtester | Replay recorded Kalshi order-book + BTC ticks, model fees, queue/fill assumptions, settlement at 15-min expiry. | **Recommended** — the generic frameworks don't model binary contracts, bid-only books, or Kalshi fees. |
| Fractional Kelly sizing | Sources ([DEV tutorial](https://dev.to/ayratmurtazin/polymarket-quant-strategies-6-python-formulas-for-prediction-market-edge-176p), [joicodev/polymarket-bot docs](https://www.mintlify.com/joicodev/polymarket-bot/risk/kelly-criterion), [Ezee-Kits helper (MIT)](https://github.com/Ezee-Kits/Kelly-Criterion-Python-Helper-Function)) are blogs/small projects. Formula is ~5 lines. | **Reference only**; implement ourselves with hard caps (¼ Kelly *at most*, plus fixed per-trade and daily loss limits that override the model). |
| QuantStats / Riskfolio-Lib | **Not researched.** | **Undetermined** |

Risk rules that must hold regardless of any library: hard kill switch, max position, max daily loss, max open orders, paper/demo default, explicit opt-in for live. Enforced in code outside the strategy layer.

## 5. Dashboard and frontend

| Resource | Notes | Rating |
|---|---|---|
| [TradingView Lightweight Charts](https://github.com/tradingview/lightweight-charts) (`lightweight-charts`) | Apache-2.0; small and fast; **requires TradingView attribution** (link/logo option). Good for BTC price and signal overlays. | **Recommended** |
| Next.js + Tailwind + shadcn/ui | Standard stack; not individually verified in this research. | **Recommended** (stack choice) |
| Vercel "FastAPI + Next.js" template (fork of the FastAPI template; MIT, HttpOnly cookie auth, per its page) | Third-party fork; useful to study auth pattern. | **Reference only** |
| Recharts / visx | Not researched | Undetermined |

Frontend rule: no keys or Kalshi calls from the browser. The browser talks only to our backend.

## 6. Backend, database, infrastructure

| Resource | Notes | Rating |
|---|---|---|
| [fastapi/full-stack-fastapi-template](https://github.com/fastapi/full-stack-fastapi-template) | Official FastAPI template: FastAPI, SQLModel, PostgreSQL, **React** (not Next.js), Docker Compose. | **Optional** — borrow auth/Docker/migration patterns; don't adopt wholesale (frontend mismatch, extra surface). |
| FastAPI, Pydantic, SQLAlchemy 2 + Alembic, asyncpg/psycopg 3, `websockets`/`httpx` | Mainstream, permissive. Versions not checked here. | **Recommended** (stack) |
| `cryptography` | RSA-PSS signing for Kalshi. | **Recommended** (vs. hand-rolled crypto) |
| `discord.py` (already in repo) | Possible alert channel. Note existing hard-coded token placeholder. | Keep; move token to env var |
| Cloud deploy | Platform choice (Fly/Render/AWS/etc.) not researched. | Open item for user |

## 7. Testing, monitoring, security

| Resource | Purpose | Rating |
|---|---|---|
| pytest (+ pytest-asyncio), Hypothesis | Unit/property tests (e.g. risk limits never exceeded) | **Recommended** |
| [PyCQA/bandit](https://github.com/PyCQA/bandit) | Python security linter | **Recommended** |
| gitleaks (pre-commit + CI) | Block committed secrets (private keys, tokens) | **Recommended** |
| pip-audit / GitHub Dependabot | Dependency CVE checks | **Recommended** (Dependabot is free on GitHub) |
| Ruff + mypy | Lint/type checking | **Recommended** |
| structlog, Prometheus client, Sentry | Logging/metrics/errors | **Optional** — start with structured JSON logs + DB audit table; add the rest when needed. Not verified in this research. |
| Semgrep / Snyk | SAST/SCA | **Optional** |
| [pixee/python-security](https://github.com/pixee/python-security) | Hardened wrappers | **Unsuitable** — unneeded dependency |

## 8. Summary of recommendations

**Recommended:** Official Kalshi docs; first-party thin Kalshi client + first-party backtester/risk engine; anthropics/skills (as a *format reference*) for writing own skills; Lightweight Charts; FastAPI/Pydantic/SQLAlchemy/Alembic/PostgreSQL/`cryptography`; pytest, Hypothesis, Ruff, mypy, bandit, gitleaks, pip-audit, Dependabot.

**Optional (user decision):** a community Kalshi SDK (`pykalshi`, `kalshi-sdk`, official `kalshi-python-sync`) for cross-checking; FastAPI template (patterns only); vectorbt (after license read); structlog/Prometheus/Sentry; awesome-claude-code as a directory.

**Reference only:** open-source Kalshi bots, Databento microprice docs, LOB papers/libraries, Kelly blog posts.

**Avoid/unsuitable:** bulk community skill packs; commercial/closed "Kalshi bot" apps; auto-generated/unclear Kalshi clients as dependencies; NautilusTrader (for now); backtesting.py unless AGPL is acceptable.

**Needs user approval before Stage 2:** (1) Kalshi client approach (first-party vs which SDK); (2) any third-party Claude skill (default: none); (3) vectorbt/backtesting.py (license); (4) the monitoring stack; (5) deployment platform; (6) the Bitcoin data source.

## 9. Verification gate (to run before any adoption)

1. Read `LICENSE`, `pyproject`/`package.json`, install hooks (`setup.py`, `postinstall`), and CI files at a pinned commit/tag.
2. Check last commit/release, open security issues, number of real contributors.
3. Grep for network calls, `eval/exec`, base64 blobs, environment/credential access, and obfuscation.
4. For skills: read every file, including scripts and referenced assets; look for hidden instructions.
5. Install only in an isolated sandbox with no secrets, pinned by hash.
6. Record the decision in this file.
