# Cloudflare build pattern and costs

Figures collected 2026-12-09 by a research agent. The Cloudflare, Stripe and Twilio numbers came from search snippets because the official pages did not load in that session. Check the official pricing page before quoting any of them.

## Pattern for a paid content app

- Static site (HTML, JSON content) served as Workers static assets. Static requests are free.
- One Worker for the parts that need a server: Stripe Checkout session, Stripe webhook, and a signed access token for paying customers.
- D1 (SQLite) for customers and entitlements. KV is fine for a token lookup.
- Email receipts and login links through a transactional email service.
- No runtime AI calls unless the plan price covers them.

Keep paid content behind the Worker. Files left in a public repo or a public static folder can be downloaded by anyone, so a paywall drawn in the browser alone protects nothing.

## Costs

| Item | Cost |
|---|---|
| Workers paid plan | $5 a month, includes 10M requests |
| D1 | included at this size (5 GB, 25B row reads on paid) |
| Domain (.com at cost) | about $11 a year |
| Stripe card fee | 2.9% + $0.30 per charge |
| Stripe Billing (subscriptions) | 0.7% of volume |
| Stripe Tax, if used | 0.5% |
| Transactional email | free tier covers about 3,000 a month |

Worked example at $10 a month per subscriber: Stripe takes about $0.71. Total cost with 50 subscribers is about $41 a month; with 400, about $290, nearly all of it payment fees.

If the product makes AI calls: at the agent-reported small-model price, 20 calls a day of 2,000 tokens in and 500 out comes to about $0.27 per user per month. Look up current model prices before relying on this.

## Pricing rules

- Seasonal consumer product (test prep): free core plus a one-time season pass. Parents resent a subscription they forget to cancel, and refunds and chargebacks cost more than the sale.
- Steady high-intent traffic to a tool used weekly: card at signup with a 7-day trial. In Stripe Checkout this is `subscription_data[trial_period_days]`.
- Business buyers: monthly retainer plus a setup fee, sold with a demo on their own data.
- Thin traffic: do not add a card wall. It cuts signups several-fold, and there are too few to spare.

## Messaging costs (only if a product sends texts or calls)

- US text: about $0.0083 per segment plus carrier fees. Local number about $1.15 a month.
- 10DLC registration: brand about $46 once (about $4.50 for a sole proprietor), campaign vetting $15, campaign $2 to $10 a month.
- Voice AI platforms: roughly $0.08 to $0.13 a minute all in.
