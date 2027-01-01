# Creator Pro Skills

Open-source skills for Claude Code, Codex, and other AI agents. Each skill solves a specific problem and includes a working example you can try.

## Skills

| Skill | What it does | Example |
| --- | --- | --- |
| [Realistic B-roll](skills/realistic-b-roll/) | Make a cutaway with Nano Banana Pro and Gemini Omni 1.2, then match the video color to its first frame. | [Watch the demo](skills/realistic-b-roll/#example) |
| [Video to GIF](skills/video-to-gif/) | Turn a video clip into a looping preview for a README or social post. | [Watch the demo](skills/video-to-gif/#example) |

## Install

With Node.js 22.20 or newer, run the Skills CLI in your project and choose your agent.

```sh
npx skills add TryCreatorPro/skills
```

To install just one skill, use its folder name.

```sh
npx skills add TryCreatorPro/skills --skill video-to-gif
```

Open the skill's README for requirements and a prompt to try. Restart your agent if the skill doesn't appear.

[Contribute a skill](CONTRIBUTING.md) · [MIT license](LICENSE)

---

Want to make videos without the command line? Try [Creator Pro](https://trycreatorpro.com/).
