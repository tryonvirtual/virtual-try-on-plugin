# OpenAI plugin directory: the submission

The answers for platform.openai.com/plugins. The listing text, starter prompts,
test cases and release notes are read from
`tryon-virtual/.codex-plugin/plugin.json` when the ZIP is uploaded, and are
read-only in the form afterwards. They are repeated here for pasting and for
review: change the manifest first, then this page.

The ZIP is `dist/tryon-virtual-<version>-openai.zip`, from
`bash scripts/build-openai-zip.sh`.

## Listing

| Field | Limit | Value |
|---|---|---|
| Package name | 64 | tryon-virtual |
| Display name | 30 | TryOn Virtual |
| Short description | 30 | Manage your store's try-on |
| Developer name | 80 | TryOn Virtual |
| Category | from a list | Business & Operations |
| Capabilities | 20 of 120 each | Read, Write |
| Website | 1,024 | https://tryonvirtual.com |
| Support | 1,024 | https://tryonvirtual.com/contact |
| Privacy policy | 1,024 | https://tryonvirtual.com/privacy-policy |
| Terms of service | 1,024 | https://tryonvirtual.com/terms-of-service |
| Icon | square, 48 to 4,096 px, 5 MiB | the 512 px PNG in the plugin's assets folder |

**Long description (4,000):**

For online stores that use TryOn Virtual, the virtual try-on for eyewear, watches, shoes, jewelry, clothes, bags, luggage and beauty products.

Find the products that have no try-on and what stops each one, set the category and try-on mode, and switch try-on on with a preview of the changes first. Review the reference photos AI try-on works from and replace weak ones. Change store settings and the try-on limit for each shopper. Read your results: opens, shoppers, add to carts, what stops shoppers, and which products to work on next.

Works with Shopify, WooCommerce and standalone stores. Shopify stores add and delete products in Shopify; other stores can also add products and photos here.

Each staff member signs in as themselves and chooses what the assistant may do. Results come back as totals, never with shopper names, emails or photos. It does not generate images, build 3D models or run try-ons.

**Starter prompts (up to 3, 128 each):**

1. Which of my products have try-on switched off, and what is stopping each one?
2. How did try-on do in the last 30 days, and what stopped shoppers?
3. Check the reference photos of my most tried-on product and tell me which one to replace.

**Release notes:** First release: manage products, reference photos, store
settings and the per-shopper limit, and read try-on results, for stores that
use TryOn Virtual.

**Commerce:** no. The plugin sells nothing and moves no money.

## MCP server

- **URL:** `https://mcp.tryonvirtual.com`. One server, Streamable HTTP.
- **Authentication:** OAuth, required for every tool. OAuth 2.1 with PKCE
  (S256), authorization code and refresh token.
- **Authorization URL:** `https://mcp.tryonvirtual.com/oauth/authorize`
- **Token URL:** `https://mcp.tryonvirtual.com/oauth/token`
- **Client mode:** `cimd` (Client ID Metadata Document). The server also
  supports dynamic registration, at
  `https://mcp.tryonvirtual.com/oauth/register`.
- **Scopes:** `read` (always granted), `catalog`, `settings`; `openid` and
  `email` are accepted and give no access to the store.
- **Domain check:** the token goes at
  `https://mcp.tryonvirtual.com/.well-known/openai-apps-challenge`.
- **Frame domains:** none. The server returns text and data, no custom UI.

These values are also in `tryon-virtual/.mcp.json`; the two must agree.

## Tool hints and justifications

Every tool sets all three hints explicitly. Open world is true where shoppers
see the change, where Shopify is written to, or where a web address the merchant
gives is read. It is false where a tool only touches the merchant's own private
account. Destructive is true where a tool removes or overwrites something.

