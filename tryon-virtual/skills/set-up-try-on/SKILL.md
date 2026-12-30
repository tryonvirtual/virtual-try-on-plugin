---
name: set-up-try-on
description: Switch virtual try-on on or off for a store's products with TryOn Virtual, and set their category and mode. Use when someone asks which products have no try-on, why a product cannot be switched on, to enable, activate, disable or turn off try-on for one product or many, to change a product's category, to choose between AI photo try-on and live AR, or to change store settings such as the try-on limit for each shopper. Needs the TryOn Virtual connector. Not for choosing the photos AI try-on uses (improve-reference-photos) or adding new products (add-products).
---

# Set up try-on

A product offers try-on to shoppers once it has a category, a mode, and try-on
switched on. This skill takes a group of products from "no try-on" to "live and
checked". Shoppers see the result, so nothing changes before the person has
seen a preview and said yes.

## One or two calls at a time

A store has room for only a few calls at once, shared by everyone connected to
it. Make one or two calls, wait for the answers, then make the next. Do not read
many products side by side: `list_products` and `get_catalog_opportunities`
answer for many in one call.

When a tool answers `busy`, nothing was done. Wait a few seconds and send the
same call again.

## 1. Find the products

- `get_store` first, once per conversation: it says which store this is, which
  permissions the connection has and which tools do not work for this kind of
  store.
- `list_products` filters by `category`, `tryon_enabled`, `mode` and
  `has_3d_model`, and `search` finds part of a title. It returns the newest
  first, 50 a page. Say how many match before going further.
- `get_catalog_opportunities` answers "why not" for the whole catalog at once:
  how many products have try-on on and off, and the ones that cannot be switched
  on yet, each with its reason. It also lists products whose page was visited
  while their try-on was off. That list is often short, because visits are
  recorded only while a product shows the button. It is not a ranking of the
  store's most visited products.
- When the person says "all my products", offer to start with the ones they know
  shoppers look at most. This connection cannot tell which those are for
  products that never had try-on.

## 2. See what is in the way

`get_product` gives the reasons for one product in `cannot_switch_on_because`,
with small images of its photos.

| In the way | What to do |
|---|---|
| No category | Suggest one from the title and the photos, and ask. Never guess silently: the category decides how the product is placed on the shopper. |
| Live AR with no finished 3D model | Offer AI photo try-on, which needs photos only. This connection cannot make or upload a 3D model; the person does that in the panel or the Shopify app. |
| A beauty product set to live AR | Beauty products work with AI photo try-on only. |
| No mode chosen (`mode` is null) | This is not in the list of reasons, but the switch needs one. Ask which, and send it in the same call. |

A product with no photo can be switched on for AI try-on but has nothing to
work from. Sort the photo out first.

At most a few photos come back as images. For a photo with no image, say that
you have not seen it and give its link. Do not describe it from its name.

## 3. Choose category and mode

- **Category** is one of eyewear, watch, shoes, jewelry, clothes, bag, luggage
  or beauty. Jewelry also has a type (earring, necklace, ring or bracelet), sent
  as `jewellery_type`, which decides where on the body it goes. Check it on
  titles that name none.
- **AI photo try-on** (`ai`) works for every category, from the product's
  photos. The shopper uploads a photo of themselves.
- **Live AR** (`ar`) uses the shopper's camera and needs a finished 3D model.
  Keep it where a product already has one that works.
- **Changing the mode switches try-on off** for that product. To keep it live,
  send the new mode and `tryon_enabled` true in the same call.

## 4. Preview, confirm, apply

1. Call `update_products` with `preview_only` true. One call takes up to 50
   products, all with the same change, so group products by the change they
   need.
2. Show the person a short table: product, what changes, from what, to what.
   List the products that would be skipped, each with its reason.
3. Ask for a clear yes. For more than one group, ask once per group, not once
   for everything.
4. Send the same call without `preview_only`.
5. If the call ends without a clear answer, or a product comes back as
   `not_confirmed`, look at the products with `get_product` or `list_products`
   before sending it again.

Preview even a single product when the change takes try-on away from shoppers:
switching off, or changing the mode or category of a live product.

"Which products should I switch on?" is a question, not a yes.

## 5. Check the result

- Report what changed and what was skipped, from the answer, not from the
  preview.
- Read one or two of the products again with `get_product`.
- The store shows a change within a few minutes, and a product new to AI try-on
  needs a little time to be prepared. Color variants follow their product. The
  id of a variant is refused, with the product's id to send instead.
- Suggest that the person opens one product page in their store. If the button
  is missing there although try-on is on, the button itself is not on their
  product page yet. It is placed in the store's theme or page template, not
  from here. On Shopify, `get_storefront_engagement` says whether the button is
  on the live theme.

For products that matter most, offer `improve-reference-photos` next: the
photos decide how good an AI try-on looks.

## Changing store settings

Settings apply to the whole store, not to the products being worked on: the
try-on window's language, related products, its Add to cart button, new products
switched on by themselves, and how many AI try-ons one shopper gets.

1. Read them with `get_settings`. It says which ones this store may change, and
   why not for the others.
2. Say what is set now, what it would become, and that shoppers see it within a
   few minutes. Wait for a clear yes.
3. Send only what changes: `update_settings`, or `update_shopper_limit` for the
   limit for each shopper. If one setting is refused, none is changed.
4. Confirm from the answer, which has the values before and after. Keep the old
   ones, to put them back if asked.

When a tool refuses, its message is written for the merchant: pass it on as it
is.

## Undoing a change

Keep the "from" values of the preview. To undo, preview and send those values
again. Switching try-on off removes the option from the product page; it
deletes nothing.
