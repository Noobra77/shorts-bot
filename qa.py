import json, os, subprocess, sys

def run(args):
    return subprocess.run(args, check=True, capture_output=True, text=True)

def inspect(path):
    if not os.path.isfile(path) or os.path.getsize(path) < 100_000:
        raise RuntimeError(f"Missing or suspiciously small render: {path}")
    meta = json.loads(run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", path]).stdout)
    video = next((s for s in meta.get("streams", []) if s.get("codec_type") == "video"), None)
    audio = next((s for s in meta.get("streams", []) if s.get("codec_type") == "audio"), None)
    if not video:
        raise RuntimeError(f"No video stream: {path}")
    if not audio:
        raise RuntimeError(f"No audio stream: {path}")
    width, height = int(video.get("width", 0)), int(video.get("height", 0))
    if (width, height) != (1080, 1920):
        raise RuntimeError(f"Expected 1080x1920 vertical video, got {width}x{height}")
    rate = video.get("avg_frame_rate", "0/1")
    n, d = (int(x) for x in rate.split("/"))
    fps = n / max(d, 1)
    if fps < 24:
        raise RuntimeError(f"Frame rate too low: {fps:.2f} fps")
    duration = float(meta.get("format", {}).get("duration", 0))
    if duration < 3 or duration > 180:
        raise RuntimeError(f"Unexpected duration: {duration:.2f}s")
    # Full decode catches truncated or corrupt frames/audio before artifact delivery.
    run(["ffmpeg", "-v", "error", "-i", path, "-f", "null", "-"])
    return {"file": path, "bytes": os.path.getsize(path), "width": width, "height": height,
            "fps": round(fps, 3), "duration_seconds": round(duration, 2),
            "video_codec": video.get("codec_name"), "audio_codec": audio.get("codec_name"),
            "status": "passed"}

def main():
    files = sys.argv[1:]
    if not files:
        raise SystemExit("Usage: python qa.py out/*.mp4")
    reports = [inspect(p) for p in files if os.path.isfile(p)]
    if not reports:
        raise SystemExit("No rendered MP4 files found")
    os.makedirs("out", exist_ok=True)
    with open("out/qa-report.json", "w") as f:
        json.dump(reports, f, indent=2)
    print(json.dumps(reports, indent=2))

if __name__ == "__main__":
    main()
