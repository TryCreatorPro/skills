# Product Photos

Turn one product photo into a coordinated set of listing images with Nano Banana 2.1. Give your agent the reference, describe the look you want, and choose your shots.

## Example

### One dress, four listing photos

<p align="center">
  <a href="../examples/product-photos/dress-flat-lay.jpg"><img src="../examples/product-photos/dress-flat-lay.jpg" width="520" alt="Cobalt blue sundress laid out on warm limestone in soft afternoon light"></a>
</p>

We started with one AI-generated reference of a dress on a hanger. For the lead photo, we asked fal to lay the dress on pale limestone, with soft shadows at the edges and no props. Select any image to see it at full size.

| Original reference | On model |
| --- | --- |
| [![Cobalt sundress hanging on a wooden door](../examples/product-photos/dress.jpg)](../examples/product-photos/dress.jpg) | [![Model wearing the dress in a sunlit courtyard](../examples/product-photos/on-model.jpg)](../examples/product-photos/on-model.jpg) |
| **Studio** | **Detail** |
| [![Front view of the dress against an off-white background](../examples/product-photos/studio.jpg)](../examples/product-photos/studio.jpg) | [![Close-up of the white trim against cobalt fabric](../examples/product-photos/detail.jpg)](../examples/product-photos/detail.jpg) |

### Try this prompt

> Use Product Photos with fal on dress.jpg. Make four 4:5 images at 2K. Start with an overhead shot of the dress alone on warm limestone. Fan out the skirt, keep the whole dress in frame and let soft leaf shadows fall across the corners. Add an on-model shot in a sunny courtyard, a clean studio shot on off-white and a close-up of the white trim at the neckline. Keep the cobalt blue color, straps, gathers and trim placement consistent. Show me the plan and estimated cost first.

## Install

With Node.js 22.20 or newer, run this in your project folder and select your agent.

```sh
npx skills add TryCreatorPro/skills --skill product-photos
```

Use Python 3.10 or newer. Ask your agent to install [Pillow and Requests](requirements.txt) in a virtual environment.

## Set up fal

Create a key in the [fal dashboard](https://fal.ai/dashboard/keys) and set `FAL_KEY` in your agent's environment. Planning is free. Each generated photo is a paid request that sends your instructions and reference images to fal.

If you start your agent from Bash or Zsh, run this command, paste your key at the hidden prompt, then launch your agent from the same terminal. Keep keys out of chat and project files.

```sh
printf 'fal key: ' && read -rs FAL_KEY && export FAL_KEY && printf '\n'
```

<details>
<summary>Already using Kie or PoYo?</summary>

You only need one account. Set its key and name that provider in your prompt. Both alternatives upload the references to their own file service before generation.

| Provider | Environment variable | CLI option |
| --- | --- | --- |
| [Kie](https://kie.ai/api-key) | `KIE_API_KEY` | `--provider kie` |
| [PoYo](https://poyo.ai/dashboard/api-key) | `POYO_API_KEY` | `--provider poyo` |

</details>

## Use your own photos

Save one to ten JPG, PNG or WebP photos of the same item in your project folder, up to 10 MB each. Put the clearest front view first. Include close-ups of details you need the model to preserve. Replace `dress.jpg` in the prompt with your filenames.

Check the results against the original before publishing. AI can change colors, fit and small details.

[Browse all skills](../README.md)

---

Want to make videos without the command line? Try [Creator Pro](https://trycreatorpro.com/).
