import json, os, subprocess, sys, datetime
import numpy as np, soundfile as sf, sherpa_onnx as s
M = "models/sherpa-onnx-supertonic-3-tts-int8-2026-05-11"
QUEUE = "queue.json"
OUT = "out"

def tts():
    cfg = s.OfflineTtsConfig(model=s.OfflineTtsModelConfig(
        supertonic=s.OfflineTtsSupertonicModelConfig(
            duration_predictor=f"{M}/duration_predictor.int8.onnx",
            text_encoder=f"{M}/text_encoder.int8.onnx",
            vector_estimator=f"{M}/vector_estimator.int8.onnx",
            vocoder=f"{M}/vocoder.int8.onnx",
            tts_json=f"{M}/tts.json",
            unicode_indexer=f"{M}/unicode_indexer.bin",
            voice_style=f"{M}/voice.bin"),
        num_threads=2, provider="cpu"))
    return s.OfflineTts(cfg)

def next_item():
    q = json.load(open(QUEUE))
    if not q["items"]:
        sys.exit("queue empty: add items to queue.json")
    return q, q["items"][0]

def main():
    q, item = next_item()
    os.makedirs(OUT, exist_ok=True)
    engine = tts(); sr = engine.sample_rate; gap = np.zeros(int(0.18 * sr), dtype=np.float32)
    chunks, timing, t = [], [], 0.0
    for seg in item["segments"]:
        a = engine.generate(seg, sid=item.get("speaker", 3), speed=1.0)
        x = np.array(a.samples, dtype=np.float32)
        timing.append((seg, t, len(x) / sr)); t += len(x) / sr + 0.18
        chunks += [x, gap]
    wav = os.path.join(OUT, "voice.wav")
    sf.write(wav, np.concatenate(chunks), sr)
    print("voice seconds", round(t, 2))
    # visuals: one still per segment from item["frames"] (PNG paths in repo) rendered by ffmpeg
    name = item["id"]
    mp4 = os.path.join(OUT, f"{name}.mp4")
    subprocess.run(["python", "render.py", name, wav, json.dumps(timing), mp4], check=True)
    print("rendered", mp4)
    # upload step is NOT yet verified end-to-end; see UPLOAD.md before enabling
    if os.environ.get("ENABLE_UPLOAD") == "1":
        subprocess.run(["python", "upload.py", mp4, item["title"], item["description"]], check=True)
    q["items"] = q["items"][1:]; q.setdefault("done", []).append({"id": name, "date": datetime.date.today().isoformat()})
    json.dump(q, open(QUEUE, "w"), indent=1)

if __name__ == "__main__":
    main()
