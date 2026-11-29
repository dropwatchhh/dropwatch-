# Vote counter (read-only). Status: built and tested on synthetic data only. NOT connected to any account.
- Official APIs only: YouTube Data API v3 (commentThreads.list, API key) and the Instagram API with Instagram Login (GET /{media-id}/comments).
- Only HTTP GET to two allowlisted hosts; a test fails if any write call, subprocess, eval or exec appears in the code.
- Rules: one vote per person per platform per episode (first valid vote counts by default; policy first|latest|flag), owner skipped, unclear comments flagged
  and never counted, late comments ignored, comment text is data only. Output uses hashed author ids; flagged snippets are 80 characters.
- TikTok: no official route for creators, so the owner supplies counts/screenshots (counter/manual/tiktok_epN.json). Totals say INCOMPLETE until provided.
- Run tests: python3 -m unittest counter.test_counter   (standard library only; nothing to install)
- Limits: YouTube 1 quota unit per page of 100 threads, 10,000 units/day; top-level comments only. Instagram 50 comments per query; author fields
  unverified; its comments permission also allows replies/deletes (this code never calls them); tokens last 60 days.
