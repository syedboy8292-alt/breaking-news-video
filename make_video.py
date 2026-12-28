import os
import math
import subprocess
import textwrap
from PIL import Image, ImageDraw, ImageFont

p1_text = os.environ.get("PARA_PART1", "").strip() or "முக்கியச் செய்தி வெளியாகியுள்ளது. இது குறித்து முழு விவரங்கள் தற்போது வெளியிடப்பட்டுள்ளன."
p2_text = os.environ.get("PARA_PART2", "").strip() or "மேலும் இது தொடர்பான கூடுதல் தகவல்கள் மற்றும் முழு செய்தி கீழே உள்ள பதிவில் கொடுக்கப்பட்டுள்ளன."
rates_ticker_text = os.environ.get("RATES_TICKER", "").strip() or "NEWS PAPER 360   |   உடனுக்குடன் உண்மைச் செய்திகள்   |   தமிழ்நாடு, இந்தியா மற்றும் உலகச் செய்திகள்"

# 16 Seconds (8s for Para 1 + 8s for Para 2 so 250 characters are easy to read!)
duration = 16.0
fps = 24
total_frames = int(fps * duration)

CARD_W, CARD_H = 1040, 520

def load_card_photo(fname):
    if os.path.exists(fname) and os.path.getsize(fname) > 1000:
        try:
            raw = Image.open(fname).convert("RGB")
            aspect = raw.width / raw.height
            if aspect > CARD_W / CARD_H:
                nh, nw = CARD_H, int(CARD_H * aspect)
            else:
                nw, nh = CARD_W, int(CARD_W / aspect)
            res = raw.resize((nw, nh), Image.Resampling.BILINEAR)
            l = (nw - CARD_W) // 2
            t = (nh - CARD_H) // 5
            return res.crop((l, t, l + CARD_W, t + CARD_H))
        except Exception:
            pass
    return None

cards = [load_card_photo(fn) for fn in ["photo1.jpg", "photo2.jpg", "photo3.jpg"]]
valid_c = next((c for c in cards if c is not None), None)
cards = [c if c is not None else valid_c for c in cards]

font_en_news = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 30)
font_en_upd = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 28)
font_rates = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoSansTamil-Bold.ttf", 30)
font_ta_para = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoSansTamil-Bold.ttf", 31)

GRAD_H = 580
blue_grad = Image.new("RGBA", (1040, GRAD_H), (0, 0, 0, 0))
g_draw = ImageDraw.Draw(blue_grad)
for y in range(GRAD_H):
    alpha = int(255 * ((y / 130.0) ** 1.4)) if y < 130 else 255
    ratio = min(1.0, y / float(GRAD_H))
    g_draw.line([(0, y), (1040, y)], fill=(int(5 * (1 - ratio)), int(42 + 25 * (1 - ratio)), int(125 + 65 * (1 - ratio)), alpha))

base_template = Image.new("RGB", (1080, 1080), color=(255, 255, 255))
b_draw = ImageDraw.Draw(base_template)
b_draw.rectangle([30, 14, 165, 54], fill=(230, 0, 35))
b_draw.text((97, 34), "NEWS", font=font_en_news, fill="white", anchor="mm")
b_draw.text((97, 76), "UPDATE", font=font_en_upd, fill=(100, 110, 125), anchor="lm")

logo_file = "logo.png.png" if os.path.exists("logo.png.png") else ("logo.png" if os.path.exists("logo.png") else None)
if logo_file:
    raw_logo = Image.open(logo_file).convert("RGBA")
    l_h = 84
    l_w = int(raw_logo.width * (l_h / raw_logo.height))
    if l_w > 340:
        l_w = 340
        l_h = int(raw_logo.height * (l_w / raw_logo.width))
    user_logo = raw_logo.resize((l_w, l_h), Image.Resampling.LANCZOS)
    base_template.paste(user_logo, (1050 - l_w, 13 + (84 - l_h) // 2), user_logo)

ticker_strip = Image.new("RGB", (5200, 80), (255, 255, 255))
ts_draw = ImageDraw.Draw(ticker_strip)
ts_draw.line([(0, 0), (5200, 0)], fill=(230, 0, 35), width=4)
ts_draw.text((1050, 40), rates_ticker_text + "   |   " + rates_ticker_text, font=font_rates, fill=(215, 0, 30), anchor="lm")

# Optimized for 250 Characters (Up to 7 lines, alternating highlight on lines 1 & 4)
def draw_sample_style_paragraph(draw_obj, cx, start_y, text_str, accent_color):
    lines = textwrap.wrap(text_str, width=38)[:7]
    line_h = 46
    for idx, line in enumerate(lines):
        col = accent_color if idx in (0, 3) else (255, 255, 255)
        draw_obj.text((cx, start_y + idx * line_h), line, font=font_ta_para, fill=col, anchor="ma")

ffmpeg_proc = subprocess.Popen([
    "ffmpeg", "-y", "-f", "rawvideo", "-vcodec", "rawvideo", "-s", "1080x1080",
    "-pix_fmt", "rgb24", "-r", str(fps), "-i", "-",
    "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", "video_only.mp4"
], stdin=subprocess.PIPE)

for f in range(total_frames):
    t = f / fps
    pulse = 0.5 + 0.5 * math.sin(t * 7.0)

    # 3 Photos change across 16s (0-5.3s, 5.3-10.6s, 10.6-16s)
    if t < 5.33:
        img_idx = 0
        zoom = 1.0 + 0.10 * (t / 5.33)
    elif t < 10.66:
        img_idx = 1
        zoom = 1.10 - 0.10 * ((t - 5.33) / 5.33)
    else:
        img_idx = 2
        zoom = 1.0 + 0.10 * ((t - 10.66) / 5.34)

    # 2 Paragraphs (250 chars each): 0-8s & 8-16s
    if t < 8.0:
        para_idx = 0
        local_p_t = t
        active_para = p1_text
        line_accent = (255, 238, 0)
    else:
        para_idx = 1
        local_p_t = t - 8.0
        active_para = p2_text
        line_accent = (0, 238, 255)

    img = base_template.copy()
    draw = ImageDraw.Draw(img)

    arrow_x = 240 + int(7 * pulse)
    draw.polygon([(arrow_x, 60), (arrow_x + 22, 76), (arrow_x, 92), (arrow_x + 9, 76)], fill=(230, 0, 35))

    photo_y = 110
    if cards[img_idx]:
        zw, zh = int(CARD_W * zoom), int(CARD_H * zoom)
        z_img = cards[img_idx].resize((zw, zh), Image.Resampling.BILINEAR)
        zx = (zw - CARD_W) // 2
        zy = (zh - CARD_H) // 5
        img.paste(z_img.crop((zx, zy, zx + CARD_W, zy + CARD_H)), (20, photo_y))
    else:
        draw.rectangle([20, photo_y, 1060, photo_y + CARD_H], fill=(15, 40, 90))

    grad_y = 420
    img.paste(blue_grad, (20, grad_y), blue_grad)
    draw = ImageDraw.Draw(img)

    p_ease = 1 - (1 - min(1.0, local_p_t / 0.35)) ** 3
    para_cx = int(1440 - 900 * p_ease) if para_idx == 1 else int(-360 + 900 * p_ease)
    draw_sample_style_paragraph(draw, para_cx, grad_y + 135, active_para, line_accent)

    offset_x = int((t * 230) % 2500)
    img.paste(ticker_strip.crop((offset_x, 0, offset_x + 1040, 80)), (20, 1000))

    ffmpeg_proc.stdin.write(img.tobytes())

ffmpeg_proc.stdin.close()
ffmpeg_proc.wait()
