# GPT Image — Free Image Generation via Codex CLI

Generate images for free using Codex CLI's built-in `image_gen` tool (backed by `gpt-image-1.5`). No API key needed — uses ChatGPT OAuth login.

## Quick Start

### Single Image (text-to-image)
```bash
codex exec --skip-git-repo-check \
  -c 'approval_policy="on-failure"' \
  "Use the image_gen tool to generate an image with this exact prompt: 'A cute robot reading a newspaper on a park bench, watercolor style'" \
  < /dev/null
```
Output lands in `~/.codex/generated_images/<session-id>/`.

### Image Editing (with reference)
```bash
REF_IMG="/path/to/reference.jpg"
DEST="/path/to/output.png"

codex exec --skip-git-repo-check \
  -c 'approval_policy="on-failure"' \
  -c 'sandbox_permissions=["disk-full-read-access","disk-full-write-access"]' \
  --add-dir "$(dirname $DEST)" \
  "First, look at the reference image at ${REF_IMG}. Then use the image_gen tool to generate: 'A photorealistic lifestyle shot of [describe product from reference] on a wooden workbench in a warm-lit workshop'. Save to ${DEST}" < /dev/null
```

### Batch Generation (parallel, recommended)
```bash
# Create prompts file
cat > prompts.jsonl <<EOF
{"id": "sunset_cat", "prompt": "A cat watching sunset on a rooftop, anime style"}
{"id": "robot_chef", "prompt": "A robot cooking in a kitchen, watercolor"}
EOF

# Run with 4 workers (~3.3x speedup)
./parallel_generate_v3.sh prompts.jsonl --workers 4

# Output: ~/gptimage/outputs/batch_<timestamp>/
```

## Available Scripts

| Script | Purpose |
|--------|---------|
| `parallel_generate_v3.sh` | **Recommended** — batch parallel generation, race-condition-free |
| `generate.sh` | Single-image wrapper |
| `demo_generate.py` | OpenAI API demos (text-to-image, transparent bg, sizes) |
| `demo_edit.py` | OpenAI API image editing (style transfer, inpainting, masks) |
| `demo_quick.py` | API key verification test |

## Critical Details

1. **Always `< /dev/null`** — required when running codex exec from scripts
2. **Don't specify `-m` model flag** — default works; `-m gpt-4o` fails with ChatGPT auth
3. **Use v3 script** — v1 `parallel_generate.sh` has a concurrency race condition
4. **`--add-dir`** — needed for writing to custom output paths
5. **sandbox_permissions** — needed for reading reference images
6. **Image models**: `gpt-image-1.5` (newest), `gpt-image-1`, `gpt-image-1-mini`

## Performance

| Workers | 8 Images Wall Time | Speedup |
|---------|-------------------|---------|
| 1 (sequential) | ~7 min | 1x |
| 4 (parallel) | ~2 min | 3.3x |

Average per image: ~50s (overhead from codex process startup).

## Cost

**$0** — uses ChatGPT subscription OAuth, no per-image charge.

Compare: OpenAI API = $0.04/image (standard) to $0.19/image (HD 1536x1536).

## Architecture

```
prompts.jsonl
  → parallel_generate_v3.sh (N workers)
    → codex exec (per worker, < /dev/null)
      → Codex CLI (gpt-5.4 + built-in image_gen skill)
        → gpt-image-1.5
          → PNG in ~/.codex/generated_images/
      → copy to outputs/batch_<ts>/<id>.png (absolute path in prompt)
  → results.jsonl (timing per image)
```

## Alternative: OpenAI API (if you have a key)

Faster (~10s/image) but costs money. See `demo_generate.py` and `demo_edit.py`.

```python
from openai import OpenAI
import base64
from pathlib import Path

client = OpenAI()  # needs OPENAI_API_KEY

response = client.images.generate(
    model="gpt-image-1",
    prompt="your prompt here",
    n=1, size="1024x1024", quality="high",
)
Path("out.png").write_bytes(base64.b64decode(response.data[0].b64_json))
```

### API Image Editing (inpainting)
```python
response = client.images.edit(
    model="gpt-image-1",
    image=open("input.png", "rb").read(),
    mask=open("mask.png", "rb").read(),   # optional
    prompt="Replace the background with a sunset beach",
    n=1, size="1024x1024",
)
```

### Transparent Background
```python
response = client.images.generate(
    model="gpt-image-1",
    prompt="A product shot of headphones, no background",
    background="transparent", output_format="png",
    n=1, size="1024x1024", quality="high",
)
```
