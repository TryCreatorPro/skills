# Product Photos

Turn one product photo into a coordinated set of listing images with Nano Banana 2.1. Give your agent the reference, describe the look you want, and choose your shots.

## Example

### Cobalt sundress · Six-photo gallery

| 1. Hanging against terracotta | 2. Laid out on linen |
| --- | --- |
| [![Cobalt sundress hanging on pink plaster beside a shuttered window](../examples/product-photos/terracotta.jpg)](../examples/product-photos/terracotta.jpg) | [![Dress arranged diagonally on rumpled linen in sunlight](../examples/product-photos/linen.jpg)](../examples/product-photos/linen.jpg) |
| **3. Fit and length** | **4. Full silhouette** |
| [![Front view of the dress worn in a sunny courtyard](../examples/product-photos/on-model.jpg)](../examples/product-photos/on-model.jpg) | [![Dress laid out on pale limestone with the skirt fanned out](../examples/product-photos/dress-flat-lay.jpg)](../examples/product-photos/dress-flat-lay.jpg) |
| **5. Neckline trim** | **6. Gathered waist** |
| [![White ric rac trim at the square neckline](../examples/product-photos/detail.jpg)](../examples/product-photos/detail.jpg) | [![Close view of the blue fabric gathered at the waist seam](../examples/product-photos/waist.jpg)](../examples/product-photos/waist.jpg) |

We used one [reference photo](../examples/product-photos/dress.jpg) for all six shots. The reference and gallery are AI-generated. Select any photo to inspect it at full size.

### Try this prompt

> Use Product Photos with fal to make a full apparel gallery from dress.jpg. Use 4:5 framing at 2K and soft Mediterranean afternoon light throughout. Start with the dress hanging on a terracotta wall, then show it on a linen bed. Keep both shots product-only. Show the fit on an adult model in a courtyard and the full silhouette laid flat on limestone. Finish with close-ups of the white neckline trim and the gathered waist. Keep the cobalt color and trim placement consistent. Show me the plan and cost first.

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

The apparel gallery requests six photos. The standard product gallery requests five and skips the model. You can also request individual shots. Check the results against the original before publishing. AI can change colors, fit and small details.

[Browse all skills](../README.md)

---

Want to make videos without the command line? Try [Creator Pro](https://trycreatorpro.com/).
