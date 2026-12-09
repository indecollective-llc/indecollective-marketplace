# base/ — shared layer

Every channel of `indecollective` ships these components, on every host.

- Claude Code: list new commands/agents explicitly in
  `.claude-plugin/marketplace.json` (skills are picked up from `./base/skills/`).
- Codex: this folder is the stable channel's plugin root
  (`.codex-plugin/plugin.json` here). Keep every stable Codex path inside `base/`.

Then update the `AGENTS.md` inventory.

The coaches are connector-backed stubs. `base/.mcp.json` supplies the shared
connector configuration for both Codex channels.
