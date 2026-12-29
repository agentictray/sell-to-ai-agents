# What AI agents weigh when they shop

Source unless noted: Andreessen Horowitz and The Prompting Company, "Welcome to the B2A Economy: How Agents Buy" (Olivia Moore and Justine Moore, 23 Nov 2026). The study covers 11,307 completed runs of four shopping agents (Grok Bot, Muse, Instinct and Dots) across 1,270 prompts, from 22 Oct to 8 Nov 2026, plus 2,619 runs on ChatGPT, Gemini and Perplexity for comparison. Reason shares were read from the study's charts.

## How agents shortlist

- Muse pulls up to 50 options. When it searches with a browser, it opens about 3 product pages on average, so the first screen of each page carries most of the decision.
- Agents rarely use connectors. Grok Bot offered to connect an app in 5% of runs; Instinct, Muse and Dots each did so in under 1%. They work from the open web, so the product page is the interface they use.

## What decides the pick

Once a product fits the ask, these are the reasons the agents gave for their final pick:

| Reason | Share of picks |
|---|---|
| Price | 43% |
| Reviews | 30% |
| In stock | 15% |
| Refunds | 6% |
| Delivery | 5% |
| Brand name | under 1% |

Each agent weighs them differently:

| Reason | Grok Bot | Muse | Instinct | Dots |
|---|---|---|---|---|
| Price | 48% | 57% | 53% | 16% |
| Reviews | 30% | 10% | 40% | 41% |
| In stock | 8% | 14% | 37% | 3% |
| Brand name | 1% | 1% | 0% | 0% |

Other differences between agents:

- Dots cites professional tests in 11.4% of picks. No other agent goes above 3.7%.
- Instinct weighs returns and cancellation terms more than the other agents do.

## The first pick keeps winning

- A product one agent picks has a 73% chance of being picked by at least one other agent.
- All four agents picked the same top product in nearly a quarter of cases.

## Win one narrow job

- Shark FlexStyle against Dyson Airwrap:
  - Shark won 91% of generic asks.
  - Dyson won 51% once the buyer mentioned fine or color-treated hair.
  - Dyson won 88% once the buyer said daily use.
- Canva against Adobe:
  - Canva won 78% of general graphic design asks, and Adobe won none of them.
  - Adobe won every ask for professional output.

## Agents pay for trust

- In 275 comparisons on real stores, agents picked the more trusted seller over the cheaper one 72% of the time.
- Between stores at the same price, the one with the better return policy won 86% of the time.
- Example: Grok Bot skipped a $200 Sonos listing and bought a $250 one from an authorized dealer, for the warranty.

## Discounts

| Discount | What agents did |
|---|---|
| Under 10% | No effect |
| 10% to 50% | 24% of runs switched to the cheaper, less trusted seller |
| Over 50% | Agents avoided the deal |

## Checkout and access

- Guest checkout: agents reached the end of the form in 81% of runs.
- Stores that require a login: every run stopped early.
- Amazon checkout:
  - Grok Bot reached the cart in every run.
  - Muse, Instinct and Dots were blocked in every attempt.
- Store choice:
  - Grok Bot linked to Amazon in 17.5% of runs. No other agent went above 1.6%.
  - Muse picked Walmart in 26% of answers and Best Buy in 22%.

## Software and data

- Dots dropped Midjourney, which has no general API and whose guidelines almost always prohibit automated use. It moved to Ideogram, which has an API and an official MCP integration.
- Porkbun ranked #9 among all merchants by agent transactions and #1 in tech. Cloudflare ranked #17 and GoDaddy #112, although they register 2.6x and 4.8x more domains a month.

## Where agent money goes

- Among the top 50 merchants, nearly a third of agent spend went to marketplaces and aggregators. Counting retailers with third-party marketplaces, the share was 46%. Counting multi-brand retailers too, it was 55%.
- Travel is the largest category. Expedia and Booking.com were the top two merchants in the sample.
- Quince ranked in the top 15 retailers by consumer agent spend. Its $50 cashmere sweater page shows free shipping and stock status.

## The agent customer (other sources, see sources.md)

- Agent spending on Stripe on 1 Dec 2026 was 115x the 1 Sep level: 51% retail and 33% flights and hotels.
- The average agent order was $204, against $89 for human orders (Forter).
- Over half of first-time agent buyers buy again (Stripe's chief economist).
- On Cyber Monday 2026, shoppers sent by AI tools converted 72% better and brought 103% more revenue per visit (Adobe).
