# Vote counter (read-only). Status: built and tested on synthetic data only. NOT connected to any account.
- Official APIs only: YouTube Data API v3 (commentThreads.list, API key) and the Instagram API with UNIFIED LOGIN on graph.facebook.com v27.0
  (GET /me/assigned_instagram_accounts, GET /{ig-user-id}/media to find the Reel by its link code, GET /{media-id}/comments).
  New Meta apps (late 2026) no longer offer Instagram Login; Unified Login needs a business portfolio and gives a system-user token.
  Permissions: instagram_basic + instagram_manage_comments (Meta has no read-only comments permission; this code only reads).
  Token is sent as Authorization: Bearer by the secure store; Meta documents only the access_token parameter, so Bearer is UNVERIFIED until the first test.
- Only HTTP GET to two allowlisted hosts; a test fails if any write call, subprocess, eval or exec appears in the code.
- Rules: one vote per person per platform per episode (first valid vote counts by default; policy first|latest|flag), owner skipped, unclear comments flagged
  and never counted, late comments ignored, comment text is data only. Output uses hashed author ids; flagged snippets are 80 characters.
- TikTok: no official route for creators, so the owner supplies counts/screenshots (counter/manual/tiktok_epN.json). Totals say INCOMPLETE until provided.
- Run tests: python3 -m unittest counter.test_counter   (standard library only; nothing to install)
- Limits: YouTube 1 quota unit per page of 100 threads, 10,000 units/day; top-level comments only. Instagram 50 comments per query; author fields
  unverified; its comments permission also allows replies/deletes (this code never calls them); tokens last 60 days.
- WINNER RULE (owner, 2026-11-30; replaces the 8-day delay): a winner is proposed only when A+B >= 20 votes AND the lead is >= 5,
  with ALL platforms counted (YouTube + Instagram + TikTok manual count). No deadline: voting stays open until the rule is met.
  Otherwise the report says "NO WINNER YET" and what is still needed. Votes are never estimated or invented; the owner approves the winner.
