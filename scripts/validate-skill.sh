#!/usr/bin/env bash
# Validate the grade-spec skill: frontmatter present, manifests consistent,
# scoring script parses. Runs locally and in CI. Exit non-zero on any failure.
set -euo pipefail

root="$(cd "$(dirname "$0")/.." && pwd)"
cd "$root"

skill=".claude/skills/grade-spec"
skill_md="$skill/SKILL.md"
sqi_py="$skill/scripts/sqi.py"

fail=0
err() { echo "FAIL: $*" >&2; fail=1; }
ok()  { echo "ok:   $*"; }

# 1. Required files exist.
for f in "$skill_md" "$skill/references/spec-quality-index.md" "$sqi_py"; do
  [ -f "$f" ] && ok "exists $f" || err "missing $f"
done

# 2. SKILL.md has YAML frontmatter with name + description.
if [ -f "$skill_md" ]; then
  if [ "$(head -1 "$skill_md")" = "---" ]; then
    front="$(awk 'NR>1{if($0=="---")exit; print}' "$skill_md")"
    echo "$front" | grep -qE '^name:[[:space:]]*\S'        && ok "SKILL.md has name"        || err "SKILL.md frontmatter missing name"
    echo "$front" | grep -qE '^description:[[:space:]]*\S' && ok "SKILL.md has description" || err "SKILL.md frontmatter missing description"
  else
    err "SKILL.md missing YAML frontmatter (must start with '---')"
  fi
fi

# 3. plugin.json points skills at the skill dir and is valid JSON.
if command -v python3 >/dev/null 2>&1; then
  python3 - <<'PY' || fail=1
import json, sys
p = json.load(open(".claude-plugin/plugin.json"))
if p.get("skills") != ".claude/skills/grade-spec":
    print(f"FAIL: plugin.json skills != .claude/skills/grade-spec (got {p.get('skills')!r})", file=sys.stderr)
    sys.exit(1)
json.load(open(".claude-plugin/marketplace.json"))
print("ok:   plugin.json + marketplace.json valid, skills path correct")
PY
else
  err "python3 not found (needed to validate manifests and sqi.py)"
fi

# 4. sqi.py parses.
if command -v python3 >/dev/null 2>&1 && [ -f "$sqi_py" ]; then
  python3 -m py_compile "$sqi_py" && ok "sqi.py compiles" || err "sqi.py syntax error"
fi

if [ "$fail" -ne 0 ]; then
  echo "validation FAILED" >&2
  exit 1
fi
echo "validation passed"
