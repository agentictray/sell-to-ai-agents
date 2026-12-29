# Would an AI agent buy this shoe?

Fellrun is an example shop. The page was checked on 29 December 2026 with the script in this repo.

**4 of 11 checks pass. The biggest problem: robots.txt keeps AI out of the cart and the return policy.**

| # | Check | Result | On the page | What to change |
|---|---|---|---|---|
| 1 | Price | pass | "$98.00" near the top | |
| 2 | Total | fix | "Shipping calculated at checkout" | Write the shipping cost next to $98.00 |
| 3 | Reviews | fix | No rating, no reviews | Show the rating and the number of reviews as text |
| 4 | Stock | pass | "In stock" | |
| 5 | Returns and warranty | fix | Only a link called "Refund policy" | Write "30 days to send them back" under the price, then the warranty |
| 6 | Who sells it | pass | "Every shoe is cut and glued by six people in one workshop" | |
| 7 | Discount | pass | None | |
| 8 | One clear use | fix | The title is only "Trail Runner" | "Trail Runner, for wet rock and gravel" |
| 9 | Checkout without an account | unknown | The cart was empty and says nothing about guests | Buy a pair by hand, without logging in |
| 10 | AI can get in | fix | The product page opens. robots.txt blocks /cart and /policies/ | Remove those two lines |
| 11 | Product data | fix | None | Add Product and Offer data: name, price, currency, stock |

Check 12 is for software only.

## Fix these first

1. **Open the cart and the policies.** Delete `Disallow: /cart` and `Disallow: /policies/` from robots.txt.
2. **Show the full price.** Put the shipping cost next to $98.00. Price decided 43% of the picks in the [a16z study](https://a16z.com/welcome-to-the-b2a-economy-how-agents-buy/).
3. **Show your reviews as text.** They decided 30% of the picks.
4. **Write the 30 days under the price.** At the same price, the better return terms won 86% of the time.
5. **Say who the shoe is for.** Use the words a buyer would ask for, like "wet rock".

## Now ask the agents

Ask each one, then write down what it picked and why. This wasn't done here, because Fellrun isn't a real shop.

- best trail running shoes
- best trail running shoes for wet rock
- best trail running shoes under $100
- Fellrun or [your competitor]?
- where to buy Fellrun Trail Runner
