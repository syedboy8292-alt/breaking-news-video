import os
import subprocess
import textwrap
from PIL import Image, ImageDraw, ImageFont

hook_text = os.environ.get("HOOK_TEXT", "").strip()
if not hook_text:
    hook_text = "முக்கிய செய்தி"

mood_color = os.environ.get("MOOD_COLOR", "").strip()
if not mood_color or not mood_color.startswith("#"):
    mood_color = "#D90429"

# 1. Create Scene 1 Image: "NEWS UPDATE" (Red Background)
img1 = Image.new("RGB", (1080, 1920), color="#B80000")
draw1 = ImageDraw.Draw(img1)
font_en = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 95)
draw1.text((540, 960), "NEWS UPDATE", font=font_en, fill="white", anchor="mm")
img1.save("scene1.png")

# 2. Create Scene 2 Image: Tamil Hook Text (Dynamic Mood Color Background)
img2 = Image.new("RGB", (1080, 1920), color=mood_color)
draw2 = ImageDraw.Draw(img2)
font_ta = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoSansTamil-Bold.ttf", 68)

wrapped_lines = textwrap.wrap(hook_text, width=18)
wrapped_text = "\n".join(wrapped_lines)
draw2.multiline_text((540, 960), wrapped_text, font=font_ta, fill="white", anchor="mm", align="center", spacing=28)
img2.save("scene2.png")

# 3. Convert Images to Video Clips
subprocess.run([
    "ffmpeg", "-y", "-loop", "1", "-i", "scene1.png",
    "-c:v", "libx264", "-t", "2", "-pix_fmt", "yuv420p", "part1.mp4"
], check=True)

subprocess.run([
    "ffmpeg", "-y", "-loop", "1", "-i", "scene2.png",
    "-c:v", "libx264", "-t", "6", "-pix_fmt", "yuv420p", "part2.mp4"
], check=True)

with open("list.txt", "w") as f:
    f.write("file 'part1.mp4'\nfile 'part2.mp4'\n")

subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", "list.txt", "-c", "copy", "video_only.mp4"], check=True)

# 4. Generate Urgent News Pulse Audio (8 seconds) & Merge with Video
audio_expr = "aevalsrc=0.25*sin(2*PI*523.25*t)*lt(mod(t\\,0.5)\\,0.12)+0.20*sin(2*PI*659.25*t)*between(mod(t\\,0.5)\\,0.12\\,0.24)+0.15*sin(2*PI*130.81*t):s=44100:d=8"

subprocess.run([
    "ffmpeg", "-y",
    "-i", "video_only.mp4",
    "-f", "lavfi", "-i", audio_expr,
    "-c:v", "copy", "-c:a", "aac", "-b:a", "128k", "-shortest",
    "output.mp4"
], check=True)
