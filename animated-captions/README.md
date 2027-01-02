# Animated Captions

Turn speech into timed captions and export a video with captions plus an editable SRT subtitle file. **Start with Whisper.** It's free, runs on your computer, and needs no account or API key.

[See all four styles](#examples) · [Optional cloud setup](#optional-cloud-setup)

## Make your first video with Whisper

1. Put your video in your project folder. We'll call it `tumbler.mp4`.
2. With Node.js 22.20 or newer, open a terminal in that folder, run this command, and select your agent.

   ```sh
   npx skills add TryCreatorPro/skills --skill animated-captions
   ```

3. Open the project in Codex or Claude Code. Restart your agent if the skill doesn't appear. Paste this prompt and replace the filename with yours.

   > Use the Animated Captions skill on tumbler.mp4. Set up the required packages and run Whisper locally. Use short white phrases with a black outline. Save the captioned video and subtitles in a new folder and keep my original video unchanged.

Whisper downloads its speech model on the first run. Your recording stays on your computer. Look for `captioned.mp4` to watch the result, `captioned.srt` for subtitle text and timing, and `words.json` to reuse the word timings.

## Which option should I use?

Stay with local Whisper for all four styles. If you prefer cloud transcription, use fal with ElevenLabs Scribe v2. If you have an exact script, fal can also match each word to the audio. Caption styling always runs locally.

## Examples

Same recording, four caption styles. The previews zoom in on the captions. Select any preview to watch the full video with sound.

### 1. Short phrases · Default

[![Short white phrases in TikTok Sans with a black outline](../examples/animated-captions/preview.gif)](https://raw.githubusercontent.com/TryCreatorPro/skills/main/examples/animated-captions/demo.mp4)

> Use the Animated Captions skill to caption tumbler.mp4 in the default Creator Pro style. Keep each phrase on one line in white TikTok Sans with a black outline.

[Watch with sound](https://raw.githubusercontent.com/TryCreatorPro/skills/main/examples/animated-captions/demo.mp4)

### 2. Highlight the spoken word

[![Bold uppercase Anton captions with the current word highlighted in amber](../examples/animated-captions/sports-preview.gif)](https://raw.githubusercontent.com/TryCreatorPro/skills/main/examples/animated-captions/sports.mp4)

> Use the Animated Captions skill to caption tumbler.mp4 in bold, all-caps Anton. Keep the phrase in place and turn each word amber as I say it. Leave the other words white.

[Watch with sound](https://raw.githubusercontent.com/TryCreatorPro/skills/main/examples/animated-captions/sports.mp4)

### 3. Editorial pop

[![Dark serif phrases popping into view on a rounded light background](../examples/animated-captions/editorial-preview.gif)](https://raw.githubusercontent.com/TryCreatorPro/skills/main/examples/animated-captions/editorial.mp4)

> Use the Animated Captions skill to give tumbler.mp4 an editorial look. Use dark navy DM Serif Display on a rounded off-white background with no text outline. Have each phrase pop into place.

[Watch with sound](https://raw.githubusercontent.com/TryCreatorPro/skills/main/examples/animated-captions/editorial.mp4)

### 4. One word at a time

[![Large Oswald captions appearing one word at a time](../examples/animated-captions/word-preview.gif)](https://raw.githubusercontent.com/TryCreatorPro/skills/main/examples/animated-captions/word.mp4)

> Use the Animated Captions skill to caption tumbler.mp4 one word at a time. Use large white Oswald at weight 650 with a black outline. Keep each word centered as I speak.

[Watch with sound](https://raw.githubusercontent.com/TryCreatorPro/skills/main/examples/animated-captions/word.mp4)

You can also describe your own look, share a reference screenshot, or supply a font file.

## Optional cloud setup

1. Create a key in the [fal dashboard](https://fal.ai/dashboard/keys). Cloud transcription is paid and sends your audio to fal. Script alignment also sends the script.
2. Give your agent access to the key through its environment. Use `FAL_KEY`. Keep the key out of chat and project files.
3. If you launch your agent from a Mac or Linux terminal, run the following command in Bash or Zsh. Paste the key when prompted and press Enter. The input stays hidden. Launch your agent from that same terminal so it inherits the key for this session.

```sh
printf 'Paste your fal key and press Enter: ' && read -rs FAL_KEY && export FAL_KEY && printf '\n'
```

> Use the Animated Captions skill on tumbler.mp4 with fal Scribe v2. Highlight the word I'm saying in amber. Show me the estimated cost before uploading audio.

If you have a word-for-word script, save it as plain text beside the video. The skill can ask fal to find when each word was spoken. If you improvised, use the transcription prompt above.

> Use the Animated Captions skill with fal to align script.txt to the speech in tumbler.mp4. Keep my script's wording and add the default captions. Show me the estimated cost before sending the audio and script.

<details>
<summary>Already using PoYo?</summary>

[PoYo](https://poyo.ai/dashboard/api-key) also offers paid Scribe v2 transcription. Set `POYO_API_KEY` and request PoYo or pass `--provider poyo`. This uploads the extracted audio to PoYo. Script alignment requires fal.

```sh
printf 'PoYo key: ' && read -rs POYO_API_KEY && export POYO_API_KEY && printf '\n'
```

</details>

## Change the style for free

Keep the original video and the saved `words.json`. You can fix spelling in that file and try another look without uploading audio or paying for transcription again.

> Use the Animated Captions skill on the original tumbler.mp4 with words.json from the last run. Apply the editorial pop style and save it as editorial.mp4. Keep the first version.

<details>
<summary>Manual setup and troubleshooting</summary>

All options need Python 3.10+, FFmpeg with libx264, and ffprobe. From the installed skill folder containing `SKILL.md`, use a Python virtual environment and run the following on macOS or Linux.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

For local Whisper, also run `python -m pip install faster-whisper`. Cloud users can skip that package.

To check the plan, replace the paths below with your own. Add `--execute` to actually run it.

```sh
python scripts/captions.py /project/tumbler.mp4 --out /project/captions
```

- For cloud transcription, append `--provider fal`. For an exact script, append `--provider fal --script /project/script.txt`.
- If a key is missing, check that you launched your agent from the terminal where you set the key. A desktop app opened separately may have a different environment.
- Use a new output folder when changing recordings or transcription providers. For another style on the same recording, append `--words /project/captions/words.json --name editorial --mode pop --font dm-serif`.

</details>

[Browse all skills](../README.md)

---

Want to make videos without the command line? Try [Creator Pro](https://trycreatorpro.com/).
