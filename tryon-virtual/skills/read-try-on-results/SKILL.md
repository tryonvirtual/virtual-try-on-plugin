---
name: read-try-on-results
description: Read and explain a store's virtual try-on results with TryOn Virtual, and turn them into next steps. Use when someone asks how try-on is doing, for a weekly or monthly report, which products do best or worst, why few shoppers open try-on or add to cart, what stops shoppers, or what to work on next. Needs the TryOn Virtual connector. Reads only; it changes nothing and has no order or shopper data.
---

# Read try-on results

The numbers answer three questions in order: do shoppers find try-on, does it
work for them, and what do they do next. Reading them out of order is how a
store ends up changing photos when the button was never seen.

## The order

1. **`get_analytics_summary`** for the `period` (`24h`, `7d`, `30d` or `90d`). Use
   30 days unless the person names another. A day or a week of a small store is
   mostly noise. It compares with the period before when the store has that; if
   not, give the numbers without a trend.
2. **`get_storefront_engagement`**: product page views, times the button was
   shown, opens. This is "do they find it". On Shopify it also says whether the
   button is on the live theme, as it was when the theme was last read: when it
   is hidden or not found, look at that before anything else. For a store that is not on Shopify, page views and button views
   are normally not recorded, so start from the opens.
3. **`get_tryon_funnel`**: where shoppers drop out after opening. This is "does
   it work". Not every store has it.
4. **`get_issues`**: cameras, failed AI try-ons, refused photos, errors of the
   try-on window, and shoppers turned away by a limit, each with its reasons.
5. **`get_product_analytics`**: products ranked by try-ons, then one product's
   own steps with `product_id`. Every store has these steps, so use them when the
   funnel of the whole store is not available.
6. **`get_catalog_opportunities`**: how much of the catalog has try-on, and the
   products that cannot be switched on yet and why.

Stop when the question is answered. "How did last week go?" needs step 1 and
one sentence, not six calls.

Go through the steps one or two calls at a time, not all at once. A store has
room for only a few calls at once, shared by everyone connected to it.

- **`busy`:** nothing was done. Wait a few seconds and send the same call again.
- **`took_too_long`:** send it again with a shorter `period`, such as `7d` instead
  of `30d`; for `query_tryon_events`, with dates closer together. Say which
  period the numbers are for, and do not compare numbers of different periods.

`query_tryon_events` is for a question the others leave open, such as opens by
device per week: name the `events`, one `group_by`, and dates at most 92 days
apart. Not every store has it.

When a tool answers "This store's plan does not include that.", tell the person
exactly that, once, and go on with the other tools. Add nothing about it.

When a name or number is unclear, ask `explain_metrics` before explaining it to
the person.

## What the pattern means

| Pattern | Likely cause | Next step |
|---|---|---|
| Button hidden or not found on the live theme | It was never placed, or a theme change removed it | Open a product page to confirm, then place it in the store's theme |
| Many page views, button rarely shown | The button sits low on the page | Move it near Add to cart or onto the main photo, in the store's theme |
| Button shown, few opens | Shoppers do not understand it or do not notice it | Check its wording and look on a phone |
| Opens, but few try-ons | Shoppers stop at the consent, photo or camera step | `get_issues` for cameras and refused photos; the rest is hesitation |
| AI try-ons started, clearly fewer completed | Failures, or shoppers leaving while the picture is made | `get_issues` for the reasons |
| AI try-ons completed, few add to carts | How the result looks, or the product itself | `improve-reference-photos` for that product first |
| Good rates, small totals | Too few products have try-on | `get_catalog_opportunities` for how many, then `set-up-try-on` |

These are leads to check, not proof. Say "likely", and name what would confirm
it.

## Traps

- **Opens and try-ons are not people.** One shopper opens try-on several times,
  and in live AR every change of color is another try-on. `unique_visitors` is
  the number of people, and only of those who tried something on.
- **People cannot be added up** over products or periods: the same shopper would
  count twice.
- **An add to cart is a click inside try-on.** It is not an order. Shoppers who
  close try-on and use the page's own button are not counted, so it shows less
  than the real effect.
- **Saves are a live AR number.** AI results are kept for the shopper without
  being counted, so few saves on an AI store says nothing about quality.
- **Page views are only of pages that show the button,** and only of shoppers who
  allow analytics. A product that never had try-on has none, which does not mean
  that nobody visits it. Opens are recorded for everyone, so opens divided by
  views is not an exact rate.
- **Visited products without try-on** are mostly products whose try-on was
  switched off during the period. Never present that list as the most visited
  products of the store.
- **Problems have two numbers.** `times` counts every attempt, `shoppers` counts
  people. Quote the shoppers.
- **Two limits turn shoppers away.** `shopper_limit` is the limit for each
  shopper, which the store sets itself: `get_settings` shows it and
  `update_shopper_limit` changes it. `store_paused` means try-on was paused for
  everyone because the store reached its monthly use, which `get_store` shows.
  Say which one it is. For the second, state the fact and stop.
- **Small counts swing.** Going from 2 to 4 is "2 more", never "up 100%".
- **A new product or a switch in the period** breaks a comparison. Check whether
  products were switched on before crediting a trend.

Results come with `reading_notes` where a number is easy to misread. Apply them,
and pass on the ones that change the conclusion.

## The answer

- Lead with one sentence that answers the question.
- Then three to five numbers, each with what it means in plain words, and its
  direction against the period before when the comparison is there.
- Then at most three next steps, the most useful first, each tied to the
  number behind it. Offer to do the ones this connection can do.
- Say what the data cannot show. There is no order or revenue data here, so do
  not estimate sales from add to carts. There is no data about single
  shoppers, so do not describe any.
- Compare the store with its own past. Do not quote what is normal for other
  stores: this connection does not know it.

Reading is not permission to change. When a next step changes the store, use
the skill for it, with its preview and its yes.
