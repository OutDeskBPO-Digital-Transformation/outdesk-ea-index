#!/usr/bin/env python3
"""Launch the OutdeskBPO EA MkDocs portal, auto-detecting cloned sibling repos."""

from pathlib import Path
import subprocess
import sys

INDEX_DIR = Path(__file__).resolve().parent
WORKSPACE_DIR = INDEX_DIR.parent

SIBLING_REPOS = [
    ("Strategy & Governance", "outdesk-ea-strategy-governance"),
    ("Engineering Docs", "outdesk-engineering-docs"),
    ("Integration Docs", "outdesk-integration-docs"),
    ("Public Partner APIs", "outdesk-public-docs"),
]


def build_portal_config() -> tuple[str, list[str], list[str]]:
    """Build a MkDocs config string including only locally available sibling repos."""
    base_config = (INDEX_DIR / "mkdocs.yml").read_text(encoding="utf-8")

    # Strip the trailing standalone nav block so we can replace it with detected repos.
    nav_marker = "\nnav:\n"
    if nav_marker in base_config:
        base_config = base_config.split(nav_marker, 1)[0]

    included = []
    skipped = []
    nav_lines = ["nav:", "  - Architecture Index: index.md"]

    for label, repo_dir in SIBLING_REPOS:
        repo_mkdocs = WORKSPACE_DIR / repo_dir / "mkdocs.yml"
        if repo_mkdocs.is_file():
            included.append(repo_dir)
            nav_lines.append(f"  - {label}: '!include ./{repo_dir}/mkdocs.yml'")
        else:
            skipped.append(repo_dir)

    portal_header = f"docs_dir: {INDEX_DIR.name}/docs\nplugins:\n  - search\n  - monorepo\n\n"
    config_text = base_config.rstrip() + "\n\n" + portal_header + "\n".join(nav_lines) + "\n"
    return config_text, included, skipped


def main() -> int:
    config_text, included, skipped = build_portal_config()

    print(f"Index project: {INDEX_DIR.name}")
    print(f"Included repos ({len(included)}): {', '.join(included) if included else 'none'}")
    if skipped:
        print(f"Skipped (not cloned locally): {', '.join(skipped)}")

    # mkdocs-monorepo-plugin resolves !include relative to the config file without '..'
    temp_config = WORKSPACE_DIR / ".mkdocs.portal.yml"
    temp_config.write_text(config_text, encoding="utf-8")

    cmd = [sys.executable, "-m", "mkdocs", "serve", "-f", str(temp_config), *sys.argv[1:]]
    try:
        return subprocess.call(cmd, cwd=str(WORKSPACE_DIR))
    except KeyboardInterrupt:
        return 0
    finally:
        temp_config.unlink(missing_ok=True)


if __name__ == "__main__":
    raise SystemExit(main())
