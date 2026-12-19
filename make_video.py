import os
import math
import subprocess
import textwrap
from PIL import Image, ImageDraw, ImageFont

line1_text = os.environ.get("HOOK_LINE1", "").strip() or "முக்கிய செய்தி"
line2_text = os.environ.get("HOOK_LINE2", "").strip() or "முழு விவரம் கீழே"

mood_color = os.environ.get("MOOD_COLOR", "").strip()
if not mood_color or not mood_color.startswith("#"):
    mood_color = "#D90429"

def hex_to_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))

accent_rgb = hex_to_rgb(mood_color)

font_brand = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 54)
font_en_xl = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 84)
font_en_lg = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 58)
font_badge = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 34)
font_ta_xl = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoSansTamil-Bold.ttf", 58)
font_ta_sm = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoSansTamil-Bold.ttf", 36)

# Pre-render High-Tech Dark Studio Gradient Background with Grid Lines
bg_base = Image.new("RGB", (1080, 1920), color="#070B19")
bg_draw = ImageDraw.Draw(bg_base)
for y in range(0, 1920, 4):
    ratio = 1.0 - abs(y - 960) / 960.0
    r = int(10 + accent_rgb[0] * 0.28 * ratio)
    g = int(16 + accent_rgb[1] * 0.28 * ratio)
    b = int(38 + accent_rgb[2] * 0.28 * ratio)
    bg_draw.line([(0, y), (1080, y)], fill=(r, g, b), width=4)

for gx in range(0, 1080, 90):
    bg_draw.line([(gx, 0), (gx, 1920)], fill=(255, 255, 255), width=1)
for gy in range(0, 1920, 90):
    bg_draw.line([(0, gy), (1080, gy)], fill=(255, 255, 255), width=1)

# Dim the grid lines by blending with dark background
dark_overlay = Image.new("RGB", (1080, 1920), color="#070B19")
bg_base = Image.blend(bg_base, dark_overlay, alpha=0.25)

os.makedirs("frames", exist_ok=True)
fps = 24
total_seconds = 10
total_frames = fps * total_seconds

