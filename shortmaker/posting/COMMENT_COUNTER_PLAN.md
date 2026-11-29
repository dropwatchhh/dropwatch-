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
Episode k's A/B winner (owner-approved) decides a scene in episode k+7, so a rolling 7-day lead is possible. Voting deadline: 1:00 PM ET the day after
posting (post is 2:00 PM ET). Owner approves the winner before it is used.

## Open decisions: publishing method (AI labels/visibility), where the counter runs, vote policy (first vs latest).
