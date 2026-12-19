import json, math, os
import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT = "creative-previews-v2"
W, H, SR = 1080, 1920, 24000
os.makedirs(OUT, exist_ok=True)
for folder in ("voices", "sounds", "art"):
    os.makedirs(os.path.join(OUT, folder), exist_ok=True)

MODEL = "models/sherpa-onnx-supertonic-3-tts-int8-2026-05-11"
TEXT = "Welcome to Lorks-s. Discover the hidden science behind everyday things."

def font(size, bold=True):
    paths = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf"
    ]
    for path in paths:
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            pass
    return ImageFont.load_default()

def gradient(top, bottom):
    im = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(im)
    for y in range(H):
        t = y / (H - 1)
        c = tuple(round(top[i] * (1-t) + bottom[i] * t) for i in range(3))
        d.line((0, y, W, y), fill=c)
    return im

def glow(im, xy, radius, color, blur=100):
    layer = Image.new("RGBA", im.size, (0,0,0,0))
    ImageDraw.Draw(layer).ellipse((xy[0]-radius, xy[1]-radius, xy[0]+radius, xy[1]+radius), fill=(*color, 180))
    layer = layer.filter(ImageFilter.GaussianBlur(blur))
    return Image.alpha_composite(im.convert("RGBA"), layer)

def label(im, kicker, headline, sub, ink=(255,255,255)):
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((72, 90, 420, 154), radius=24, fill=(255,255,255,28), outline=(*ink,120), width=2)
    d.text((96, 105), kicker.upper(), font=font(26), fill=ink)
    d.text((72, 220), headline, font=font(72), fill=ink, spacing=12)
    d.text((76, 420), sub, font=font(30, False), fill=ink)
    d.text((72, 1780), "LORKS-S  /  CREATIVE AUDITION", font=font(22), fill=ink)

def art_cinematic():
    im = glow(gradient((7,18,42),(14,74,94)), (790,760), 310, (255,154,74), 150)
    d = ImageDraw.Draw(im)
    d.polygon([(0,1120),(220,970),(470,1100),(720,940),(1080,1080),(1080,1920),(0,1920)], fill=(8,37,57,255))
    d.polygon([(160,1120),(760,1080),(940,1190),(820,1280),(260,1280)], fill=(24,31,45,255))
    d.rectangle((420,850,650,1080), fill=(220,226,229,255))
    d.rectangle((470,770,610,850), fill=(193,77,55,255))
    d.line((530,700,530,850), fill=(240,240,238,255), width=12)
    label(im, "cinematic story", "THE OCEAN\nHAS SECRETS", "Atmospheric • dramatic light • layered depth")
    return im.convert("RGB")

def art_editorial():
    im = gradient((244,239,224),(218,226,218)); d=ImageDraw.Draw(im)
    d.rectangle((0,0,W,620), fill=(18,42,53))
    d.text((72,90),"FIELD NOTES  /  01",font=font(26),fill=(177,211,199))
    d.text((72,190),"WHY WAVES\nBREAK",font=font(86),fill=(255,247,229))
    d.ellipse((170,760,900,1490), fill=(30,93,112))
    d.arc((110,820,960,1460),190,350,fill=(255,255,255),width=26)
    d.arc((210,900,850,1400),190,350,fill=(226,165,95),width=16)
    d.line((540,650,540,1510),fill=(28,62,70),width=4)
    d.text((72,1570),"A visual explainer in a premium\nmagazine / science-journal language.",font=font(32,False),fill=(24,45,50),spacing=12)
    d.text((72,1780),"LORKS-S  /  CREATIVE AUDITION",font=font(22),fill=(24,45,50))
    return im

