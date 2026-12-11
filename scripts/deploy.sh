#!/usr/bin/env bash
# deploy.sh — 部署儀表板
#   有 Cloudflare token → Cloudflare Pages
#   冇 → git push（GitHub Pages）
set -uo pipefail
cd "$(dirname "$0")/.." || exit 2

python scripts/build_dashboard.py || { echo "dashboard build FAILED"; exit 3; }

if [ -n "${CLOUDFLARE_API_TOKEN:-}" ] && [ -n "${CLOUDFLARE_ACCOUNT_ID:-}" ]; then
  echo "→ Cloudflare Pages"
  npx --yes wrangler@latest pages deploy dashboard \
      --project-name="${CF_PROJECT:-ai-collab-hub}" \
      --branch=main --commit-dirty=true
elif [ -f "$HOME/.wrangler/config/default.toml" ]; then
  echo "→ Cloudflare Pages（wrangler 已登入）"
  npx --yes wrangler@latest pages deploy dashboard --project-name="${CF_PROJECT:-ai-collab-hub}" --commit-dirty=true
else
  echo "→ 無 Cloudflare 憑證，改用 GitHub Pages"
  echo "  要切 Cloudflare：export CLOUDFLARE_API_TOKEN=... CLOUDFLARE_ACCOUNT_ID=..."
  git add -A
  git -c user.name=ai-collab-bot -c user.email=bot@local commit -m "dashboard: rebuild $(date +%F_%H%M)" || echo "(nothing to commit)"
  git push
  echo "  GitHub Pages: https://jeffreykan97work-cmd.github.io/ai-collab-hub/dashboard/"
fi
