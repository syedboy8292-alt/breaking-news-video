import os
import re
import math
import subprocess
import textwrap
import urllib.request
from PIL import Image, ImageDraw, ImageFont

main_headline = os.environ.get("MAIN_HEADLINE", "").strip() or "முக்கிய செய்தி"
p1_text = os.environ.get("PARA_PART1", "").strip() or "முக்கியச் செய்தி வெளியாகியுள்ளது."
p2_text = os.environ.get("PARA_PART2", "").strip() or "இது குறித்து அதிகாரப்பூர்வ தகவல் வெளியிடப்பட்டுள்ளது."
p3_text = os.environ.get("PARA_PART3", "").strip() or "மேலும் முழு விவரங்கள் கீழே உள்ள பதிவில் கொடுக்கப்பட்டுள்ளன."

def get_live_rates():
    gold, silver, petrol, diesel = "Rs.9,250/g", "Rs.108/g", "Rs.100.80/L", "Rs.92.39/L"
    headers = {"User-Agent": "Mozilla/5.0"}
    try:
        html = urllib.request.urlopen(urllib.request.Request("https://goodreturns.in", headers=headers), timeout=5).read().decode("utf-8", errors="ignore")
        m = re.search(r"22 Carat Gold Rate.*?₹\s*([0-9,]+)", html, re.S)
        if m: gold = f"Rs.{m.group(1)}/g"
    except Exception: pass
    try:
        html = urllib.request.urlopen(urllib.request.Request("https://goodreturns.in", headers=headers), timeout=5).read().decode("utf-8", errors="ignore")
        m = re.search(r"1 Gram Silver Rate.*?₹\s*([0-9,.]+)", html, re.S)
        if m: silver = f"Rs.{m.group(1)}/g"
    except Exception: pass
    try:
        html = urllib.request.urlopen(urllib.request.Request("https://goodreturns.in", headers=headers), timeout=5).read().decode("utf-8", errors="ignore")
        m = re.search(r"₹\s*(10[0-9]\.[0-9]{2})", html)
        if m: petrol = f"Rs.{m.group(1)}/L"
    except Exception: pass
    try:
        html = urllib.request.urlopen(urllib.request.Request("https://goodreturns.in", headers=headers), timeout=5).read().decode("utf-8", errors="ignore")
        m = re.search(r"₹\s*(9[0-9]\.[0-9]{2})", html)
        if m: diesel = f"Rs.{m.group(1)}/L"
    except Exception: pass
    return f"GOLD: {gold}   |   SILVER: {silver}   |   PETROL: {petrol}   |   DIESEL: {diesel}"

rates_ticker_text = get_live_rates()

# Clean 12-Second Video (4 seconds per photo & paragraph, No AI Voice!)
duration = 12.0
fps = 24
total_frames = int(fps * duration)

CARD_W, CARD_H = 1040, 540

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
font_rates = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 32)
font_ta_headline = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoSansTamil-Bold.ttf", 44)
font_ta_para = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoSansTamil-Regular.ttf", 29)

GRAD_H = 560
blue_grad = Image.new("RGBA", (1040, GRAD_H), (0, 0, 0, 0))
g_draw = ImageDraw.Draw(blue_grad)
for y in range(GRAD_H):
    alpha = int(255 * ((y / 140.0) ** 1.4)) if y < 140 else 255
    ratio = min(1.0, y / float(GRAD_H))
    g_draw.line([(0, y), (1040, y)], fill=(int(5 * (1 - ratio)), int(42 + 25 * (1 - ratio)), int(125 + 65 * (1 - ratio)), alpha))

base_template = Image.new("RGB", (1080, 1080), color=(255, 255, 255))
b_draw = ImageDraw.Draw(base_template)
b_draw.rectangle([30, 14, 165, 54], fill=(230, 0, 35))
b_draw.text((97, 34), "NEWS", font=font_en_news, fill="white", anchor="mm")
b_draw.text((97, 76), "UPDATE", font=font_en_upd, fill=(100, 110, 125), anchor="lm")

# Paste User's Uploaded Channel Logo (logo.png.png) on Top Right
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

