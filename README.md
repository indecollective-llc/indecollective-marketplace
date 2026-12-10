# indecollective-marketplace

A plugin marketplace for **Claude Code / Cowork** and **Codex / ChatGPT** that
distributes one plugin — `indecollective` — as two channels. Claude Code uses
**`strict:false` composition**; Codex uses one `.codex-plugin/plugin.json` per
channel. Both hosts load the same skill files.

- **`indecollective`** (stable) = the `base/` layer.
- **`indecollective-dev`** (preview) = `base/` + the `experimental/` overlay.

`base/` is the shared component library every channel ships; `experimental/` is
the preview-only overlay. `.claude-plugin/marketplace.json` is the composition
recipe: each channel is a `strict:false` entry that lists, by explicit path, the
components it exposes. There are **no per-channel `plugin.json` files** (a
`plugin.json` declaring components alongside `strict:false` is a load conflict).

Vendored third-party plugins (if any) live under `plugins/` as intact
`strict:true` forks, installed standalone and optionally pulled into the preview
channel.

The coaches require the IndeCollective connector and a current membership. Follow the
[member onboarding steps](docs/member-onboarding.md) to connect and sign in.

## Install

### Claude Code

```
/plugin marketplace add indecollective-llc/indecollective-marketplace
/plugin install indecollective@indecollective-marketplace
/plugin install indecollective-dev@indecollective-marketplace   # preview
```

### Codex CLI

```
codex plugin marketplace add indecollective-llc/indecollective-marketplace
codex plugin add indecollective@indecollective-marketplace
codex plugin add indecollective-dev@indecollective-marketplace   # preview
```

Skills appear as `indecollective:<skill>` (e.g. `indecollective:ic-clients-problems-coach`).

### ChatGPT desktop app (Work mode / Codex)

1. Customize → Plugins → **Add** → **Add plugin marketplace**, and fill in:
   - Source: `https://github.com/indecollective-llc/indecollective-marketplace.git`
   - Git ref: `main`
   - Sparse paths: leave empty (the preview channel needs the whole repo)
2. In the Plugins Directory, choose **IndeCollective** and install
   `indecollective`.

Use the HTTPS address, not `git@github.com:…`: the repo is private and the app
clones it with your saved GitHub login. The SSH form fails with
`Permission denied (publickey)` unless the Mac has a GitHub SSH key.

A workspace admin can then publish it to the ChatGPT workspace from
chatgpt.com/plugins → Personal → ⋯ → Publish. It is not in OpenAI's public
plugin directory.

## Caveat: not true release channels

Stable/preview here is approximated with distinct plugin names and a shared version. The canonical release-channel mechanism (two marketplaces
pinned to different git refs/SHAs, assigned via managed settings) is out of
scope. This installs as stable-vs-preview but is not true update-channel
semantics.

## Editing

See `AGENTS.md` for the operating guide, invariants, and the component
inventory.
