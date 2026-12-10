# Changelog

All notable changes to scroll-zoom-thing are documented here.

## [Unreleased]

### Added
- `overrides/main.html` and `overrides/partials/seo.html`: Open Graph and Twitter tags on every page, JSON-LD on the home page, and a 1200x630 social card (`extra.og_image`)
- `src/llms.txt` and `src/llms-full.txt`, served at the site root (they were 404 on the live site)
- `examples/scaffold-and-build.sh`: prompt-free scaffold of a new site plus a strict build
- `tests/test_new_site.py`: scaffolds every template and builds each with `mkdocs build --strict`
- `requirements-dev.txt` for the test dependencies

### Fixed
- The home page title no longer repeats the site name and contains no dash; the License page now matches the repository `LICENSE` file instead of claiming MIT
- README, `llms.txt` and `AGENTS.md` no longer say that scripts or a reduced-motion rule ship in `home.css`/`home.html` (they do not)
- `scripts/new-site.sh` no longer needs `rsync` for the `marketing-hero` and `product-docs` templates (it failed with `rsync: command not found` and left a half-built project that blocked the next attempt)
- `marketing-hero` and `product-docs` now apply the site name, description, URLs, hero copy and CTAs you enter, instead of silently keeping this repo's values, and no longer copy this repo's owner files (CITATION.cff, CODEOWNERS, FUNDING.yml)
- The `minimal` template home page now uses `home.html`, so its parallax hero renders

## [1.0.0] - 2026-04-21

### Added
- Pure-CSS 3D perspective parallax implementation extracted from mkdocs-material
- MkDocs Material site with documented layers (`home.html`, `home.css`)
- Claude agent skills: setup-parallax, generate-prompts, convert-images, tune-layers
- Claude slash commands in `.claude/commands/`
- Agent documentation in `agents/`
- Docs: how-it-works, your-own-layers, advanced-css, ai-image-generation