for f in range(total_frames):
    t = f / fps
    img = bg_base.copy()
    draw = ImageDraw.Draw(img, "RGBA")

    pulse = 0.5 + 0.5 * math.sin(t * 7.0)
    sweep_x = int((t * 450) % 1400) - 200

    # Top Studio Header Bar with Gold Trim
    draw.rectangle([0, 0, 1080, 190], fill=(15, 20, 35, 245))
    draw.rectangle([0, 184, 1080, 192], fill=(255, 195, 0, 255))
    
    # Brand Pill Logo (NEWS PAPER 360)
    draw.rounded_rectangle([60, 45, 620, 145], radius=16, fill=(200, 0, 25, 255))
    draw.text((340, 95), "NEWS PAPER 360", font=font_brand, fill="white", anchor="mm")

    # LIVE Flashing Pill on Top Right
    live_alpha = 255 if pulse > 0.4 else 140
    draw.rounded_rectangle([820, 55, 1020, 135], radius=40, fill=(255, 255, 255, live_alpha))
    draw.ellipse([845, 80, 875, 110], fill=(220, 0, 0, 255))
    draw.text((940, 95), "LIVE", font=font_badge, fill=(200, 0, 25, 255), anchor="mm")

    # Center Glassmorphic News Studio Plate
    card_y1, card_y2 = 340, 1520
    glow_alpha = int(120 + 135 * pulse)
    draw.rounded_rectangle([55, card_y1 - 10, 1025, card_y2 + 10], radius=38, outline=(*accent_rgb, glow_alpha), width=6)
    draw.rounded_rectangle([70, card_y1, 1010, card_y2], radius=32, fill=(14, 18, 32, 225), outline=(255, 255, 255, 90), width=3)

    # Top Ribbon inside Glass Card ("BREAKING NEWS")
    draw.rounded_rectangle([240, 305, 840, 385], radius=14, fill=(215, 0, 30, 255), outline=(255, 215, 0, 255), width=3)
    draw.text((540, 345), "BREAKING NEWS", font=font_badge, fill="white", anchor="mm")

    # Fixed Safe Light Sweep Bar across Card
    sx0 = max(75, sweep_x)
    sx1 = min(1005, sweep_x + 120)
    if sx1 > sx0:
        draw.rectangle([sx0, 420, sx1, 426], fill=(255, 215, 0, 180))

    # 4-Stage Smooth Motion Graphics
    if t < 2.0:
        prog = min(1.0, t / 0.35)
        ease = 1 - (1 - prog) ** 3
        x_pos = int(1500 - 960 * ease)
        draw.text((x_pos, 900), "NEWS", font=font_en_xl, fill=(255, 215, 0, 255), anchor="mm")
        draw.text((1080 - x_pos, 1010), "UPDATE", font=font_en_xl, fill="white", anchor="mm")
    elif t < 5.0:
        local_t = t - 2.0
        prog = min(1.0, local_t / 0.35)
        ease = 1 - (1 - prog) ** 3
        x_pos = int(-450 + 990 * ease)
        wrapped1 = "\n".join(textwrap.wrap(line1_text, width=14))
        draw.multiline_text((x_pos, 940), wrapped1, font=font_ta_xl, fill="white", anchor="mm", align="center", spacing=28)
    elif t < 8.0:
        local_t = t - 5.0
        prog = min(1.0, local_t / 0.35)
        ease = 1 - (1 - prog) ** 3
        x_pos = int(1500 - 960 * ease)
        wrapped2 = "\n".join(textwrap.wrap(line2_text, width=14))
        draw.multiline_text((x_pos, 940), wrapped2, font=font_ta_xl, fill=(255, 240, 200, 255), anchor="mm", align="center", spacing=28)
    else:
        local_t = t - 8.0
        prog = min(1.0, local_t / 0.35)
        ease = 1 - (1 - prog) ** 3
        y_pos = int(1350 - 410 * ease)
        draw.text((540, y_pos - 55), "NEWS PAPER 360", font=font_en_lg, fill=(255, 215, 0, 255), anchor="mm")
        draw.text((540, y_pos + 45), "முழு விவரம் கீழே...", font=font_ta_sm, fill="white", anchor="mm")

    # Bottom Scrolling TV News Ticker
    draw.rectangle([0, 1680, 1080, 1920], fill=(180, 0, 20, 255))
    draw.rectangle([0, 1680, 1080, 1688], fill=(255, 215, 0, 255))
    ticker_x = int(1100 - ((t * 220) % 2200))
    draw.text((ticker_x, 1765), "BREAKING NEWS  •  NEWS PAPER 360  •  உடனுக்குடன் உலகச் செய்திகள்  •  முழு செய்தி கீழே உள்ள பதிவில்...", font=font_ta_sm, fill="white", anchor="lm")

    img.convert("RGB").save(f"frames/frame_{f:04d}.png")

subprocess.run([
    "ffmpeg", "-y", "-framerate", str(fps), "-i", "frames/frame_%04d.png",
    "-c:v", "libx264", "-pix_fmt", "yuv420p", "video_only.mp4"
], check=True)

# Real Rhythmic TV News Broadcast Music
music_expr = (
    "aevalsrc="
    "0.35*sin(2*PI*65.41*t)*exp(-4*mod(t\\,0.5))+"
    "0.22*sin(2*PI*130.81*t)*exp(-3*mod(t+0.25\\,0.5))+"
    "0.14*(sin(2*PI*261.63*t)+sin(2*PI*329.63*t)+sin(2*PI*392.00*t))*(0.6+0.4*sin(2*PI*2*t))+"
    "0.08*sin(2*PI*523.25*t)*lt(mod(t\\,0.25)\\,0.06)"
    ":s=44100:d=10"
)

subprocess.run([
    "ffmpeg", "-y",
    "-i", "video_only.mp4",
    "-f", "lavfi", "-i", music_expr,
    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
    "output.mp4"
], check=True)