ticker_strip = Image.new("RGB", (3400, 80), (255, 255, 255))
ts_draw = ImageDraw.Draw(ticker_strip)
ts_draw.line([(0, 0), (3400, 0)], fill=(230, 0, 35), width=4)
ts_draw.text((1050, 40), rates_ticker_text + "   |   " + rates_ticker_text, font=font_rates, fill=(215, 0, 30), anchor="lm")

w_head = "\n".join(textwrap.wrap(main_headline, width=22))
tmp_draw = ImageDraw.Draw(base_template)
bbox_h = tmp_draw.multiline_textbbox((540, 555), w_head, font=font_ta_headline, align="center", spacing=12)
head_h = bbox_h[3] - bbox_h[1]

def draw_colored_paragraph(draw_obj, cx, top_y, text_str, highlight_color):
    lines = textwrap.wrap(text_str, width=38)
    for idx, line in enumerate(lines):
        words = line.split(" ")
        total_w = sum(draw_obj.textlength(w + " ", font=font_ta_para) for w in words) - draw_obj.textlength(" ", font=font_ta_para)
        curr_x = cx - (total_w / 2.0)
        curr_y = top_y + (idx * 44)
        for w_idx, word in enumerate(words):
            w_col = highlight_color if (w_idx % 3 == 1 and len(word) > 3) else (245, 248, 255)
            draw_obj.text((curr_x, curr_y), word, font=font_ta_para, fill=w_col, anchor="la")
            curr_x += draw_obj.textlength(word + " ", font=font_ta_para)

ffmpeg_proc = subprocess.Popen([
    "ffmpeg", "-y", "-f", "rawvideo", "-vcodec", "rawvideo", "-s", "1080x1080",
    "-pix_fmt", "rgb24", "-r", str(fps), "-i", "-",
    "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", "video_only.mp4"
], stdin=subprocess.PIPE)

for f in range(total_frames):
    t = f / fps
    pulse = 0.5 + 0.5 * math.sin(t * 7.0)

    if t < 4.0:
        scene, local_t = 0, t
        active_para, para_accent = p1_text, (0, 235, 255)
        zoom = 1.0 + 0.12 * (local_t / 4.0)
    elif t < 8.0:
        scene, local_t = 1, t - 4.0
        active_para, para_accent = p2_text, (255, 210, 60)
        zoom = 1.12 - 0.12 * (local_t / 4.0)
    else:
        scene, local_t = 2, t - 8.0
        active_para, para_accent = p3_text, (120, 255, 165)
        zoom = 1.0 + 0.12 * (local_t / 4.0)

    img = base_template.copy()
    draw = ImageDraw.Draw(img)

    arrow_x = 240 + int(7 * pulse)
    draw.polygon([(arrow_x, 60), (arrow_x + 22, 76), (arrow_x, 92), (arrow_x + 9, 76)], fill=(230, 0, 35))

    photo_y = 110
    if cards[scene]:
        zw, zh = int(CARD_W * zoom), int(CARD_H * zoom)
        z_img = cards[scene].resize((zw, zh), Image.Resampling.BILINEAR)
        zx, zy = (zw - CARD_W) // 2, (zh - CARD_H) // 2
        img.paste(z_img.crop((zx, zy, zx + CARD_W, zy + CARD_H)), (20, photo_y))
    else:
        draw.rectangle([20, photo_y, 1060, photo_y + CARD_H], fill=(15, 40, 90))

    grad_y = 440
    img.paste(blue_grad, (20, grad_y), blue_grad)
    draw = ImageDraw.Draw(img)

    h_ease = 1 - (1 - min(1.0, t / 0.35)) ** 3
    head_x = int(-360 + 900 * h_ease)
    y_head_top = grad_y + 115
    draw.multiline_text((head_x, y_head_top), w_head, font=font_ta_headline, fill=(255, 238, 0), anchor="ma", align="center", spacing=12)

    p_ease = 1 - (1 - min(1.0, local_t / 0.3)) ** 3
    para_cx = int(1440 - 900 * p_ease) if scene % 2 == 1 else int(-360 + 900 * p_ease)
    draw_colored_paragraph(draw, para_cx, y_head_top + head_h + 26, active_para, para_accent)

    offset_x = int((t * 210) % 1800)
    img.paste(ticker_strip.crop((offset_x, 0, offset_x + 1040, 80)), (20, 1000))

    ffmpeg_proc.stdin.write(img.tobytes())

ffmpeg_proc.stdin.close()
ffmpeg_proc.wait()
