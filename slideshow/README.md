# Slideshow

Turn a topic or a folder of photos into a swipeable Instagram carousel or TikTok photo post. Your agent pitches three opening lines, picks one and makes the next slide answer it. You get numbered JPEGs ready to upload in order.

## Examples

Three five-slide stories. Select any image to see it full size. Each plan includes the alternate hooks and photography directions. The photos were generated with Nano Banana 2.1. Captions use the bundled TikTok Sans font and are rendered locally.

### The coffee mug trick

| 1 | 2 | 3 | 4 | 5 |
| --- | --- | --- | --- | --- |
| [![The coffee mug trick, slide 1](../examples/slideshow/potatoes/01.jpg)](../examples/slideshow/potatoes/01.jpg) | [![The coffee mug trick, slide 2](../examples/slideshow/potatoes/02.jpg)](../examples/slideshow/potatoes/02.jpg) | [![The coffee mug trick, slide 3](../examples/slideshow/potatoes/03.jpg)](../examples/slideshow/potatoes/03.jpg) | [![The coffee mug trick, slide 4](../examples/slideshow/potatoes/04.jpg)](../examples/slideshow/potatoes/04.jpg) | [![The coffee mug trick, slide 5](../examples/slideshow/potatoes/05.jpg)](../examples/slideshow/potatoes/05.jpg) |

[View the slide plan](../examples/slideshow/potatoes/deck.json)

### The ceiling light test

| 1 | 2 | 3 | 4 | 5 |
| --- | --- | --- | --- | --- |
| [![The ceiling light test, slide 1](../examples/slideshow/lighting/01.jpg)](../examples/slideshow/lighting/01.jpg) | [![The ceiling light test, slide 2](../examples/slideshow/lighting/02.jpg)](../examples/slideshow/lighting/02.jpg) | [![The ceiling light test, slide 3](../examples/slideshow/lighting/03.jpg)](../examples/slideshow/lighting/03.jpg) | [![The ceiling light test, slide 4](../examples/slideshow/lighting/04.jpg)](../examples/slideshow/lighting/04.jpg) | [![The ceiling light test, slide 5](../examples/slideshow/lighting/05.jpg)](../examples/slideshow/lighting/05.jpg) |

[View the slide plan](../examples/slideshow/lighting/deck.json)

### The oversized shirt

| 1 | 2 | 3 | 4 | 5 |
| --- | --- | --- | --- | --- |
| [![The oversized shirt, slide 1](../examples/slideshow/style/01.jpg)](../examples/slideshow/style/01.jpg) | [![The oversized shirt, slide 2](../examples/slideshow/style/02.jpg)](../examples/slideshow/style/02.jpg) | [![The oversized shirt, slide 3](../examples/slideshow/style/03.jpg)](../examples/slideshow/style/03.jpg) | [![The oversized shirt, slide 4](../examples/slideshow/style/04.jpg)](../examples/slideshow/style/04.jpg) | [![The oversized shirt, slide 5](../examples/slideshow/style/05.jpg)](../examples/slideshow/style/05.jpg) |

[View the slide plan](../examples/slideshow/style/deck.json)

## Install

With Node.js 22.20 or newer, run this in your project and choose your agent.

```sh
npx skills add TryCreatorPro/skills --skill slideshow
```

Ask your agent to install the [dependencies](requirements.txt) with Python 3.10 or newer.

## Try it

> Use the Slideshow skill with my five photos from the kitchen folder. Make an Instagram carousel about the trick behind these crispy potatoes. Give me three opening options, pick the best and show the technique on slide two. Keep everything local.

> Use the Slideshow skill with fal to make five images about making a rental feel cozy at night. Open on the finished room, then show the same room with just the overhead light on. Keep the furniture consistent. Show me the hooks, plan and estimated price before generating.

## Costs and privacy

With your own photos, cropping and captions run locally for free. For generated images, set FAL_KEY from the [fal dashboard](https://fal.ai/dashboard/keys). Each new shot costs one Nano Banana 2.1 request. A five-image deck at the default 2K needs five requests. Rewriting captions on cached images is free.

If you prefer Kie (KIE_API_KEY) or PoYo (POYO_API_KEY), name the provider. Only the selected provider receives the image prompts and references. By default, later generated shots use the first clean image as a reference, even when that image is your own photo. Ask your agent to disable cover matching if needed.

[Browse all skills](../README.md)

---

Want to make videos without the command line? Try [Creator Pro](https://trycreatorpro.com/).
