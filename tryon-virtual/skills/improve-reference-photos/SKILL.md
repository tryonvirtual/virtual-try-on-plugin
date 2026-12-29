---
name: improve-reference-photos
description: Review and replace the reference photos that AI photo try-on works from, with TryOn Virtual. Use when someone says a try-on looks wrong, such as a wrong color, a missing logo or pattern or a wrong size, or asks to check, choose, add or change a product's reference photos, or wants a photo used for try-on without showing it in their store. Needs the TryOn Virtual connector. Not for the photos on the product page (add-products), and it creates no images.
---

# Improve reference photos

AI photo try-on works from up to three photos of a product. TryOn Virtual picks
them from the product's own photos; the person can choose others. Good
reference photos are the main thing a store controls about how a try-on looks.

These photos are separate from the store's gallery. A photo added here is used
for try-on only and does not appear on the product page.

## What each slot is for

| Slot | A good photo |
|---|---|
| `main` | The whole product, from the front, alone, on a plain background. Every try-on uses it, so it can be replaced but never emptied. |
| `second`, `third` | What the main photo cannot show: a close-up of a print, buckle or stone; the product worn, so its size reads right; the back or the side. |

An empty second or third slot is better than a weak photo in it.

## Match the complaint to the photo

| What the shopper sees | Look at |
|---|---|
| Wrong color | The color of each photo. For a product in several colors, the slots of that color. |
| Missing logo, pattern or detail | Whether any slot shows that detail close up |
| Too big or too small | Whether any slot shows the product worn |
| Part of the product missing | Whether the main photo shows all of it, uncovered |
| Text or extra objects in the result | Banners, watermarks, size charts or props in any slot |

If the photos are fine, say so. A single odd result can come from the
shopper's own photo, and changing good reference photos to chase it makes the
next ones worse.

## Review

1. `get_reference_photos` with the product. It works for products on AI photo
   try-on that have finished preparing. If it answers that the product is not
   ready, wait and try later; if the product uses live AR, these photos do not
   apply.
2. For a product in several colors, ask which color, and pass it. Each color
   has its own three slots, so a fix for red does nothing for blue.
3. Go slot by slot: what the photo shows, any warning that came with it, and
   whether it does that slot's job. The answer includes small thumbnails: look
   at them, and judge from what you see. They are too small for fine detail
   such as stitching or small print, so for that give the person the link to the
   full photo and ask.
4. Name the one slot most worth changing, and why. Do not redo all three by
   reflex.

A warning is advice, not an error. Text printed on the product itself is fine;
a banner over the photo is not. "May not show the whole product" matters for
the main slot and is normal for a close-up.

## Replace

Prefer the photos the product already has. In order:

1. **A photo already among the candidates:** `set_reference_photo` with its id
   and the slot.
2. **Another photo of this product:** `add_reference_photo` with
   `product_photo_id`.
3. **A photo on the web:** `add_reference_photo` with `image_url`. It must be
   the direct address of the image, public, with no redirect.
4. **A photo on the person's computer:** `create_upload_link`. Give them the
   link, say that it works for 15 minutes and needs no login, so it is not for
   sharing, and wait until they say they are done. Then use the `upload_id`. A
   photo dropped into the chat does not reach the store.

`add_reference_photo` can put the photo in a slot in the same call. Leave the
slot out to add it as a candidate first, and place it after the person has
agreed.

Before any change, show what is in the slot now and what will replace it, and
wait for a yes. Every shopper's next try-on uses the new photo.

- A photo can fill one slot only. To swap two, put a different photo in one
  of them first.
- To empty the second or third slot, send `photo_id` null. The main slot
  refuses this: give it another photo instead.
- A slot the TryOn Virtual team chose for the store cannot be changed here.
  The person can ask the team in the support chat.
- To hand a slot back to the automatic choice, the person uses "Use automatic"
  on the product's page in the panel or the Shopify app.

Tell the person not to use a photo that must stay private: reference photos
are stored where anyone with the address can open them.

## After

Read the slots again and confirm what is in place. This connection cannot run
a try-on, so suggest that the person tries the product in their own store in a
few minutes. Keep the old photo's id in the conversation, so that the change
can be undone.
