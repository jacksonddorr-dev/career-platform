from datetime import date

import pytest

from app import blog
from app.main import app
from app.models import Profile, Status


def write_post(folder, slug, title, day, body, summary="A summary."):
    (folder / f"{slug}.md").write_text(
        f"---\ntitle: {title}\ndate: {day}\nsummary: {summary}\n---\n\n{body}\n", encoding="utf-8")


@pytest.fixture
def posts_dir(tmp_path, monkeypatch):
    monkeypatch.setattr(blog, "POSTS_DIR", tmp_path)
    return tmp_path


@pytest.fixture
def profile(db_session):
    db_session.add(Profile(full_name="Live Candidate", headline="Analytics engineer", status=Status.PUBLISHED))
    db_session.commit()


def test_load_posts_reads_front_matter_and_sorts_newest_first(posts_dir):
    write_post(posts_dir, "older", "Older post", "2026-11-01", "Old.")
    write_post(posts_dir, "newer", "Newer post", "2026-12-01", "## Heading\n\nNew **bold**.")

    posts = blog.load_posts()

    assert [p.slug for p in posts] == ["newer", "older"]
    assert posts[0].title == "Newer post"
    assert posts[0].date == date(2026, 12, 1)
    assert posts[0].summary == "A summary."
    assert "<h2>Heading</h2>" in posts[0].html
    assert "<strong>bold</strong>" in posts[0].html


def test_raw_html_in_a_post_is_escaped(posts_dir):
    write_post(posts_dir, "x", "X", "2026-12-01", "<script>alert(1)</script>")

    assert "<script>" not in blog.load_posts()[0].html


def test_post_without_front_matter_is_rejected(posts_dir):
    (posts_dir / "bad.md").write_text("# No front matter\n", encoding="utf-8")

    with pytest.raises(ValueError, match="bad.md"):
        blog.load_posts()


def test_blog_index_lists_posts(client, profile, posts_dir):
    write_post(posts_dir, "first-post", "First post", "2026-12-01", "Body.", summary="What it's about.")

    response = client.get("/blog")

    assert response.status_code == 200
    assert 'href="/blog/first-post"' in response.text
    assert "First post" in response.text
    assert "What it&#39;s about." in response.text


def test_blog_index_with_no_posts_says_so(client, profile, posts_dir):
    response = client.get("/blog")

    assert response.status_code == 200
    assert "No posts yet" in response.text


def test_post_page_renders_markdown(client, profile, posts_dir):
    write_post(posts_dir, "first-post", "First post", "2026-12-01", "Some *text*.")

    response = client.get("/blog/first-post")

    assert response.status_code == 200
    assert "<h1 class=\"page-title\">First post</h1>" in response.text
    assert "<em>text</em>" in response.text
    assert '<time datetime="2026-12-01">December 1, 2026</time>' in response.text


@pytest.mark.parametrize("slug", ["missing", "..%2Fsecrets", "first-post.md"])
def test_unknown_post_is_404(client, profile, posts_dir, slug):
    write_post(posts_dir, "first-post", "First post", "2026-12-01", "Body.")

    assert client.get(f"/blog/{slug}").status_code == 404


def test_nav_links_to_blog(client, profile, posts_dir):
    assert 'href="/blog"' in client.get("/").text
    assert 'href="/blog" aria-current="page"' in client.get("/blog").text


def test_committed_posts_load_and_their_images_are_served(client):
    posts = blog.load_posts()
    assert posts, "expected at least one post in content/blog"
    for post in posts:
        for src in post.image_paths:
            assert client.get(src).status_code == 200, src
