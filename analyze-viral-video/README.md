# Analyze Viral Video

Give your agent a Reel, TikTok or Short. Get a timestamped critique, a scorecard and a specific edit to try. The script extracts evidence locally. Your agent interprets it and assigns the ratings.

## Example

[![Preview of a creator holding an iced coffee tumbler](../examples/analyze-viral-video/preview.gif)](https://raw.githubusercontent.com/TryCreatorPro/skills/main/examples/animated-captions/demo.mp4)

[Watch the full 720p video with sound](https://raw.githubusercontent.com/TryCreatorPro/skills/main/examples/animated-captions/demo.mp4)

### Feedback on this cut

**Keep the opening joke. Show the mouse moving.** The line about iced coffee needing its own desk gives the cup a personality. The viewer spends the rest of the clip looking at the cup in someone's hands. The selling point is the space it leaves on a desk.

| Dimension | Rating | Evidence |
| --- | --- | --- |
| Hook | 4/5 | 0–3s · The cup is visible immediately. The first line gives desk workers a familiar problem. On mute, the joke takes until about 1.75s to land. |
| Middle | 2/5 | 3–7.4s · The creator introduces the 30-ounce capacity, then the narrow base. At 6.5s the hand and caption compete with the taper we're meant to notice. |
| Payoff | 2/5 | 7.4–13s · We hear how the cup fits beside a laptop. The final shot still shows the creator holding it. |
| Clarity | 4/5 | 0.5–12.5s · The short white phrases read well against the cardigan. Move the line about the base away from the cup. |
| Share or save | 2/5 | 10–13s · A friend with a tiny desk might relate. A visual clearance test would give them a concrete reason to send it. |

**Editorial score: 56/100.** Based on sampled frames and a local transcript. No viewer analytics were supplied. The middle is a place to test, not a measured drop in retention.

### The edit I'd try

1. **0–3s** · Keep the line “My iced coffee shouldn't need its own desk.” Test a new overhead shot of the mouse bumping into a wide cup against the current opening.
2. **3–7.4s** · Punch in on the narrow base when the creator says “narrower.” Move that caption above the rim. This can use the existing footage.
3. **7.4s to the end** · Film the tumbler beside a laptop. Show one uninterrupted mouse sweep past the base and cut on the completed movement. This needs a new shot.

For a second hook, try “Can I actually use my mouse with this here?” over the desk shot. For the first test, keep the original audio, length and everything after 3s identical. Compare the share of viewers still watching at 3s across comparable audiences. Test the ending separately with completion rate.

## Install

With Node.js 22.20 or newer, run this in your project and choose your agent.

```sh
npx skills add TryCreatorPro/skills --skill analyze-viral-video
```

Use Python 3.10+, FFmpeg and ffprobe. Ask your agent to install [the dependencies](requirements.txt). For spoken videos, supply a transcript or install faster-whisper. The first transcription downloads the base model. No paid video API is required. Your agent may process the frames or transcript through its own service.

## Try it

> Use the Analyze Viral Video skill on reel.mp4. My audience is people working at small desks. Review the hook, middle and payoff. Score each part, show me the timestamps and tell me what to change first. Give me one edit I can make without reshooting.

[Browse all skills](../README.md)

---

Want to make videos without the command line? Try [Creator Pro](https://trycreatorpro.com/).
