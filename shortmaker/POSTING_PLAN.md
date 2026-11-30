# Posting plan (nothing installed, connected or paid)

UPDATE: Upload-Post was dropped by the owner. Route is Buffer FREE, partly manual (Notify Me for TikTok/Instagram, YouTube Studio for YouTube).

Status: waiting for owner OK. Nothing posts until the owner approves each video, caption and hashtag set.
HOLD: see posting/EPISODE_HOLD.md (Day 1 waits for a 20-vote, 5-lead Day 0 result).

## Recommendation (revised after the free-tools search)
Free-first, partly manual: upload once to Buffer's free plan (3 channels), or use each platform's own free scheduler as the zero-third-party fallback.
No installs, no paid plan, no API keys needed to start. Publer Business (about $21/mo) stays the later option if full automation is wanted.
Not recommended: self-hosting (Postiz/n8n) or building our own poster: TikTok and YouTube API projects stay private-only until each passes its own audit.

## Free options reviewed (official APIs or approved services only)
- Platform schedulers (Meta Business Suite, TikTok web, YouTube Studio): free, public, no reviews; manual uploads x3.
- Buffer free: 3 channels, 10 scheduled posts per channel; direct publishing to Instagram/TikTok; reminders only for effects/audio.
- Publer free: 3 accounts, 10 scheduled posts each, no API.
- Upload-Post + guyaga skill: free plan has no TikTok (Basic $24/mo); skill is one commit (Mar 2026), docs-only, one host (api.upload-post.com), MIT.
- Excluded by rules: browser-bot uploaders and unofficial-API libraries.

## Security rules
- No passwords, API keys or tokens in chat or in git. `.gitignore` blocks `.env`, `*.key`, `*.pem`, `secrets/`, `tokens*.json`.
- Social accounts connect through the service's own OAuth pop-up, signed in by the owner. Any API key is created by the owner and
  stored through the secure credential form or a local `.env` that is never committed.

## Testing order (no public post before approval)
1. TikTok: visibility "Only me". 2. YouTube: Private. 3. Instagram: no private option found for API posts; use a private test account.
4. Confirm the AI label shows on each platform in the private test. 5. Only then ask the owner to approve one public post.

## AI labels
Apply to all three (synthesized voices and AI-assisted art): TikTok "AI-generated content", YouTube "altered or synthetic content",
Instagram "AI info". Field names (vendor-documented, verify): TikTok is_aigc, YouTube containsSyntheticMedia, Instagram is_ai_generated.

## Length
Our videos are 65-75 s. Platform limits found: YouTube Shorts up to 3 min; TikTok per-account (Buffer auto-publishes up to 10 min);
Instagram Reels via Buffer 3 s to 15 min (sources conflict, one says 90 s through the Graph API). Test with the real file.

## API-service comparison (official pages read 2026-11-29; unverified items marked)
- Upload-Post: Free $0 (no TikTok, 10 uploads/mo, 2 profiles); Basic $24/mo ($16/mo annual) with TikTok. No free trial. Cancel in settings;
  refund terms conflict (pricing page: 15-day money-back; Terms 7.3: non-refundable). Params: TikTok privacy_level SELF_ONLY, post_mode MEDIA_UPLOAD (draft);
  YouTube privacyStatus private; Instagram media_type REELS (no private/draft option). AI labels: is_aigc / is_ai_generated / containsSyntheticMedia.
  Daily caps per account: IG 50, TikTok 15, YouTube 30. Vendor says it runs its own approved TikTok app (unverified). Stores OAuth tokens.
- Ayrshare: Premium $149/mo; trial is the $299 Launch plan for 28 days, card required. Cancel with 48 h refund option. Too expensive.
- Publer Business: API only on Business; live price page unreadable; 14-day trial (card unknown); direct-vs-reminder TikTok unclear. Unverified.
- Post Bridge: $39/mo, 7-day trial; API reference unreadable; privacy/AI-label params not found. Unverified.
- Buffer free: API included but no upload endpoint (needs a public media URL); privacy and AI-label fields not found.

## Secure key handling
The owner creates the API key in the service's dashboard. It is entered only through the secure credential form (never in chat, never in git).
Every API post needs the owner's explicit approval first (exact payload shown).

## Upload-Post: pre-payment facts (official pages, read 2026-11-29)
- Refund: pricing page promises a 15-day money-back guarantee on paid plans; Terms 7.3 says payments are generally non-refundable, case by case.
  Start of the 15 days, request procedure and cancel-effective date are NOT stated. Only email found: info@upload-post.com (contact page 404).
  Get the answers in writing BEFORE paying. No proration; auto-renews; cancel in account settings.
- TikTok: included on Basic; vendor says it runs its own approved TikTok app (no audit). Public posting depends on the account allowing
  PUBLIC_TO_EVERYONE; vendor recommends draft mode (post_mode=MEDIA_UPLOAD); 15 posts/day cap; not verified by TikTok documents.
- Upload counting: one credit PER PLATFORM per upload (a 3-platform post = 3 credits); scheduled posts count when created, cancelling returns the credit.
  Failed/deleted uploads: not documented. Usage readable free at GET /api/uploadposts/me (api_usage.used/limit/remaining).
- Free plan: 10 credits/month, 2 profiles, no TikTok. Do NOT click "Try for free" on paid cards.
- Header format: Authorization: Apikey <key>. Dashboard: app.upload-post.com (manage-users, api-keys).
