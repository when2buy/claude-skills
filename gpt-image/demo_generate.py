#!/usr/bin/env python3
"""
GPT Image Generation & Editing Demo
Uses OpenAI's gpt-image-1 model (the "GPT Image" model available via API)

Usage:
  export OPENAI_API_KEY="sk-..."
  python demo_generate.py
"""

import os
import base64
import time
from pathlib import Path
from openai import OpenAI

OUTPUT_DIR = Path(__file__).parent / "outputs"
OUTPUT_DIR.mkdir(exist_ok=True)

# You can also pass api_key= directly
client = OpenAI()

MODEL = "gpt-image-1"  # The GPT image model available via API


def save_image(b64_data: str, filename: str) -> str:
    """Save base64 image data to file."""
    path = OUTPUT_DIR / filename
    path.write_bytes(base64.b64decode(b64_data))
    print(f"  Saved: {path}")
    return str(path)


def demo_1_text_to_image():
    """Basic text-to-image generation."""
    print("\n=== Demo 1: Text-to-Image Generation ===")

    prompts = [
        {
            "prompt": (
                "A hyper-realistic photograph of a glass sphere sitting on a wooden table, "
                "reflecting a sunset beach scene. The sphere acts as a lens, inverting the "
                "background. Shot with a macro lens, shallow depth of field."
            ),
            "name": "glass_sphere",
        },
        {
            "prompt": (
                "Isometric 3D render of a tiny cozy Japanese ramen shop at night. "
                "Warm light spilling from windows, steam rising from the kitchen, "
                "a small cat sitting outside. Miniature tilt-shift style, highly detailed."
            ),
            "name": "ramen_shop",
        },
        {
            "prompt": (
                "An oil painting in the style of the Dutch Golden Age masters showing "
                "a programmer's desk with a mechanical keyboard, multiple monitors showing code, "
                "a coffee cup, and dramatic Rembrandt lighting from a window on the left."
            ),
            "name": "programmer_dutch_painting",
        },
    ]

    for item in prompts:
        print(f"\n  Generating: {item['name']}...")
        t0 = time.time()
        response = client.images.generate(
            model=MODEL,
            prompt=item["prompt"],
            n=1,
            size="1024x1024",
            quality="high",
        )
        elapsed = time.time() - t0
        save_image(response.data[0].b64_json, f"gen_{item['name']}.png")
        print(f"  Time: {elapsed:.1f}s")


def demo_2_transparent_background():
    """Generate image with transparent background (useful for stickers, icons)."""
    print("\n=== Demo 2: Transparent Background ===")

    prompt = (
        "A cute cartoon dragon mascot holding a laptop, kawaii style, "
        "clean vector illustration, no background"
    )
    print(f"  Generating dragon mascot with transparent bg...")
    t0 = time.time()
    response = client.images.generate(
        model=MODEL,
        prompt=prompt,
        n=1,
        size="1024x1024",
        quality="high",
        background="transparent",
        output_format="png",
    )
    elapsed = time.time() - t0
    save_image(response.data[0].b64_json, "gen_dragon_transparent.png")
    print(f"  Time: {elapsed:.1f}s")


def demo_3_different_sizes():
    """Generate in different aspect ratios."""
    print("\n=== Demo 3: Different Sizes / Aspect Ratios ===")

    sizes = [
        ("1024x1024", "square"),
        ("1536x1024", "landscape"),
        ("1024x1536", "portrait"),
    ]

    prompt = (
        "A majestic mountain landscape with a lake in the foreground, "
        "aurora borealis in the sky, photorealistic"
    )

    for size, label in sizes:
        print(f"  Generating {label} ({size})...")
        t0 = time.time()
        response = client.images.generate(
            model=MODEL,
            prompt=prompt,
            n=1,
            size=size,
            quality="high",
        )
        elapsed = time.time() - t0
        save_image(response.data[0].b64_json, f"gen_aurora_{label}.png")
        print(f"  Time: {elapsed:.1f}s")


def demo_4_text_rendering():
    """GPT Image models are much better at rendering text in images."""
    print("\n=== Demo 4: Text Rendering (GPT Image specialty) ===")

    prompt = (
        'A professional movie poster for a film called "NEURAL DREAMS". '
        'The title "NEURAL DREAMS" is displayed prominently at the top in '
        "elegant chrome metallic text. Below is a futuristic cityscape at night "
        "with neural network patterns in the sky. At the bottom in smaller text: "
        '"Coming Summer 2025". Dark blue and cyan color palette.'
    )
    print("  Generating movie poster with text...")
    t0 = time.time()
    response = client.images.generate(
        model=MODEL,
        prompt=prompt,
        n=1,
        size="1024x1536",  # portrait for poster
        quality="high",
    )
    elapsed = time.time() - t0
    save_image(response.data[0].b64_json, "gen_movie_poster.png")
    print(f"  Time: {elapsed:.1f}s")


def demo_5_complex_scene():
    """Complex scene with multiple elements and specific spatial relationships."""
    print("\n=== Demo 5: Complex Scene Composition ===")

    prompt = (
        "A photorealistic top-down flat lay photograph of a creative workspace: "
        "In the center, an open sketchbook with pencil drawings of robots. "
        "Top-left: a cup of matcha latte with latte art. "
        "Top-right: a pair of wireless earbuds in their case. "
        "Bottom-left: three colored pencils (red, blue, yellow) arranged diagonally. "
        "Bottom-right: a small succulent plant in a terracotta pot. "
        "The surface is a light oak wood desk. "
        "Natural soft lighting from above, Instagram style."
    )
    print("  Generating complex flat lay scene...")
    t0 = time.time()
    response = client.images.generate(
        model=MODEL,
        prompt=prompt,
        n=1,
        size="1024x1024",
        quality="high",
    )
    elapsed = time.time() - t0
    save_image(response.data[0].b64_json, "gen_flatlay_workspace.png")
    print(f"  Time: {elapsed:.1f}s")


if __name__ == "__main__":
    print("GPT Image Generation Demo")
    print(f"Model: {MODEL}")
    print(f"Output directory: {OUTPUT_DIR}")

    # Run all demos
    demo_1_text_to_image()
    demo_2_transparent_background()
    demo_3_different_sizes()
    demo_4_text_rendering()
    demo_5_complex_scene()

    print("\n\nAll demos complete! Check the outputs/ directory.")
    print(f"Files generated in: {OUTPUT_DIR}")
