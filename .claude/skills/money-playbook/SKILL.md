---
name: money-playbook
description: Turn a money-making idea into a researched go/no-go verdict and a build plan. Use this whenever the owner shares a YouTube video, article, post or their own idea about making money, side income, a SaaS, an "AI for a trade" product, an open-source clone, a lead-gen site, or asks "can this work for us", "how do we make $X a month", "what should we build to make money", or "watch this and tell me if we should do it". Also use it when re-checking an earlier verdict or picking the next product to build. It covers pulling the full source, extracting the playbook, testing it against what the owner already has, sending cheaper agents out for evidence, checking real search demand, scoring the options, and the Cloudflare + Stripe build pattern.
---

# Money Playbook

A repeatable way to answer "can this make us money?" with evidence instead of enthusiasm.

The owner runs a home-service business in South Florida, is not a developer, builds with AI agents, and wants a side income of $500-$2,000 a month that can grow. Time is the scarce resource, so the work that falls on the owner (selling, support) counts for more than the work an agent can do (building, content, SEO).

Most business videos are told by the winner. The job here is to separate the part of the story that transfers from the part that depended on advantages the owner does not have, then say plainly what to build.

## The workflow

### 1. Get the whole source

Read all of it before forming a view. A title and a description are marketing; the caveats are in the middle of the transcript.

- YouTube is usually blocked for direct fetches in cloud sessions. Pull the transcript with the DataForSEO tools (`serp_youtube_video_info_live_advanced`, then `serp_youtube_video_subtitles_live_advanced`, location "United States", language "en"). The subtitle result is large and is saved to a file; flatten it with `scripts/flatten_transcript.py <saved-file> <out.txt>`.
- Auto-captions mangle product names. Take names from the video description, not the captions.

### 2. Extract the playbook

Write down, in a few lines each:

- What is sold, to whom, at what price.
- How customers find it (the distribution). This is usually the real business.
- What the teller already had before starting: audience, followers, earlier products, years of practice, technical skill, timing.
- Which numbers were shown and which were only said.
- Anything the teller says does NOT work. These lines are the most useful and the easiest to miss.

### 3. Test the fit

Hold the playbook against what the owner has, and against what they lack.

Has: a working home-service business (proof and case study), GoHighLevel with live automations, local SEO skill, B2B outreach machinery, agents that can build and write at near-zero cost, a Cloudflare account for hosting, and any products already built (check the repo for assets before proposing something new; a product that is 90% built beats a better idea that is 0% built).

Lacks: a developer audience, GitHub followers, spare hours for sales calls and support.

If the playbook's distribution depends on something in the second list, the playbook does not transfer as told, however good the numbers look.

### 4. Send out cheaper agents for evidence

Run the research in parallel on cheaper models and keep the judgment here. Brief templates are in `references/research-briefs.md`. Always cover:

1. A skeptical check of the source's claims and the teller's hidden advantages.
2. The market for each candidate: who sells it now, at what price, to whom, and what buyers complain about.
3. Costs to run it (hosting, payments, messaging, AI calls).
4. Legal and compliance limits.
5. At least one candidate that is not the owner's idea.

Ask every agent for source links, a verified/claimed/inferred mark on each finding, and a plain list of what it could not find. Carry the "not found" items into the verdict. Thin evidence is a finding; do not smooth it over.

### 5. Check demand with numbers

Search data is the cheapest proof that people already want the thing.

- `kw_data_google_ads_search_volume` for the head terms, at the right location (state or country). Read the 12 monthly figures, not the average: seasonal products hide in averages.
- `serp_organic_live_advanced` for the top 10. Weak results (free-site builders, thin blogs, Quora, new domains) mean a newcomer can rank. Strong brands on every line mean months of work.
- CPC is a rough signal of what a customer is worth.

A candidate with no measurable demand needs another kind of proof (pre-sales, a waiting list, three people who say yes with a card) before anything is built.

### 6. Score the candidates

One row per candidate:

| Check | Question |
|---|---|
| Demand proof | Is there data that people search for or pay for this now? |
| Edge | Why would the owner win against whoever ranks or sells today? |
| First dollar | Weeks until someone can pay. |
| Owner hours | Hours a week of the owner's own time after launch. |
| Who does the work | Share an agent can do versus the owner. |
| Monthly cost | Fixed cost with zero customers. |
| Support load | What breaks at 50 customers, and who answers. |
| Legal risk | Licences, consent rules, children's data, trademarks. |
| Growth path | What the second and third product are. |

Prefer the candidate where an agent does most of the work and the owner's hours stay low, even if the headline revenue is smaller.

### 7. Give the verdict

Lead with the answer. Use this shape and keep it short:

```
Verdict on the idea: <works / works with changes / does not transfer> and the one reason.
What we build instead (or first): <product>, <price>, <who buys>.
Expected money: <range and timing, with the assumption behind it>.
Cost and time: <monthly cost>, <build time>, <owner hours a week>.
What I need from you: <accounts, decisions>.
Stop rule: <date and number at which we drop it>.
Not confirmed: <the gaps in the evidence>.
```

Give ranges with their assumptions. Never promise income.

### 8. Build it

Follow `references/cloudflare-stack.md` for hosting, payments and costs. Rules that keep a small product profitable:

- Ship the smallest thing a customer can pay for, then improve it.
- Keep runtime AI calls out of the product unless the customer pays for them. A database of prepared content costs nothing to serve.
- A Claude subscription is for building. A product that makes AI calls for customers needs API billing; look up current prices before quoting them.
- Match the pricing to the buyer (see the pricing section in `references/cloudflare-stack.md`).

### 9. Set the stop rule and log it

Every bet gets a date and a number. If it misses, stop and take the next candidate. Add the verdict, the data and the stop rule to `references/verdict-log.md` so the next session starts from evidence.

## Reference files

- `references/oss-alternative-playbook.md`: the open-source alternative playbook (Elie Steinbock interview, Dec 2026), what transfers, what does not.
- `references/verdict-log.md`: dated verdicts with the data behind them. Read before proposing anything; update after every run.
- `references/cloudflare-stack.md`: hosting and payment pattern, cost sheet, pricing rules.
- `references/research-briefs.md`: agent brief templates.
- `scripts/flatten_transcript.py`: turns a saved subtitle result into plain text.
