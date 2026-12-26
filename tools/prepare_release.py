"""Prepare the disposable Actions checkout for PyPI. Run only in the release job."""

import json
import os
import re
from pathlib import Path
from urllib.parse import urlsplit

import tomllib


def prepare():
    pyproject = Path("pyproject.toml")
    metadata = pyproject.read_text(encoding="utf-8")
    project = tomllib.loads(metadata)["project"]
    expected = "v" + project["version"]
    if os.environ["GITHUB_EVENT_NAME"] == "release" and os.environ.get("RELEASE_TAG") != expected:
        raise SystemExit(f"Release tag must match {expected}")
    if "urls" in project:
        raise SystemExit("Project URLs are generated in the release checkout")

    repository = "https://github.com/" + os.environ["GITHUB_REPOSITORY"]
    revision = os.environ["GITHUB_SHA"]
    docs_url = os.environ.get("DOCS_URL", "").strip()
    if docs_url:
        url = urlsplit(docs_url)
        if url.scheme != "https" or not url.hostname or url.query or url.fragment:
            raise SystemExit("DOCS_URL must be an HTTPS directory URL or left empty")
        if url.path.endswith(".html"):
            raise SystemExit("Remove the page filename from DOCS_URL")

    def github_link(match):
        path = match.group(1)
        if not Path(path).exists():
            raise SystemExit(f"Missing README link target: {path}")
        if docs_url and path in ("docs/index.md", "docs/zh/index.md"):
            page = "zh.html" if path == "docs/zh/index.md" else ""
            return f"]({docs_url.rstrip('/')}/{page})"
        kind = "tree" if Path(path).is_dir() else "blob"
        return f"]({repository}/{kind}/{revision}/{path})"

    readme = Path("README.md")
    text = re.sub(
        r"\]\(((?:docs|examples)/[^)]*|CITATION\.cff|LICENSE)\)",
        github_link,
        readme.read_text(encoding="utf-8"),
    )
    readme.write_text(text, encoding="utf-8")
    urls = {
        "Repository": repository,
        "Issues": repository + "/issues",
        "Documentation": docs_url or f"{repository}/blob/{revision}/docs/index.md",
    }
    links = "\n".join(f"{name} = {json.dumps(url)}" for name, url in urls.items())
    pyproject.write_text(metadata + "\n[project.urls]\n" + links + "\n", encoding="utf-8")


if __name__ == "__main__":
    prepare()
