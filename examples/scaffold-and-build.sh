#!/usr/bin/env bash
#
# examples/scaffold-and-build.sh - create a parallax docs site and build it
# without answering any prompts, then check that the hero rendered.
#
# Usage (from the repo root, with `pip install -r requirements.txt` done):
#   ./examples/scaffold-and-build.sh [project-name] [template]
#
# The project is created next to this repository at ../<project-name>/.
# template is minimal (default), marketing-hero or product-docs.

set -euo pipefail

PROJECT_NAME="${1:-parallax-demo}"
TEMPLATE="${2:-minimal}"
REPO_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
DEST="$(cd "$REPO_ROOT/.." && pwd)/$PROJECT_NAME"

# Every answer the scaffolder would prompt for, supplied up front.
export SITE_NAME="Parallax Demo"
export SITE_DESCRIPTION="A layered CSS parallax hero with no JavaScript."
export SITE_URL="https://parallax-demo.example.com"
export REPO_URL="https://github.com/your-name/parallax-demo"
export REPO_NAME="your-name/parallax-demo"
export HERO_HEADLINE="Depth without JavaScript"
export HERO_SUBHEAD="Four layers, one perspective container, zero scroll listeners."
export PRIMARY_CTA_LABEL="Get started"
export PRIMARY_CTA_HREF="getting-started/"
export SECONDARY_CTA_LABEL="About"
export SECONDARY_CTA_HREF="about/"
export PRIMARY_COLOR="#0e7c66"
export ACCENT_COLOR="#14a484"

"$REPO_ROOT/scripts/new-site.sh" "$PROJECT_NAME" "$TEMPLATE"

cd "$DEST"
python -m mkdocs build --strict

if ! grep -q "Depth without JavaScript" _site/index.html; then
  echo "error: the hero headline is missing from _site/index.html" >&2
  exit 1
fi

echo
echo "Built $DEST/_site. Preview it with:"
echo "  cd $DEST && python -m mkdocs serve"
