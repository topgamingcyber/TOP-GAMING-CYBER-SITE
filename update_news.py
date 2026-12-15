import html
import re
import xml.etree.ElementTree as ET
from urllib.request import Request, urlopen
from urllib.parse import urlparse
from email.utils import parsedate_to_datetime
from datetime import datetime, timezone

FEEDS = {
    "gaming": [
        ("IGN", "https://www.ign.com/rss/v2/articles/feed"),
        ("PC Gamer", "https://www.pcgamer.com/rss/"),
        ("GameSpot", "https://www.gamespot.com/feeds/news/"),
    ],
    "cyber": [
        ("BleepingComputer", "https://www.bleepingcomputer.com/feed/"),
        ("SecurityWeek", "https://www.securityweek.com/feed/"),
        ("CISA", "https://www.cisa.gov/cybersecurity-advisories/all.xml"),
    ],
}

def tag_name(element):
    return element.tag.rsplit("}", 1)[-1].lower()

def child_text(element, names):
    for child in element:
        if tag_name(child) in names:
            return "".join(child.itertext()).strip()
    return ""

def get_link(entry):
    for child in entry:
        if tag_name(child) == "link":
            href = child.attrib.get("href")
            value = href or (child.text or "").strip()
            if value.startswith(("https://", "http://")):
                return value
    return ""

def get_date(entry):
    value = child_text(entry, {"pubdate", "published", "updated", "date"})
    if not value:
        return None
    try:
        return parsedate_to_datetime(value).astimezone(timezone.utc)
    except Exception:
        try:
            return datetime.fromisoformat(value.replace("Z", "+00:00")).astimezone(timezone.utc)
        except Exception:
            return None

def fetch_feed(source, url):
    request = Request(url, headers={"User-Agent": "TOP-Gaming-Cyber-NewsBot/1.0"})
    with urlopen(request, timeout=25) as response:
        root = ET.fromstring(response.read())

    results = []
    for entry in root.iter():
        if tag_name(entry) not in {"item", "entry"}:
            continue
        title = child_text(entry, {"title"})
        link = get_link(entry)
        if not title or not link:
            continue
        if urlparse(link).scheme not in {"http", "https"}:
            continue
        results.append({
            "title": re.sub(r"\s+", " ", title),
            "link": link,
            "source": source,
            "date": get_date(entry),
        })
    return results

def build_page(category, feeds):
    articles = []
    for source, url in feeds:
        try:
            found = fetch_feed(source, url)
            articles.extend(found)
            print(f"{category}: {source}: {len(found)} articles")
        except Exception as error:
            print(f"{category}: {source} unavailable: {error}")

    unique = {}
    for article in articles:
        unique.setdefault(article["link"], article)

    articles = list(unique.values())
    articles.sort(key=lambda item: item["date"] or datetime.min.replace(tzinfo=timezone.utc), reverse=True)
    articles = articles[:12]

    if not articles:
        raise RuntimeError(f"No articles received for {category}")

    output = ['<section class="auto-news"><h2>Latest Updates</h2>']
    for article in articles:
        title = html.escape(article["title"])
        link = html.escape(article["link"], quote=True)
        source = html.escape(article["source"])
        date = article["date"].strftime("%d %b %Y") if article["date"] else "Date unavailable"
        output.append(
            f'<article class="card"><h2><a href="{link}" target="_blank" rel="noopener noreferrer">{title}</a></h2>'
            f'<p>{source} · {date}</p></article>'
        )
    output.append("</section>")
    return "\n".join(output)

for category, feeds in FEEDS.items():
    path = f"news/{category}/index.html"
    with open(path, encoding="utf-8") as file:
        page = file.read()

    start = "<!-- AUTO_NEWS_START -->"
    end = "<!-- AUTO_NEWS_END -->"
    if start not in page or end not in page:
        raise RuntimeError(f"News markers missing in {path}")

    generated = build_page(category, feeds)
    before, remainder = page.split(start, 1)
    _, after = remainder.split(end, 1)

    with open(path, "w", encoding="utf-8") as file:
        file.write(before + start + "\n" + generated + "\n" + end + after)

    print(f"Updated {path}")

print("TOP News update completed.")


# Update the homepage preview using the latest generated news cards.
import re

home_path = "index.html"
with open(home_path, encoding="utf-8") as file:
    homepage = file.read()

start_marker = "<!-- HOME_NEWS_START -->"
end_marker = "<!-- HOME_NEWS_END -->"

if start_marker not in homepage or end_marker not in homepage:
    raise RuntimeError("Homepage news markers missing")

preview = ['<section class="home-news" id="latest-news">',
           '<div class="home-section-heading">',
           '<p class="eyebrow">STAY UPDATED</p>',
           '<h2>Latest News</h2>',
           '<p>Fresh gaming and cybersecurity headlines.</p>',
           '</div>', '<div class="home-news-grid">']

for category, label in (("gaming", "Gaming News"), ("cyber", "Cyber News")):
    with open(f"news/{category}/index.html", encoding="utf-8") as file:
        news_page = file.read()

    match = re.search(
        r"<!-- AUTO_NEWS_START -->(.*?)<!-- AUTO_NEWS_END -->",
        news_page, re.S
    )
    if not match:
        raise RuntimeError(f"News markers missing for {category}")

    cards = re.findall(
        r'<article class="card">.*?</article>',
        match.group(1), re.S
    )

    preview.append(f'<div class="home-news-category"><h3>{label}</h3>')
    for card in cards[:3]:
        preview.append(card)
    preview.append(f'<a class="text-link" href="news/{category}/">View all {label} →</a></div>')

preview.extend(['</div>', '</section>'])
generated_preview = "\n".join(preview)

before, remainder = homepage.split(start_marker, 1)
_, after = remainder.split(end_marker, 1)

with open(home_path, "w", encoding="utf-8") as file:
    file.write(before + start_marker + "\n" + generated_preview + "\n" + end_marker + after)

print("Homepage Latest News preview updated.")
