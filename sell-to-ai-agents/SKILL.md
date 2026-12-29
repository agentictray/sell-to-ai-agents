---
name: sell-to-ai-agents
description: Audit a store, product page or pricing page for AI shopping agents (Grok Bot, Muse, Instinct, Dots, ChatGPT) and rank the fixes that get it picked and bought. Use when someone asks how to sell to AI agents, why agents skip their product, or how to get recommended and bought by AI shopping assistants.
license: MIT
---

# Sell to AI agents

Reads a page the way a shopping agent does, scores it on 12 checks and returns the fixes in order of impact.

Before scoring, read [references/what-agents-weigh.md](references/what-agents-weigh.md). For feeds, payment rails, bot rules and AI search, read [references/checklist.md](references/checklist.md). Sources: [references/sources.md](references/sources.md).

## Inputs

If something is missing, ask for it once:

- the URL: a product page, a store or a pricing page;
- what the person sells and to whom;
- the countries they sell in;
- one or two rivals a buyer compares them with;
- a checkout or cart URL, if they want the login check.

If the person gives only a URL, infer the rest from the page and say what you inferred.

## Steps

1. **See the page as an agent does.** Run:

   ```
   python3 scripts/agent_view.py <url> [--checkout <cart-or-checkout-url>]
   ```

   The script makes the following requests and reads:
   - fetches the raw HTML with no JavaScript, once as a browser and once with each AI agent's user agent;
   - reads robots.txt for the AI crawlers;
   - pulls price, stock, rating, review count, returns, shipping and discounts from the visible text and the JSON-LD.

   If the script cannot reach the site (for example, a sandbox without network), there are two fallbacks:
   - ask the person for the page source (in the browser: View source, then save) and their robots.txt, and run `python3 scripts/agent_view.py <url> --html page.html --robots robots.txt`;
   - or fetch the URL and /robots.txt with your web tool.

   List the checks you could not run.
2. **Score the 12 checks below** as pass, fix or unknown. Unknown is a valid result: never guess a value you could not see.
3. **Run the buyer test.** Write 5 prompts in the buyer's words:
   - a generic "best X";
   - one with a narrow job ("best X for daily use");
   - one "X vs rival";
   - one with a budget;
   - one "where to buy X".

   Give the prompts to the person to run in each agent they care about, or run them in any agent you can reach. Log the product and store each agent picked and the reason it gave, using the template in references/checklist.md.
4. **Write the report** in the format below.

## The 12 checks

| # | Check | Pass when | Finding behind it |
|---|---|---|---|
| 1 | Price readable | The price and currency are in the raw HTML, near the top of the text | Price decided 43% of agent picks |
| 2 | All-in total | Shipping, fees and subscription terms sit next to the price | Agents compare totals across stores |
| 3 | Reviews readable | The rating and review count are in the HTML | Reviews decided 30% of picks (Muse 10%, the other three 30 to 41%) |
| 4 | Stock stated | Availability is in the HTML | Stock decided 15% of picks |
| 5 | Returns and warranty | The return window and warranty are on the product page | At the same price, the better return terms won 86% of the time |
| 6 | Seller trust | The page says who sells it: official store, authorized dealer, warranty, company details | Agents picked the more trusted seller over a cheaper one 72% of the time |
| 7 | Discount sanity | No markdown above 50% on the same item, and no small discount used as the main lever. A "compared to other brands' retail" line is a judgment call: say so in the report | Under 10% off changed nothing; above 50% off, agents avoided the deal |
| 8 | Narrow job | The page names a use case and a buyer ("for fine hair", "for teams under 10") | Shark won 91% of generic hair dryer asks; Dyson won 88% once the buyer said daily use |
| 9 | Guest checkout | A buyer can pay without creating an account | 81% of guest checkouts reached the last step; every run on a login-only store stopped early |
| 10 | Agent access | The page answers AI user agents with 200, robots.txt allows the search and user agents, and no bot wall sits on cart or checkout | Amazon blocked three of the four agents at checkout in every attempt |
| 11 | Machine-readable offer | JSON-LD Product with an Offer (price, currency, availability), plus a product feed where the person sells | Feeds and checkout protocols read structured data; schema alone moved AI citations about 2%, within noise |
| 12 | Software only: API and MCP | A public API or official MCP server, and no terms that ban automated use | Dots dropped a tool that banned automated use and picked one with an official MCP |

Weights for ranking fixes: blockers first (checks 9 and 10, then 1). Then the pick drivers in order of weight: price, reviews, stock, returns, trust. Then the rest.

## Report format

1. **Verdict**: one line with checks passed out of 12 and the single biggest blocker.
2. **Scorecard**: a table with check, result, evidence and fix. Evidence quotes what the page or script showed.
3. **Top 5 fixes**, ranked. For each fix give:
   - the exact change: a copy line, a setting or a file;
   - the finding behind it, with its number and source.
4. **Buyer test log**, if it was run: prompt, agent, product picked, store, reason.
5. **Not checked**: what you could not see and how to check it.
6. **Date** of the report. Agents and payment rails change every month, so the person should rerun the buyer test every week.

## Rules

- Every number you cite comes from references/what-agents-weigh.md or references/sources.md, with its source. Never invent a statistic, and never promise a lift in sales.
- Quote the page for every pass and every fix.
- The script sends about ten requests per URL. Run it on single pages; do not loop it over a whole site.
- A 200 for an AI user agent shows the server does not block that name. Real agents also drive full browsers from known IP ranges, so confirm access with the buyer test.
- Write fixes as instructions the person can hand to a developer or copywriter as they are.