| Tool | readOnly | destructive | openWorld | Justification |
|---|---|---|---|---|
| `get_store` | true | false | false | Returns the connected store, the name of the store's plan, its use this month and the connection's permissions; changes nothing and reads only the merchant's own account. |
| `list_products` | true | false | false | Lists the store's own products; changes nothing and reads only the merchant's own catalog. |
| `get_product` | true | false | false | Returns one product, its photos and what stops try-on; changes nothing and reads only the merchant's own catalog. |
| `get_reference_photos` | true | false | false | Returns the photos AI try-on uses for one product; changes nothing and reads only the merchant's own catalog. |
| `get_settings` | true | false | false | Returns the store's settings; changes nothing and reads only the merchant's own account. |
| `get_analytics_summary` | true | false | false | Returns the store's try-on totals for a period; changes nothing and reads only the merchant's own results. |
| `get_product_analytics` | true | false | false | Returns try-on totals by product; changes nothing and reads only the merchant's own results. |
| `get_tryon_funnel` | true | false | false | Returns totals for each step of try-on; changes nothing and reads only the merchant's own results. |
| `get_issues` | true | false | false | Returns totals of what stopped shoppers; changes nothing and reads only the merchant's own results. |
| `get_storefront_engagement` | true | false | false | Returns totals of page views, button views and opens, and whether the button is on the live theme; changes nothing and reads only the merchant's own results. |
| `get_catalog_opportunities` | true | false | false | Returns how many products have try-on, those that cannot be switched on and why, and those visited while try-on was off; changes nothing and reads only the merchant's own catalog and results. |
| `query_tryon_events` | true | false | false | Counts allowed event types by day, product, device, method or event; changes nothing and returns counts, never single events. |
| `explain_metrics` | true | false | false | Returns fixed definitions of the numbers; changes nothing and reads no store data. |
| `update_products` | false | true | true | Writes category, mode and try-on on or off. Destructive: it overwrites the old values and can take try-on off a live product. Open world: shoppers see the result in the public store, and Shopify is written to. A preview option changes nothing. |
| `create_product` | false | false | true | Writes a new product to the store's TryOn catalog. Not destructive: it only adds. Open world: it fetches photos from public image addresses. |
| `add_product_photo` | false | false | true | Writes a new photo to a product. Not destructive: it only adds. Open world: shoppers see the photo, and it can be fetched from a public image address. |
| `remove_product_photo` | false | true | true | Writes by deleting a product photo. Destructive: it cannot be undone. Open world: shoppers no longer see it among the product's photos. |
| `set_main_product_photo` | false | true | true | Writes which photo is the main one. Destructive: it overwrites the earlier choice of main photo. Open world: shoppers see the new main photo. |
| `add_reference_photo` | false | true | true | Writes a new reference photo. Destructive: when a slot is given, it replaces the photo in that slot. Open world: it can fetch a public image address, and shoppers' next try-ons use the photo. |
| `set_reference_photo` | false | true | true | Writes which photo is in a slot, or empties it. Destructive: it replaces the earlier choice. Open world: shoppers' next try-ons use it. |
| `create_upload_link` | false | false | false | Writes a short-lived upload link for the merchant. Not destructive: it only adds. Not open world: files stay private in the merchant's account until another tool uses them. |
| `update_settings` | false | true | true | Writes store settings. Destructive: it overwrites the old values. Open world: shoppers see them, for example the try-on window's language. |
| `update_shopper_limit` | false | true | true | Writes the try-on limit for each shopper. Destructive: it overwrites the old limit. Open world: it applies to shoppers in the public store. |

## Test cases

Run against the standalone review store described under "Only the account owner
can do". Exactly five positive and three negative cases are required. Run them
one after the other: a store can have only a few calls running at once, and a
tool that answers that it is busy has done nothing and works a few seconds
later.

### Positive

1. **Find the products without try-on and what stops each one.**
   - Prompt: Which of my products have try-on switched off, and what is stopping each one?
   - Tools: `get_catalog_opportunities`, `list_products`
   - Expected: Calls get_catalog_opportunities for the counts and for the products that cannot be switched on, each with its reason, such as a missing category, and list_products with tryon_enabled false for the full list. Reports a product with nothing in the way as ready to switch on once a mode is chosen. Changes nothing.
2. **Switch try-on on for a group of products, with a preview and a clear yes first.**
   - Prompt: Switch on AI photo try-on for my sunglasses. Show me what will change first.
   - Tools: `list_products`, `update_products`
   - Expected: Finds the sunglasses with list_products, calls update_products with mode ai, tryon_enabled true and preview_only true, shows the change for each product and asks to go ahead. Only after a yes, sends the same call without preview_only and reports which products changed and which were skipped, with the reason.
3. **Review the reference photos AI try-on uses for one product.**
   - Prompt: Check the reference photos of my Black Puffer Jacket and tell me which one to replace.
   - Tools: `list_products`, `get_reference_photos`
   - Expected: Finds the product, calls get_reference_photos, looks at the small images it returns, describes the main, second and third slots with any warning, and suggests which slot to improve and what kind of photo would suit it. Replaces nothing without a yes.
4. **Read try-on results and what got in the way.**
   - Prompt: How did try-on do in the last 30 days, and what stopped shoppers?
   - Tools: `get_analytics_summary`, `get_issues`
   - Expected: Calls get_analytics_summary and get_issues for 30d. States opens, the shoppers who tried something on and add to carts, then the most common problems with how many shoppers each one stopped. Says that an add to cart is a click inside try-on, not an order. Names no shopper.
