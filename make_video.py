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

full_voice_text = f"{main_headline}. {p1_text} {p2_text} {p3_text}"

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
        "edge-tts", "--voice", "ta-IN-PallaviNeural", "--rate=+12%",
        "--text", full_voice_text, "--write-media", "voice.mp3"
    ], check=True)
    if os.path.exists("voice.mp3") and os.path.getsize("voice.mp3") > 500:
        has_voice = True
except Exception:
    has_voice = False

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

# 1. Main Headline Font: LARGE & BOLD
font_ta_headline = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoSansTamil-Bold.ttf", 44)
# 2. Paragraph Font: SMALLER & NORMAL REGULAR (Not Bold!)
font_ta_para = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoSansTamil-Regular.ttf", 29)

GRAD_H = 560
blue_grad = Image.new("RGBA", (1040, GRAD_H), (0, 0, 0, 0))
g_draw = ImageDraw.Draw(blue_grad)
for y in range(GRAD_H):
    if y < 140:
        alpha = int(255 * ((y / 140.0) ** 1.4))
    else:
        alpha = 255
    ratio = min(1.0, y / float(GRAD_H))
    r = int(0 + 5 * (1 - ratio))
    g = int(42 + 25 * (1 - ratio))
    b = int(125 + 65 * (1 - ratio))
    g_draw.line([(0, y), (1040, y)], fill=(r, g, b, alpha))

os.makedirs("frames", exist_ok=True)

# Helper function to draw readable paragraph with subtle color highlights inside words (No top border color!)
def draw_colored_paragraph(draw_obj, cx, top_y, text_str, highlight_color):
    lines = textwrap.wrap(text_str, width=38)
    line_height = 44
    for idx, line in enumerate(lines):
        words = line.split(" ")
        # Measure total line width to center it cleanly
        total_w = sum(draw_obj.textlength(w + " ", font=font_ta_para) for w in words) - draw_obj.textlength(" ", font=font_ta_para)
        curr_x = cx - (total_w / 2.0)
        curr_y = top_y + (idx * line_height)
        for w_idx, word in enumerate(words):
            # Highlight every 3rd key word inside the paragraph with vibrant accent color
            w_col = highlight_color if (w_idx % 3 == 1 and len(word) > 3) else (245, 248, 255, 255)
            draw_obj.text((curr_x, curr_y), word, font=font_ta_para, fill=w_col, anchor="la")
            curr_x += draw_obj.textlength(word + " ", font=font_ta_para)

for f in range(total_frames):
    t = f / fps
    pulse = 0.5 + 0.5 * math.sin(t * 7.0)

    if t < 4.0:
        scene = 0
        local_t = t
        active_para = p1_text
        para_accent = (0, 235, 255, 255)      # Cyan highlight inside paragraph
        zoom = 1.0 + 0.12 * (local_t / 4.0)
    elif t < 8.0:
        scene = 1
        local_t = t - 4.0
        active_para = p2_text
        para_accent = (255, 210, 60, 255)     # Warm Gold highlight inside paragraph
        zoom = 1.12 - 0.12 * (local_t / 4.0)
    else:
        scene = 2
        local_t = t - 8.0
        active_para = p3_text
        para_accent = (120, 255, 165, 255)    # Mint Green highlight inside paragraph
        zoom = 1.0 + 0.12 * (local_t / 4.0)

    img = Image.new("RGB", (1080, 1080), color=(255, 255, 255))
    draw = ImageDraw.Draw(img, "RGBA")

    # 1. TOP WHITE HEADER (Clean, No Extra Top Border Colors)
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

    # 2. CENTER PHOTO FRAME BOX (110 to 650px)
    photo_y = 110
    if cards[scene]:
        zw, zh = int(CARD_W * zoom), int(CARD_H * zoom)
        z_img = cards[scene].resize((zw, zh), Image.Resampling.LANCZOS)
        zx = (zw - CARD_W) // 2
        zy = (zh - CARD_H) // 2
        img.paste(z_img.crop((zx, zy, zx + CARD_W, zy + CARD_H)), (20, photo_y))
    else:
        draw.rectangle([20, photo_y, 1060, photo_y + CARD_H], fill=(15, 40, 90, 255))

    # 3. SMOOTH ROYAL BLUE GRADIENT FADE (440 to 1000px)
    grad_y = 440
    img.paste(blue_grad, (20, grad_y), blue_grad)
    draw = ImageDraw.Draw(img, "RGBA")

    # Smooth Slide-In for Main Headline at start (0.0s)
    h_prog = min(1.0, t / 0.35)
    h_ease = 1 - (1 - h_prog) ** 3
    head_x = int(-360 + 900 * h_ease)

    # LARGE BOLD MAIN HEADLINE (Top Section of Blue Area)
    w_head = "\n".join(textwrap.wrap(main_headline, width=22))
    y_head_top = grad_y + 115
    bbox_h = draw.multiline_textbbox((head_x, y_head_top), w_head, font=font_ta_headline, align="center", spacing=12)
    head_h = bbox_h[3] - bbox_h[1]

    draw.multiline_text((head_x, y_head_top), w_head, font=font_ta_headline, fill=(255, 238, 0, 255), anchor="ma", align="center", spacing=12)

    # SMALLER NORMAL REGULAR PARAGRAPH BELOW HEADLINE (Smooth Slide per 4s Scene)
    p_prog = min(1.0, local_t / 0.3)
    p_ease = 1 - (1 - p_prog) ** 3
    para_cx = int(1440 - 900 * p_ease) if scene % 2 == 1 else int(-360 + 900 * p_ease)

    y_para_top = y_head_top + head_h + 26
    draw_colored_paragraph(draw, para_cx, y_para_top, active_para, para_accent)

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
