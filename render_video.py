#!/usr/bin/env python3
"""Renders a clean, animated Say This / Not That vertical video (1080x1920) with Pillow + FFmpeg.

All text comes from environment variables so GitHub Actions (or any runner) can pass it in:
NOT_THAT, SAY_THIS, TIP  (required)   HANDLE, SUBTITLE, OUT, AUDIO_FILE (optional)
"""
import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
SS = 2  # supersampling for smooth edges
HERE = os.path.dirname(os.path.abspath(__file__))

HANDLE = os.environ.get("HANDLE", "@wordsthatwork.pk")
SUBTITLE = os.environ.get("SUBTITLE", "Communication skills for parents and professionals")
NOT_THAT = os.environ.get("NOT_THAT", "No, I am way too busy for that right now.")
SAY_THIS = os.environ.get("SAY_THIS", "I would love to help, but my plate is completely full this week.")
TIP = os.environ.get("TIP", "It shows appreciation for the offer while firmly setting a clear boundary.")
OUT = os.environ.get("OUT", os.path.join(HERE, "out", "video.mp4"))
AUDIO_FILE = os.environ.get("AUDIO_FILE", "")

NAVY1, NAVY2 = (11, 31, 58), (18, 50, 92)
GOLD, WHITE, SOFT, TIPC = (212, 167, 58), (255, 255, 255), (203, 213, 225), (226, 232, 240)
RED, GREEN = (239, 68, 68), (34, 197, 94)
MARGIN = 80


def font(name, size):
    return ImageFont.truetype(os.path.join(HERE, "fonts", f"Poppins-{name}.ttf"), int(size * SS))


def new_layer(w, h):
    return Image.new("RGBA", (int(w * SS), int(h * SS)), (0, 0, 0, 0))


