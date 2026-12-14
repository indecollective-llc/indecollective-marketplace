# AGENTS.md — indecollective-marketplace

Operating guide for agents (Claude Code, Codex, others) editing this repo.
`CLAUDE.md` is a one-line `@AGENTS.md` import so Claude Code loads this file;
edit this file, not `CLAUDE.md`.

## What this is

One plugin, `indecollective`, in two channels, shipped to two hosts from the
same component files:

- `indecollective` (stable) = `base/`
- `indecollective-dev` (preview) = `base/` + `experimental/`

| Host | Marketplace manifest | Stable plugin root | Preview plugin root |
| --- | --- | --- | --- |
| Claude Code / Cowork | `.claude-plugin/marketplace.json` (`strict:false` entries) | `./` (lists `./base/...`) | `./` (lists `./base/...` + `./experimental/...`) |
| Codex / ChatGPT desktop | `.agents/plugins/marketplace.json` | `./base` → `base/.codex-plugin/plugin.json` | `./` → `.codex-plugin/plugin.json` |

Codex reads `.agents/plugins/marketplace.json` before
`.claude-plugin/marketplace.json`, so each host gets its own catalog.

## Invariants (do not break)

### Shared

- **One version everywhere.** Both channels, on both hosts, carry the marketplace
  version (`.claude-plugin/marketplace.json` → `version`). No `-dev` suffix.
  `scripts/validate.sh` enforces this.
- Keep skills host-neutral: no Claude-only or Codex-only tool names in `SKILL.md`
  bodies unless the skill branches on host.
- Keep the marketplace name off the reserved list.

### Claude Code

- Channels are `strict:false` → **never** add a `.claude-plugin/plugin.json` for
  `indecollective` or `indecollective-dev` (declaring components there is a load
  conflict). Codex's `.codex-plugin/plugin.json` files are invisible to Claude
  Code and are required — leave them.
- `hooks`/`mcpServers` are **inlined as an object** in each channel entry — never
  a file path or array. The file-path/array forms pass `claude plugin validate`
  but the runtime loader rejects them (`hooks` errors on load; `mcpServers` is
  silently dropped). Compose the preview channel's object as a **superset** of the
  stable channel's: when you add a base hook/server, add it to both entries. Omit
  the field when a channel has none. The inline `hooks` value is the event map
  directly (`{"SessionStart": […]}`), with no outer `"hooks"` wrapper.
- Component fields point at explicit paths; keep empty dirs with `.gitkeep`.
  `commands`/`skills` may use a bare `./dir/` path; **`agents` paths must be
  `./*.md` files** (omit the `agents` field entirely when a layer has none — a
  bare agents dir is schema-invalid).

### Codex

- Stable plugin root is `base/`, so every stable-channel Codex path must resolve
  **inside `base/`** (`./skills/`). Codex rejects paths that leave the plugin root.
- Preview plugin root is the repo root; its `skills` field is an array:
  `["./base/skills/", "./experimental/skills/"]`.
- Both channels use `base/.mcp.json`: stable references `./.mcp.json` and preview
  references `./base/.mcp.json`.
- Every Codex path starts with `./`. Codex has no commands or agents components;
  commands and agents ship to Claude Code only.

## Component inventory (keep in sync)

Enumerate every component by name and where it lives. Update this table AND the
explicit paths in both manifests whenever you add or remove a component.

> The `feedback` and `onboard` skills are the upstream-owned PSR pack (source:
> limbic-marketplace). Do not hand-edit them here; changes flow from upstream.

| Component | `base/` (both channels) | `experimental/` (preview only) | Hosts |
| --- | --- | --- | --- |
| commands | _(none)_ | _(none)_ | Claude |
| agents | _(none)_ | _(none)_ | Claude |
| skills | `ic-clients-problems-coach`, `ic-productization-coach`, `ic-value-pricing-coach`, `ic-brand-coach`, `ic-pipeline-coach`, `ic-sales-coach`, `ic-mindset-coach`, `ic-ai-employees-coach`, `ic-coach-finder`, `ic-cofounder-checkup` | _(none)_ | Claude, Codex |
| hooks | _(none)_ | _(none)_ | — |
| mcpServers | `indecollective` (the member connector, by URL) | _(none)_ | Claude, Codex |

