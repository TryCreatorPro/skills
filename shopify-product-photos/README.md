# Shopify Product Photos

Give your agent a phone photo of your product or a flat design exported from Canva. It can use Nano Banana 2.1 to make a clean main image, a lifestyle photo, a close-up, a flat lay or an on-model shot. You get JPEGs to review before adding them to Shopify.

## Example

We started with one [printable dinner invitation](../examples/shopify-product-photos/invitation.png) and asked for three square photos with warm afternoon light. Select a photo to inspect the 2048 × 2048 result.

| Original artwork | Main image · fal |
| --- | --- |
| [<img src="../examples/shopify-product-photos/invitation.png" alt="Pasta Night invitation artwork" width="230">](../examples/shopify-product-photos/invitation.png) | [![Invitation on an off-white surface](../examples/shopify-product-photos/hero.jpg)](../examples/shopify-product-photos/hero.jpg) |
| **Lifestyle · PoYo** | **Flat lay · Kie** |
| [![Invitation on striped linen beside fresh tomatoes and basil](../examples/shopify-product-photos/lifestyle.jpg)](../examples/shopify-product-photos/lifestyle.jpg) | [![Overhead view of the invitation on a linen table setting](../examples/shopify-product-photos/flat-lay.jpg)](../examples/shopify-product-photos/flat-lay.jpg) |

We used a different provider for each example to test all three. **You only need one account.** Every provider supports every shot style.

## Install

With Node.js 22.20 or newer, run this in your project folder and select your agent.

```sh
npx skills add TryCreatorPro/skills --skill shopify-product-photos
```

Use Python 3.10 or newer. Ask your agent to install [Pillow and Requests](requirements.txt) in a virtual environment. No Shopify login is needed.

## Choose a provider

Create a key with the provider you already use. Each photo is a paid request. The skill sends your references and instructions to that provider. Planning is free.

| Account | Environment variable | How it receives the photos |
| --- | --- | --- |
| [PoYo](https://poyo.ai/dashboard/api-key) | `POYO_API_KEY` | PoYo file upload |
| [fal](https://fal.ai/dashboard/keys) | `FAL_KEY` | Embedded in the request |
| [Kie](https://kie.ai/api-key) | `KIE_API_KEY` | Kie file upload |

Set the variable in your agent's environment. Keep keys out of chat and project files. If you start your agent from Bash or Zsh, run the line for your provider, paste your key at the hidden prompt, then launch your agent in that same terminal.

```sh
# PoYo
printf 'PoYo key: ' && read -rs POYO_API_KEY && export POYO_API_KEY && printf '\n'
# fal
printf 'fal key: ' && read -rs FAL_KEY && export FAL_KEY && printf '\n'
# Kie
printf 'Kie key: ' && read -rs KIE_API_KEY && export KIE_API_KEY && printf '\n'
```

## Try it

Save one to ten photos of the same item as JPG, PNG or WebP files, up to 10 MB each. Replace the filenames and provider in these prompts.

**Printable invitation**

> Use Shopify Product Photos with PoYo. Turn invitation.png into a 5 × 7 inch stationery mockup. Make a clean main image, a lifestyle scene and an overhead flat lay. Use striped linen, tomatoes and basil around the edges for the styled photos. Keep the printed text unchanged. Show me the plan and cost first.

**Physical product**

> Use fal to turn front.jpg and label.jpg into two square Shopify photos of my candle. Make one clean studio shot and one on a walnut bedside table in morning light. Keep the label legible and check the wording against the original.

**Clothing**

> Use Kie to make a 4:5 on-model photo and a close-up of the embroidered pocket from jacket.png. Keep the fabric color and stitching consistent. Give me alt text for both.

Check the results against your originals before publishing. AI can change small lettering and product details. For digital downloads, identify the photos as mockups so shoppers know what they receive.

[Browse all skills](../README.md)

---

Want to make videos without the command line? Try [Creator Pro](https://trycreatorpro.com/).
