#!/bin/bash
# GPT Image Generation via Codex CLI
# Usage: ./generate.sh "prompt" output_filename.png
#
# This uses Codex's built-in image_gen tool (backed by GPT Image model)
# Auth is handled by Codex's ChatGPT login — no OPENAI_API_KEY needed!

PROMPT="$1"
OUTPUT="$2"

if [ -z "$PROMPT" ] || [ -z "$OUTPUT" ]; then
    echo "Usage: $0 \"prompt\" output_filename.png"
    exit 1
fi

OUTPUT_DIR="$(cd "$(dirname "$OUTPUT")" 2>/dev/null && pwd)/$(basename "$OUTPUT")"
if [ -z "$OUTPUT_DIR" ]; then
    OUTPUT_DIR="/home/colligo/gptimage/outputs/$(basename "$OUTPUT")"
fi

echo "Generating: $PROMPT"
echo "Output: $OUTPUT_DIR"

# Run codex exec to generate image
RESULT=$(codex exec --json --skip-git-repo-check --ephemeral \
    -C /home/colligo/gptimage \
    "Use the built-in image_gen tool to generate this image: ${PROMPT}. Do NOT use CLI fallback or scripts. Just generate with the built-in tool." \
    2>&1)

# Find the most recently generated image
LATEST=$(find /home/colligo/.codex/generated_images -name "*.png" -mmin -3 -type f 2>/dev/null | sort -r | head -1)

if [ -n "$LATEST" ]; then
    mkdir -p "$(dirname "$OUTPUT_DIR")"
    cp "$LATEST" "$OUTPUT_DIR"
    echo "✓ Saved to: $OUTPUT_DIR ($(du -h "$OUTPUT_DIR" | cut -f1))"
else
    echo "✗ No image found. Codex output:"
    echo "$RESULT" | tail -5
    exit 1
fi
