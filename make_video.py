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

base_rgb = hex_to_rgb(mood_color)

font_brand = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 64)
font_en_xl = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 88)
font_badge = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 38)
font_ta_xl = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoSansTamil-Bold.ttf", 60)
font_ta_sm = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoSansTamil-Bold.ttf", 36)

os.makedirs("frames", exist_ok=True)
fps = 24
total_seconds = 10
total_frames = fps * total_seconds

for f in range(total_frames):
    t = f / fps
    img = Image.new("RGB", (1080, 1920), color="#0B0C10")
    draw = ImageDraw.Draw(img)

    # Pulsing Glow & Box Movement Math (TV Channel Style)
    pulse = 0.5 + 0.5 * math.sin(t * 6.0)
    box_offset = int(18 * math.sin(t * 5.0))
    glow_r = min(255, int(base_rgb[0] + (255 - base_rgb[0]) * 0.45 * pulse))
    glow_g = min(255, int(base_rgb[1] + (255 - base_rgb[1]) * 0.45 * pulse))
    glow_b = min(255, int(base_rgb[2] + (255 - base_rgb[2]) * 0.45 * pulse))
    border_color = (glow_r, glow_g, glow_b)

    # Animated Outer Moving Frame (In & Out Motion)
    m = 45 + box_offset
    draw.rectangle([m, 280 + box_offset, 1080 - m, 1600 - box_offset], outline=border_color, width=6)
    
    # Inner Card
    draw.rounded_rectangle([85, 320, 995, 1560], radius=30, fill=base_rgb, outline="white", width=5)

    # Animated Corner Accent Boxes (Bright/Dim Effect)
    corner_col = (255, int(180 + 75 * pulse), int(50 + 150 * pulse))
    draw.rectangle([60 - box_offset, 260, 160 - box_offset, 290], fill=corner_col)
    draw.rectangle([920 + box_offset, 1590, 1020 + box_offset, 1620], fill=corner_col)

    # Top Brand Header (NEWS PAPER 360)
    draw.rectangle([0, 0, 1080, 220], fill="#B80000")
    draw.text((540, 110), "NEWS PAPER 360", font=font_brand, fill="white", anchor="mm")

    # LIVE Flashing Badge
    badge_bg = "#FFFFFF" if pulse > 0.35 else "#FFD166"
    draw.rounded_rectangle([400, 365, 680, 430], radius=12, fill=badge_bg)
    draw.text((540, 397), "LIVE UPDATE", font=font_badge, fill="#B80000", anchor="mm")

    # 4-Stage Slide Transitions
    if t < 2.0:
        prog = min(1.0, t / 0.4)
        x_pos = int(1600 - 1060 * (1 - (1 - prog) ** 3))
        draw.text((x_pos, 960), "NEWS UPDATE", font=font_en_xl, fill="white", anchor="mm")
    elif t < 5.0:
        local_t = t - 2.0
        prog = min(1.0, local_t / 0.4)
        x_pos = int(-500 + 1040 * (1 - (1 - prog) ** 3))
        wrapped1 = "\n".join(textwrap.wrap(line1_text, width=14))
        draw.multiline_text((x_pos, 960), wrapped1, font=font_ta_xl, fill="white", anchor="mm", align="center", spacing=26)
    elif t < 8.0:
        local_t = t - 5.0
        prog = min(1.0, local_t / 0.4)
        x_pos = int(1600 - 1060 * (1 - (1 - prog) ** 3))
        wrapped2 = "\n".join(textwrap.wrap(line2_text, width=14))
        draw.multiline_text((x_pos, 960), wrapped2, font=font_ta_xl, fill="white", anchor="mm", align="center", spacing=26)
    else:
        local_t = t - 8.0
        prog = min(1.0, local_t / 0.4)
        y_pos = int(1400 - 440 * (1 - (1 - prog) ** 3))
        draw.text((540, y_pos - 60), "BREAKING NEWS", font=font_en_xl, fill="#FFD166", anchor="mm")
        draw.text((540, y_pos + 60), "NEWS PAPER 360", font=font_brand, fill="white", anchor="mm")

    # Bottom Ticker Footer
    draw.rectangle([0, 1680, 1080, 1920], fill="#16181D")
    draw.text((540, 1800), "முழு செய்தி கீழே உள்ள பதிவில்...", font=font_ta_sm, fill="#FFD166", anchor="mm")

    img.save(f"frames/frame_{f:04d}.png")

subprocess.run([
    "ffmpeg", "-y", "-framerate", str(fps), "-i", "frames/frame_%04d.png",
    "-c:v", "libx264", "-pix_fmt", "yuv420p", "video_only.mp4"
], check=True)

audio_expr = "aevalsrc=0.25*sin(2*PI*523.25*t)*lt(mod(t\\,0.5)\\,0.12)+0.20*sin(2*PI*659.25*t)*between(mod(t\\,0.5)\\,0.12\\,0.24)+0.15*sin(2*PI*130.81*t):s=44100:d=10"

subprocess.run([
    "ffmpeg", "-y",
    "-i", "video_only.mp4",
    "-f", "lavfi", "-i", audio_expr,
    "-c:v", "copy", "-c:a", "aac", "-b:a", "128k", "-shortest",
    "output.mp4"
], check=True)
