"""READ-ONLY fetchers for the official YouTube Data API and the Instagram API with Unified Login (graph.facebook.com).
Only HTTP GET, only two allowlisted hosts.
Credentials are never in this code: in the cloud they are injected by the secure credential store (header only); locally use env vars."""
import json, os, urllib.parse, urllib.request
from datetime import datetime, timezone

ALLOWED_HOSTS = {"www.googleapis.com", "graph.facebook.com"}
IG_BASE = "https://graph.facebook.com/v27.0"   # Unified Login host and version per Meta docs read 2026-11-30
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


def _ig_hdr():
    # The secure store injects the real token into this header. Meta's docs show the token as an access_token parameter and do
    # not document a Bearer header; the one real test call checks whether Bearer is accepted (unverified until then).
    return {"Authorization": f"Bearer {os.environ.get('IG_TOKEN', 'injected')}"}


def find_ig_media(shortcode, get=http_get):
    """Look up the IG media id of our own Reel from its link code. Read-only. Returns (media_id or None, status)."""
    try:
        accts = get(f"{IG_BASE}/me/assigned_instagram_accounts?" + urllib.parse.urlencode({"fields": "id,username"}), _ig_hdr())
    except Exception as e:
        return None, [f"instagram account lookup error: {type(e).__name__}"]
    for acct in accts.get("data", []):
        url = f"{IG_BASE}/{acct['id']}/media?" + urllib.parse.urlencode({"fields": "id,shortcode,permalink", "limit": 50})
        for _ in range(10):
            try:
                data = get(url, _ig_hdr())
            except Exception as e:
                return None, [f"instagram media lookup error: {type(e).__name__}"]
            for m in data.get("data", []):
                if m.get("shortcode") == shortcode or f"/{shortcode}/" in (m.get("permalink") or "") + "/":
                    return m["id"], []
            url = (data.get("paging") or {}).get("next")
            if not url:
                break
    return None, ["instagram: Reel not found among the connected account's media"]


def instagram_comments(media_id, get=http_get):
    hdr = _ig_hdr()
    status, out = [], []
    url = f"{IG_BASE}/{media_id}/comments?" + urllib.parse.urlencode({"fields": "id,text,timestamp,from{id,username}", "limit": 50})
    for attempt in (0, 1):
        try:
            data = get(url, hdr)
            break
        except Exception as e:
            if attempt == 0:                                   # author fields may be unsupported: retry without them
                url = f"{IG_BASE}/{media_id}/comments?" + urllib.parse.urlencode({"fields": "id,text,timestamp", "limit": 50})
                status.append("author fields unavailable: votes cannot be de-duplicated")
                continue
            status.append(f"instagram error: {type(e).__name__}")
            return out, status
    for _ in range(MAX_PAGES):
        for c in data.get("data", []):
            frm = c.get("from") or {}
            out.append({"id": c["id"], "author_id": frm.get("id") or frm.get("username"), "author_name": frm.get("username"),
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
