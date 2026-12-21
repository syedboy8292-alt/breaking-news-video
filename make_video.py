import os
import re
import math
import subprocess
import textwrap
import urllib.request
from PIL import Image, ImageDraw, ImageFont

p1_text = os.environ.get("PART1_TEXT", "").strip() or "முக்கிய செய்தி"
p2_text = os.environ.get("PART2_TEXT", "").strip() or "விரிவான தகவல் வெளியானது"
p3_text = os.environ.get("PART3_TEXT", "").strip() or "முழு விவரம் கீழே உள்ள பதிவில்"

full_voice_text = f"{p1_text}. {p2_text}. {p3_text}."

def get_live_rates():
    gold, silver, petrol, diesel = "Rs.9,250/g", "Rs.108/g", "Rs.100.80/L", "Rs.92.39/L"
    headers = {"User-Agent": "Mozilla/5.0"}
    try:
        html = urllib.request.urlopen(urllib.request.Request("https://goodreturns.in", headers=headers), timeout=8).read().decode("utf-8", errors="ignore")
        m = re.search(r"22 Carat Gold Rate.*?₹\s*([0-9,]+)", html, re.S)
        if m:
            gold = f"Rs.{m.group(1)}/g"
    except Exception:
        pass
    try:
        html = urllib.request.urlopen(urllib.request.Request("https://goodreturns.in", headers=headers), timeout=8).read().decode("utf-8", errors="ignore")
        m = re.search(r"1 Gram Silver Rate.*?₹\s*([0-9,.]+)", html, re.S)
        if m:
            silver = f"Rs.{m.group(1)}/g"
    except Exception:
        pass
    try:
        html = urllib.request.urlopen(urllib.request.Request("https://goodreturns.in", headers=headers), timeout=8).read().decode("utf-8", errors="ignore")
        m = re.search(r"₹\s*(10[0-9]\.[0-9]{2})", html)
        if m:
            petrol = f"Rs.{m.group(1)}/L"
    except Exception:
        pass
    try:
        html = urllib.request.urlopen(urllib.request.Request("https://goodreturns.in", headers=headers), timeout=8).read().decode("utf-8", errors="ignore")
        m = re.search(r"₹\s*(9[0-9]\.[0-9]{2})", html)
        if m:
            diesel = f"Rs.{m.group(1)}/L"
    except Exception:
        pass
    return f"GOLD: {gold}   |   SILVER: {silver}   |   PETROL: {petrol}   |   DIESEL: {diesel}"

rates_ticker_text = get_live_rates()

has_voice = False
try:
    subprocess.run([
        "edge-tts", "--voice", "ta-IN-PallaviNeural", "--rate=+8%",
        "--text", full_voice_text, "--write-media", "voice.mp3"
    ], check=True)
    if os.path.exists("voice.mp3") and os.path.getsize("voice.mp3") > 500:
        has_voice = True
except Exception:
    has_voice = False

duration = 12.0
fps = 24
total_frames = int(fps * duration)

CARD_W, CARD_H = 1040, 560

def load_card_photo(fname):
    if os.path.exists(fname) and os.path.getsize(fname) > 1000:
        try:
            raw = Image.open(fname).convert("RGB")
            aspect = raw.width / raw.height
            if aspect > CARD_W / CARD_H:
                nh, nw = CARD_H, int(CARD_H * aspect)
            else:
                nw, nh = CARD_W, int(CARD_W / aspect)
            res = raw.resize((nw, nh), Image.Resampling.LANCZOS)
            l, t = (nw - CARD_W) // 2, (nh - CARD_H) // 2
            return res.crop((l, t, l + CARD_W, t + CARD_H))
        except Exception:
            pass
    return None

cards = [load_card_photo(fn) for fn in ["photo1.jpg", "photo2.jpg", "photo3.jpg"]]
valid_c = next((c for c in cards if c is not None), None)
cards = [c if c is not None else valid_c for c in cards]

font_en_news = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 30)
font_en_upd = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 28)
font_logo_lg = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 34)
font_logo_sm = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 24)
font_logo_xs = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 16)
font_rates = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 32)

font_ta_yellow = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoSansTamil-Bold.ttf", 36)
font_ta_white = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoSansTamil-Bold.ttf", 32)

# Smooth Blue Gradient Overlay matching user's 1080x1080 Canva template
GRAD_H = 540
blue_grad = Image.new("RGBA", (1040, GRAD_H), (0, 0, 0, 0))
g_draw = ImageDraw.Draw(blue_grad)
for y in range(GRAD_H):
    if y < 150:
        alpha = int(255 * ((y / 150.0) ** 1.4))
    else:
        alpha = 255
    ratio = min(1.0, y / float(GRAD_H))
    r = int(0 + 5 * (1 - ratio))
    g = int(42 + 25 * (1 - ratio))
    b = int(125 + 65 * (1 - ratio))
    g_draw.line([(0, y), (1040, y)], fill=(r, g, b, alpha))

os.makedirs("frames", exist_ok=True)

