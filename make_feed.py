#!/usr/bin/env python3
"""Build an RSS 2.0 feed for The Drinks Business from its public WordPress post list.

Standard library only. Writes docs/feed.xml.
"""
import html
import json
import re
import sys
import subprocess
from datetime import datetime, timezone
from email.utils import format_datetime
from pathlib import Path
from xml.sax.saxutils import escape

SITE = "https://www.thedrinksbusiness.com"
API = f"{SITE}/wp-json/wp/v2/posts?per_page=50&_embed=author,wp:term"
OUT = Path(__file__).parent / "docs" / "feed.xml"
UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/130.0 Safari/537.36")


def clean(text: str) -> str:
    """Strip HTML tags and decode entities (e.g. &#8217; -> ')."""
    text = re.sub(r"<[^>]+>", "", text or "")
    return html.unescape(text).strip()


def fetch_posts():
    # curl is used because the site's Cloudflare protection rejects Python's urllib.
    out = subprocess.run(
        ["curl", "-sS", "--fail", "--max-time", "60", "-A", UA,
         "-H", "Accept: application/json", API],
        check=True, capture_output=True, text=True,
    )
    return json.loads(out.stdout)


def rfc822(gmt: str) -> str:
    dt = datetime.fromisoformat(gmt).replace(tzinfo=timezone.utc)
    return format_datetime(dt, usegmt=True)


def build(posts) -> str:
    items = []
    for p in posts:
        emb = p.get("_embedded", {})
        authors = [a.get("name", "") for a in emb.get("author", []) if a.get("name")]
        # wp:term = [categories, tags]; keep categories only (tags are noisy)
        terms = emb.get("wp:term", [])
        cats = [t["name"] for t in (terms[0] if terms else []) if t.get("name")]
        cats = [c for c in cats if c.lower() != "front page draw-in"]
        parts = [
            f"<title>{escape(clean(p['title']['rendered']))}</title>",
            f"<link>{escape(p['link'])}</link>",
            f'<guid isPermaLink="false">tdb-{p["id"]}</guid>',
            f"<pubDate>{rfc822(p['date_gmt'])}</pubDate>",
            f"<description>{escape(clean(p['excerpt']['rendered']))}</description>",
        ]
        if authors:
            parts.append(f"<dc:creator>{escape(', '.join(authors))}</dc:creator>")
        parts += [f"<category>{escape(c)}</category>" for c in cats]
        items.append("    <item>\n      " + "\n      ".join(parts) + "\n    </item>")

    now = format_datetime(datetime.now(timezone.utc), usegmt=True)
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<rss version="2.0" xmlns:dc="http://purl.org/dc/elements/1.1/">\n'
        "  <channel>\n"
        "    <title>The Drinks Business</title>\n"
        f"    <link>{SITE}/</link>\n"
        "    <description>Latest articles from thedrinksbusiness.com (unofficial feed)</description>\n"
        "    <language>en-gb</language>\n"
        f"    <lastBuildDate>{now}</lastBuildDate>\n"
        "    <ttl>720</ttl>\n"
        + "\n".join(items) + "\n"
        "  </channel>\n"
        "</rss>\n"
    )


def main():
    try:
        posts = fetch_posts()
    except Exception as e:
        print(f"Fetch failed, keeping previous feed: {e}", file=sys.stderr)
        sys.exit(1)
    if not posts:
        print("No posts returned, keeping previous feed.", file=sys.stderr)
        sys.exit(1)
    xml = build(posts)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    # Only rewrite when the items change (ignore lastBuildDate), so Git stays quiet.
    strip = lambda s: re.sub(r"<lastBuildDate>.*?</lastBuildDate>", "", s)
    if OUT.exists() and strip(OUT.read_text(encoding="utf-8")) == strip(xml):
        print("No new articles.")
        return
    OUT.write_text(xml, encoding="utf-8")
    print(f"Wrote {len(posts)} items to {OUT}")


if __name__ == "__main__":
    main()
