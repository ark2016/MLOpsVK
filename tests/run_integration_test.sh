#!/usr/bin/env bash
set -euo pipefail

URLS=(
  "https://www.bosco.ru/catalog/men/odezhda/palto-i-kurtki/palto/"
  "https://www.yar.bestmebelshop.ru/catalog/shkafy-radiusnye/shkaf-radiusnyy-sonet-2-bms/"
  "https://mnogosna.ru/tipy-matrasov/proizvoditeli/luntek/micro-lk/matras-luntek-medium-hard-micro/"
)

json() { jq -r "$1" 2>/dev/null || echo ""; }

for u in "${URLS[@]}"; do
  echo
  echo "=== URL: $u ==="

  # ---------- 1. Parser ----------------------------------------------------
  BODY=$(curl -s -X POST http://localhost:7000/parse \
             -H "Content-Type: application/json" \
             -d "{\"url\":\"$u\"}")
  TEXT_MD=$(printf '%s' "$BODY" | json '.text_md')
  if [[ -z $TEXT_MD ]]; then
    echo "Parser returned empty text"
    continue
  fi

  echo "Markdown snippet:"
  echo "${TEXT_MD:0:200} …"
  echo

  # ---------- 2. Gateway / LLM --------------------------------------------
  PROMPT=${TEXT_MD:0:1000}
  PROMPT_JSON=$(printf '%s' "$PROMPT" | jq -Rs .)
  LLM_BODY=$(curl -s -X POST http://localhost:7100/chat \
               -H "Content-Type: application/json" \
               -d "{\"messages\":[{\"role\":\"user\",\"content\":${PROMPT_JSON}}]}")
  MSG=$(printf '%s' "$LLM_BODY" | json '.choices[0].message.content')
  echo "LLM response:"
  echo "$MSG"
  echo

  # ---------- 3. Classifier -----------------------------------------------
  SNIPPET_JSON=$(printf '%s' "${TEXT_MD:0:1000}" | jq -Rs .)
  CLF_BODY=$(curl -s -X POST http://localhost:7200/predict \
                -H "Content-Type: application/json" \
                -d "{\"text\":${SNIPPET_JSON},\"top_k\":1}")
  CATEGORY=$(printf '%s' "$CLF_BODY" | json '.prediction // .predictions[0]')
  echo "Category:"
  echo "$CATEGORY"
done

