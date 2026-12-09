#!/usr/bin/env bash
# Pre-release validation for both hosts. Run before every release.
#   1. claude plugin validate .
#   2. Version parity: every channel version == marketplace version, on both hosts.
#   3. Codex manifest paths: start with ./, stay inside the plugin root, exist.
#      (Codex silently drops bad skill paths, so the install alone won't catch them.)
#   4. Codex install of both channels in a throwaway CODEX_HOME (catches parse
#      errors) and a check that every expected SKILL.md landed in the cache.
#   5. Skill display metadata: every skills/*/agents/openai.yaml parses and has
#      non-empty interface.display_name and interface.short_description.
# Codex CLI has no `validate` subcommand; step 4 uses its real loader instead.
# Requires: claude, codex, jq, ruby. Leaves ~/.codex untouched.
set -uo pipefail
cd "$(dirname "$0")/.."

fail=0
ok()  { echo "ok   $*"; }
bad() { echo "FAIL $*"; fail=1; }

CLAUDE_MKT=.claude-plugin/marketplace.json
CODEX_MKT=.agents/plugins/marketplace.json
# channel name -> Codex plugin root
declare -a CHANNELS=("indecollective:base" "indecollective-dev:.")

echo "== claude plugin validate"
if claude plugin validate . >/tmp/claude-validate.$$ 2>&1; then ok "claude plugin validate"
else cat /tmp/claude-validate.$$; bad "claude plugin validate"; fi
rm -f /tmp/claude-validate.$$

echo "== version parity"
mv=$(jq -r '.version' "$CLAUDE_MKT")
for c in "${CHANNELS[@]}"; do
  name=${c%%:*} root=${c#*:}
  cv=$(jq -r --arg n "$name" '.plugins[] | select(.name==$n) | .version' "$CLAUDE_MKT")
  xn=$(jq -r '.name' "$root/.codex-plugin/plugin.json")
  xv=$(jq -r '.version' "$root/.codex-plugin/plugin.json")
  [[ "$xn" == "$name" ]] || bad "$root/.codex-plugin/plugin.json name '$xn' != '$name'"
  jq -e --arg n "$name" '.plugins[] | select(.name==$n)' "$CODEX_MKT" >/dev/null \
    || bad "$name missing from $CODEX_MKT"
  if [[ "$cv" == "$mv" && "$xv" == "$mv" ]]; then ok "$name $mv"
  else bad "$name: marketplace=$mv claude=$cv codex=$xv"; fi
done

echo "== codex manifest paths"
for c in "${CHANNELS[@]}"; do
  name=${c%%:*} root=${c#*:}
  while IFS= read -r p; do
    [[ -z "$p" ]] && continue
    if [[ "$p" != ./* || "$p" == *..* ]]; then bad "$name skills path '$p' must start with ./ and stay inside $root"
    elif [[ ! -d "$root/$p" ]]; then bad "$name skills path '$p' not found under $root"
    else ok "$name $p"; fi
  done < <(jq -r '.skills | if type=="array" then .[] else . end // empty' "$root/.codex-plugin/plugin.json")
  mcp=$(jq -r '.mcpServers | if type=="string" then . else empty end' "$root/.codex-plugin/plugin.json")
  if [[ -n "$mcp" ]]; then
    if [[ "$mcp" != ./* || "$mcp" == *..* ]]; then bad "$name mcpServers path '$mcp' must start with ./ and stay inside $root"
    elif [[ ! -f "$root/$mcp" ]]; then bad "$name mcpServers path '$mcp' not found under $root"
    elif ! jq -e '.mcpServers | type=="object"' "$root/$mcp" >/dev/null; then bad "$name mcpServers path '$mcp' must contain an mcpServers object"
    else ok "$name $mcp"; fi
  fi
done

echo "== connector URL parity"
stable_url=$(jq -r '.plugins[] | select(.name=="indecollective") | .mcpServers.indecollective.url // empty' "$CLAUDE_MKT")
preview_url=$(jq -r '.plugins[] | select(.name=="indecollective-dev") | .mcpServers.indecollective.url // empty' "$CLAUDE_MKT")
codex_url=$(jq -r '.mcpServers.indecollective.url // empty' base/.mcp.json)
if [[ -n "$stable_url" && "$stable_url" == "$preview_url" && "$stable_url" == "$codex_url" ]]; then ok "connector URLs match"
else bad "connector URLs differ or are missing: stable=$stable_url preview=$preview_url codex=$codex_url"; fi

echo "== codex install (isolated CODEX_HOME)"
CODEX_HOME=$(mktemp -d); export CODEX_HOME
trap 'rm -rf "$CODEX_HOME"' EXIT
if codex plugin marketplace add ./ >/dev/null 2>&1; then ok "marketplace add"
else bad "codex plugin marketplace add ./"; fi
for c in "${CHANNELS[@]}"; do
  name=${c%%:*} root=${c#*:}
  if out=$(codex plugin add "$name@$(jq -r .name "$CODEX_MKT")" 2>&1); then
    want=0
    while IFS= read -r p; do
      [[ -n "$p" && -d "$root/$p" ]] && want=$((want + $(find "$root/$p" -name SKILL.md | wc -l | tr -d " ")))
    done < <(jq -r '.skills | if type=="array" then .[] else . end // empty' "$root/.codex-plugin/plugin.json")
    got=$(find "$CODEX_HOME/plugins/cache" -path "*/$name/*" -name SKILL.md | wc -l | tr -d " ")
    if (( got == want && want > 0 )); then ok "$name installed, $got skill(s)"
    else bad "$name installed but cache has $got SKILL.md, expected $want"; fi
  else
    echo "$out"; bad "codex plugin add $name"
  fi
done

echo "== skill display metadata (agents/openai.yaml)"
# Codex reads interface.display_name / short_description for the skill's
# visible title and subtitle. Check every file that exists parses and has both.
while IFS= read -r f; do
  if err=$(ruby -ryaml -e '
      d = YAML.safe_load(File.read(ARGV[0]))
      i = d.is_a?(Hash) ? d["interface"] : nil
      abort "missing interface map" unless i.is_a?(Hash)
      %w[display_name short_description].each do |k|
        v = i[k]
        abort "interface.#{k} must be a non-empty string" unless v.is_a?(String) && !v.strip.empty?
      end' "$f" 2>&1); then ok "$f"
  else bad "$f: $err"; fi
done < <(find base experimental -path '*/skills/*/agents/openai.yaml' | sort)

echo
if (( fail )); then echo "VALIDATION FAILED"; else echo "VALIDATION PASSED"; fi
exit $fail
