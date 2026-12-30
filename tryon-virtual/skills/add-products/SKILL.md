---
name: add-products
description: Add products and product photos to a standalone or WooCommerce store in TryOn Virtual. Use when someone asks to create or import a product, add or remove product photos, choose the main photo, or upload photos from their computer. Needs the TryOn Virtual connector. On a Shopify store, products and photos are managed in Shopify, and this skill says so. Not for the photos only AI try-on uses (improve-reference-photos) or for switching try-on on (set-up-try-on).
---

# Add products

A product here is what try-on works from: a title, a category, photos, and the
id that ties it to the store's own product page. It does not create a page in
the person's shop.

## Which kind of store

`get_store` says which kind of store is connected. It decides where products
come from.

- **Shopify:** products and their photos live in Shopify and arrive here after a
  sync. `create_product` and the product photo tools do not work for these
  stores, so do not call them. Tell the person to add the product in their
  Shopify admin, then find it with `list_products`. `get_product` shows only the
  current main photo of a Shopify product; the rest of its gallery is in
  Shopify.
- **WooCommerce with the TryOn Virtual plugin for WordPress:** the plugin sends
  a product when try-on is switched on for it in WP Admin, and sends its later
  edits. Adding the same product here as well makes a duplicate. Use this skill
  only for products the person does not manage that way.
- **Any other store:** add products here.

## Before creating

1. Search `list_products` for the title. A product that already exists needs a
   photo or a category, not a second copy.
2. Collect what is missing in one question, not one at a time:
   - **Title**, as shoppers know it.
   - **Category**: eyewear, watch, shoes, jewelry, clothes, bag, luggage or
     beauty. Suggest one and let the person confirm. For jewelry, also the
     type: earring, necklace, ring or bracelet.
   - **The store's own id** for the product (`external_id`), such as the SKU or
     the id its product page uses. Ask for it. The try-on button on the store's
     page finds the product by this id, so without it someone has to connect the
     two by hand. Each id can be used once.
   - **Photos**: one clear photo of the whole product, alone, on a plain
     background. A close-up and a photo of it being worn help.
3. For several products, show the full list as a table and get one yes before
   creating the first.

There is no tool here to delete a product. Check the list before creating; a
mistake is removed in the panel.

## Create

- Call `create_product` once per product, with a `request_id` of your choosing,
  a new one for each product. The photos go in `image_urls`, up to 10 public
  https addresses of the image files themselves: no web pages, no redirects.
- **Photos must be JPEG, PNG or WebP, up to 15 MB each,** in every photo tool. The
  file itself is checked, not its name, so a GIF renamed to .jpg is refused too.
  An address can have at most 2,048 characters.
- Reading the photos can take up to a minute. Wait for the answer before
  creating the next product.
- When a tool answers `busy`, nothing was done: wait a few seconds and send the
  same call again, with the same `request_id`.
- **Read the answer.** A product is added even when one of its photos could not
  be read; `photos_failed` says which and why. Add only that photo again. Do not
  create the product a second time.
- **If the call ends without a clear answer,** look for the product with
  `list_products` first. If it is not there, send the same call with the same
  `request_id`: that cannot add it twice.

## Photos

- **From the web:** `add_product_photo` with `image_url`, one photo a call.
- **From a computer or phone:** create the product first, then
  `create_upload_link`. Give the person the link: it works for 15 minutes, takes
  up to 10 photos, and needs no login, so it is not for sharing. Wait until they
  say they are done, then call `add_product_photo` with the `upload_id`. It adds
  every photo of that upload not used yet. A photo dropped into the chat does not reach the store.
- **One link, one product.** All the photos of a link go to the product you name,
  and each uploaded photo can be used once. For several products, make one link
  for each and say which is which. A store can have 10 links open at a time.
- **Adding photos can take a minute or more.** Tell the person and wait. Photos
  listed in `not_added` are tried again by the same call with the same
  `upload_id`. If a call ends without a clear answer, look at `get_product`
  first, then add only what is missing.
- **Main photo:** the first photo is the main one. If a clearer one came later,
  use `set_main_product_photo`. It replaces the earlier choice, so say which
  photo will be the main one and ask first.
- **Removing:** `remove_product_photo` cannot be undone. Show the photo and ask
  first. AI try-on keeps its own copies and may still use it: check
  `get_reference_photos` afterwards.
- For a photo that came back with no image, say that you have not seen it and
  give its link.

## Then

A new product has try-on switched off and no mode. Say so, and offer
`set-up-try-on` to choose its mode and switch it on. Once it has been prepared,
offer `improve-reference-photos` to check the photos AI try-on picked.
