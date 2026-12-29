#!/usr/bin/env bash
# Prüft die Abhängigkeitsregeln der Fabrik selbst:
#   1. process/ und method/ nennen keine Implementierungstechnik.
#   2. Kein Plugin nennt ein konkretes Technik-Binding außer dem eigenen.
# Aufruf: scripts/check-layering.sh   (Exit 1 bei Verstößen)
set -euo pipefail
cd "$(dirname "$0")/.."

TECH='\b(java|spring|angular|react|typescript|node(\.js)?|nestjs|express|jpa|hibernate|maven|gradle|npm|npx|archunit|eslint|kotlin|vue|svelte|playwright|cucumber|flutter|dart|android|wear os|jetpack|compose|retrofit|robolectric)\b'
fail=0

echo "1) Technikbegriffe in process/ und method/"
if grep -rniE "$TECH" process method --include='*.md' --include='*.json' --include='*.yaml'; then
  echo "   -> Verstoß: Methodik und Prozess müssen technikfrei sein." ; fail=1
else
  echo "   ok"
fi

echo "2) Querverweise zwischen Technik-Bindings"
for dir in tech/*/; do
  own=$(basename "$dir")
  for other in tech/*/; do
    o=$(basename "$other")
    [[ "$o" == "$own" ]] && continue
    if grep -rnwi -- "$o" "$dir"; then
      echo "   -> Verstoß: Binding '$own' nennt Binding '$o'." ; fail=1
    fi
  done
done
[[ $fail -eq 0 ]] && echo "   ok"

exit $fail
