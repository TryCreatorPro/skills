# Analyze Viral Video

Find the moment someone might stop scrolling, the reason they keep watching and the part they might send to a friend. Give your agent a TikTok, Reel or Short, from a silent comedy sketch to a gaming highlight, tutorial or personal story. It reviews the actual clip and suggests edits with timestamps.

## Example

[![Preview of a creator holding an iced coffee tumbler](../examples/analyze-viral-video/preview.gif)](https://raw.githubusercontent.com/TryCreatorPro/skills/main/examples/animated-captions/demo.mp4)

[Watch the full 720p video with sound](https://raw.githubusercontent.com/TryCreatorPro/skills/main/examples/animated-captions/demo.mp4)

### Feedback on this cut

**The funniest part is over by 2.5 seconds.** “My iced coffee shouldn't need its own desk” sounds like something you'd text a coworker. I’d keep that line and give the coffee a job by the end.

| Dimension | Rating | What stood out |
| --- | --- | --- |
| Hook | 4/5 | 0–2.5s · The raised eyebrows sell the exaggeration. Even on mute, you get the joke when “need its own desk” appears around 1.75s. |
| Middle | 2/5 | 3–8s · The joke gives way to an explanation. Her reaction at 5.5s is the one moment I’d pull forward. It looks like she’s about to admit something ridiculous. |
| Payoff | 2/5 | 8–13s · The last line explains how much room she has to move her mouse. I was still waiting to find out what else the coffee was going to demand. |
| Clarity | 4/5 | 0.5–12.5s · The short captions are easy to follow. The longest line at 10s stretches almost the full width of the frame. |
| Share or save | 2/5 | 1.75–2.5s · The opening is worth sending to the coworker who walks in with a huge coffee every morning. The last ten seconds don’t give us another laugh to share. |

**Editorial score: 56/100.** This is a reading of the sampled frames and captions. Without audience data, I can’t tell where people actually swiped away.

### The edit I'd try

1. **0–2.5s** · Keep the opening intact, including the smile after “desk.”
2. **3–8s** · Cut straight to the squint at 5.5s. Freeze that reaction for a beat and cover the existing caption with a calendar notification reading “Meeting request from Iced Coffee.”
3. **8–13s** · Jump to the smile around 11s. Reveal the meeting title on the notification, “Your annual performance review.” Cut back to the opening as soon as the viewer can read it.

Use the original audio through the first joke, then mute the explanation. Both reactions are already in the footage. For a second opening, try “My coffee thinks it works here.” Both versions set up the same calendar invite.

**First test:** Make two versions of the shorter cut with different opening lines. Keep the timing, reaction and ending identical. Compare the percentage still watching at three seconds with similar audiences. Test the punchline separately by comparing shares per 1,000 views.

## Install

With Node.js 22.20 or newer, run this in your project and choose your agent.

```sh
npx skills add TryCreatorPro/skills --skill analyze-viral-video
```

Use Python 3.10+, FFmpeg and ffprobe. Ask your agent to install [the dependencies](requirements.txt). For spoken videos, supply a transcript or install faster-whisper. The first transcription downloads the base model. No paid video API is required. Your agent may process the frames or transcript through its own service.

## Try it

> Use the Analyze Viral Video skill on reel.mp4. What would a first-time viewer understand in the first two seconds? Show me where the story loses momentum, whether the ending pays off and what someone might share. Give me one edit I can make without reshooting.

> Use the Analyze Viral Video skill to compare breakout.mp4 and recent.mp4. Both are silent animated Shorts. Where does each joke become clear to someone who has never seen the characters? Give me one change to test.

[Browse all skills](../README.md)

---

Want to make videos without the command line? Try [Creator Pro](https://trycreatorpro.com/).