for f in range(total_frames):
    t = f / fps
    pulse = 0.5 + 0.5 * math.sin(t * 7.0)

    if t < 4.0:
        scene = 0
        local_t = t
        top_yellow = p1_text
        sub_white = p2_text
        zoom = 1.0 + 0.12 * (local_t / 4.0)
    elif t < 8.0:
        scene = 1
        local_t = t - 4.0
        top_yellow = p2_text
        sub_white = p3_text
        zoom = 1.12 - 0.12 * (local_t / 4.0)
    else:
        scene = 2
        local_t = t - 8.0
        top_yellow = p1_text
        sub_white = p3_text
        zoom = 1.0 + 0.12 * (local_t / 4.0)

    img = Image.new("RGB", (1080, 1080), color=(255, 255, 255))
    draw = ImageDraw.Draw(img, "RGBA")

    # 1. TOP WHITE HEADER (0 to 110px)
    draw.rectangle([30, 14, 165, 54], fill=(230, 0, 35, 255))
    draw.text((97, 34), "NEWS", font=font_en_news, fill="white", anchor="mm")
    draw.text((97, 76), "UPDATE", font=font_en_upd, fill=(100, 110, 125, 255), anchor="lm")
    arrow_x = 240 + int(7 * pulse)
    draw.polygon([(arrow_x, 60), (arrow_x + 22, 76), (arrow_x, 92), (arrow_x + 9, 76)], fill=(230, 0, 35, 255))

    draw.rounded_rectangle([740, 14, 1050, 94], radius=10, fill=(20, 20, 25, 255))
    draw.rectangle([975, 14, 1050, 94], fill=(230, 0, 35, 255))
    draw.text((857, 38), "NEWS PAPER", font=font_logo_sm, fill="white", anchor="mm")
    draw.text((857, 68), "TAMIL LIVE", font=font_logo_xs, fill=(255, 215, 0, 255), anchor="mm")
    draw.text((1012, 54), "360", font=font_logo_lg, fill="white", anchor="mm")

    # 2. CENTER PHOTO FRAME BOX (110 to 670px)
    photo_y = 110
    if cards[scene]:
        zw, zh = int(CARD_W * zoom), int(CARD_H * zoom)
        z_img = cards[scene].resize((zw, zh), Image.Resampling.LANCZOS)
        zx = (zw - CARD_W) // 2
        zy = (zh - CARD_H) // 2
        img.paste(z_img.crop((zx, zy, zx + CARD_W, zy + CARD_H)), (20, photo_y))
    else:
        draw.rectangle([20, photo_y, 1060, photo_y + CARD_H], fill=(15, 40, 90, 255))

    # 3. SMOOTH ROYAL BLUE GRADIENT FADE (460 to 1000px)
    grad_y = 460
    img.paste(blue_grad, (20, grad_y), blue_grad)
    draw = ImageDraw.Draw(img, "RGBA")

    prog = min(1.0, local_t / 0.35)
    ease = 1 - (1 - prog) ** 3
    text_x = int(-360 + 900 * ease) if scene % 2 == 0 else int(1440 - 900 * ease)

    # Dynamic Spacing Calculation so Yellow and White text NEVER overlap!
    w_yellow = "\n".join(textwrap.wrap(top_yellow, width=26))
    w_white = "\n".join(textwrap.wrap(sub_white, width=28))

    y_yellow_top = grad_y + 135
    bbox_y = draw.multiline_textbbox((text_x, y_yellow_top), w_yellow, font=font_ta_yellow, align="center", spacing=12)
    yellow_h = bbox_y[3] - bbox_y[1]

    # Draw Yellow Headline (Top Anchor 'ma' so it grows downward cleanly)
    draw.multiline_text((text_x, y_yellow_top), w_yellow, font=font_ta_yellow, fill=(255, 238, 0, 255), anchor="ma", align="center", spacing=12)

    # Draw White Sub-Headline exactly 28px below Yellow Headline
    y_white_top = y_yellow_top + yellow_h + 28
    draw.multiline_text((540, y_white_top), w_white, font=font_ta_white, fill=(255, 255, 255, 255), anchor="ma", align="center", spacing=12)

    # 4. BOTTOM WHITE TICKER BAR WITH RED LIVE RATES (1000 to 1080px)
    bar_y = 1000
    draw.rectangle([20, bar_y, 1060, 1080], fill=(255, 255, 255, 255))
    draw.line([(20, bar_y), (1060, bar_y)], fill=(230, 0, 35, 255), width=4)

    ticker_img = Image.new("RGBA", (1040, 80), (255, 255, 255, 0))
    t_draw = ImageDraw.Draw(ticker_img)
    tx = int(1050 - ((t * 210) % 2250))
    t_draw.text((tx, 40), rates_ticker_text, font=font_rates, fill=(215, 0, 30, 255), anchor="lm")
    img.paste(ticker_img, (20, bar_y), ticker_img)

    img.convert("RGB").save(f"frames/frame_{f:04d}.png")

subprocess.run([
    "ffmpeg", "-y", "-framerate", str(fps), "-i", "frames/frame_%04d.png",
    "-c:v", "libx264", "-pix_fmt", "yuv420p", "video_only.mp4"
], check=True)

music_expr = (
    f"aevalsrc="
    f"0.15*sin(2*PI*65.41*t)*exp(-4*mod(t\\,0.5))+"
    f"0.07*(sin(2*PI*261.63*t)+sin(2*PI*329.63*t)+sin(2*PI*392.00*t))*(0.6+0.4*sin(2*PI*2*t))"
    f":s=44100:d={duration}"
)

if has_voice:
    subprocess.run([
        "ffmpeg", "-y",
        "-i", "video_only.mp4",
        "-i", "voice.mp3",
        "-f", "lavfi", "-i", music_expr,
        "-filter_complex", "[1:a]volume=1.6[v];[2:a]volume=0.30[m];[v][m]amix=inputs=2:duration=longest[aout]",
        "-map", "0:v", "-map", "[aout]",
        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", str(duration),
        "output.mp4"
    ], check=True)
else:
    subprocess.run([
        "ffmpeg", "-y",
        "-i", "video_only.mp4",
        "-f", "lavfi", "-i", music_expr,
        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", str(duration),
        "output.mp4"
    ], check=True)
