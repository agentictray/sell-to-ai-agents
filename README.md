# sell-to-ai-agents

Claude skill that checks a store or product page the way AI shopping agents read it (Grok Bot, Muse, Instinct, Dots, ChatGPT) and returns the fixes, ranked.

## Install

Claude Code:

```
git clone https://github.com/Traianoverse/sell-to-ai-agents
cp -r sell-to-ai-agents/sell-to-ai-agents ~/.claude/skills/
```

Claude apps: download [sell-to-ai-agents.zip](sell-to-ai-agents.zip), then Customize > Skills > + > Create skill > Upload a skill. Code execution has to be on (Settings > Capabilities).

## Use

```
Check https://yourstore.com/products/your-product for AI shopping agents
```

Or run the script directly:

```
python3 sell-to-ai-agents/scripts/agent_view.py https://yourstore.com/products/your-product --checkout https://yourstore.com/checkout
```

## Checks

1. Price in the raw HTML
2. All-in total next to the price
3. Rating and review count readable
4. Stock stated
5. Returns and warranty on the page
6. Who sells it
7. Discounts under 50%
8. One narrow use case
9. Guest checkout
10. AI agents not blocked
11. Product and Offer in JSON-LD
12. API and MCP (software)

Example report: [examples/quince-crewneck.md](examples/quince-crewneck.md). Sources: [sources.md](sell-to-ai-agents/references/sources.md).

MIT
