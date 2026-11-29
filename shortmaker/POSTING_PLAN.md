# Posting plan (research only: nothing installed, connected or paid yet)

Status: waiting for owner OK. Nothing posts until the owner approves each video, caption and hashtag set.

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
