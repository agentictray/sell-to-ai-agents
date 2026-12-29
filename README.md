# sell-to-ai-agents

**Checks if an AI agent could buy from your shop, and tells you what to change.**

![Would an AI agent buy this trail shoe? It can read the price and the stock. Reviews and product data are missing.](assets/sell-to-ai-agents.jpg)

## Install

Paste this to your AI agent:

```
Install the skill from https://github.com/agentictray/sell-to-ai-agents and check my product page
```

Or in your terminal:

```bash
npx skills add agentictray/sell-to-ai-agents
```

Free. Works in Claude Code, Codex and Cursor.

For claude.ai, download [the zip](sell-to-ai-agents.zip) and upload it under Customize > Skills.

## What you get

- What an AI agent can read on your product page, and what it can't.
- 12 checks: price, total cost, reviews, stock, returns, who sells it, checkout and more.
- The 5 things to fix first, with the exact words to change.
- 5 questions to ask ChatGPT and other agents, to see if they pick you.

## Ask it

- `Check mystore.com/products/my-product for AI agents`
- `Can an AI agent buy from my shop without an account?`
- `Why do AI agents skip my product?`

## Good to know

- It checks one page at a time.
- It can't see everything. When it doesn't know, it says so.
- Nobody can promise you more sales.
- Want your whole site checked, and who AI picks instead of you? Use [agentic-seo](https://github.com/agentictray/agentic-seo).

[See a full check](examples/trail-shoe.md). [Where the numbers come from](sell-to-ai-agents/references/sources.md).

MIT license. Made by [Traiano](https://github.com/agentictray).
