"""READ-ONLY fetchers for the official YouTube Data API and the Instagram API. Only HTTP GET, only two allowlisted hosts.
Credentials are never in this code: in the cloud they are injected by the secure credential store (header only); locally use env vars."""
import json, os, urllib.parse, urllib.request
from datetime import datetime, timezone

ALLOWED_HOSTS = {"www.googleapis.com", "graph.instagram.com"}
MAX_PAGES = 60


def _parse(ts):
    return datetime.fromisoformat(ts.replace("Z", "+00:00")).astimezone(timezone.utc)


def http_get(url, headers=None):
    p = urllib.parse.urlparse(url)
    if p.scheme != "https" or p.hostname not in ALLOWED_HOSTS:
        raise ValueError(f"blocked host: {p.hostname}")
    req = urllib.request.Request(url, headers=headers or {}, method="GET")
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def youtube_comments(video_id, get=http_get):
    """Top-level comments only (replies are not counted). Returns (comments, status) where status lists completeness problems."""
    key = os.environ.get("YT_API_KEY", "injected")
    base = "https://www.googleapis.com/youtube/v3/commentThreads?" + urllib.parse.urlencode(
        {"part": "snippet", "videoId": video_id, "maxResults": 100, "order": "time", "textFormat": "plainText"})
    out, token, status = [], None, []
    for _ in range(MAX_PAGES):
        url = base + (f"&pageToken={urllib.parse.quote(token)}" if token else "")
        try:
            data = get(url, {"x-goog-api-key": key})
        except Exception as e:                              # includes commentsDisabled / quota errors
            status.append(f"youtube error: {type(e).__name__}")
            return out, status
        for it in data.get("items", []):
            s = it["snippet"]["topLevelComment"]["snippet"]
            out.append({"id": it["id"], "author_id": (s.get("authorChannelId") or {}).get("value"), "author_name": s.get("authorDisplayName"),
                        "text": s.get("textDisplay") or s.get("textOriginal") or "", "ts": _parse(s["publishedAt"])})
            if it["snippet"].get("totalReplyCount"):
                status.append("some comments have replies (replies are not counted)") if "replies" not in " ".join(status) else None
        token = data.get("nextPageToken")
        if not token:
            return out, status
    status.append("truncated: page limit reached")
    return out, status


def instagram_comments(media_id, get=http_get):
    token = os.environ.get("IG_TOKEN", "injected")
    hdr = {"Authorization": f"Bearer {token}"}
    status, out = [], []
    url = f"https://graph.instagram.com/v21.0/{media_id}/comments?" + urllib.parse.urlencode({"fields": "id,text,timestamp,username,from", "limit": 50})
    for attempt in (0, 1):
        try:
            data = get(url, hdr)
            break
        except Exception as e:
            if attempt == 0:                                   # author fields may be unsupported: retry without them
                url = f"https://graph.instagram.com/v21.0/{media_id}/comments?" + urllib.parse.urlencode({"fields": "id,text,timestamp", "limit": 50})
                status.append("author fields unavailable: votes cannot be de-duplicated")
                continue
            status.append(f"instagram error: {type(e).__name__}")
            return out, status
    for _ in range(MAX_PAGES):
        for c in data.get("data", []):
            frm = c.get("from") or {}
            out.append({"id": c["id"], "author_id": frm.get("id") or c.get("username"), "author_name": c.get("username"),
                        "text": c.get("text") or "", "ts": _parse(c["timestamp"].replace("+0000", "+00:00"))})
        nxt = (data.get("paging") or {}).get("next")
        if not nxt:
            return out, status
        try:
            data = get(nxt, hdr)
        except Exception as e:
            status.append(f"instagram paging error: {type(e).__name__}")
            return out, status
    status.append("truncated: page limit reached")
    return out, status
