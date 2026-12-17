# shorts-bot

Daily pipeline: takes the next item from `queue.json`, voices it with Supertonic 3 (sherpa-onnx), renders a vertical MP4, and (when enabled) uploads it to YouTube as Public through Composio.

## Setup
1. Add repo secret `COMPOSIO_API_KEY` (Settings -> Secrets and variables -> Actions).
2. Enable upload only after UPLOAD.md is verified: set env `ENABLE_UPLOAD=1`.
3. Add items to `queue.json` (the daily run consumes one).

## Limits
- The queue is the content source. Trend discovery is not automated here; add topics you choose.
- `render.py` and `upload.py` are not yet written; the first daily run will fail until they are.
