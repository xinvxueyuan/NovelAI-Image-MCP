"""Guards for repository-level configuration that CI depends on."""

from __future__ import annotations

from pathlib import Path
import re

REPO_ROOT = Path(__file__).resolve().parents[3]


def test_dependabot_updates_uv_lock_with_the_uv_ecosystem() -> None:
    """Python dependency PRs must refresh uv.lock, not just pyproject.toml.

    The `pip` ecosystem rewrites requirements but leaves uv.lock stale, so
    every Python bump failed `uv lock --check` in CI (see PR #65). The `uv`
    ecosystem updates both files in the same PR.
    """
    dependabot = REPO_ROOT / ".github" / "dependabot.yml"
    ecosystems = re.findall(
        r"^\s*-\s*package-ecosystem:\s*(\S+)\s*$",
        dependabot.read_text(encoding="utf-8"),
        re.MULTILINE,
    )

    assert (REPO_ROOT / "uv.lock").is_file()
    assert "uv" in ecosystems
    assert "pip" not in ecosystems
