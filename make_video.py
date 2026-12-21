import os
import re
import math
import subprocess
import textwrap
import urllib.request
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

p1_text = os.environ.get("PART1_TEXT", "").strip() or "முக்கிய செய்தி"
p2_text = os.environ.get("PART2_TEXT", "").strip() or "விரிவான தகவல் வெளியானது"
p3_text = os.environ.get("PART3_TEXT", "").strip() or "முழு விவரம் கீழே உள்ள பதிவில்"

full_voice_text = f"{p1_text}. {p2_text}. {p3_text}."

# 1. Fetch Live Chennai Gold, Silver, Petrol & Diesel Rates
def get_live_rates():
    gold, silver, petrol, diesel = "Rs.9,250/g", "Rs.108/g", "Rs.100.80/L", "Rs.92.39/L"
    headers = {"User-Agent": "Mozilla/5.0"}
    try:
        html = urllib.request.urlopen(urllib.request.Request("https://goodreturns.in", headers=headers), timeout=8).read().decode("utf-8", errors="ignore")
        m = re.search(r"22 Carat Gold Rate.*?₹\s*([0-9,]+)", html, re.S)
        if m: gold = f"Rs.{m.group(1)}/g"
    except Exception: pass
    try:
        html = urllib.request.urlopen(urllib.request.Request("https://goodreturns.in", headers=headers), timeout=8).read().decode("utf-8", errors="ignore")
        m = re.search(r"1 Gram Silver Rate.*?₹\s*([0-9,.]+)", html, re.S)
        if m: silver = f"Rs.{m.group(1)}/g"
    except Exception: pass
    try:
        html = urllib.request.urlopen(urllib.request.Request("https://goodreturns.in", headers=headers), timeout=8).read().decode("utf-8", errors="ignore")
        m = re.search(r"₹\s*(10[0-9]\.[0-9]{2})", html)
        if m: petrol = f"Rs.{m.group(1)}/L"
    except Exception: pass
    try:
        html = urllib.request.urlopen(urllib.request.Request("https://goodreturns.in", headers=headers), timeout=8).read().decode("utf-8", errors="ignore")
        m = re.search(r"₹\s*(9[0-9]\.[0-9]{2})", html)
        if m: diesel = f"Rs.{m.group(1)}/L"
    except Exception: pass
    return f"GOLD (22K): {gold}   |   SILVER: {silver}   |   PETROL: {petrol}   |   DIESEL: {diesel}"

rates_ticker_text = get_live_rates()

# 2. Generate Tamil AI Voiceover synced to 12 seconds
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

# 3. Load 3 Generated AI Photos (with fallback if one fails)
def load_card_photo(fname):
    if os.path.exists(fname) and os.path.getsize(fname) > 1000:
        try:
            raw = Image.open(fname).convert("RGB")
            card_w, card_h = 1000, 620
            aspect = raw.width / raw.height
            if aspect > card_w / card_h:
                nh, nw = card_h, int(card_h * aspect)
            else:
                nw, nh = card_w, int(card_w / aspect)
            res = raw.resize((nw, nh), Image.Resampling.LANCZOS)
            l, t = (nw - card_w) // 2, (nh - card_h) // 2
            return res.crop((l, t, l + card_w, t + card_h)), ImageEnhance.Brightness(raw.resize((1080, 1920)).filter(ImageFilter.GaussianBlur(25))).enhance(0.4)
        except Exception:
            pass
    return None, None

cards = []
bgs = []
for fn in ["photo1.jpg", "photo2.jpg", "photo3.jpg"]:
    c, b = load_card_photo(fn)
    cards.append(c)
    bgs.append(b)

# Fill missing slots with available photo or default studio blue
valid_c = next((c for c in cards if c is not None), None)
valid_b = next((b for b in bgs if b is not None), Image.new("RGB", (1080, 1920), color="#001F54"))
cards = [c if c is not None else valid_c for c in cards]
bgs = [b if b is not None else valid_b for b in bgs]

font_en_news = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 36)
font_en_upd = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 34)
font_logo_lg = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 38)
font_logo_sm = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 28)
font_rates = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 38)

font_ta_main = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoSansTamil-Bold.ttf", 50)
font_ta_sub = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoSansTamil-Bold.ttf", 36)

# Pre-build Royal Blue Gradient Plate
blue_plate = Image.new("RGB", (1000, 740), color="#002B80")
bp_draw = ImageDraw.Draw(blue_plate)
for y in range(740):
    ratio = y / 740.0
    bp_draw.line([(0, y), (1000, y)], fill=(int(10 * (1 - ratio)), int(43 + 35 * (1 - ratio)), int(128 + 75 * (1 - ratio))))

os.makedirs("frames", exist_ok=True)

