import feedparser
from datetime import datetime

RSS_FEEDS = [
    "https://news.google.com/rss/search?q=scam+OR+fraud+OR+phishing&hl=en-US&gl=US&ceid=US:en",
    "https://news.google.com/rss/search?q=WhatsApp+scam+OR+online+scam&hl=en-US&gl=US&ceid=US:en",
    "https://news.google.com/rss/search?q=AI+scam+OR+job+scam+OR+shopping+scam&hl=en-US&gl=US&ceid=US:en",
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
]

def find_trending_stories():
    stories = []
    seen = set()

    for feed_url in RSS_FEEDS:
        try:
            feed = feedparser.parse(feed_url)

            for entry in feed.entries:
                title = entry.get("title", "").strip()
                summary = entry.get("summary", "").strip()
                url = entry.get("link", "").strip()

                text = f"{title} {summary}".lower()

                if not title or not url:
                    continue

                if not any(keyword in text for keyword in KEYWORDS):
                    continue

                if title.lower() in seen:
                    continue

                seen.add(title.lower())

                stories.append({
                    "title": title,
                    "url": url,
                    "summary": summary
                })

                if len(stories) >= 20:
                    return stories

        except Exception as error:
            print(f"Feed error: {error}")

    return stories


if __name__ == "__main__":
    print("=" * 60)
    print("SCAMRADAR NEWS AGENT")
    print("Run time:", datetime.utcnow().isoformat())
    print("=" * 60)

    stories = find_trending_stories()

    print(f"\nFound {len(stories)} scam-related stories.\n")

    for number, story in enumerate(stories, 1):
        print(f"{number}. {story['title']}")
        print(f"URL: {story['url']}")
        print(f"Summary: {story['summary'][:500]}")
        print("-" * 60)
