"""Blog posts stored as Markdown files in content/blog/.

Each file starts with a front-matter block:

    ---
    title: The post's title
    date: 2026-12-10
    summary: One or two sentences for the index page and search results.
    ---

The file name without ".md" is the post's URL slug. Raw HTML in a post is
escaped, not rendered.
"""
import re
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

from markdown_it import MarkdownIt

POSTS_DIR = Path(__file__).resolve().parent.parent / "content" / "blog"
REQUIRED = ("title", "date", "summary")
FRONT_MATTER = re.compile(r"\A---\n(.*?)\n---\n", re.DOTALL)

_markdown = MarkdownIt("commonmark", {"html": False}).enable("table")


@dataclass(frozen=True)
class Post:
    slug: str
    title: str
    date: date
    summary: str
    html: str
    image_paths: list[str] = field(default_factory=list)


def _parse(path: Path) -> Post:
    text = path.read_text(encoding="utf-8")
    match = FRONT_MATTER.match(text)
    if not match:
        raise ValueError(f"{path.name}: missing front matter (--- title/date/summary ---)")
    meta = {}
    for line in match.group(1).splitlines():
        key, sep, value = line.partition(":")
        if sep:
            meta[key.strip()] = value.strip()
    missing = [key for key in REQUIRED if not meta.get(key)]
    if missing:
        raise ValueError(f"{path.name}: front matter is missing {', '.join(missing)}")
    tokens = _markdown.parse(text[match.end():])
    images = [child.attrs["src"] for token in tokens if token.children
              for child in token.children if child.type == "image"]
    return Post(slug=path.stem, title=meta["title"], date=date.fromisoformat(meta["date"]),
                summary=meta["summary"], html=_markdown.renderer.render(tokens, _markdown.options, {}),
                image_paths=[str(src) for src in images])


def load_posts() -> list[Post]:
    """All posts, newest first. Reads the files on each call; there are only a few."""
    if not POSTS_DIR.is_dir():
        return []
    return sorted((_parse(path) for path in POSTS_DIR.glob("*.md")), key=lambda post: post.date, reverse=True)


def find_post(slug: str) -> Post | None:
    return next((post for post in load_posts() if post.slug == slug), None)
