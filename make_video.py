import os
import math
import subprocess
import textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

line1_text = os.environ.get("HOOK_LINE1", "").strip() or "முக்கிய செய்தி"
line2_text = os.environ.get("HOOK_LINE2", "").strip() or "முழு விவரம் கீழே"
full_voice_text = f"{line1_text}. {line2_text}."

mood_color = os.environ.get("MOOD_COLOR", "").strip()
if not mood_color or not mood_color.startswith("#"):
    mood_color = "#D90429"

def hex_to_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))

accent_rgb = hex_to_rgb(mood_color)

# 1. Generate Natural Tamil AI Voiceover (Pallavi Neural Voice - Free)
has_voice = False
try:
    subprocess.run([
        "edge-tts", "--voice", "ta-IN-PallaviNeural", "--rate=+5%",
        "--text", full_voice_text, "--write-media", "voice.mp3"
    ], check=True)
    if os.path.exists("voice.mp3") and os.path.getsize("voice.mp3") > 500:
        has_voice = True
except Exception:
    has_voice = False

duration = 8.0
if has_voice:
    probe = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", "voice.mp3"
    ]).decode().strip()
    duration = max(7.0, min(14.0, float(probe) + 1.2))

# 2. Load Real News Photo (or fallback to dark studio background)
bg_base = Image.new("RGB", (1080, 1920), color="#0B0F19")
news_photo_card = None

if os.path.exists("news_photo.jpg") and os.path.getsize("news_photo.jpg") > 1000:
    try:
        raw_img = Image.open("news_photo.jpg").convert("RGB")
        bg_resized = raw_img.resize((1080, 1920), Image.Resampling.LANCZOS)
        bg_blurred = bg_resized.filter(ImageFilter.GaussianBlur(radius=28))
        bg_base = ImageEnhance.Brightness(bg_blurred).enhance(0.45)

        card_w, card_h = 940, 540
        aspect = raw_img.width / raw_img.height
        if aspect > card_w / card_h:
            new_h = card_h
            new_w = int(card_h * aspect)
        else:
            new_w = card_w
            new_h = int(card_w / aspect)
        cropped = raw_img.resize((new_w, new_h), Image.Resampling.LANCZOS)
        left = (new_w - card_w) // 2
        top = (new_h - card_h) // 2
        news_photo_card = cropped.crop((left, top, left + card_w, top + card_h))
    except Exception:
        news_photo_card = None

font_brand = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 52)
font_badge = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 34)
font_ta_xl = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoSansTamil-Bold.ttf", 56)
font_ta_sm = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoSansTamil-Bold.ttf", 36)

os.makedirs("frames", exist_ok=True)
fps = 24
total_frames = int(fps * duration)
half_time = duration * 0.48

