---
name: add-products
description: Add products and product photos to a standalone or WooCommerce store in TryOn Virtual. Use when someone asks to create or import a product, add, remove or reorder product photos, set a main photo, or upload photos from their computer. Needs the TryOn Virtual connector. On a Shopify store, products and photos are managed in Shopify, and this skill says so. Not for the photos only AI try-on uses (improve-reference-photos) or for switching try-on on (set-up-try-on).
---

# Add products

A product here is what try-on works from: a title, a category, photos, and the
id that ties it to the store's own product page. It does not create a page in
the person's shop.

## Which kind of store

`get_store` says which kind of store is connected. It decides where products
come from.

- **Shopify:** products and their photos live in Shopify and arrive by
  themselves after a sync. Do not call `create_product` or the product photo
  tools. Tell the person to add the product in their Shopify admin, then find
  it with `list_products`.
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
   - **The store's own id** for the product, such as the SKU or the id its
     product page uses. Ask for it. The try-on button on the store's page finds
     the product by this id, so without it someone has to connect the two by
     hand. Each id can be used once.
   - **Photos**: one clear photo of the whole product, alone, on a plain
     background. A close-up and a photo of it being worn help.
3. For several products, show the full list as a table and get one yes before
   creating the first.

There is no tool here to delete a product. Check the list before creating; a
mistake is removed in the panel.

## Photos

- **From the web:** pass the image addresses in `create_product`, up to 10. Each
  must be public, be the image itself and not a page that shows it, and not
  redirect.
- **From a computer:** create the product without photos, then
  `create_upload_link`. Give the person the link: it works for 15 minutes, takes
  up to 10 JPEG, PNG or WebP files of up to 15 MB each, and needs no login, so
  it is not for sharing. Wait until they say they are done, then call
  `add_product_photo` with the `upload_id`. A photo dropped into the chat does
  not reach the store.
- **After creating, read the answer.** A product can be created while one of its
  photos could not be fetched. Report which photo failed and add only that one
  again. Do not create the product a second time.
- **Main photo:** the first photo is the main one. If a clearer one came later,
  use `set_main_product_photo`.
- **Removing:** `remove_product_photo` cannot be undone. Show the photo and ask
  first.

## If a call seems to fail

After a timeout, look for the product with `list_products` before trying again.
It may already be there.

## Then

A new product has try-on switched off. Say so, and offer `set-up-try-on` to
choose its mode and switch it on. Once it has been prepared, offer
`improve-reference-photos` to check the photos AI try-on picked.
