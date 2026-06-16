# CMC Skill Hub Agent Starter

This repository contains a minimal local agent starter for CoinMarketCap Agent Hub / Skills Marketplace.

It connects to the CMC Skill Hub MCP endpoint over Streamable HTTP, finds available skills, executes a selected skill, and can wrap the response in Telegram-friendly Markdown.

## Why this exists

CoinMarketCap describes Agent Hub as a way for AI agents to call structured crypto-market skills instead of stitching together raw APIs and doing heavy parsing locally. The public Agent Hub page says the workflow is to add MCP to an AI agent and then ask the agent to run skills. The Skills Marketplace page positions skills as pipelines that route user requests into precise execution rather than raw data overload.

## Features

- Streamable HTTP MCP connection to `https://mcp.coinmarketcap.com/skill-hub/stream`.
- Header authentication with `X-CMC-MCP-API-KEY` from `CMC_MCP_API_KEY`.
- `find_skill` helper.
- `execute_skill` helper.
- Telegram Markdown report wrapper for skill output.
- No committed secrets.
- No third-party Python runtime dependencies.

## Setup

```bash
cp .env.example .env
# Edit .env and set CMC_MCP_API_KEY, or export it in your shell.
export CMC_MCP_API_KEY="your-key-here"
```

Optional:

```bash
export CMC_MCP_ENDPOINT="https://mcp.coinmarketcap.com/skill-hub/stream"
export CMC_MCP_TIMEOUT_SEC=300
```

## Find a skill

```bash
python -m cmc_agent_hub_agent.cli find "btc price"
```

## Execute the daily market overview skill

```bash
python -m cmc_agent_hub_agent.cli execute daily_market_overview --params '{"preview": true}'
```

## Generate Telegram Markdown

```bash
python -m cmc_agent_hub_agent.cli execute daily_market_overview --params '{"preview": true}' --telegram-report
```

## Notes

- Do not commit `.env` or any file containing your CMC MCP API key.
- If your IDE or CLI already has CMC Skill Hub configured as an MCP server, you can use the native tool names exposed by that client instead of this standalone CLI.
- Some long-running skills can take more than 60 seconds, so keep `CMC_MCP_TIMEOUT_SEC=300` for preview and production tests.