def finish(img):
    return img.resize((img.width // SS, img.height // SS), Image.LANCZOS)


def wrap(text, fnt, max_w):
    words, lines, cur = text.split(), [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if fnt.getlength(trial) <= max_w * SS or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def spaced(draw, xy, text, fnt, fill, spacing):
    x, y = xy
    for ch in text:
        draw.text((x, y), ch, font=fnt, fill=fill)
        x += fnt.getlength(ch) + spacing * SS


def make_background():
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    for y in range(H):
        t = y / (H - 1)
        d.line([(0, y), (W, y)], fill=tuple(int(NAVY1[i] + (NAVY2[i] - NAVY1[i]) * t) for i in range(3)))
    return img.convert("RGBA")


def make_header():
    h, d_av = 250, 180
    layer = new_layer(W, h)
    d = ImageDraw.Draw(layer)
    logo = Image.open(os.path.join(HERE, "assets", "logo.png")).convert("RGB").resize((d_av * SS, d_av * SS), Image.LANCZOS)
    mask = Image.new("L", (d_av * SS, d_av * SS), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, d_av * SS - 1, d_av * SS - 1), fill=255)
    ax, ay = MARGIN * SS, 20 * SS
    layer.paste(logo, (ax, ay), mask)
    d.ellipse((ax, ay, ax + d_av * SS, ay + d_av * SS), outline=GOLD, width=3 * SS)
    tx = MARGIN + d_av + 36
    sub_f, hd_f = font("Regular", 30), font("SemiBold", 40)
    sub_lines = wrap(SUBTITLE, sub_f, W - tx - MARGIN)
    block = len(sub_lines) * 42 + 54
    y = (20 + d_av / 2 - block / 2) * SS
    for ln in sub_lines:
        d.text((tx * SS, y), ln, font=sub_f, fill=SOFT)
        y += 42 * SS
    d.text((tx * SS, y + 8 * SS), HANDLE, font=hd_f, fill=GOLD)
    d.rectangle((MARGIN * SS, (h - 8) * SS, (W - MARGIN) * SS, (h - 4) * SS), fill=GOLD)
    return finish(layer)


def make_title():
    f = font("ExtraBold", 108)
    h = 250
    layer = new_layer(W, h)
    d = ImageDraw.Draw(layer)
    d.text((MARGIN * SS, 0), "SAY THIS,", font=f, fill=WHITE)
    d.text((MARGIN * SS, 118 * SS), "NOT THAT", font=f, fill=GOLD)
    return finish(layer)


def make_box(label, phrase, color, kind, psize):
    pad, icon_d, gap = 46, 100, 34
    pf, lf = font("SemiBold", psize), font("Bold", 30)
    text_x = MARGIN + pad + icon_d + gap
    lines = wrap(phrase, pf, W - MARGIN - pad - text_x)
    line_h = int(psize * 1.28)
    box_h = pad * 2 + 40 + 14 + line_h * len(lines)
    layer = new_layer(W, box_h)
    d = ImageDraw.Draw(layer)
    fill = color + (int(255 * 0.17),)
    d.rounded_rectangle((MARGIN * SS, 0, (W - MARGIN) * SS - 1, box_h * SS - 1), radius=44 * SS, fill=fill, outline=color, width=4 * SS)
    cx, cy = (MARGIN + pad + icon_d / 2) * SS, (box_h / 2) * SS
    r = icon_d / 2 * SS
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=color)
    w_line = 10 * SS
    if kind == "x":
        k = 0.30 * icon_d * SS
        for a, b in (((-k, -k), (k, k)), ((-k, k), (k, -k))):
            d.line((cx + a[0], cy + a[1], cx + b[0], cy + b[1]), fill=WHITE, width=w_line)
            for p in (a, b):
                d.ellipse((cx + p[0] - w_line / 2, cy + p[1] - w_line / 2, cx + p[0] + w_line / 2, cy + p[1] + w_line / 2), fill=WHITE)
    else:
        pts = [(cx - 0.27 * icon_d * SS, cy + 0.02 * icon_d * SS), (cx - 0.08 * icon_d * SS, cy + 0.22 * icon_d * SS), (cx + 0.30 * icon_d * SS, cy - 0.20 * icon_d * SS)]
        d.line(pts, fill=WHITE, width=w_line, joint="curve")
        for p in (pts[0], pts[2]):
            d.ellipse((p[0] - w_line / 2, p[1] - w_line / 2, p[0] + w_line / 2, p[1] + w_line / 2), fill=WHITE)
    spaced(d, (text_x * SS, pad * SS), label, lf, (252, 165, 165) if kind == "x" else (134, 239, 172), 4)
    y = (pad + 40 + 14) * SS
    for ln in lines:
        d.text((text_x * SS, y), ln, font=pf, fill=WHITE)
        y += line_h * SS
    return finish(layer), box_h


def make_tip(size):
    f = font("Regular", size)
    lines = wrap(TIP, f, W - 2 * MARGIN - 44)
    line_h = int(size * 1.45)
    h = line_h * len(lines) + 10
    layer = new_layer(W, h)
    d = ImageDraw.Draw(layer)
    d.rounded_rectangle((MARGIN * SS, 0, (MARGIN + 10) * SS, (h - 6) * SS), radius=5 * SS, fill=GOLD)
    y = 0
    for ln in lines:
        d.text(((MARGIN + 44) * SS, y), ln, font=f, fill=TIPC)
        y += line_h * SS
    return finish(layer), h


def make_footer():
    h = 150
    layer = new_layer(W, h)
    d = ImageDraw.Draw(layer)
    d.rectangle((MARGIN * SS, 0, (W - MARGIN) * SS, 3 * SS), fill=GOLD + (115,))
    f1, f2 = font("Bold", 46), font("Regular", 34)
    t1, t2 = f"Follow {HANDLE}", "for daily communication tips"
    d.text(((W * SS - f1.getlength(t1)) / 2, 34 * SS), t1, font=f1, fill=GOLD)
    d.text(((W * SS - f2.getlength(t2)) / 2, 94 * SS), t2, font=f2, fill=SOFT)
    return finish(layer)


def layout():
    for psize in range(64, 38, -2):
        for tsize in (46, 42, 38):
            no, no_h = make_box("NOT THAT", NOT_THAT, RED, "x", psize)
            yes, yes_h = make_box("SAY THIS", SAY_THIS, GREEN, "check", psize)
            tip, tip_h = make_tip(tsize)
            y_no = 690
            y_yes = y_no + no_h + 44
            y_tip = y_yes + yes_h + 56
            if y_tip + tip_h <= 1550:
                return no, y_no, yes, y_yes, tip, y_tip
    return no, y_no, yes, y_yes, tip, y_tip


def ease(t):
    t = max(0.0, min(1.0, t))
    return 1 - (1 - t) ** 3


def anim(t, start, dur=0.8):
    return ease((t - start) / dur)


def paste(base, layer, x, y, alpha, dy=0.0):
    if alpha <= 0.002:
        return
    if alpha < 0.999:
        a = layer.getchannel("A").point(lambda v: int(v * alpha))
        layer = layer.copy()
        layer.putalpha(a)
    base.alpha_composite(layer, (x, int(y + dy)))


def main():
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    bg = make_background()
    header, title, footer = make_header(), make_title(), make_footer()
    no, y_no, yes, y_yes, tip, y_tip = layout()
    total = 13.5
    n_frames = int(total * FPS)

    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"]
    if AUDIO_FILE and os.path.exists(AUDIO_FILE):
        cmd += ["-i", AUDIO_FILE, "-af", "apad"]
    else:
        cmd += ["-f", "lavfi", "-i", "anullsrc=channel_layout=stereo:sample_rate=44100"]
    cmd += ["-shortest", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-preset", "medium",
            "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", OUT]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)

    poster = None
    for i in range(n_frames):
        t = i / FPS
        frame = bg.copy()
        paste(frame, header, 0, 110, anim(t, 0.0, 0.8))
        a = anim(t, 0.5, 0.9)
        paste(frame, title, 0, 400, a, (1 - a) * 36)
        a = anim(t, 1.6, 0.9)
        dim = 1.0 - 0.38 * anim(t, 4.6, 0.6)
        paste(frame, no, 0, y_no, a * dim, (1 - a) * 50)
        a = anim(t, 4.6, 0.9)
        paste(frame, yes, 0, y_yes, a, (1 - a) * 50)
        a = anim(t, 8.2, 0.9)
        paste(frame, tip, 0, y_tip, a, (1 - a) * 30)
        a = anim(t, 10.5, 0.8)
        paste(frame, footer, 0, 1590, a, (1 - a) * 20)
        if i == int(11.5 * FPS):
            poster = frame.convert("RGB")
        proc.stdin.write(frame.convert("RGB").tobytes())
    proc.stdin.close()
    if proc.wait() != 0:
        sys.exit("ffmpeg failed")
    if poster is not None:
        poster.save(os.path.join(os.path.dirname(OUT), "preview.png"))
    print("Rendered", OUT)


if __name__ == "__main__":
    main()