for f in range(total_frames):
    t = f / fps
    img = bg_base.copy()
    draw = ImageDraw.Draw(img, "RGBA")
    pulse = 0.5 + 0.5 * math.sin(t * 7.0)

    # Top Header Bar
    draw.rectangle([0, 0, 1080, 180], fill=(12, 16, 28, 240))
    draw.rectangle([0, 174, 1080, 182], fill=(255, 195, 0, 255))
    draw.rounded_rectangle([55, 40, 610, 140], radius=16, fill=(210, 0, 25, 255))
    draw.text((332, 90), "NEWS PAPER 360", font=font_brand, fill="white", anchor="mm")

    # LIVE Badge
    live_alpha = 255 if pulse > 0.4 else 150
    draw.rounded_rectangle([820, 50, 1020, 130], radius=40, fill=(255, 255, 255, live_alpha))
    draw.ellipse([845, 75, 875, 105], fill=(220, 0, 0, 255))
    draw.text((940, 90), "LIVE", font=font_badge, fill=(200, 0, 25, 255), anchor="mm")

    # Place Real News Photo in Upper Half (with subtle zoom effect)
    if news_photo_card:
        zoom = 1.0 + 0.05 * (t / duration)
        zw, zh = int(940 * zoom), int(540 * zoom)
        z_img = news_photo_card.resize((zw, zh), Image.Resampling.LANCZOS)
        zx = (zw - 940) // 2
        zy = (zh - 540) // 2
        cropped_z = z_img.crop((zx, zy, zx + 940, zy + 540))
        img.paste(cropped_z, (70, 240))
        draw.rectangle([66, 236, 1014, 784], outline=(255, 255, 255, 220), width=5)
        text_box_top = 840
    else:
        text_box_top = 420

    # Tamil Headline Plate (Starts immediately at 0.0s)
    text_box_bottom = 1600
    draw.rounded_rectangle([65, text_box_top, 1015, text_box_bottom], radius=32, fill=(14, 18, 32, 235), outline=(*accent_rgb, 240), width=6)

    # Breaking News Pill on Card Top
    draw.rounded_rectangle([280, text_box_top - 32, 800, text_box_top + 32], radius=14, fill=(215, 0, 30, 255), outline=(255, 215, 0, 255), width=3)
    draw.text((540, text_box_top), "BREAKING NEWS", font=font_badge, fill="white", anchor="mm")

    center_y = (text_box_top + text_box_bottom) // 2 + 15

    # Immediate Tamil Hook Line 1 -> Tamil Hook Line 2
    if t < half_time:
        prog = min(1.0, t / 0.3)
        ease = 1 - (1 - prog) ** 3
        x_pos = int(-450 + 990 * ease)
        wrapped1 = "\n".join(textwrap.wrap(line1_text, width=15))
        draw.multiline_text((x_pos, center_y), wrapped1, font=font_ta_xl, fill="white", anchor="mm", align="center", spacing=26)
    else:
        local_t = t - half_time
        prog = min(1.0, local_t / 0.3)
        ease = 1 - (1 - prog) ** 3
        x_pos = int(1500 - 960 * ease)
        wrapped2 = "\n".join(textwrap.wrap(line2_text, width=15))
        draw.multiline_text((x_pos, center_y), wrapped2, font=font_ta_xl, fill=(255, 225, 110, 255), anchor="mm", align="center", spacing=26)

    # Bottom Scrolling Ticker
    draw.rectangle([0, 1690, 1080, 1920], fill=(180, 0, 20, 255))
    draw.rectangle([0, 1690, 1080, 1698], fill=(255, 215, 0, 255))
    ticker_x = int(1100 - ((t * 240) % 2200))
    draw.text((ticker_x, 1775), "NEWS PAPER 360  •  உடனுக்குடன் உலகச் செய்திகள்  •  முழு விவரம் கீழே உள்ள பதிவில்...", font=font_ta_sm, fill="white", anchor="lm")

    img.convert("RGB").save(f"frames/frame_{f:04d}.png")

subprocess.run([
    "ffmpeg", "-y", "-framerate", str(fps), "-i", "frames/frame_%04d.png",
    "-c:v", "libx264", "-pix_fmt", "yuv420p", "video_only.mp4"
], check=True)

# Subtle Background Music + Clear Tamil AI Voiceover Mix
music_expr = (
    f"aevalsrc="
    f"0.16*sin(2*PI*65.41*t)*exp(-4*mod(t\\,0.5))+"
    f"0.08*(sin(2*PI*261.63*t)+sin(2*PI*329.63*t)+sin(2*PI*392.00*t))*(0.6+0.4*sin(2*PI*2*t))"
    f":s=44100:d={duration}"
)

if has_voice:
    subprocess.run([
        "ffmpeg", "-y",
        "-i", "video_only.mp4",
        "-i", "voice.mp3",
        "-f", "lavfi", "-i", music_expr,
        "-filter_complex", "[1:a]volume=1.6[v];[2:a]volume=0.35[m];[v][m]amix=inputs=2:duration=first[aout]",
        "-map", "0:v", "-map", "[aout]",
        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
        "output.mp4"
    ], check=True)
else:
    subprocess.run([
        "ffmpeg", "-y",
        "-i", "video_only.mp4",
        "-f", "lavfi", "-i", music_expr,
        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
        "output.mp4"
    ], check=True)
