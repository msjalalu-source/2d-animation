import os, math, subprocess
from PIL import Image
W, H = 1280, 720

def load(n):
    p = f"assets/{n}.png"
    if not os.path.exists(p): return None
    im = Image.open(p).convert("RGBA")
    box = im.getchannel("A").point(lambda a: 255 if a > 40 else 0).getbbox()
    return im.crop(box) if box else im

names = "boy_standing boy_dua old_man old_woman cow goat grass moon sun star".split()
A = {n: load(n) for n in names}

def ease(v):
    v = max(0, min(1, v))
    return v * v * (3 - 2 * v)

def bg(n, p):
    path = f"assets/{n}.png"
    if not os.path.exists(path): return Image.new("RGBA", (W, H), (40, 80, 110, 255))
    s = 1 + 0.08 * p
    im = Image.open(path).convert("RGBA").resize((int(W * s), int(H * s)))
    x, y = (im.width - W) // 2, (im.height - H) // 2
    return im.crop((x, y, x + W, y + H))

def put(f, n, cx, bottom, h, alpha=1):
    im = A[n]
    if im is None or alpha <= 0: return
    im = im.resize((max(1, int(im.width * h / im.height)), max(1, int(h))))
    mask = im.getchannel("A").point(lambda a: int(a * alpha))
    f.paste(im, (int(cx - im.width / 2), int(bottom - im.height)), mask)

def frame(t):
    s, u = int(t // 10), t % 10
    p = u / 10
    step = abs(math.sin(u * 5)) * 10
    if s == 0:
        f = bg("bg_room", p)
        a = ease((u - 4) / 2)
        put(f, "boy_standing", 640, 690, 430, 1 - a)
        put(f, "boy_dua", 640, 690, 340, a)
    elif s == 1:
        f = bg("bg_river", p)
        put(f, "sun", 1120, 260 - 110 * ease(p), 130)
        k = ease(u / 7)
        walk = step if u < 7 else 0
        put(f, "old_man", -150 + 560 * k, 660 - walk, 390)
        put(f, "old_woman", -330 + 540 * k, 670 - walk, 360)
        put(f, "cow", 850 + 20 * math.sin(u), 650, 250)
        put(f, "goat", 1120 - 30 * math.sin(u), 690, 170)
        for x in (80, 350, 650, 950, 1220):
            put(f, "grass", x, 725, 90 + 4 * math.sin(u * 2 + x))
    else:
        f = bg("bg_waterfall", p)
        f = Image.blend(f, Image.new("RGBA", (W, H), (5, 10, 40, 255)), 0.45)
        put(f, "moon", 1100, 210, 140)
        for i in range(8):
            put(f, "star", 90 + i * 130, 120 + (i % 3) * 60, 30 + 12 * math.sin(u * 3 + i))
        put(f, "boy_standing", 200 + 440 * ease(u / 6), 690 - (step if u < 6 else 0), 400)
    k = ease(min(u, 10 - u))
    return Image.blend(Image.new("RGBA", (W, H), (0, 0, 0, 255)), f, k)

ff = subprocess.Popen("ffmpeg -y -f rawvideo -pix_fmt rgb24 -s 1280x720 -r 24 -i - -c:v libx264 -pix_fmt yuv420p /tmp/video.mp4".split(), stdin=subprocess.PIPE)
for i in range(30 * 24):
    ff.stdin.write(frame(i / 24).convert("RGB").tobytes())
ff.stdin.close()
assert ff.wait() == 0
