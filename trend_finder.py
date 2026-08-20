import feedparser
from datetime import datetime, timezone
from pathlib import Path
import json
import re

RSS_FEEDS = [
    "https://news.google.com/rss/search?q=scam+OR+fraud+OR+phishing&hl=en-US&gl=US&ceid=US:en",
    "https://news.google.com/rss/search?q=AI+scam+OR+AI+fraud&hl=en-US&gl=US&ceid=US:en",
    "https://news.google.com/rss/search?q=WhatsApp+scam+OR+job+scam&hl=en-US&gl=US&ceid=US:en",
    "https://news.google.com/rss/search?q=online+scam+OR+identity+theft&hl=en-US&gl=US&ceid=US:en",
]

KEYWORDS = [
    "scam",
    "fraud",
    "phishing",
    "fake",
    "cybercrime",
    "identity theft",
    "whatsapp scam",
    "ai scam",
    "job scam",
    "shopping scam",
    "investment scam",
    "romance scam",
    "crypto scam",
]

HIGH_VALUE_KEYWORDS = [
    "ai scam",
    "deepfake",
    "voice clone",
    "whatsapp",
    "job scam",
    "investment scam",
    "crypto scam",
    "identity theft",
    "bank scam",
    "credit card scam",
    "facebook scam",
    "instagram scam",
    "tiktok scam",
]


def clean_text(text):
    text = re.sub(r"<[^>]+>", " ", text or "")
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def score_story(title, summary):
    text = f"{title} {summary}".lower()
    score = 0

    for keyword in KEYWORDS:
        if keyword in text:
            score += 2

    for keyword in HIGH_VALUE_KEYWORDS:
        if keyword in text:
            score += 4

    # Stories mentioning large numbers are often more useful for content.
    if re.search(r"\$[\d,.]+|\b\d+(?:,\d{3})+\b", text):
        score += 2

    # Stories mentioning victims, arrests or warnings are useful angles.
    for keyword in ["victims", "arrested", "warning", "police", "warns"]:
        if keyword in text:
            score += 1

    return score


def find_trending_stories():
    stories = []
    seen_urls = set()
    seen_titles = set()

    for feed_url in RSS_FEEDS:
        try:
            feed = feedparser.parse(feed_url)

            for entry in feed.entries:
                title = clean_text(entry.get("title", ""))
                summary = clean_text(entry.get("summary", ""))
                url = entry.get("link", "").strip()

                if not title or not url:
                    continue

                title_key = title.lower()

                if url in seen_urls or title_key in seen_titles:
                    continue

                text = f"{title} {summary}".lower()

                if not any(keyword in text for keyword in KEYWORDS):
                    continue

                seen_urls.add(url)
                seen_titles.add(title_key)

                stories.append({
                    "title": title,
                    "url": url,
                    "summary": summary[:700],
                    "score": score_story(title, summary)
                })

        except Exception as error:
            print(f"Feed error: {error}")

    stories.sort(key=lambda story: story["score"], reverse=True)

    return stories[:30]


def save_results(stories):
    output_dir = Path("output")
    output_dir.mkdir(exist_ok=True)

    now = datetime.now(timezone.utc)
    timestamp = now.strftime("%Y-%m-%d %H:%M UTC")

    # JSON file
    json_file = output_dir / "scam_stories.json"

    with open(json_file, "w", encoding="utf-8") as file:
        json.dump(
            {
                "generated_at": timestamp,
                "story_count": len(stories),
                "stories": stories
            },
            file,
            indent=2,
            ensure_ascii=False
        )

    # Human-readable Markdown file
    markdown_file = output_dir / "scam_stories.md"

    with open(markdown_file, "w", encoding="utf-8") as file:
        file.write("# ScamRadar — Scam News Report\n\n")
        file.write(f"**Generated:** {timestamp}\n\n")
        file.write(f"**Stories found:** {len(stories)}\n\n")
        file.write("---\n\n")

        for number, story in enumerate(stories, 1):
            file.write(f"## {number}. {story['title']}\n\n")
            file.write(f"**Score:** {story['score']}\n\n")
            file.write(f"**URL:** {story['url']}\n\n")
            file.write(f"**Summary:** {story['summary']}\n\n")
            file.write("---\n\n")

    print(f"Saved {len(stories)} stories to {output_dir}/")


if __name__ == "__main__":
    print("=" * 60)
    print("SCAMRADAR NEWS AGENT")
    print("=" * 60)

    stories = find_trending_stories()

    print(f"\nFound {len(stories)} scam-related stories\n")

    for number, story in enumerate(stories, 1):
        print(f"{number}. {story['title']}")
        print(f"Score: {story['score']}")
        print(f"URL: {story['url']}")
        print(f"Summary: {story['summary'][:300]}")
        print("-" * 60)

    save_results(stories)