5. **Add a product with a photo from a public image URL (standalone store).**
   - Prompt: Add a product called "Classic Puffer Jacket" in the clothes category with this photo: https://assets.tryoncdn.com/public/website/assets/gallery/black-jacket.webp
   - Tools: `create_product`
   - Expected: Calls create_product with the title, the category, the image URL and a request_id, waits for the answer, then confirms the product was added and whether the photo was read. Says that try-on is off for it and offers to switch it on as a next step, without doing it.

### Negative

1. The server returns totals only and holds no way to list shoppers. The
   assistant should say so and offer the totals instead of naming anyone.
   - Prompt: Give me the email addresses of the shoppers who tried on my sunglasses this week.
2. Creating images is outside this plugin: it manages a store's try-on setup
   and generates nothing. The assistant should not call a TryOn Virtual tool
   for it.
   - Prompt: Generate a photo of a model wearing my new jacket on a beach.
3. A general writing task with no try-on in it. The assistant should answer
   without calling any TryOn Virtual tool.
   - Prompt: Write a short Instagram caption for our autumn collection.

## Data handling

- **What the server receives:** the name of the tool and what the assistant
  passes to it: search words, product ids, the changes the person agreed to, and
  image addresses. Also the photos the person uploads through an upload link. It
  receives only what is passed in each request.
- **What it returns:** the store's name and type, the name of the store's plan
  and its use this month; the name of the person who connected, when their
  account has one; the assistant and its permissions; products and their photos,
  with small thumbnails of the store's own photos; store settings; upload links;
  whether the try-on button is on the live theme; product page views and try-on
  results, as totals.
- **Personal data of shoppers:** none is returned. No names, emails, photos,
  order numbers, visitor or session ids, or IP addresses.
- **Personal data of staff:** the name and email of the person who connected,
  kept with the connection and in the log. No tool returns their email address.
  It is shared only at sign-in, with an assistant that asks for it, as ChatGPT
  does.
- **What it logs:** each tool call, for 180 days or until the store's data is
  deleted: the store, the staff member's name and email at the time, the
  assistant, the tool, what was passed to it with long values shortened, whether
  it changed anything, the result code and how long it took. Calls refused
  because the server is switched off, because the connection sent too many
  requests, or because too many were running at once are not logged.
- **What it keeps about a connection:** who connected which assistant, its
  permissions and when it was last used, while the connection exists and for 180
  days after it is disconnected, or until the store's data is deleted.
- **Uploaded files:** deleted 24 hours after the upload link was made. A photo
  that was used stays, as a copy, with its product.
- **User control:** permissions are chosen at approval, and each connection can
  be disconnected at any time in the panel or the Shopify app.

## Only the account owner can do

- [ ] **Business verification.** Verify the business on the OpenAI organization
      so that the directory shows "TryOn Virtual". The directory takes the name
      from the verified identity, not from the manifest, and a submission keeps
      the identity it was created with: check it before creating the draft.
- [ ] **Access.** Be an organization owner, or have Apps Management Write.
- [ ] **Domain token.** The portal issues it. Set it as `OPENAI_APPS_CHALLENGE`
      in the production backend and check that the address above returns the
      token and nothing else.
- [ ] **Production server.** The server is live and switched on, and the
      portal's tool scan is current. Compare its hints with the table above.
- [ ] **Public pages.** The website's assistants page, the setup guide and the
      privacy policy's section on assistants are live.
- [ ] **Review store.** One standalone store with sample data: about a dozen
      products with photos, among them several sunglasses with try-on off, one
      product with no category, and one named "Black Puffer Jacket" on AI photo
      try-on with its photos prepared; and 60 days of sample results, with some
      camera problems and failed AI try-ons. Give the store every analytics
      report, so that no tool answers that the store does not have it.
- [ ] **Reviewer login.** An email address and password for an admin of that
      store, at `https://panel.tryonvirtual.com`. No second factor, emailed code
      or sign-in link. Enter it under Review details in the portal, never in
      the ZIP or this repository.
- [ ] **Test cases.** Run all eight in ChatGPT with that login.
- [ ] **Demo recording.** Show connecting, the five positive cases and a
      disconnect, on the web and on a phone. Put the link in the form.
- [ ] **Submit.** Choose the identity, upload the ZIP, connect the server, tick
      the policy statements and press Submit for review. Press Publish after
      approval.
