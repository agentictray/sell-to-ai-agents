# Full checklist: selling to AI agents

Use the 12 checks in SKILL.md for a product page. Use this list when the person asks for the whole picture: catalog, payments, bot rules and AI search. Numbers come with their sources in sources.md.

## 1. Be the product agents pick

- [ ] Price is competitive for the job named in the prompt. After fit, price decides 43% of agent picks, reviews 30% and stock 15%. Brand name decides under 1%.
- [ ] One narrow job per page. Shark won 91% of generic hair dryer asks; Dyson won 88% once the buyer said daily use.
- [ ] You are the default somewhere. A product one agent picks has a 73% chance of being picked by another, so the first winner keeps winning.
- [ ] Trust is visible: authorized seller, warranty, return terms. The more trusted seller won 72% of the time, and the better return policy won 86% of the time at the same price.
- [ ] Discounts stay between 10% and 50%. Under 10% changes nothing. Above 50%, agents avoid the deal.

## 2. Let the agent read, price and check out

- [ ] All-in price near the top of the page: shipping, subscription terms, returns and warranty. Agents compare totals.
- [ ] Prices, specs and limits are in plain HTML. Content that loads through JavaScript can come back empty to a crawler.
- [ ] Pop-ups, cookie walls and nav clutter are stripped from the pages agents need (specs, prices, answers).
- [ ] Product feed submitted to ChatGPT with stable item IDs. Price and stock refresh every 15 minutes, and live checks get an answer in under 4 seconds.
- [ ] On Google: native_commerce checkout turned on in Merchant Center, and /.well-known/ucp published.
- [ ] Guest checkout. Agents finished 81% of guest checkouts and none that required an account.
- [ ] Software: an API and an MCP server, and no terms banning automated use. An agent dropped a tool that banned automated use and picked one with an official MCP.

## 3. Stop declining good agent orders

- [ ] Bot rules audited on cart and checkout. Amazon blocked three of the four big shopping agents at checkout in every attempt.
- [ ] Signed agents allowlisted. ChatGPT's browser signs every request with Web Bot Auth, and Cloudflare, Akamai and HUMAN can verify it.
- [ ] Agent signatures checked for expiry and replay. Visa's agent signatures expire within 8 minutes and carry a nonce; never accept the same nonce twice.
- [ ] A decline ladder in place of blanket declines: approve, cap the amount, ask the user to confirm, and decline last. Chargebacks on agent orders are still the merchant's.

## 4. Plug into the rails agents pay with

- [ ] ChatGPT Wallet: no integration needed. The agent pays with a network token on the current checkout.
- [ ] Google UCP: checkout inside AI Mode and Gemini, and the store stays merchant of record.
- [ ] Stripe Shared Payment Tokens are scoped and time-limited. Charge them like any payment and never reuse one.
- [ ] Software or data sold per request: x402 or MPP.
- [ ] Ask the acquirer about Visa Agentic Ready and Mastercard Agent Pay, then test real agent orders.

## 5. Let AI crawlers in

- [ ] robots.txt allows OAI-SearchBot, ChatGPT-User, Claude-SearchBot, Claude-User and PerplexityBot. Training bots can stay blocked and the site can still get cited.
- [ ] On Cloudflare, check the Search, Agent and Training switches. New domains block Agent on pages with ads.
- [ ] Server logs show which pages AI bots hit, how often, and which return errors. Canonicals, redirects and dead URLs that AI keeps citing get fixed.
- [ ] Skip llms.txt. Of the sites that publish one, 97% got zero requests in a month.
- [ ] Keep schema for Google rich results and feeds. Pages that added it moved about 2% in ChatGPT and AI Mode citations, within noise.

## 6. Get into the sources AI reads

- [ ] Every URL that AI cites for your buyer prompts is saved, and the domains are ranked by count. That ranking is the PR list.
- [ ] You are on third-party "best X" lists. They are 43.8% of the pages ChatGPT cites on top-of-funnel buying prompts, and 80.9% of list citations go to lists the brand did not write.
- [ ] Your own product pages are complete. ChatGPT scopes about 1 in 6 of its searches to a single site.
- [ ] Reddit is measured by how often answers name you. Reddit fell from 3.83% to 0.52% of ChatGPT's visible citations in four days in August 2026, and ChatGPT still reads it to build answers.
- [ ] Description, category, pricing and features match on every profile (G2, Capterra, GitHub, LinkedIn, Crunchbase, marketplaces). AI repeats whichever version it finds.
- [ ] Small blogs and creators that already get cited for your prompts are pitched first.

## 7. Write pages AI can quote

- [ ] The answer comes in the first sentence, and every H2 is a question buyers ask.
- [ ] Every section stands alone with its own subject and numbers, because AI lifts single passages.
- [ ] Long pages carry 2 or 3 tables (pricing, limits, comparisons). Engines parse tables and skip most images.
- [ ] One page per buyer question, per "you vs rival" and per "alternatives to rival", each saying where the rival wins.
- [ ] Pages per use case, team size and industry. Narrow prompts are the cheapest to win.
- [ ] Numbers nobody else has: benchmarks, pricing studies, customer data.
- [ ] Key pages updated every month, with the date shown. 76.4% of ChatGPT's most-cited pages were updated in the last 30 days.

## 8. Fix what AI says about you

- [ ] Every month, ask each engine about your pricing, features and limits. Log each wrong claim, trace it to its page, and fix that page or ask its owner to.
- [ ] Docs, pricing and changelogs are current. Old pages are where wrong prices and dead features come from.
- [ ] Selling to developers: Claude Code and Cursor can install your SDK from the docs alone.

## 9. Measure

- [ ] Real buyer prompts are collected from sales calls, support tickets, Reddit and an onboarding question ("Did an AI tool send you? What did you ask it?"). One company collected 9,214 answers in about three months this way.
- [ ] Brand-name prompts are kept out of the visibility score. They inflate it.
- [ ] One AI channel in analytics: referrers chatgpt.com, perplexity.ai, claude.ai and gemini.google.com, plus utm_source=chatgpt.com. Many of these visits otherwise land in Unassigned or Direct.
- [ ] "AI assistant" is an answer to "How did you hear about us?", with a follow-up on the prompt.
- [ ] AI signups and revenue are reported next to the other channels. One SaaS got 12.1% of its signups from 0.5% of its traffic.
- [ ] Each agent is tested on its own every week. One sent shoppers to Amazon in 17.5% of runs, the others in 1.6% at most.

## Buyer test log (template)

| Date | Prompt | Agent | Product picked | Store | Reason given | Your product shown? |
|---|---|---|---|---|---|---|
| | best [category] | Grok Bot | | | | |
| | best [category] for [narrow job] | Muse | | | | |
| | [you] vs [rival] | Instinct | | | | |
| | [category] under [budget] | Dots | | | | |
| | where to buy [product] | ChatGPT | | | | |
