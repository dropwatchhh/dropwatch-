#!/usr/bin/env python3
"""READ-ONLY scheduled check: newest Marlo YouTube upload, A/B vote count, comment snippets (no usernames). Writes state/latest_check.json."""
import json, os
from datetime import datetime, timezone
import fetch, votes
CH = "UCwlfpOeqULCwMQJUGuD1Mfg"
H = {"x-goog-api-key": "injected"}
d = fetch.http_get(f"https://www.googleapis.com/youtube/v3/playlistItems?part=snippet&maxResults=6&playlistId=UU{CH[2:]}", H)
items = sorted(((i["snippet"]["publishedAt"], i["snippet"]["resourceId"]["videoId"], i["snippet"]["title"]) for i in d.get("items", [])), reverse=True)
vid = items[0][1]
cs, st = fetch.youtube_comments(vid)
r = votes.tally(cs, "youtube", [CH], datetime(2100, 1, 1, tzinfo=timezone.utc), "s", "first")
out = {"as_of": datetime.now(timezone.utc).isoformat(), "latest": items[0], "comments": len(cs), "votes": r["votes"],
       "flagged": [f["snippet"] for f in r["flagged"]], "status": st}
os.makedirs(os.path.join(os.path.dirname(__file__), "state"), exist_ok=True)
json.dump(out, open(os.path.join(os.path.dirname(__file__), "state", "latest_check.json"), "w"), indent=1, default=str)
print(json.dumps(out, indent=1, default=str))
for c in cs:
    print(" -", c["text"][:140].replace("\n", " "))
