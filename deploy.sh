#!/usr/bin/env bash
#
# deploy.sh - Self-hosted Netlify-style deploy pipeline.
# Static hosting + preview/production deploys + plugin hooks.
# Free, local, runs on your own box. No billing.
#
# Layout expected:
#   <site-root>/
#     src/              your actual site (html/css/js or a build output)
#     plugins/          optional plugin hooks (pre_build.py, post_deploy.py)
#     deploy.sh         (this file)
#
# Serves out of:
#   /var/www/sites/<site-name>/production/     <- live site
#   /var/www/sites/<site-name>/previews/<branch>/  <- preview builds
#
# Usage:
#   ./deploy.sh preview <site-name>      # deploy current branch as a preview
#   ./deploy.sh production <site-name>   # promote current branch to production
#   ./deploy.sh list <site-name>         # list active previews

set -euo pipefail

CMD="${1:-}"
SITE="${2:-}"
BASE_DIR="/var/www/sites"
SRC_DIR="./src"
PLUGIN_DIR="./plugins"

if [[ -z "$CMD" || -z "$SITE" ]]; then
  echo "Usage: ./deploy.sh [preview|production|list] <site-name>"
  echo ""
  echo "Examples:"
  echo "  ./deploy.sh preview mysite      # Deploy current branch as preview"
  echo "  ./deploy.sh production mysite   # Deploy current branch to production"
  echo "  ./deploy.sh list mysite         # List active previews"
  exit 1
fi

run_hooks() {
  local stage="$1"
  if [[ -d "$PLUGIN_DIR" ]]; then
    for plugin in "$PLUGIN_DIR"/*/; do
      hook="${plugin}${stage}.py"
      if [[ -f "$hook" ]]; then
        echo "  -> plugin hook: $hook"
        python3 "$hook" "$SITE" "$TARGET" || true
      fi
    done
  fi
}

check_dependencies() {
  if ! command -v rsync &> /dev/null; then
    echo "Error: rsync is required but not installed."
    echo "Install: sudo apt install rsync"
    exit 1
  fi
  
  if ! command -v python3 &> /dev/null; then
    echo "Error: python3 is required but not installed."
    exit 1
  fi
}

case "$CMD" in
  preview)
    BRANCH=$(git rev-parse --abbrev-ref HEAD 2>/dev/null || echo "unknown")
    SAFE_BRANCH=$(echo "$BRANCH" | tr '/' '-')
    TARGET="$BASE_DIR/$SITE/previews/$SAFE_BRANCH"

    echo "[deploy] preview: $SITE @ $BRANCH"
    check_dependencies
    run_hooks "pre_build"

    mkdir -p "$TARGET"
    if [[ -d "$SRC_DIR" ]]; then
      rsync -a --delete "$SRC_DIR"/ "$TARGET"/
      echo "[deploy] synced $SRC_DIR/ -> $TARGET/"
    else
      echo "Error: $SRC_DIR directory not found"
      exit 1
    fi

    run_hooks "post_deploy"

    echo "[deploy] done -> $TARGET"
    echo "[deploy] preview URL: http://localhost/preview/$SITE/$SAFE_BRANCH/"
    ;;

  production)
    TARGET="$BASE_DIR/$SITE/production"

    echo "[deploy] production: $SITE"
    check_dependencies
    run_hooks "pre_build"

    mkdir -p "$TARGET"
    if [[ -d "$SRC_DIR" ]]; then
      rsync -a --delete "$SRC_DIR"/ "$TARGET"/
      echo "[deploy] synced $SRC_DIR/ -> $TARGET/"
    else
      echo "Error: $SRC_DIR directory not found"
      exit 1
    fi

    run_hooks "post_deploy"

    echo "[deploy] done -> $TARGET"
    echo "[deploy] live at configured production domain"
    ;;

  list)
    TARGET="$BASE_DIR/$SITE/previews"
    if [[ -d "$TARGET" ]]; then
      echo "Active previews for $SITE:"
      ls -1 "$TARGET" | while read -r preview; do
        echo "  - $preview"
      done
    else
      echo "No previews yet for $SITE"
    fi
    ;;

  *)
    echo "Unknown command: $CMD"
    echo "Usage: ./deploy.sh [preview|production|list] <site-name>"
    exit 1
    ;;
esac
