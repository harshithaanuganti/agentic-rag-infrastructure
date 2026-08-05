import requests
import time
import re
import html

HN_BASE = "https://hacker-news.firebaseio.com/v0"

def get_top_story_ids(limit=200):
    resp = requests.get(f"{HN_BASE}/topstories.json")
    resp.raise_for_status()
    return resp.json()[:limit]

def get_item(item_id):
    resp = requests.get(f"{HN_BASE}/item/{item_id}.json")
    resp.raise_for_status()
    return resp.json()

def clean_html(raw_text):
    if not raw_text:
        return ""
    text = html.unescape(raw_text)
    text = re.sub(r"<[^>]+>", " ", text)
    return re.sub(r"\s+", " ", text).strip()

def fetch_comments(kids, max_comments=10, sleep=0.1):
    comments = []
    for comment_id in (kids or [])[:max_comments]:
        item = get_item(comment_id)
        if not item or item.get("deleted") or item.get("dead"):
            continue
        text = clean_html(item.get("text", ""))
        if text:
            comments.append({"id": comment_id, "text": text, "author": item.get("by", "")})
        time.sleep(sleep)
    return comments

def fetch_corpus(limit=200, max_comments_per_story=10, sleep=0.1):
    docs = []
    for item_id in get_top_story_ids(limit):
        item = get_item(item_id)
        if not item:
            continue
        title = item.get("title", "")
        story_text = clean_html(item.get("text", ""))

        if title or story_text:
            docs.append({
                "id": item_id,
                "chunk_source": "story",
                "title": title,
                "text": story_text or title,
                "url": item.get("url", ""),
            })
        time.sleep(sleep)

        comments = fetch_comments(item.get("kids"), max_comments=max_comments_per_story, sleep=sleep)
        for c in comments:
            docs.append({
                "id": f"{item_id}-c{c['id']}",
                "chunk_source": "comment",
                "title": title,
                "text": c["text"],
                "url": item.get("url", ""),
            })

    return docs

if __name__ == "__main__":
    corpus = fetch_corpus(limit=50, max_comments_per_story=10)
    story_count = sum(1 for d in corpus if d["chunk_source"] == "story")
    comment_count = sum(1 for d in corpus if d["chunk_source"] == "comment")
    print(f"Fetched {len(corpus)} documents ({story_count} stories, {comment_count} comments)")