def art_motion():
    im=gradient((23,10,55),(6,26,64)); d=ImageDraw.Draw(im)
    for i in range(12):
        x=70+i*92
        d.line((x,650,x+250,1450),fill=(40,105,180),width=4)
    d.rounded_rectangle((90,600,990,1350),radius=48,fill=(15,32,75),outline=(50,232,210),width=8)
    d.ellipse((250,780,830,1360),outline=(255,75,160),width=22)
    d.arc((220,750,860,1390),190,335,fill=(255,220,80),width=30)
    d.text((130,150),"SCIENCE, IN",font=font(68),fill=(255,255,255))
    d.text((130,240),"MOTION.",font=font(100),fill=(60,245,210))
    d.text((130,430),"Fast cuts • kinetic type • bold geometry",font=font(28,False),fill=(224,232,255))
    d.text((72,1780),"LORKS-S  /  CREATIVE AUDITION",font=font(22),fill=(255,255,255))
    return im

def art_documentary():
    im=gradient((22,30,32),(58,76,68)); d=ImageDraw.Draw(im)
    rng=np.random.default_rng(8)
    for i in range(80):
        x=int(rng.integers(0,W)); y=int(rng.integers(560,H))
        r=int(rng.integers(2,8)); d.ellipse((x-r,y-r,x+r,y+r),fill=(180,193,166))
    d.rectangle((72,90,1008,1620),outline=(211,219,194),width=3)
    d.text((120,160),"EXPLAINED / FIELD REPORT",font=font(25),fill=(202,219,195))
    d.text((120,300),"THE FORCE\nBEHIND THE\nWAVE",font=font(82),fill=(245,244,224),spacing=12)
    d.line((120,780,920,780),fill=(211,219,194),width=3)
    d.polygon([(140,1300),(350,1060),(540,1210),(740,950),(920,1300)],fill=(91,125,112))
    d.text((120,1450),"Measured • grounded • documentary pacing",font=font(28,False),fill=(230,232,216))
    d.text((72,1780),"LORKS-S  /  CREATIVE AUDITION",font=font(22),fill=(245,244,224))
    return im

def tts_engine():
    import sherpa_onnx as s
    m=MODEL
    cfg=s.OfflineTtsConfig(model=s.OfflineTtsModelConfig(
        supertonic=s.OfflineTtsSupertonicModelConfig(
            duration_predictor=f"{m}/duration_predictor.int8.onnx",
            text_encoder=f"{m}/text_encoder.int8.onnx",
            vector_estimator=f"{m}/vector_estimator.int8.onnx",
            vocoder=f"{m}/vocoder.int8.onnx", tts_json=f"{m}/tts.json",
            unicode_indexer=f"{m}/unicode_indexer.bin", voice_style=f"{m}/voice.bin"),
        num_threads=2, provider="cpu"))
    return s.OfflineTts(cfg)

