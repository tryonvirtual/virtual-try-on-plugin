# TryOn Virtual for AI assistants

[TryOn Virtual](https://tryonvirtual.com) adds virtual try-on to online
stores: shoppers see eyewear, watches, shoes, jewelry, clothes, bags, luggage
and beauty products on themselves, from a photo or live through their camera.

This plugin connects a store that uses TryOn Virtual to your AI assistant, so
you and your staff can set up try-on, improve the photos it works from and
understand your results by asking, instead of working through the panel.

## What you can ask

- "Which of my products have try-on switched off, and what is stopping each one?"
- "Switch on AI photo try-on for my sunglasses. Show me what will change first."
- "Check the reference photos of my most tried-on product and tell me which one to replace."
- "How did try-on do in the last 30 days, and what stopped shoppers?"
- "Why do few shoppers open try-on, and what should I change first?"

The plugin adds five skills that walk the assistant through those jobs:

| Skill | What it does |
|---|---|
| `connect` | Explains the approval page and its permissions, and fixes a connection |
| `set-up-try-on` | Finds products without try-on, sets category and mode, previews, switches on; changes store settings |
| `improve-reference-photos` | Reviews the photos AI try-on works from and replaces weak ones |
| `read-try-on-results` | Reads your numbers in a sensible order and says what to do next |
| `add-products` | Adds products and photos (WooCommerce and standalone stores) |

## How it treats your store

- **You can preview product changes before they are made.** The assistant can
  show what switching try-on, or changing the category or mode, would do to up to
  50 products without doing it. The skills tell it to show you that preview, and
  to ask before it changes a photo.
- **It works on one store: yours.** A connection reaches only the store you
  approved it for.
- **It sees totals, not shoppers.** Results come back as counts and rates. No
  shopper names, email addresses, photos or order numbers are returned.
- **It does not generate anything.** It creates no images, builds no 3D models
  and runs no try-ons.

## Connecting

You need a store that uses TryOn Virtual: the
[Shopify app](https://apps.shopify.com/virtualtryon), or an account in the
[merchant panel](https://panel.tryonvirtual.com) for WooCommerce and every
other kind of store.

The first time, your assistant opens a TryOn Virtual page in your browser. You
sign in, check which assistant is asking and for which store, and choose what
it may do. Shopify stores can approve inside the Shopify admin.

| Permission | Lets the assistant |
|---|---|
| Read (always included) | See your products, photos, settings and try-on results |
| Change products, photos and try-on | Edit products, photos and reference photos; switch try-on on or off; set mode and category |
| Change store settings | Edit store settings and the try-on limit for each shopper |

Each staff member connects with their own sign-in, and a connection never does
more than that person's role allows. See and disconnect your assistants under
Settings, Connected assistants in the panel, or on the Connected assistants
page in the Shopify app. Disconnecting stops the assistant at once.

A few things depend on the store. On Shopify, products and product photos are
added and deleted in Shopify, and the assistant sees a product's main photo only.
Switching try-on on by itself for new products is a Shopify setting. The
comparison with the period before, the try-on funnel of the whole store and the
detailed event counts are not available to every store.

## Install

**Claude:** in Settings, Connectors, add a custom connector with the address
`https://mcp.tryonvirtual.com`.

**ChatGPT:** add a remote MCP server with the same address in ChatGPT's
settings, and choose OAuth if it asks how to sign in.

**Claude Code**

```
/plugin marketplace add tryonvirtual/virtual-try-on-plugin
/plugin install tryon-virtual@tryon-virtual
```

**Codex**

```
codex plugin marketplace add tryonvirtual/virtual-try-on-plugin
codex plugin add tryon-virtual@tryon-virtual
```

**Other assistants** that take a remote MCP server by address: add
`https://mcp.tryonvirtual.com`.

The setup guide, with troubleshooting, is at
[docs.tryonvirtual.com/ai-assistants](https://docs.tryonvirtual.com/ai-assistants/).

## What this plugin sends and fetches

The plugin runs no code on your computer. It is a reference to one remote MCP
server and five skills written in plain text.

- **Where it connects.** Your assistant talks to `https://mcp.tryonvirtual.com`
  over HTTPS, for the tools and for sign-in. You approve the connection in your
  own browser, in the merchant panel at `https://panel.tryonvirtual.com` or in
  your Shopify admin. The assistant then holds an OAuth token, which stops
  working when you disconnect.
- **Photos.** A photo given by its https address is fetched by TryOn Virtual's
  servers. A photo from your computer goes through an upload link that you open in
  your browser. The link works for 15 minutes and takes up to 10 photos.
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
- The plugin itself stores nothing and sends nothing to any other service.

## Privacy

Privacy policy: <https://tryonvirtual.com/privacy-policy>.
Terms of service: <https://tryonvirtual.com/terms-of-service>.
Support: <https://tryonvirtual.com/contact> or hello@tryonvirtual.com.

## License

MIT. See [LICENSE](LICENSE).
