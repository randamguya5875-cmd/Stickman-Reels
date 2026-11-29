import json, glob, os, math, subprocess, textwrap
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30

def font(size):
    try:
        return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", size)
    except Exception:
        return ImageFont.load_default()

def stick(d, x, y, t):
    s = math.sin(t * 8) * 40
    c = "white"
    d.ellipse([x-50, y-250, x+50, y-150], outline=c, width=8)
    d.polygon([(x-40, y-240), (x-60, y-290), (x-20, y-250)], fill="red")
    d.polygon([(x+40, y-240), (x+60, y-290), (x+20, y-250)], fill="red")
    d.line([x, y-150, x, y], fill=c, width=8)
    d.line([x, y-120, x-60+s, y-60], fill=c, width=8)
    d.line([x, y-120, x+60-s, y-60], fill=c, width=8)
    d.line([x, y, x-50+s, y+110], fill=c, width=8)
    d.line([x, y, x+50-s, y+110], fill=c, width=8)

def render(path):
    story = json.load(open(path))
    name = story["name"]
    os.makedirs("output", exist_ok=True)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo",
           "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "veryfast",
           f"output/{name}.mp4"]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    f = font(70)
    n = 0
    for sc in story["scenes"]:
        for i in range(int(sc["seconds"] * FPS)):
            t = n / FPS
            img = Image.new("RGB", (W, H), sc["background"])
            d = ImageDraw.Draw(img)
            d.line([0, 1400, W, 1400], fill="gray", width=6)
            stick(d, 200 + (t * 120) % 680, 1290, t)
            text = "\n".join(textwrap.wrap(sc["caption"], 22))
            d.multiline_text((W//2, 300), text, font=f, fill="yellow",
                             anchor="ma", align="center")
            p.stdin.write(img.tobytes())
            n += 1
    p.stdin.close()
    p.wait()

for path in sorted(glob.glob("stories/*.json")):
    render(path)
