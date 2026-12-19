import json, math, os
import numpy as np
import soundfile as sf
from scenes import scene

OUT = "creative-previews"
os.makedirs(OUT, exist_ok=True)
os.makedirs(os.path.join(OUT, "voices"), exist_ok=True)
os.makedirs(os.path.join(OUT, "sounds"), exist_ok=True)
os.makedirs(os.path.join(OUT, "art"), exist_ok=True)

TEXT = "Welcome to Lorks-s. Here is a quick voice and sound style preview."
MODEL = "models/sherpa-onnx-supertonic-3-tts-int8-2026-05-11"

def make_tts():
    import sherpa_onnx as s
    cfg = s.OfflineTtsConfig(model=s.OfflineTtsModelConfig(
        supertonic=s.OfflineTtsSupertonicModelConfig(
            duration_predictor=f"{MODEL}/duration_predictor.int8.onnx",
            text_encoder=f"{MODEL}/text_encoder.int8.onnx",
            vector_estimator=f"{MODEL}/vector_estimator.int8.onnx",
            vocoder=f"{MODEL}/vocoder.int8.onnx",
            tts_json=f"{MODEL}/tts.json",
            unicode_indexer=f"{MODEL}/unicode_indexer.bin",
            voice_style=f"{MODEL}/voice.bin"),
        num_threads=2, provider="cpu"))
    return s.OfflineTts(cfg)

def write_sound_design(sr=24000):
    duration = 12
    t = np.arange(sr * duration, dtype=np.float32) / sr
    beds = {
        "ambient": 0.10*np.sin(2*np.pi*110*t) + 0.035*np.sin(2*np.pi*164.81*t) + 0.02*np.sin(2*np.pi*220*t),
        "pulse": 0.075*np.sin(2*np.pi*(82+1.5*np.sin(2*np.pi*0.25*t))*t) + 0.035*np.sin(2*np.pi*164*t),
        "cinematic": 0.07*np.sin(2*np.pi*55*t) + 0.04*np.sin(2*np.pi*82.41*t) + 0.025*np.sin(2*np.pi*123.47*t)
    }
    for name, x in beds.items():
        fade = np.minimum(1, np.minimum(t/0.8, (duration-t)/1.0))
        sf.write(f"{OUT}/sounds/music-bed-{name}.wav", (x*fade).astype(np.float32), sr)
    specs = {"whoosh": (180, 900, .55), "pop": (1200, 180, .12), "impact": (95, 42, .32),
             "riser": (140, 1200, 1.0), "chime": (880, 1320, .5)}
    for name, (f0, f1, dur) in specs.items():
        n = int(sr*dur); tt = np.arange(n, dtype=np.float32)/sr
        freq = f0 + (f1-f0)*(tt/max(dur, .001))
        phase = 2*np.pi*np.cumsum(freq)/sr
        env = np.sin(np.pi*np.minimum(1, tt/dur))**2
        wave = np.sin(phase)*env
        if name in ("whoosh", "impact"):
            rng = np.random.default_rng(42)
            wave += rng.normal(0, .12, n).astype(np.float32)*env
        sf.write(f"{OUT}/sounds/sfx-{name}.wav", (wave*.25).astype(np.float32), sr)

def main():
    engine = make_tts()
    voice_manifest = []
    for speaker in range(6):
        for speed in (0.92, 1.0, 1.08):
            audio = engine.generate(TEXT, sid=speaker, speed=speed)
            samples = np.asarray(audio.samples, dtype=np.float32)
            path = f"{OUT}/voices/voice-{speaker}-speed-{speed:.2f}.wav"
            sf.write(path, samples, audio.sample_rate)
            voice_manifest.append({"file": path, "speaker_id": speaker, "speed": speed,
                                   "duration_seconds": round(len(samples)/audio.sample_rate, 2)})
    names = ["hook", "weight", "bowwave", "secondwave", "cancel", "design"]
    art_manifest = []
    for name in names:
        path = f"{OUT}/art/art-{name}.png"
        scene(name).save(path)
        art_manifest.append({"file": path, "style_id": name})
    write_sound_design()
    manifest = {
      "notice": "Original synthetic audition pack. Pick favorites before production defaults are changed.",
      "voice_samples": voice_manifest,
      "art_samples": art_manifest,
      "sound_samples": [
        {"file": f"{OUT}/sounds/music-bed-{x}.wav", "type": "music_bed", "style": x}
        for x in ("ambient", "pulse", "cinematic")
      ] + [
        {"file": f"{OUT}/sounds/sfx-{x}.wav", "type": "sound_effect", "style": x}
        for x in ("whoosh", "pop", "impact", "riser", "chime")
      ]
    }
    with open(f"{OUT}/manifest.json", "w") as f:
        json.dump(manifest, f, indent=2)
    print("Creative audition pack created:", len(voice_manifest), "voice samples,", len(art_manifest), "art samples, 8 sound samples.")

if __name__ == "__main__":
    main()
