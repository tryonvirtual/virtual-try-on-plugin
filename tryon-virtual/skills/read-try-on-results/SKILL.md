---
name: read-try-on-results
description: Read and explain a store's virtual try-on results with TryOn Virtual, and turn them into next steps. Use when someone asks how try-on is doing, for a weekly or monthly report, which products do best or worst, why few shoppers open try-on or add to cart, what stops shoppers, or what to work on next. Needs the TryOn Virtual connector. Reads only; it changes nothing and has no order or shopper data.
---

# Read try-on results

The numbers answer three questions in order: do shoppers find try-on, does it
work for them, and what do they do next. Reading them out of order is how a
store ends up changing photos when the button was never seen.

## The order

1. **`get_analytics_summary`** for the period, compared with the one before.
   Use 30 days unless the person names another. A day or a week of a small
   store is mostly noise.
2. **`get_storefront_engagement`**: product page views, button shown, opens.
   This is "do they find it".
3. **`get_tryon_funnel`**: where shoppers drop out after opening. This is
   "does it work". Not every store has this report. If the tool says it is not
   included for this store, say that the report is not available, go on with
   the others, and leave it there.
4. **`get_issues`**: refused cameras, failed AI try-ons by reason, widget
   errors, shoppers turned away by a limit.
5. **`get_product_analytics`**: which products carry the result, then one
   product's own steps.
6. **`get_catalog_opportunities`**: visited products with no try-on, and
   products that cannot be switched on.

Stop when the question is answered. "How did last week go?" needs step 1 and
one sentence, not six calls.

`query_tryon_events` is for a question the others leave open, such as opens by
device per day. Like the funnel, not every store has it. When a name or number
is unclear, ask `explain_metrics` before explaining it to the person.

## What the pattern means

| Pattern | Likely cause | Next step |
|---|---|---|
| Many page views, button rarely shown | The button sits low on the page | Move it near Add to cart or onto the main photo, in the store's theme |
| Button shown, few opens | Shoppers do not understand it or do not notice it | Check its wording and look on a phone |
| Opens, but few try-ons | Shoppers stop at the consent, photo or camera step | `get_issues` for refused cameras; the rest is hesitation |
| AI try-ons started, clearly fewer finished | Failures, or shoppers leaving | `get_issues` for the reasons |
| Try-ons finished, few add to carts | How the result looks, or the product itself | `improve-reference-photos` for that product first |
| Good rates, small totals | Too few products have try-on | `get_catalog_opportunities`, then `set-up-try-on` |

These are leads to check, not proof. Say "likely", and name what would confirm
it.

## Traps

- **Opens are not people.** One shopper opens try-on several times. Use the
  shopper count for "how many people".
- **An add to cart is a click inside try-on.** It is not an order. Shoppers who
  close try-on and use the page's own button are not counted, so it shows less
  than the real effect.
- **Saves are a live AR number.** AI results are kept for the shopper without a
  save click, so few saves on an AI store says nothing about quality.
- **Page views and button views are low by design.** They count only visitors
  who allow analytics. Read them as a rate against each other, not as traffic.
- **A refused camera is counted on every attempt.** Count shoppers.
- **Two limits turn shoppers away.** One is the try-on limit for each shopper,
  which the store sets itself: `get_settings` shows it and
  `update_shopper_limit` changes it. The other is the store's monthly use, shown by
  `get_store`. Say which one it is. For the second, state the fact and stop.
- **Small counts swing.** Going from 2 to 4 is "2 more", never "up 100%".
- **A new product or a switch in the period** breaks a comparison. Check
  whether products were switched on before crediting a trend.

Results come with `reading_notes` where a number is easy to misread. Apply them,
and pass on the ones that change the conclusion.

## The answer

- Lead with one sentence that answers the question.
- Then three to five numbers, each with its direction against the period
  before and what it means in plain words.
- Then at most three next steps, the most useful first, each tied to the
  number behind it. Offer to do the ones this connection can do.
- Say what the data cannot show. There is no order or revenue data here, so do
  not estimate sales from add to carts. There is no data about single
  shoppers, so do not describe any.
- Compare the store with its own past. Do not quote what is normal for other
  stores: this connection does not know it.

Reading is not permission to change. When a next step changes the store, use
the skill for it, with its preview and its yes.
