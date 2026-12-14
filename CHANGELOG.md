# Changelog

All notable changes to the IndeCollective marketplace are documented here. The format
follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/); versions are
keyed to the marketplace version and its channel versions.

## [Unreleased]

## [2.3.0] — 2026-12-13
### Added
- IC - Co-founder Check-up (`ic-cofounder-checkup`).
### Changed
- Marketplace and both channels bumped to 2.3.0.

## [2.2.0] — 2026-12-10
### Added
- IC - AI Employees Coach (`ic-ai-employees-coach`).
### Changed
- Marketplace and both channels bumped to 2.2.0.

## [2.1.0] — 2026-12-09
### Breaking
- Every coach is renamed to start with `ic-`: `ic-clients-problems-coach`, `ic-productization-coach`, `ic-value-pricing-coach`, `ic-brand-coach`, `ic-pipeline-coach`, `ic-sales-coach`.
### Added
- IC - Mindset Coach (`ic-mindset-coach`) and IC - Coach Finder (`ic-coach-finder`).
### Changed
- Display names are now "IC - ..." for each coach and "IndeCollective Coach" for the plugin ("IndeCollective Coach (dev)" for the preview channel).
- Marketplace and both channels bumped to 2.1.0.
### Changed
- The repo now lives at `indecollective-llc/indecollective-marketplace`. Install lines in the README updated. No plugin component changed.

### Changed
- Validate that the preview connector URLs match across hosts.
- Allow additional preview skill directories in the thin-skill inventory test.

## [2.0.0] — 2026-12-08
### Changed
- The connector address is now `https://aicoaches.indecollective.io/mcp`, with sign-in through IndeCollective's own WorkOS. Anyone connected to the earlier sandbox address reconnects once.
### Breaking
- Every coach now requires the IndeCollective connector and a current membership.
- Removed coaching materials, templates, and build scripts from the plugin.
- Removed the preview-only `-thin` skills; the six stable coaches now use the connector.

## [1.7.0] — 2026-12-07
### Added
- Preview connector stubs for the Productization, Value & Pricing, Brand, Pipeline,
  and Sales coaches. The Pipeline stub includes the brand color extraction script.
### Changed
- Marketplace and both channels bumped to 1.7.0; stable coach content is unchanged.

## [1.6.1] — 2026-12-07
### Added
- `icp-coach-thin` in the preview channel. The preview channel bundles the
  IndeCollective connector at `https://ic-coach-mcp-sandbox.fly.dev/mcp`.
### Changed
- The stable channel is unchanged apart from the version.

## [1.6.0] — 2026-12-06
### Added
- `sales-coach` skill (Sales Coach, folder 08, Week 8 Leading Sales Conversations):
  prep a sales call, debrief a transcript into value statements and a recap,
  prep the Fingerprints Meeting, draft the value-based proposal with cover note
  and champion talking points, and practice with the coach playing the buyer.
  Feeds the member's 08 Sales Playbook through the 08 save prompt. Step 4 asks
  the host's built-in Word tool for a `.docx`, and falls back to paste-ready
  text when there is none. Codex title "Sales Coach".
### Changed
- `pipeline-coach` and `value-pricing-coach` now name `sales-coach` for
  proposals, pricing talks, objections, and closing.
- `tests/test_skill_structure.py`: covers `sales-coach`, and the host-terms
  check is now case-insensitive (one `value-pricing-coach` line reworded).
- Versions: marketplace and both channels 1.5.3 → 1.6.0.
### Removed
- `docs/superpowers/` (coach skill spec and plan) moved to `indecollective-research-lab`.
  No plugin component changed.

## [1.5.3] — 2026-12-06
### Removed
- The connector tracer added in 1.5.0–1.5.2: the `whoami` skill, `base/.mcp.json`, and the
  `mcpServers` entries in all four channel manifests. The plugin ships the five coach skills
  and no connector again. Research and tracer code now live in `indecollective-research-lab`.
- Versions: marketplace and both channels 1.5.2 → 1.5.3.

## [1.5.2] — 2026-12-06
### Added
- **Tracer, remove before release:** both Claude channels now bundle the IC Tracer test
  connector, inlined by URL as `mcpServers` in `.claude-plugin/marketplace.json`, so the
  `whoami` skill can be tested in Claude Cowork.
- Versions: marketplace and both channels 1.5.1 → 1.5.2.

## [1.5.1] — 2026-12-06
### Changed
- **Tracer, remove before release:** the Codex channels now bundle the IC Tracer test
  connector by URL (`base/.mcp.json`, `mcpServers` in both `.codex-plugin/plugin.json`
  files) instead of by a registered app ID. `base/.app.json` is removed. A URL works for
  any account; an app ID worked only for the account that created it.
