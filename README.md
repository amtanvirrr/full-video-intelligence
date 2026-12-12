# Full Video Intelligence

Evidence-led video understanding and task execution for long-form and short-form videos shared from YouTube, Facebook, Instagram, and TikTok.

<p align="center"><img src="assets/full-video-intelligence-logo.png" alt="Full Video Intelligence" width="180"></p>

<p align="center"><strong>Understand videos beyond watching.</strong></p>

<p align="center"><a href="https://Full-Video-Intelligence.igniix.com">Website</a> · <a href="https://chatgpt.com/plugins/plugins_6b1d3c86a2608191b4512298458daaf3">ChatGPT plugin page</a> · <a href="https://github.com/amtanvirrr/full-video-intelligence/issues">Issues</a></p>

## What it does

Full Video Intelligence is an evidence-led workflow for analyzing and acting on video content shared from YouTube, Facebook, Instagram, and TikTok. It supports long-form videos, livestream replays, and short-form clips, subject to the media being accessible to the AI environment.

It can help produce structured summaries, chronological outlines, timestamped notes, transcript and speech analysis, visual observations, on-screen text extraction, key claims, action items, and user-requested deliverables based on the video.

## How to use

1. Open the [ChatGPT plugin page](https://chatgpt.com/plugins/plugins_6b1d3c86a2608191b4512298458daaf3) and follow the access instructions shown there.
2. Share a supported video URL.
3. Describe what you want analyzed or created.
4. Review the evidence, timestamps, and coverage limitations in the response.

The portable workflow source is in [skills/full-video-analysis/SKILL.md](skills/full-video-analysis/SKILL.md). Other AI environments must support this skill format; compatibility is not automatic.

## Supported platforms

- YouTube videos and Shorts
- Facebook videos and Reels
- Instagram Reels and video posts
- TikTok videos

A supported URL does not guarantee retrieval. Login walls, privacy settings, region restrictions, age gates, deleted posts, anti-bot controls, unsupported live streams, and platform changes can prevent access. The workflow must not bypass authentication, DRM, paywalls, or privacy controls.

## Evidence-first principles

- Never claim complete video inspection unless the full media was accessible and covered.
- Distinguish transcript, audio, visual, on-screen text, metadata, and external evidence.
- Disclose sampling intervals, inaccessible ranges, and coverage gaps.
- Use timestamps only when supported by the source timeline.
- Never invent scenes, quotes, transcripts, or findings.

## Repository contents

- `skills/full-video-analysis/SKILL.md`: workflow instructions
- `plugin.json`: plugin manifest
- `.codex-plugin/plugin.json`: Codex plugin metadata
- `assets/`: project branding
- `docs/`: installation, features, and limitations

## Availability notice

The ChatGPT plugin page currently belongs to a private, user-scoped plugin configuration. Publishing this repository publicly does not automatically make the ChatGPT plugin publicly installable. Public ChatGPT distribution requires the relevant product publishing and access settings to be enabled.

## Contributing

Bug reports, documentation improvements, and focused pull requests are welcome. Read [CONTRIBUTING.md](CONTRIBUTING.md) first. Do not submit credentials, private media, or personal information.

## License

MIT. See [LICENSE](LICENSE).

**Maintainer:** [@amtanvirrr](https://github.com/amtanvirrr) · **Publisher:** IGNIiX
