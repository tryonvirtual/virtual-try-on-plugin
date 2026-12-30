# TryOn Virtual for AI assistants

[![TryOn Virtual MCP connector – tool definition quality and endpoint health on Glama](https://glama.ai/mcp/connectors/com.tryonvirtual.mcp/try-on-virtual/badges/score.svg)](https://glama.ai/mcp/connectors/com.tryonvirtual.mcp/try-on-virtual)

[TryOn Virtual](https://tryonvirtual.com) adds virtual try-on to online
stores: shoppers see your products on themselves, from a photo or live through
their camera. This plugin connects a store that uses it to Claude, ChatGPT,
Codex and other assistants, so merchants can switch products on, improve the
photos try-on works from, change settings and understand their results by
asking.

What it does, what it asks for and what it sends are in
[tryon-virtual/README.md](tryon-virtual/README.md).

[Website](https://tryonvirtual.com/ai-assistants) ·
[Setup guide](https://docs.tryonvirtual.com/ai-assistants/) ·
[Contact](https://tryonvirtual.com/contact)

## Install

You need a store that uses TryOn Virtual: the
[Shopify app](https://apps.shopify.com/virtualtryon), or an account in the
[merchant panel](https://panel.tryonvirtual.com) for any other store.

**Claude and ChatGPT:** add a custom connector (a remote MCP server) with the
address `https://mcp.tryonvirtual.com`, then sign in to your store.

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

## This repository

- `tryon-virtual/` is the plugin: its two manifests, the MCP server reference,
  the skills and the icon. It holds only Markdown, JSON, YAML and one image.
- `.claude-plugin/marketplace.json` lists it, so the install commands above
  work against this repository.
- `scripts/` checks the directory rules (`python3 scripts/check.py`) and builds
  the upload archives (`bash scripts/build-openai-zip.sh`); CI runs both.
- `listing/` is the copy for the Claude and OpenAI directories.

A release: raise `version` in both manifests under `tryon-virtual/`, then merge
to `main`.

## License

MIT. See [LICENSE](LICENSE).