- Versions: marketplace and both channels 1.5.0 → 1.5.1.

## [1.5.0] — 2026-12-06
### Added
- **Tracer, remove before release:** `whoami` skill and a Codex `apps` mapping
  (`base/.app.json`, referenced from both `.codex-plugin/plugin.json` files) to the IC Tracer
  test connector. Proves a skill in the plugin can call a bundled connector in ChatGPT. The
  connector ID belongs to one ChatGPT account, so this does not work for other people.
### Changed
- **Breaking (invocation names):** every skill now ends in `-coach`.
  `icp` → `icp-coach`, `productization` → `productization-coach`,
  `value-pricing` → `value-pricing-coach`, `brand` → `brand-coach`,
  `pipeline` → `pipeline-coach`. Folders under `base/skills/` and every
  cross-reference between skills were renamed to match. Display titles
  (`agents/openai.yaml`) and skill behavior are unchanged.
- `tests/test_skill_structure.py` now also covers `icp-coach`.
- Versions: marketplace and both channels 1.4.0 → 1.5.0.

## [1.4.0] — 2026-12-05
### Added
- `productization` skill (Productization Coach, folder 04): writes `03 Offers`.
- `value-pricing` skill (Value & Pricing Coach, folder 05): writes `04 Value and Pricing`.
- `brand` skill (Brand Coach, folder 06): writes `05 Brand and Voice`.
- `pipeline` skill (Pipeline Coach, folder 07): writes drafts for `06 Network and Relationships` and `07 Partnerships`, plus the leave-behind `.docx`.
- Codex display metadata for each new skill: `agents/openai.yaml` with display names "Productization Coach", "Value & Pricing Coach", "Brand Coach", "Pipeline Coach".
- Scripts and assets: `value-pricing/scripts/vb_onepager.py` (Value Bank one-pager PDF + PNG); `pipeline/scripts/fill_leave_behind.py`, `pipeline/scripts/brand_colors.py`, and `pipeline/assets/*.docx` (leave-behind template and two examples).
- `tests/` suite (skill structure, one-pager, leave-behind) and `requirements-dev.txt`.
### Changed
- `icp` hand-off now names the next coaches: `productization` (offers), `value-pricing` (pricing), `brand` (brand).
- Versions: marketplace and both channels 1.3.0 → 1.4.0.

## [1.3.0] — 2026-12-05
### Added
- `icp` skill display metadata: `base/skills/icp/agents/openai.yaml` sets the
  visible title "ICP Coach" and subtitle "Define and validate your ideal
  client". Invocation name (`icp`) and skill behavior unchanged.
- `scripts/validate.sh` step 5: every `skills/*/agents/openai.yaml` must parse
  as YAML and carry non-empty `interface.display_name` and
  `interface.short_description` (requires `ruby`).
- CI: `.github/workflows/validate.yml` runs `scripts/validate.sh` on pushes to
  `main` and on PRs.
### Changed
- Versions: marketplace and both channels 1.2.0 → 1.3.0.

## [1.2.0] — 2026-12-05
### Added
- Codex / ChatGPT desktop support: `.agents/plugins/marketplace.json` catalog,
  `base/.codex-plugin/plugin.json` (stable `indecollective`) and
  `.codex-plugin/plugin.json` (preview `indecollective-dev`). Both hosts load
  the same `base/` and `experimental/` skill files.
- `scripts/validate.sh`: pre-release check for both hosts — `claude plugin
  validate`, version alignment, Codex path rules, and an isolated Codex install
  of both channels (Codex has no `validate` command).
### Changed
- Versioning: both channels now carry the marketplace version.
  `indecollective` 0.2.0 → 1.2.0, `indecollective-dev` 0.2.0-dev.0 → 1.2.0
  (`-dev` suffix dropped).
- `CLAUDE.md` → `AGENTS.md` (host-neutral operating guide). `CLAUDE.md` is now a
  one-line `@AGENTS.md` import.
- README: install steps for Claude Code, Codex CLI, and ChatGPT desktop.

## [1.1.0] — 2026-12-05
### Added
- `icp` skill (`base/skills/icp/`, both channels): Week 3 Ideal Client and
  Painkiller Problems coach, Steps 1–4, with worksheet, research prompt, and 02
  template as reference files.
### Changed
- Channel versions: `indecollective` 0.1.0 → 0.2.0, `indecollective-dev`
  0.1.0-dev.0 → 0.2.0-dev.0.

## [1.0.0] — initial
### Added
- Scaffolded the IndeCollective composed-channel marketplace (stable
  `indecollective` 0.1.0 + preview `indecollective-dev` 0.1.0-dev.0), stub-only.
