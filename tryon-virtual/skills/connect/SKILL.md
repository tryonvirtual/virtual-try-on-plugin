---
name: connect
description: Connect an AI assistant to a TryOn Virtual store, or fix a connection. Use when TryOn Virtual is not connected yet, a TryOn Virtual tool answers that a permission is missing or the connection is no longer valid, the wrong store is connected, or someone asks what the assistant may do with their store or how to disconnect it. Explains the approval page and its three permissions; changes nothing in the store.
---

# Connect TryOn Virtual

Connecting takes one approval in the person's browser. TryOn Virtual opens a
page, they sign in to their store, choose what the assistant may do, and
approve. This skill explains that page so the person knows what they are
agreeing to, and what to do when a connection stops working.

## A store first

The person needs a store that already uses TryOn Virtual: the Shopify app from
apps.shopify.com/virtualtryon, or an account at panel.tryonvirtual.com for
WooCommerce and every other kind of store.

Each staff member connects as themselves, with their own sign-in. Calls are
recorded under that person's name, so a shared login hides who changed what.

## The approval page

1. **Sign in.** With a panel account, the person logs in as usual. A Shopify
   store without one chooses the Shopify option, types its address, such as
   `your-store.myshopify.com`, and approves inside the Shopify admin.
2. **Check two names.** The page names the assistant that is asking and the
   store it will reach. The person approves only if both are right and they
   just started the connection themselves.
3. **Choose the permissions**, then approve. If the page says the request ran
   out, start again from the assistant.

Afterwards, call `get_store` and tell the person which store is connected and
which permissions it has. That catches a wrong store before anything changes.

## The three permissions

| On the page | In a tool's message | Lets the assistant | Who can give it |
|---|---|---|---|
| Read (always included) | `read` | See products, photos, settings and try-on results | Everyone on the team |
| Change products, photos and try-on | `catalog` | Edit products, photos and reference photos; switch try-on on or off; set mode and category | Panel admins and editors, Shopify staff |
| Change store settings | `settings` | Edit store settings and the try-on limit for each shopper | Panel admins, Shopify staff |

Suggest the smallest set that does the job. Someone who only wants to
understand their results needs Read alone.

A connection never does more than the person's role allows today. When a role
is reduced, the connection loses those rights at once. When a role is raised,
an existing connection gains nothing: it keeps the permissions it was approved
with until the person connects again.

## Fixing a connection

- **A permission is missing.** Name the permission from the message, by its name
  on the page. The person disconnects the assistant, connects it again and
  leaves that permission ticked. Permissions are chosen only while approving.
- **The connection was approved by someone who can no longer allow this.** The
  person's role was reduced, and reconnecting alone will not help. First a store
  admin changes the role. Then the person disconnects the assistant, connects it
  again and ticks the permission. Or an admin makes the change with their own
  assistant.
- **The connection expired or was removed.** Sign in again from the
  assistant's own connector settings. This also happens when the Shopify app
  was uninstalled: install it first.
- **The wrong store is connected.** Disconnect it there, sign out of the
  panel, then connect again and check the store's name on the page.

Never repeat a refused call in the hope that it passes. Nothing changes until
the person acts.

## Where connections are managed

- **Panel:** Settings, Connected assistants.
- **Shopify:** the Connected assistants page in the TryOn app.

The list shows who connected which assistant and when it was last used.
Disconnecting stops that assistant at once. Uninstalling the Shopify app
disconnects every assistant of that store.

## Adding TryOn Virtual to an assistant

The server address is `https://mcp.tryonvirtual.com`. In Claude or ChatGPT the
person adds it as a custom connector; other assistants that take a remote MCP
server use the same address. The person can read the setup guide at
docs.tryonvirtual.com/ai-assistants/.
