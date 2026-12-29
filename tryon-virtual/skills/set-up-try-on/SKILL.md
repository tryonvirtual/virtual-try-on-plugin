---
name: set-up-try-on
description: Switch virtual try-on on or off for a store's products with TryOn Virtual, and set their category and mode. Use when someone asks which products have no try-on, why a product cannot be switched on, to enable, activate, disable or turn off try-on for one product or many, to change a product's category, or to choose between AI photo try-on and live AR. Needs the TryOn Virtual connector. Not for choosing the photos AI try-on uses (improve-reference-photos) or adding new products (add-products).
---

# Set up try-on

A product offers try-on to shoppers once it has a category, a mode, and try-on
switched on. This skill takes a group of products from "no try-on" to "live and
checked". Shoppers see the result, so nothing changes before the person has
seen a preview and said yes.

## 1. Find the products

- `get_store` first, once per conversation: it says which store this is, which
  permissions the connection has and which tools apply to this kind of store.
- `list_products` filters by category, by try-on on or off, by mode and by
  whether there is a 3D model, and searches by title. It returns pages of 50.
  Say how many match before going further.
- When the person says "all my products", offer to start with the ones
  shoppers already visit. `get_catalog_opportunities` lists products with
  visits and no try-on.

## 2. See what is in the way

`get_product` lists what stops a product from being switched on, and returns
small thumbnails of its photos. Three things stop it:

| In the way | What to do |
|---|---|
| No category | Suggest one from the title and the thumbnails, and ask. Never guess silently: the category decides how the product is placed on the shopper. |
| Live AR with no 3D model | Offer AI photo try-on, which needs photos only. This connection cannot make or upload a 3D model; the person does that in the panel or the Shopify app. |
| A beauty product set to live AR | Beauty products work with AI photo try-on only. |

A product with no photo can be switched on for AI try-on but has nothing to
work from. Sort the photo out first.

## 3. Choose category and mode

- **Category** is one of eyewear, watch, shoes, jewelry, clothes, bag, luggage
  or beauty. Jewelry also has a type (earring, necklace, ring or bracelet),
  which decides where on the body it goes. Check it on titles that name none.
- **AI photo try-on** (`ai`) works for every category, from the product's
  photos. The shopper uploads a photo of themselves.
- **Live AR** (`ar`) uses the shopper's camera and needs a 3D model. Keep it
  where a product already has a model that works.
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

Preview even a single product when the change takes try-on away from shoppers:
switching off, or changing the mode or category of a live product.

"Which products should I switch on?" is a question, not a yes.

## 5. Check the result

- Report what changed and what was skipped, from the answer, not from the
  preview.
- Read one or two of the products again with `get_product`.
- A product new to AI try-on needs a little time to be prepared. Its color
  variants follow it, so there is no need to change them one by one.
- Suggest that the person opens one product page in their store. If the button
  is missing there although try-on is on, the button itself is not on their
  product page yet. It is placed in the store's theme or page template, not
  from here.

For products that matter most, offer `improve-reference-photos` next: the
photos decide how good an AI try-on looks.

## Undoing a change

Keep the "from" values of the preview. To undo, preview and send those values
again. Switching try-on off removes the option from the product page; it
deletes nothing.
