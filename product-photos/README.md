# Product Photos

Give your agent a phone photo of your product or a flat design exported from Canva. It can use Nano Banana 2.1 to make a clean main image, a lifestyle photo, a close-up, a flat lay or an on-model shot. You get JPEGs to review before adding them to your store.

## Example

We started with one [printable dinner invitation](../examples/product-photos/invitation.png) and asked for three square photos with warm afternoon light. Select a photo to inspect the 2048 × 2048 result.

| Original artwork | Main image |
| --- | --- |
| [<img src="../examples/product-photos/invitation.png" alt="Pasta Night invitation artwork" width="230">](../examples/product-photos/invitation.png) | [![Invitation on an off-white surface](../examples/product-photos/hero.jpg)](../examples/product-photos/hero.jpg) |
| **Lifestyle** | **Flat lay** |
| [![Invitation on striped linen beside fresh tomatoes and basil](../examples/product-photos/lifestyle.jpg)](../examples/product-photos/lifestyle.jpg) | [![Overhead view of the invitation on a linen table setting](../examples/product-photos/flat-lay.jpg)](../examples/product-photos/flat-lay.jpg) |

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

## Try it

Save one to ten photos of the same item as JPG, PNG or WebP files, up to 10 MB each. Replace the filenames in these prompts.

**Printable invitation**

> Use Product Photos with fal. Turn invitation.png into a 5 × 7 inch stationery mockup. Make a clean main image, a lifestyle scene and an overhead flat lay. Use striped linen, tomatoes and basil around the edges for the styled photos. Keep the printed text unchanged. Show me the plan and cost first.

**Physical product**

> Use fal to turn front.jpg and label.jpg into two square photos of my candle. Make one clean studio shot and one on a walnut bedside table in morning light. Keep the label legible and check the wording against the original.

**Clothing**

> Use fal to make a 4:5 on-model photo and a close-up of the embroidered pocket from jacket.png. Keep the fabric color and stitching consistent. Give me alt text for both.

Check the results against your originals before publishing. AI can change small lettering and product details. For digital downloads, identify the photos as mockups so shoppers know what they receive.

[Browse all skills](../README.md)

---

Want to make videos without the command line? Try [Creator Pro](https://trycreatorpro.com/).