def audio_pack():
    t=np.arange(SR*12,dtype=np.float32)/SR
    beds={}
    def pad(chords, pulse=0.0, bright=0.0):
        x=np.zeros_like(t)
        for f,a in chords:
            x += a*np.sin(2*np.pi*f*t + 0.18*np.sin(2*np.pi*.11*t))
        if pulse:
            beat=np.maximum(0,np.sin(2*np.pi*2*t))**8
            x += pulse*beat*np.sin(2*np.pi*58*t)
        if bright:
            x += bright*np.sin(2*np.pi*440*t)*np.sin(2*np.pi*.25*t)**2
        return x
    beds["warm_ambient"]=pad([(110,.07),(164.81,.035),(220,.018)],bright=.008)
    beds["tension_pulse"]=pad([(55,.055),(82.4,.03),(123.5,.02)],pulse=.045)
    beds["cinematic_rise"]=pad([(65.4,.05),(98,.03),(146.8,.02)],bright=.025)
    beds["upbeat_electro"]=pad([(130.8,.04),(196,.025),(261.6,.02)],pulse=.035,bright=.018)
    beds["minimal_documentary"]=pad([(98,.04),(146.8,.02),(196,.012)])
    beds["dark_mystery"]=pad([(46.2,.06),(69.3,.03),(103.8,.018)],pulse=.018)
    fade=np.minimum(1,np.minimum(t/.9,(12-t)/1.2))
    for name,x in beds.items():
        sf.write(f"{OUT}/sounds/music-{name}.wav",(x*fade*.7).astype(np.float32),SR)
    specs={"soft_whoosh":(160,1100,.55,"noise"),"snap":(1450,220,.09,"tone"),
           "deep_impact":(90,38,.42,"noise"),"reverse_riser":(120,1500,1.25,"noise"),
           "glass_chime":(880,1760,.75,"tone"),"low_thump":(72,42,.28,"tone"),
           "digital_tick":(1900,700,.07,"tone"),"water_splash":(700,160,.48,"noise")}
    rng=np.random.default_rng(17)
    for name,(f0,f1,dur,kind) in specs.items():
        n=int(SR*dur); q=np.arange(n,dtype=np.float32)/SR
        freq=f0+(f1-f0)*(q/max(dur,.001))
        phase=2*np.pi*np.cumsum(freq)/SR
        env=(np.sin(np.pi*np.minimum(1,q/dur))**2)
        if name=="reverse_riser": env=np.linspace(.02,1,n,dtype=np.float32)**2
        wave=np.sin(phase)
        if kind=="noise": wave=.62*wave+.38*rng.normal(0,1,n).astype(np.float32)
        if name=="glass_chime": wave += .28*np.sin(2*phase*1.5)
        sf.write(f"{OUT}/sounds/sfx-{name}.wav",(wave*env*.22).astype(np.float32),SR)

def main():
    engine=tts_engine(); voices=[]
    for sid in range(6):
        for speed in (.92,1.0,1.08):
            a=engine.generate(TEXT,sid=sid,speed=speed)
            samples=np.asarray(a.samples,dtype=np.float32)
            path=f"{OUT}/voices/voice-{sid}-speed-{speed:.2f}.wav"
            sf.write(path,samples,a.sample_rate)
            voices.append({"file":path,"speaker_id":sid,"speed":speed,
                           "duration_seconds":round(len(samples)/a.sample_rate,2)})
    arts={"cinematic_story":art_cinematic(),"premium_editorial":art_editorial(),
          "motion_graphics":art_motion(),"documentary_field":art_documentary()}
    art_manifest=[]
    for name,im in arts.items():
        path=f"{OUT}/art/{name}.png"; im.save(path,optimize=True)
        art_manifest.append({"file":path,"direction":name,"resolution":"1080x1920"})
    audio_pack()
    sounds=[{"file":f"{OUT}/sounds/music-{n}.wav","type":"music_bed","style":n}
            for n in ("warm_ambient","tension_pulse","cinematic_rise","upbeat_electro","minimal_documentary","dark_mystery")]
    sounds += [{"file":f"{OUT}/sounds/sfx-{n}.wav","type":"sound_effect","style":n}
               for n in ("soft_whoosh","snap","deep_impact","reverse_riser","glass_chime","low_thump","digital_tick","water_splash")]
    manifest={"notice":"Audition only. No production defaults or publishing settings are changed.",
              "voice_text":TEXT,"voice_samples":voices,"art_samples":art_manifest,"sound_samples":sounds}
    with open(f"{OUT}/manifest.json","w") as f: json.dump(manifest,f,indent=2)
    with open(f"{OUT}/CATALOG.md","w") as f:
        f.write("# Lorks-s creative audition v2\n\nChoose by filename in manifest.json.\n\n")
        f.write("## Voices\n18 Supertonic voice/speed combinations.\n\n## Music\n6 original synthesized beds.\n\n## Sound effects\n8 original synthesized effects.\n\n## Visual directions\n4 distinct 1080x1920 design directions: cinematic story, premium editorial, motion graphics, documentary field.\n")
    print(f"Created {len(voices)} voice samples, {len(art_manifest)} art directions, {len(sounds)} audio samples.")
if __name__=="__main__": main()
