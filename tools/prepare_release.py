"""Prepare the disposable Actions checkout for PyPI. Run only in the release job."""

import os
import re
from pathlib import Path

import tomllib


def prepare():
    project = tomllib.loads(Path("pyproject.toml").read_text(encoding="utf-8"))["project"]
    expected = "v" + project["version"]
    if os.environ["GITHUB_EVENT_NAME"] == "release" and os.environ.get("RELEASE_TAG") != expected:
        raise SystemExit(f"Release tag must match {expected}")

    # Keep the public guide on Read the Docs. Pin local files to the release commit.
    repository = project["urls"]["Repository"]
    revision = os.environ["GITHUB_SHA"]

    def github_link(match):
        path = match.group(1)
        if not Path(path).exists():
            raise SystemExit(f"Missing README link target: {path}")
        kind = "tree" if Path(path).is_dir() else "blob"
        return f"]({repository}/{kind}/{revision}/{path})"

    readme = Path("README.md")
    text = re.sub(
        r"\]\((examples/[^)]*|CITATION\.cff|LICENSE)\)",
        github_link,
        readme.read_text(encoding="utf-8"),
    )
    readme.write_text(text, encoding="utf-8")


if __name__ == "__main__":
    prepare()
