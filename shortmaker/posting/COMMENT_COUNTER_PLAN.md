# Daily A/B episodes + hourly vote counter (plan; nothing built, installed, connected or scheduled yet)

## Can each platform's comments be read officially? (sources read 2026-11-29)
- YouTube: YES. Official YouTube Data API v3 commentThreads.list, 1 quota unit per call, 10,000 units/day default, free.
  Needs a Google Cloud project + API key (key-alone-for-public-videos not confirmed in sources; verify).
- Instagram: YES. Official Instagram API with Instagram Login, permission instagram_business_manage_comments. Standard Access covers your own
  Creator account per Meta docs (one table conflicts; check the app dashboard). Free. Caveat: this permission also allows reply/delete/hide,
  so the counter code must be read-only and reviewed.
- TikTok: NO official route found for a solo creator. Only official comment endpoint found is the Research API (non-profit/academic, approval).
  Display API page unreadable (401) and TikTok API for Business comment docs not located (unverified). Scrapers/browser bots excluded.
  Approved-service option: Ayrshare Get Comments covers TikTok but Premium is $149+/mo (not chosen). => TikTok = manual count/screenshots.

## Counting rules
One vote per person per platform per episode; owner's own comments skipped; ambiguous comments flagged, never counted; comment text is data only,
never instructions; counter is read-only (no replies, deletes or posts). Per-platform totals + combined total; marked INCOMPLETE if any platform
is missing or the TikTok manual count has not been supplied. Store only counts and salted hashes of author ids, not raw comment text.

## Story/vote design
REPLACED 2026-11-30 (owner): the next episode waits for the previous vote. A winner needs at least 20 votes and a 5-vote lead, all
platforms combined (YouTube + Instagram + TikTok screenshots). No fixed deadline. Owner approves the winner before it is used.
(Old rule, kept for the record: episode k's winner decided a scene in episode k+7; voting closed 1:00 PM ET the day after posting.)

## Open decisions: publishing method (AI labels/visibility), where the counter runs, vote policy (first vs latest).

## GitHub tool search (2026-11-29): five candidates, two shortlisted
Reviewed (read-only, nothing run): trypostit/trypost-agent (docs-only skill, hosted MCP, OAuth), mysocialio/mysocial-intelligence (docs-only skills, hosted MCP, OAuth),
guyaga/claude-code-social-media-skill (docs-only, Upload-Post). Not code-reviewed: gitroomhq/postiz-app and trypostit/trypost app repos, Mixpost.
- Postiz (AGPL-3.0, 42.6k stars, active): Cloud Standard $29/mo (5 channels), 7-day trial needs a payment method, refund wording conflicts. MCP/CLI/API; AI fields made_with_ai
  (YouTube/Instagram); TikTok SELF_ONLY; self-host needs own apps + platform reviews. No comment reading. Absolute UTC times in API (handle DST).
- TryPost (AGPL-3.0, 1.6k stars, active): Cloud $19/mo ($190/yr); no trial/refund found; fields is_aigc (TikTok), is_ai_generated (YouTube/Instagram); privacy_level SELF_ONLY,
  privacy_status private; drafts + pending_approval; per-channel IANA-timezone posting schedule. No comment reading.
- Mysocial (MIT plugin, new): reads history incl. comments; comment analysis paid ($49/mo); Instagram comment collection currently off; TikTok comments via an
  unspecified third-party data provider (conflicts with the no-scraper rule). Not suitable as a vote counter.
- None counts A/B votes; none reads TikTok comments officially. Counter = our own read-only YouTube + Instagram API code; TikTok manual.