The connector URL is `https://aicoaches.indecollective.io/mcp` (IndeCollective's own address; DNS points it at the server). It lives
in both channel entries in `.claude-plugin/marketplace.json`, `base/.mcp.json`, and
`tests/test_coach_skills.py`. Change all of them together and add a CHANGELOG entry. `docs/member-onboarding.md` also
quotes it.

Coach skills are stubs. Coach instructions and materials live in the connector repo
(`indecollective-coach-mcp`, `content/`). Never add coaching text, `references/` or
`assets/` here.

## How to add a component

- Skill → `base/skills/<name>/SKILL.md`. Both hosts pick it up through the
  existing `skills` directory paths; no manifest edit needed. Every skill also
  gets `agents/openai.yaml`; dev tests run with `.venv/bin/pytest tests/`.
- Command → `base/commands/<name>.md`, then add `./base/commands/<name>.md` to
  both Claude channels' `commands`. (Claude only.)
- Agent → `base/agents/<name>.md`, then add `./base/agents/<name>.md` to both
  Claude channels. (Claude only.)
- Hook/server, Claude → inline it into each Claude channel entry's
  `hooks`/`mcpServers` object (preview = superset of stable).
- Hook/server, Codex → configure `base/.mcp.json` for the shared connector;
  stable and preview reference that one file. Stable paths must live under `base/`.
  Hook commands get `PLUGIN_ROOT` (and `CLAUDE_PLUGIN_ROOT`).
- Preview-only → put it under `experimental/`; for Claude add it to
  `indecollective-dev` only. Codex preview already includes `./experimental/skills/`.
- Then update the inventory table above.

## Releasing

1. Bump the version in all five places to the same value:
   `.claude-plugin/marketplace.json` (top-level `version` + both `plugins[].version`),
   `base/.codex-plugin/plugin.json`, `.codex-plugin/plugin.json`.
2. Run `scripts/validate.sh`. Do not release unless it prints `VALIDATION PASSED`.
3. Add a `CHANGELOG.md` entry.

## Vendored plugins

`plugins/<name>/` are intact `strict:true` forks (own `plugin.json`, retained
upstream `LICENSE`, `VENDOR.md` change log). Wire each into
`.claude-plugin/marketplace.json` as a standalone entry; optionally pull specific
skills into `indecollective-dev`. Bump the fork's own `plugin.json` version to
mark it. To ship a fork to Codex too, give it a `.codex-plugin/plugin.json` and
add a `./plugins/<name>` entry to `.agents/plugins/marketplace.json`.

## Validate

Run before every release (and after any manifest edit). CI runs the same
script on every push to `main` and every PR (`.github/workflows/validate.yml`,
latest Claude Code + Codex CLIs from npm):

```
scripts/validate.sh
```

It runs, in order:

1. `claude plugin validate .`
2. Version check: every channel on both hosts equals the marketplace version.
3. Codex path check: every `skills` and file-based `mcpServers` path starts with
   `./`, stays inside the plugin root, and exists; server files contain an
   `mcpServers` object. Codex silently drops bad skill paths.
   Both Claude channel and Codex connector URLs must also match.
4. Codex install of both channels into a throwaway `CODEX_HOME` (`~/.codex` is
   untouched), then a check that every expected `SKILL.md` landed in the cache.

Codex CLI has **no `validate` subcommand** (checked through 0.176). Step 4 uses
Codex's real loader as the stand-in. If a future Codex release adds
`codex plugin validate`, add it to the script.

Manual end-to-end check that a Codex session sees the skills (costs a model call):

```
codex exec --skip-git-repo-check "List the names of available skills containing 'ic-'."
```

Expect `indecollective:ic-clients-problems-coach` and `indecollective-dev:ic-clients-problems-coach`.
