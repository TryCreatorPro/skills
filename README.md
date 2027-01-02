# Creator Pro Skills

Open-source skills for Claude Code, Codex, and other AI agents. Each skill solves a specific problem and includes a working example you can try.

Analyze Viral Video, Cut Silence and Animated Captions run locally by default. Slideshow uses your photos locally or generates new ones with fal. YouTube Thumbnails, Product Photos and Realistic B-roll use fal for generation. Each skill lists its optional providers.

## Skills

| Skill | What it does | Example |
| --- | --- | --- |
| [Slideshow](slideshow/) | Turn a topic or your photos into an Instagram carousel or TikTok slideshow. | [Three five-slide examples](slideshow/#examples) |
| [Analyze Viral Video](analyze-viral-video/) | Review the hook, middle and payoff of a short clip and get timestamped edits. | [Watch the clip and read the feedback](analyze-viral-video/#example) |
| [YouTube Thumbnails](youtube-thumbnails/) | Turn a video or screenshot into a reaction thumbnail with Nano Banana 2.1 and editable text, tags and arrows. | [See four creators](youtube-thumbnails/#example) |
| [Product Photos](product-photos/) | Turn a single product photo into studio, on-model and detail images with Nano Banana 2.1. | [Clothing](product-photos/#cobalt-sundress) · [Home goods](product-photos/#ceramic-table-lamp) |
| [Cut Silence](cut-silence/) | Tighten quiet pauses in Shorts and Reels while keeping speech and video in sync. | [Compare before and after](cut-silence/#example) |
| [Animated Captions](animated-captions/) | Transcribe a video and add timed phrases, word highlights, or pop animations in a style you describe. | [Compare four styles](animated-captions/#examples) |
| [Realistic B-roll](realistic-b-roll/) | Make a cutaway with Nano Banana Pro and Gemini Omni 1.2, then match the video color to its first frame. | [Watch the demo](realistic-b-roll/#example) |

## Install

With Node.js 22.20 or newer, run the Skills CLI in your project and choose your agent.

```sh
npx skills add TryCreatorPro/skills
```

To install just one skill, use its folder name.

```sh
npx skills add TryCreatorPro/skills --skill realistic-b-roll
```

Open the skill's README for requirements and a prompt to try. Restart your agent if the skill doesn't appear.

[Contribute a skill](CONTRIBUTING.md) · [MIT license](LICENSE)

---

Want to make videos without the command line? Try [Creator Pro](https://trycreatorpro.com/).
