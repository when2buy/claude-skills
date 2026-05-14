#!/bin/bash
# v3: absolute destination path baked into prompt + session-id tracking.
set -euo pipefail

PROMPTS_FILE="${1:?Usage: $0 <prompts.jsonl> [--workers N]}"
WORKERS=4
shift
while [[ $# -gt 0 ]]; do
  case "$1" in
    --workers|-w) WORKERS="$2"; shift 2;;
    *) shift;;
  esac
done

TIMESTAMP=$(date +%Y%m%d_%H%M%S)
OUTPUT_DIR="$HOME/gptimage/outputs/batch_${TIMESTAMP}_v3"
mkdir -p "$OUTPUT_DIR"
RESULTS="$OUTPUT_DIR/results.jsonl"
LOCK="$OUTPUT_DIR/.lock"

TOTAL=$(wc -l < "$PROMPTS_FILE")
echo "=== v3 generator ==="
echo "Output: $OUTPUT_DIR"
echo "Workers: $WORKERS"
echo "Total: $TOTAL"

gen_one() {
  local line="$1" idx="$2" total="$3" out_dir="$4"
  local id=$(echo "$line" | python3 -c "import json,sys; print(json.load(sys.stdin)['id'])")
  local prompt=$(echo "$line" | python3 -c "import json,sys; print(json.load(sys.stdin)['prompt'])")
  local dest="${out_dir}/${id}.png"
  local log="${out_dir}/${id}.codex.log"

  # Full instruction: generate, then save to the absolute destination.
  local full_prompt="Use the image_gen tool to generate an image with the EXACT prompt below, then SAVE the generated image file to the ABSOLUTE path ${dest} (overwrite if it already exists). Do not save anywhere else. Do not skip saving.

PROMPT: ${prompt}"

  echo "[${idx}/${total}] START: $id"
  local pre_list=$(ls -1d ~/.codex/generated_images/*/ 2>/dev/null | sort)
  local start_ns=$(date +%s%N)
  codex exec --skip-git-repo-check \
    -c 'approval_policy="on-failure"' \
    -c "sandbox_permissions=[\"disk-full-read-access\",\"disk-full-write-access\"]" \
    --add-dir "$out_dir" \
    "$full_prompt" < /dev/null > "$log" 2>&1 || true
  local end_ns=$(date +%s%N)
  local elapsed_ms=$(( (end_ns - start_ns) / 1000000 ))
  local session_id=$(grep -oE 'session id: [a-f0-9-]+' "$log" | head -1 | sed 's/session id: //')

  local status="success" fsize=0
  if [ -f "$dest" ]; then
    fsize=$(stat -c%s "$dest")
  else
    # Fallback: diff session dirs → pick worker's OWN new session
    local post_list=$(ls -1d ~/.codex/generated_images/*/ 2>/dev/null | sort)
    local new_dir=$(comm -13 <(echo "$pre_list") <(echo "$post_list") | tail -1)
    if [ -n "$new_dir" ] && [ -d "$new_dir" ]; then
      local img=$(ls -t "$new_dir"/*.png 2>/dev/null | head -1)
      if [ -n "$img" ]; then
        cp "$img" "$dest"
        fsize=$(stat -c%s "$dest")
        status="fallback_copy_from_${new_dir##*/}"
      else
        status="no_image_in_new_session_${new_dir##*/}"
      fi
    else
      status="no_new_session_dir"
    fi
  fi

  echo "[${idx}/${total}] DONE: $id ${elapsed_ms}ms status=${status} session=${session_id:-?} size=${fsize}"

  (
    flock 200
    python3 -c "import json; print(json.dumps({'id':'$id','time_ms':$elapsed_ms,'status':'$status','session_id':'${session_id:-}','file_size':$fsize}))" >> "$RESULTS"
  ) 200>"$LOCK"
}
export -f gen_one

idx=0
while IFS= read -r line; do
  idx=$((idx+1))
  gen_one "$line" "$idx" "$TOTAL" "$OUTPUT_DIR" &
  while [ "$(jobs -rp | wc -l)" -ge "$WORKERS" ]; do sleep 0.5; done
done < "$PROMPTS_FILE"
wait

echo "=== Complete ==="
ls "$OUTPUT_DIR"/*.png 2>/dev/null | wc -l
