"""End-to-end tests for scripts/new-site.sh.

Each test copies this repository into a temp directory, runs the real
scaffolder for one template, then builds the generated project with
`mkdocs build --strict`. The scaffolder is run with a PATH that has no
`rsync`, because that tool is not installed on many minimal machines and
the script must work without it.
"""

import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
TEMPLATES = ["minimal", "marketing-hero", "product-docs"]
COPY_IGNORE = shutil.ignore_patterns(".git", ".venv", "venv", "_site", "site", "__pycache__")


def path_without(tool: str, tmp: Path) -> str:
    """Return a PATH whose directories expose every executable except `tool`."""
    shim = tmp / f"bin-without-{tool}"
    shim.mkdir()
    seen = set()
    for directory in os.environ["PATH"].split(os.pathsep):
        if not directory or not os.path.isdir(directory):
            continue
        for entry in os.scandir(directory):
            if entry.name == tool or entry.name in seen:
                continue
            if entry.is_file() and os.access(entry.path, os.X_OK):
                (shim / entry.name).symlink_to(entry.path)
                seen.add(entry.name)
    return str(shim)


@pytest.fixture()
def workspace(tmp_path: Path) -> Path:
    shutil.copytree(REPO_ROOT, tmp_path / "scroll-zoom-thing", ignore=COPY_IGNORE)
    return tmp_path


@pytest.mark.parametrize("template", TEMPLATES)
def test_scaffold_builds_strictly(workspace: Path, template: str) -> None:
    project = f"demo-{template}"
    env = {
        **os.environ,
        "PATH": path_without("rsync", workspace),
        "GIT_AUTHOR_NAME": "Test",
        "GIT_AUTHOR_EMAIL": "test@example.invalid",
        "GIT_COMMITTER_NAME": "Test",
        "GIT_COMMITTER_EMAIL": "test@example.invalid",
        "SITE_NAME": "Demo Site",
        "SITE_DESCRIPTION": "A demo parallax site",
        "SITE_URL": "https://demo.example.invalid",
        "REPO_URL": "https://github.com/example/demo",
        "REPO_NAME": "example/demo",
        "HERO_HEADLINE": "Hello depth",
        "HERO_SUBHEAD": "Four layers, no JavaScript.",
        "PRIMARY_CTA_LABEL": "Start",
        "PRIMARY_CTA_HREF": "getting-started/",
        "SECONDARY_CTA_LABEL": "About",
        "SECONDARY_CTA_HREF": "about/",
        "PRIMARY_COLOR": "#0e7c66",
        "ACCENT_COLOR": "#14a484",
    }
    script = workspace / "scroll-zoom-thing" / "scripts" / "new-site.sh"
    scaffold = subprocess.run(
        ["bash", str(script), project, template],
        env=env, capture_output=True, text=True, cwd=workspace,
    )
    assert scaffold.returncode == 0, scaffold.stdout + scaffold.stderr

    dest = workspace / project
    assert (dest / "mkdocs.yml").is_file()
    assert (dest / ".git").is_dir()
    placeholder = re.compile(r"\{\{[A-Z][A-Z0-9_]*\}\}")
    leftovers = [
        str(p.relative_to(dest))
        for p in dest.rglob("*")
        if p.is_file()
        and p.suffix in {".md", ".yml", ".html", ".css", ".toml", ".txt"}
        and "_site" not in p.parts
        and placeholder.search(p.read_text(encoding="utf-8", errors="ignore"))
    ]
    assert leftovers == [], f"unsubstituted placeholders in {leftovers}"

    mkdocs_yml = (dest / "mkdocs.yml").read_text(encoding="utf-8")
    assert "site_name: Demo Site" in mkdocs_yml
    home = (dest / "overrides" / "home.html").read_text(encoding="utf-8")
    assert "Hello depth" in home
    if template == "product-docs":
        assert "mdx-pillars" not in home
        assert "mdx-intro" not in home

    build = subprocess.run(
        [sys.executable, "-m", "mkdocs", "build", "--strict"],
        capture_output=True, text=True, cwd=dest,
    )
    assert build.returncode == 0, build.stdout + build.stderr
    index = (dest / "_site" / "index.html").read_text(encoding="utf-8")
    assert "<h1>Hello depth</h1>" in index
    assert "Four layers, no JavaScript." in index
    assert 'href="getting-started/" class="md-button md-button--primary">Start</a>' in index
    assert 'href="about/" class="md-button">About</a>' in index
    assert "https://demo.example.invalid/" in index
    assert not (dest / "CITATION.cff").exists() or template == "minimal"
    if template != "minimal":
        assert '<meta property="og:site_name" content="Demo Site">' in index
        assert "application/ld+json" in index
        assert "social-card" not in mkdocs_yml and "social-card" not in index
        assert not (dest / "src" / "llms.txt").exists()
        assert not (dest / "src" / "llms-full.txt").exists()
        assert not (dest / "src" / "assets" / "social-card.png").exists()


def test_example_script_scaffolds_and_builds(workspace: Path) -> None:
    env = {
        **os.environ,
        "PATH": path_without("rsync", workspace),
        "GIT_AUTHOR_NAME": "Test",
        "GIT_AUTHOR_EMAIL": "test@example.invalid",
        "GIT_COMMITTER_NAME": "Test",
        "GIT_COMMITTER_EMAIL": "test@example.invalid",
    }
    script = workspace / "scroll-zoom-thing" / "examples" / "scaffold-and-build.sh"
    run = subprocess.run(
        ["bash", str(script), "example-site", "minimal"],
        env={**env, "PATH": f"{Path(sys.executable).parent}{os.pathsep}{env['PATH']}"},
        capture_output=True, text=True, cwd=workspace,
    )
    assert run.returncode == 0, run.stdout + run.stderr
    built = (workspace / "example-site" / "_site" / "index.html").read_text(encoding="utf-8")
    assert "Depth without JavaScript" in built