for f in range(total_frames):
    t = f / fps
    pulse = 0.5 + 0.5 * math.sin(t * 7.0)

    # Determine Scene (0: 0-4s, 1: 4-8s, 2: 8-12s)
    if t < 4.0:
        scene = 0
        local_t = t
        active_text = p1_text
        # Vibrant Yellow & Cyan Highlight
        title_color = (255, 238, 0, 255)
        tag_text = "முக்கியச் செய்தி  •  1 / 3"
        tag_color = (0, 230, 255, 255)
        # Slow Zoom In (1.00 -> 1.12)
        zoom = 1.0 + 0.12 * (local_t / 4.0)
    elif t < 8.0:
        scene = 1
        local_t = t - 4.0
        active_text = p2_text
        # Crisp White & Warm Orange-Gold Highlight
        title_color = (255, 255, 255, 255)
        tag_text = "முக்கிய விவரம்  •  2 / 3"
        tag_color = (255, 190, 40, 255)
        # Slow Zoom Out (1.12 -> 1.00)
        zoom = 1.12 - 0.12 * (local_t / 4.0)
    else:
        scene = 2
        local_t = t - 8.0
        active_text = p3_text
        # Bright Mint-Green & Yellow Highlight
        title_color = (120, 255, 160, 255)
        tag_text = "இறுதித் தகவல்  •  3 / 3"
        tag_color = (255, 238, 0, 255)
        # Slow Zoom In (1.00 -> 1.12)
        zoom = 1.0 + 0.12 * (local_t / 4.0)

    img = bgs[scene].copy()
    draw = ImageDraw.Draw(img, "RGBA")

    # Main Template Container
    top_y = 150
    draw.rectangle([40, top_y, 1040, top_y + 1620], fill=(255, 255, 255, 255))

    # 1. TOP WHITE HEADER
    draw.rectangle([65, top_y + 22, 225, top_y + 72], fill=(230, 0, 35, 255))
    draw.text((145, top_y + 47), "NEWS", font=font_en_news, fill="white", anchor="mm")
    draw.text((145, top_y + 98), "UPDATE", font=font_en_upd, fill=(100, 110, 125, 255), anchor="lm")
    arrow_x = 325 + int(8 * pulse)
    draw.polygon([(arrow_x, top_y + 78), (arrow_x + 28, top_y + 98), (arrow_x, top_y + 118), (arrow_x + 12, top_y + 98)], fill=(230, 0, 35, 255))

    # Top Right "NEWS PAPER 360" Logo
    draw.rounded_rectangle([685, top_y + 24, 1015, top_y + 116], radius=12, fill=(20, 20, 25, 255))
    draw.rectangle([935, top_y + 24, 1015, top_y + 116], fill=(230, 0, 35, 255))
    draw.text((810, top_y + 52), "NEWS PAPER", font=font_logo_sm, fill="white", anchor="mm")
    draw.text((810, top_y + 88), "TAMIL LIVE", font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 20), fill=(255, 215, 0, 255), anchor="mm")
    draw.text((975, top_y + 70), "360", font=font_logo_lg, fill="white", anchor="mm")

    # 2. CENTER PHOTO FRAME BOX (3 Images changing every 4s with Smooth Zoom In / Zoom Out)
    photo_y = top_y + 140
    if cards[scene]:
        zw, zh = int(1000 * zoom), int(620 * zoom)
        z_img = cards[scene].resize((zw, zh), Image.Resampling.LANCZOS)
        zx = (zw - 1000) // 2
        zy = (zh - 620) // 2
        img.paste(z_img.crop((zx, zy, zx + 1000, zy + 620)), (40, photo_y))
    else:
        draw.rectangle([40, photo_y, 1040, photo_y + 620], fill=(20, 45, 95, 255))

    # 3. ROYAL BLUE NEWS SECTION (Colorful Dynamic Tamil Text Changing Every 4s)
    blue_y = photo_y + 620
    img.paste(blue_plate, (40, blue_y))
    draw = ImageDraw.Draw(img, "RGBA")

    # Smooth Slide-In Animation at start of each 4s segment
    prog = min(1.0, local_t / 0.35)
    ease = 1 - (1 - prog) ** 3
    if scene % 2 == 0:
        text_x = int(-420 + 960 * ease)
    else:
        text_x = int(1500 - 960 * ease)

    # Top Colorful Stage Pill
    draw.rounded_rectangle([310, blue_y + 45, 770, blue_y + 105], radius=25, fill=(0, 20, 60, 220), outline=tag_color, width=3)
    draw.text((540, blue_y + 75), tag_text, font=font_ta_sub, fill=tag_color, anchor="mm")

    # Main Colorful Tamil Headline Text
    wrapped = "\n".join(textwrap.wrap(active_text, width=18))
    draw.multiline_text((text_x, blue_y + 390), wrapped, font=font_ta_main, fill=title_color, anchor="mm", align="center", spacing=28)

    # Progress Bar showing 12s timeline
    bar_prog_w = int(920 * (t / duration))
    draw.rectangle([80, blue_y + 685, 1000, blue_y + 695], fill=(255, 255, 255, 60))
    draw.rectangle([80, blue_y + 685, 80 + bar_prog_w, blue_y + 695], fill=(255, 215, 0, 255))

    # 4. BOTTOM WHITE TICKER BAR WITH RED LIVE RATES
    bar_y = blue_y + 740
    draw.rectangle([40, bar_y, 1040, bar_y + 120], fill=(255, 255, 255, 255))
    draw.line([(40, bar_y), (1040, bar_y)], fill=(230, 0, 35, 255), width=4)

    ticker_img = Image.new("RGBA", (1000, 120), (255, 255, 255, 0))
    t_draw = ImageDraw.Draw(ticker_img)
    tx = int(1020 - ((t * 210) % 2450))
    t_draw.text((tx, 60), rates_ticker_text, font=font_rates, fill=(215, 0, 30, 255), anchor="lm")
    img.paste(ticker_img, (40, bar_y), ticker_img)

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
