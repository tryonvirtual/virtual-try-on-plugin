# Anthropic directory: the two submissions

The words for the forms at claude.ai/directory/manage. There are two
submissions from one organization: the **MCP connector** first, then the
**Plugin bundle** that points at it. The number after a field is its character
limit.

# Part 1: MCP connector

## 1. Connection

Server URL: `https://mcp.tryonvirtual.com`. One URL for every user.

## 2. Tools

Read from the server. Every tool has a `title`, `readOnlyHint`,
`destructiveHint` and `openWorldHint`; tools that change something also have
`idempotentHint`. There are 13 tools that read and 10 that change something.
The values and the reason for each are in the table in `listing/openai.md`.

## 3. Listing

**Name (100):** TryOn Virtual

**One-liner (200):** Manage your store's virtual try-on: switch products on, choose their reference photos, change settings and understand your try-on results.

**Description (2,000):**

TryOn Virtual adds virtual try-on to online stores, so shoppers see eyewear, watches, shoes, jewelry, clothes, bags, luggage and beauty products on themselves. This connector lets the merchant and their staff manage it by asking.

Set up try-on: find the products that have none and what stops each one, set the category and mode, and switch try-on on for up to 50 products at a time. A preview shows what would change before anything does.

Improve how it looks: review the reference photos AI try-on works from, color by color, and replace weak ones with a photo from the product, from a web address or from your computer.

Understand your results: opens, shoppers and add to carts against the period before, results by product, what stops shoppers, and the visited products that have no try-on yet. Every number can be explained.

Change store settings and the try-on limit for each shopper.

It works with Shopify, WooCommerce and standalone stores. Shopify stores add and delete products in Shopify; other stores can also add products and photos here.

Each staff member signs in as themselves, chooses what the assistant may do, and can disconnect at any time. The connector returns totals only: no shopper names, emails, photos or order numbers. It does not generate images, build 3D models or run try-ons.

**Categories (1 to 5):** choose from the portal's list, the ones that name
e-commerce first, then analytics or marketing.

**Documentation URL:** `https://docs.tryonvirtual.com/ai-assistants/`

**Privacy policy URL:** `https://tryonvirtual.com/privacy-policy`

**Support contact:** `hello@tryonvirtual.com`, or
`https://tryonvirtual.com/contact`

**Icon:** the 512 px PNG in the plugin's assets folder.

**URL slug:** `tryon-virtual`. Permanent once published.

## 4. Use cases

- Find the products that have no try-on, see why, and switch them on.
- Fix a try-on that looks wrong by replacing a product's reference photo.
- Get a monthly summary of try-on results with next steps.

**Example prompts:**

1. Which of my products have try-on switched off, and what is stopping each one?
2. Switch on AI photo try-on for my sunglasses. Show me what will change first.
3. Check the reference photos of my most tried-on product and tell me which one to replace.
4. How did try-on do in the last 30 days compared with the 30 days before?

**Before connecting, users need:** a store that uses TryOn Virtual, either
through the Shopify app or with an account in the merchant panel, and their own
staff sign-in to it.

**Reads or writes:** both. Reads products, photos, settings and results. Writes
products, photos, try-on state and settings, only with the permissions the
person ticked.

## 5. Company

Company: TryOn Virtual, `https://tryonvirtual.com`. Contact for review updates:
`hello@tryonvirtual.com`.

## 6. Authentication

Sign-in is required for every tool. OAuth 2.1 with PKCE. The server supports
Client ID Metadata Documents and dynamic client registration, so Anthropic
holds no client credentials. Metadata:
`https://mcp.tryonvirtual.com/.well-known/oauth-authorization-server`.

## 7. Data handling

- **The underlying API:** TryOn Virtual's own. No third party's API is passed
  through.
- **Personal health data:** no.
- **Sponsored content:** no.
- **What the server receives:** the tool name and its arguments: search words,
  product ids, the changes the person agreed to, and image addresses. It does
  not ask for or store the conversation.
- **What it returns:** the store's name, type, account level and use this
  month; the name of the staff member who connected and what they allowed;
  products and their photos; store settings; try-on results as totals. No
  personal data of shoppers.
- **Retention:** a log of tool calls, by staff member, for 180 days. Uploaded
  files that are never used are deleted after 24 hours.

## 8. Test and launch

The form asks to confirm that every tool was run from Claude as a custom
connector. Record it here first.

| Date | Store | Tools run | Problems |
|---|---|---|---|
| not yet run | | | |

## 9. Compliance

Seven statements to acknowledge. What is true for each:

| Statement | For this connector |
|---|---|
| Directory guidelines | Read them on the day of submission; they change. |
| First-party API | The server and the API behind it are ours. |
| Financial transactions | None. No tool moves money or starts a charge. |
| AI media generation | None. No tool creates or edits an image, video or sound, builds a 3D model or runs a try-on. The tools choose which of the merchant's own photos the store's try-on uses. The try-on that shoppers run in the store is a separate service that this connector does not call. |
| Prompt injection | Tool descriptions say only what each tool does. Product titles and other store text are returned as data. |
| Conversation data | Not collected. Only the arguments of a call are logged. |
| Public documentation | `https://docs.tryonvirtual.com/ai-assistants/` |

## 10. Review and submit

Check for quality warnings on short answers before submitting.

# Part 2: Plugin bundle

## Source

- **Repository:** `tryonvirtual/virtual-try-on-plugin`
- **Plugin path:** `tryon-virtual`
- **Tracked branch:** `main`
- **How new versions reach the directory:** GitHub push webhook. Setting it up
  needs admin access to the repository.

Before pressing Validate, both of these must be clean:
`claude plugin validate --strict --profile directory tryon-virtual` and
`python3 scripts/check.py`.

## Listing details

Read from `tryon-virtual/.claude-plugin/plugin.json` and
`tryon-virtual/README.md`. Nothing to type: change the files and validate again.

## Data handling

- **Reads or stores personal data:** the plugin stores nothing. Through its
  connector the assistant reads the name of the staff member who connected, and
  the store's own data. No personal data of shoppers.
- **Sends data to services other than its declared connectors:** no.
- **How long it keeps data:** the plugin keeps none. The server keeps a log of
  tool calls for 180 days.
- **Intended for people under 18:** no.

## Compliance

Contact email: `hello@tryonvirtual.com`. Four statements to acknowledge.

## Review and submit

**Auto-publish passing versions:** on. A release is then: raise `version` in
both manifests and merge to `main`.

# Only the account owner can do

- [ ] **Account.** Submit both from one Claude organization that is allowed to
      submit, with the publisher name TryOn Virtual. A submission keeps the
      details from the day it is created: check the name first.
- [ ] **GitHub.** Connect a GitHub account on claude.ai that can push to the
      repository, and make the repository public before publishing.
- [ ] **Production server.** Live and switched on, with a valid certificate.
- [ ] **Public pages.** The website's assistants page, the setup guide and the
      privacy policy's section on assistants are live.
- [ ] **Run every tool.** Add the server as a custom connector in Claude, run
      all 23 tools against the review stores and fill in the table in step 8.
      The product and photo tools need a standalone or WooCommerce store.
- [ ] **Reviewer login.** An email address and password for a review store with
      sample data, with no second factor, emailed code or sign-in link. Do not
      put it in the portal or this repository: a reviewer asks for it by email.
- [ ] **Read and tick** the seven statements for the connector and the four for
      the plugin.
- [ ] **Submit** the connector, then the plugin. Press Publish on each when it
      passes, and pair the two listings.
