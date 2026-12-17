import sys, json, subprocess, os
from scenes import scene

SCENES = ["hook", "weight", "bowwave", "secondwave", "cancel", "design"]
FPS = 30

def ass_time(t):
    h = int(t // 3600); m = int((t % 3600) // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"

def captions(timing, hook_text, path):
    lines = []
    for seg, start, dur in timing:
        words = seg.split(); total = sum(len(w) for w in words) or 1; t = start
        for i in range(0, len(words), 3):
            ch = words[i:i + 3]; cl = sum(len(w) for w in ch) / total * dur
            lines.append((t, t + cl, " ".join(ch))); t += cl
    head = ("[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\n"
            "[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV\n"
            "Style: Default,DejaVu Sans,92,&H00FFFFFF,&H00000000,&H64000000,1,1,7,2,2,60,60,520\n"
            "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n")
    body = "".join(f"Dialogue: 0,{ass_time(a)},{ass_time(b)},Default,,0,0,0,,{{\\fad(40,40)}}{tx.upper()}\n" for a, b, tx in lines)
    if hook_text:
        body += f"Dialogue: 1,0:00:00.00,0:00:03.00,Default,,0,0,0,,{{\\an5\\pos(540,760)\\fscx60\\fscy60\\t(0,220,\\fscx100\\fscy100)}}{hook_text}\n"
    open(path, "w").write(head + body)

def main():
    name, wav, timing_json, mp4 = sys.argv[1:5]
    timing = json.loads(timing_json)
    os.makedirs("frames", exist_ok=True)
    clips = []
    for i, (sc, (seg, start, dur)) in enumerate(zip(SCENES, timing)):
        png = f"frames/{name}_{i}.png"; scene(sc).save(png)
        d = dur + 0.18; n = int(d * FPS); c = f"frames/{name}_{i}.mp4"
        vf = (f"scale=2160:3840,zoompan=z='min(zoom+0.0009,1.15)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n}:s=1080x1920:fps={FPS},format=yuv420p")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-i", png, "-t", f"{d:.3f}", "-vf", vf, "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", c], check=True)
        clips.append(c)
    open("frames/list.txt", "w").write("".join(f"file '{os.path.basename(c)}'\n" for c in clips))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", "frames/list.txt", "-c", "copy", "frames/visual.mp4"], check=True)
    captions(timing, "WHY DOES THIS SHIP\\NHAVE A HIDDEN BULB?", "frames/captions.ass")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "frames/visual.mp4", "-i", wav, "-vf", "ass=frames/captions.ass", "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-c:a", "aac", "-b:a", "192k", "-shortest", mp4], check=True)

if __name__ == "__main__":
    main()
