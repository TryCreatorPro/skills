---
name: product-photos
description: Create listing photos from physical product references or mockups from printable artwork using Nano Banana 2.1 via fal by default. Use for catalog hero shots, on-model apparel, styled flat lays, detail crops and lifestyle scenes.
---

# Product Photos

Run from this skill directory with absolute paths. Use Python 3.10+ with `python -m pip install -r requirements.txt` in a virtual environment. This skill generates assets locally saved as JPEGs. It does not modify stores.

## Understand the listing

Inspect the references. Keep one SKU and colorway per run. Ask for an image if none was supplied. Use one to ten static JPG, PNG or WebP files up to 10 MB each. Ask which item is for sale if ambiguous.

- For physical products, use the clearest front view first. Include evidence for details, scale and side views. Preserve materials, finish, seams, printed claims, closures and quantity. Avoid unseen angles and invented features.
- For digital printables, put the flat design first and add `--artwork`. Describe its intended physical size, paper and orientation. Call the result a mockup. Make clear to shoppers which files are delivered and which props are illustrative.
- For a catalog, reuse one art direction, aspect ratio, background, framing and lighting across separate SKU runs. Use a quiet, realistic setting for the hero. Avoid plain white unless requested. For product-only views, keep people out of frame and peripheral decor clear of the product. Use the store's existing crop or default to 1:1 at 2K.

## Plan the shoot

Use fal by default for every shot. Use Kie or PoYo only when requested. If the selected key is missing, explain how to set it. Check only whether the environment variable is set. Never print keys. No automatic fallback.

| Provider | Key | Nano Banana 2.1 model |
| --- | --- | --- |
| fal | FAL_KEY | google/nano-banana-2.1/edit |
| Kie | KIE_API_KEY | nano-banana-2-1 |
| PoYo | POYO_API_KEY | nano-banana-2.1 |

```sh
python3 scripts/shoot.py /project/dress.jpg --provider fal \
  --product "Cobalt blue cotton midi sundress with white ric rac at the neckline and hem" \
  --gallery apparel --resolution 2K \
  --style "Warm afternoon light. Hero hanging against terracotta plaster, lifestyle on rumpled linen, on-model in a courtyard, flat lay on limestone, detail of the neckline trim, texture of the gathered waist. Only the on-model view has a person." \
  --out /project/dress-gallery

python3 scripts/shoot.py /project/lamp.jpg --provider fal \
  --product "Green fluted ceramic table lamp with a brass neck and pleated ivory shade" \
  --gallery product --resolution 1K \
  --style "Unlit on walnut in afternoon light for the hero, glowing bedside at dusk for lifestyle, arranged on linen for the flat lay. Focus on the brass neck for detail and the glaze for texture." \
  --out /project/lamp-gallery
```

For a full apparel gallery, use `--gallery apparel` (six photos, 4:5). Present hero, lifestyle, on-model, flat lay, detail and texture in that order. Use `--gallery product` for a standard five-photo set without the model (1:1). Describe the setting or feature for each shot so each one answers a different shopper question. Override the ratio to match the store. Only include a reverse view if the user supplies a back reference.

For a custom set, repeat `--shot` instead of using a gallery preset. Use `hero` for the main listing, `flat-lay` for an overhead composition, `detail` for a visible feature, `texture` for material or construction, `lifestyle` for context, or `on-model` for wearable items. Translate the user's visual preferences into `--style`. Use `--ratio` (1:1, 4:5, 3:4, 2:3, 16:9) and `--resolution` (1K, 2K, 4K). Use separate runs for alternate treatments.

Preview without `--execute`. Report the shots, number of new requests, estimated cost using current provider rates, and references that will be sent. Obtain authorization for uploads and charges before submitting. Each shot is one independent request using the original references. For larger catalogs review one SKU before scaling up.

## Generate and review

Repeat the chosen command with `--execute`. fal receives embedded image data. Kie and PoYo stage references through their upload services. Keep the output folder private. Resume the identical command in the same folder after interruption to reuse known jobs and completed photos. If a job ID is missing after submission, verify its status with the provider before any new paid attempt.

Compare each output at full size against the original, including spelling, logos, margins, quantities, color, fit, shadows and visible details. Reject misleading changes and report discrepancies. If exact print reproduction is critical, recommend a proof using the original artwork before publication. Deliver approved JPEGs in gallery order with short, factual alt text for each. Keep provider checkpoints out of store uploads.
