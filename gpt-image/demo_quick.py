#!/usr/bin/env python3
"""
Quick single-image demo — run this first to verify your API key works.

Usage:
  export OPENAI_API_KEY="sk-..."
  python demo_quick.py
"""

import base64
import time
from pathlib import Path
from openai import OpenAI

OUTPUT_DIR = Path(__file__).parent / "outputs"
OUTPUT_DIR.mkdir(exist_ok=True)

client = OpenAI()


def main():
    print("Quick GPT Image test...")
    print("Generating a single image to verify API access...\n")

    t0 = time.time()
    response = client.images.generate(
        model="gpt-image-1",
        prompt=(
            "A cute robot sitting on a park bench reading a newspaper, "
            "watercolor illustration style, warm autumn colors, "
            'with a small sign next to it that says "Hello World"'
        ),
        n=1,
        size="1024x1024",
        quality="high",
    )
    elapsed = time.time() - t0

    img_path = OUTPUT_DIR / "quick_test.png"
    img_path.write_bytes(base64.b64decode(response.data[0].b64_json))

    print(f"Success! Image saved to: {img_path}")
    print(f"Generation time: {elapsed:.1f}s")
    print(f"\nModel used: gpt-image-1")
    print(f"Response data keys: {[k for k in response.data[0].model_fields if getattr(response.data[0], k) is not None]}")


if __name__ == "__main__":
    main()
