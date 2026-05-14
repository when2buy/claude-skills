#!/usr/bin/env python3
"""
GPT Image Editing Demo — Complex image editing capabilities

This demonstrates:
1. Style transfer (no mask needed)
2. Inpainting with mask
3. Multi-image blending (GPT image model can take multiple input images)
4. Background replacement

Usage:
  export OPENAI_API_KEY="sk-..."
  python demo_edit.py
"""

import os
import io
import base64
import time
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from openai import OpenAI

OUTPUT_DIR = Path(__file__).parent / "outputs"
OUTPUT_DIR.mkdir(exist_ok=True)

client = OpenAI()
MODEL = "gpt-image-1"


def save_image(b64_data: str, filename: str) -> str:
    path = OUTPUT_DIR / filename
    path.write_bytes(base64.b64decode(b64_data))
    print(f"  Saved: {path}")
    return str(path)


def create_test_image(width=1024, height=1024, description="test") -> bytes:
    """Create a simple test image for editing demos."""
    img = Image.new("RGB", (width, height), color=(135, 206, 235))  # sky blue
    draw = ImageDraw.Draw(img)

    # Draw a simple scene: green ground, yellow sun, brown house
    # Ground
    draw.rectangle([0, height * 2 // 3, width, height], fill=(34, 139, 34))
    # Sun
    draw.ellipse([width - 200, 30, width - 50, 180], fill=(255, 215, 0))
    # House body
    hx, hy = width // 3, height // 2
    draw.rectangle([hx, hy, hx + 300, height * 2 // 3], fill=(139, 69, 19))
    # Roof
    draw.polygon([(hx - 20, hy), (hx + 150, hy - 120), (hx + 320, hy)], fill=(178, 34, 34))
    # Door
    draw.rectangle([hx + 120, hy + 60, hx + 180, height * 2 // 3], fill=(101, 67, 33))
    # Windows
    draw.rectangle([hx + 30, hy + 30, hx + 90, hy + 80], fill=(173, 216, 230))
    draw.rectangle([hx + 210, hy + 30, hx + 270, hy + 80], fill=(173, 216, 230))

    buf = io.BytesIO()
    img.save(buf, format="PNG")
    # Also save for reference
    img.save(OUTPUT_DIR / f"input_{description}.png")
    print(f"  Created test image: input_{description}.png")
    return buf.getvalue()


def create_mask(width=1024, height=1024, region="sky") -> bytes:
    """Create a mask image. Alpha=0 (transparent) = area to edit."""
    # Start with fully opaque (don't edit)
    mask = Image.new("RGBA", (width, height), (0, 0, 0, 255))
    draw = ImageDraw.Draw(mask)

    if region == "sky":
        # Make sky area transparent (editable)
        draw.rectangle([0, 0, width, height * 2 // 3], fill=(0, 0, 0, 0))
    elif region == "ground":
        # Make ground area transparent (editable)
        draw.rectangle([0, height * 2 // 3, width, height], fill=(0, 0, 0, 0))
    elif region == "center":
        # Make center circle transparent (editable)
        cx, cy = width // 2, height // 2
        r = 200
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(0, 0, 0, 0))
    elif region == "right_half":
        draw.rectangle([width // 2, 0, width, height], fill=(0, 0, 0, 0))

    buf = io.BytesIO()
    mask.save(buf, format="PNG")
    mask.save(OUTPUT_DIR / f"mask_{region}.png")
    print(f"  Created mask: mask_{region}.png")
    return buf.getvalue()


def demo_1_style_transfer():
    """Style transfer - no mask, just re-imagine the image in a different style."""
    print("\n=== Demo 1: Style Transfer ===")

    test_img = create_test_image(description="house_scene")

    styles = [
        ("Van Gogh Starry Night style, with swirling skies and bold brushstrokes", "vangogh"),
        ("Japanese ukiyo-e woodblock print style, with flat colors and bold outlines", "ukiyoe"),
        ("Cyberpunk neon style, dark background with glowing neon lights", "cyberpunk"),
    ]

    for style_prompt, style_name in styles:
        print(f"\n  Applying style: {style_name}...")
        t0 = time.time()
        response = client.images.edit(
            model=MODEL,
            image=test_img,
            prompt=f"Transform this scene into {style_prompt}. Keep the same composition and elements.",
            n=1,
            size="1024x1024",
        )
        elapsed = time.time() - t0
        save_image(response.data[0].b64_json, f"edit_style_{style_name}.png")
        print(f"  Time: {elapsed:.1f}s")


def demo_2_inpainting():
    """Inpainting - replace masked region with new content."""
    print("\n=== Demo 2: Inpainting (Sky Replacement) ===")

    test_img = create_test_image(description="for_inpaint")
    sky_mask = create_mask(region="sky")

    edits = [
        ("A dramatic stormy sky with dark thunderclouds and lightning", "stormy_sky"),
        ("A beautiful sunset sky with orange, pink and purple gradient clouds", "sunset_sky"),
        ("A starry night sky with the Milky Way galaxy visible", "starry_sky"),
    ]

    for edit_prompt, edit_name in edits:
        print(f"\n  Inpainting: {edit_name}...")
        t0 = time.time()
        response = client.images.edit(
            model=MODEL,
            image=test_img,
            mask=sky_mask,
            prompt=edit_prompt,
            n=1,
            size="1024x1024",
        )
        elapsed = time.time() - t0
        save_image(response.data[0].b64_json, f"edit_inpaint_{edit_name}.png")
        print(f"  Time: {elapsed:.1f}s")


def demo_3_ground_replacement():
    """Replace the ground/foreground area."""
    print("\n=== Demo 3: Ground Replacement ===")

    test_img = create_test_image(description="for_ground")
    ground_mask = create_mask(region="ground")

    print("  Replacing ground with snow...")
    t0 = time.time()
    response = client.images.edit(
        model=MODEL,
        image=test_img,
        mask=ground_mask,
        prompt="Snow-covered ground with footprints, winter scene, frost on the edges",
        n=1,
        size="1024x1024",
    )
    elapsed = time.time() - t0
    save_image(response.data[0].b64_json, "edit_snow_ground.png")
    print(f"  Time: {elapsed:.1f}s")


def demo_4_object_insertion():
    """Insert objects into a specific region."""
    print("\n=== Demo 4: Object Insertion ===")

    test_img = create_test_image(description="for_object")
    center_mask = create_mask(region="center")

    print("  Inserting a fountain in the center...")
    t0 = time.time()
    response = client.images.edit(
        model=MODEL,
        image=test_img,
        mask=center_mask,
        prompt="A beautiful ornate stone water fountain with water flowing, garden style",
        n=1,
        size="1024x1024",
    )
    elapsed = time.time() - t0
    save_image(response.data[0].b64_json, "edit_fountain_insert.png")
    print(f"  Time: {elapsed:.1f}s")


def demo_5_background_removal():
    """Generate with transparent background - useful for product shots."""
    print("\n=== Demo 5: Transparent Background Generation ===")

    # Generate a product-style image directly with transparent bg
    print("  Generating product shot with transparent bg...")
    t0 = time.time()
    response = client.images.generate(
        model=MODEL,
        prompt=(
            "A sleek modern wireless headphone, matte black with rose gold accents, "
            "floating at a slight angle, product photography style, studio lighting, "
            "no background"
        ),
        n=1,
        size="1024x1024",
        quality="high",
        background="transparent",
        output_format="png",
    )
    elapsed = time.time() - t0
    save_image(response.data[0].b64_json, "gen_headphone_transparent.png")
    print(f"  Time: {elapsed:.1f}s")


if __name__ == "__main__":
    print("GPT Image Editing Demo")
    print(f"Model: {MODEL}")
    print(f"Output directory: {OUTPUT_DIR}")

    demo_1_style_transfer()
    demo_2_inpainting()
    demo_3_ground_replacement()
    demo_4_object_insertion()
    demo_5_background_removal()

    print("\n\nAll editing demos complete!")
    print(f"Files generated in: {OUTPUT_DIR}")
