# External Tools, Web Research & Plugin Integrations

Overview of third-party extraction, search, browser automation, and runtime policy integrations operated alongside Hermes (`v1.0.7`, Python `3.14.9`) on the `1.9 GiB RAM` Ubuntu VPS.

## Active Integrations

| Integration | Status | Runtime Location / Install Method | Responsibility |
| :--- | :---: | :--- | :--- |
| **`search-cascade`** | Active | `plugins/search-cascade/` | Multi-key Tavily (`11`-key rotation) with automatic DuckDuckGo (`DDGS`) zero-cost failover. |
| **`hybrid-web`** | Active | `plugins/hybrid-web/` | Routes static URLs to `Trafilatura` and JS-heavy pages to `Crawl4AI` / low-RAM Jina Reader fallback, with Playwright child-process leak reaping. |
| **`web-trafilatura`** | Active | `plugins/trafilatura/` | Fast, low-memory HTML-to-text extraction for static pages. |
| **`Agent Reach 1.6.2`** | Active | Isolated `uv 0.14.0` tool (`~/.local/bin/agent-reach`, `~/.agents/skills`) | Multi-source web discovery and reading (Exa search + Jina Reader verified live; GitHub backend optional pending `gh` CLI). |
| **`hermes-session-reset-policy`** | Active | `~/.hermes/plugins/hermes-session-reset-policy` (`v0.5.0`) | Enforces `4h` inactivity (`idle_minutes: 240`) and `4 AM` daily session resets across root + all 8 department profiles. |
| **`Crawl4AI`** | Installed | Hermes venv (`~/.hermes/hermes-agent/venv/`) | Supplemental Playwright-backed JS rendering when static extractors fail. |
| **`MarkItDown`** | Installed | Hermes venv | Converts PDFs, Office docs, and HTML into structured Markdown. |
| **`Browser-Use`** | Installed | Hermes venv | Headless Playwright web interaction for complex multi-step browser tasks. |
| **`context7` MCP** | Active | Configured in `~/.hermes/config.yaml` (`mcp_servers`) | Read-only up-to-date library documentation lookup. |
| **`Scrapling` / `curl-impersonate`** | Standby | Optional Python / system binary | Anti-bot adaptive scraping and TLS fingerprint fallback when needed. |

## Disabled Runtime Plugins (Zero File Deletions)
- `qqbot`, `weixin`, and `model-providers/minimax` are explicitly disabled via `plugins.disabled` in `config.yaml` and all 8 profile configs to eliminate startup noise and RAM overhead without deleting upstream files.

## Explicitly Excluded Tools

| Tool | Reason for Exclusion |
| :--- | :--- |
| **Firecrawl** | AGPL-3.0 self-hosting license conflict and paid cloud pricing; `Crawl4AI` (Apache-2.0) + `Trafilatura` + Jina Reader cover extraction needs at `$0`. |
| **Crawlee** | Node.js/TypeScript-only stack; misaligned with Hermes's Python-native plugin architecture. |
| **AutoScraper** | Limited dynamic site coverage compared to `Crawl4AI` and `Trafilatura`. |
