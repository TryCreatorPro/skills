"""Map the same two creative operations to each provider's model schema."""


def still(provider, prompt, aspect, reference=None):
    inputs = {"prompt": prompt, "resolution": "2K", "output_format": "png"}
    images = [reference] if reference else []
    if provider == "poyo":
        model = "nano-banana-pro-edit" if reference else "nano-banana-pro"
        inputs["size"] = aspect
        if reference:
            inputs["image_urls"] = images
    elif provider == "kie":
        model = "nano-banana-pro"
        inputs.update(aspect_ratio=aspect, image_input=images)
    elif provider == "fal":
        model = "fal-ai/nano-banana-pro" + ("/edit" if reference else "")
        inputs.update(aspect_ratio=aspect, num_images=1)
        if reference:
            inputs["image_urls"] = images
    else:
        raise ValueError("Unsupported image provider")
    return model, inputs


def animate(provider, prompt, aspect, seconds, resolution, anchor):
    model, field = {
        "fal": ("google/gemini-omni-flash/v1.2/image-to-video", "image_url"),
        "kie": ("google/gemini-omni-flash-1-2", "first_frame_url"),
        "poyo": ("gemini-omni-1.2-flash", "image_urls"),
    }[provider]
    return model, {
        "prompt": prompt, "duration": seconds, "resolution": resolution,
        "aspect_ratio": aspect, field: [anchor] if provider == "poyo" else anchor,
    }
