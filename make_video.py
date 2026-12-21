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

voice_texts = [f"{main_headline}. {p1_text}", p2_text, p3_text]
seg_durations = [4.0, 4.0, 4.0]
voice_files = ["v1.mp3", "v2.mp3", "v3.mp3"]
has_all_voices = True

for i, (vtxt, vfile) in enumerate(zip(voice_texts, voice_files)):
    try:
        subprocess.run(["edge-tts", "--voice", "ta-IN-PallaviNeural", "--rate=+8%", "--text", vtxt, "--write-media", vfile], check=True)
        if os.path.exists(vfile) and os.path.getsize(vfile) > 500:
            probe = subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", vfile]).decode().strip()
            seg_durations[i] = max(3.2, float(probe) + 0.35)
        else:
            has_all_voices = False
    except Exception:
        has_all_voices = False

if has_all_voices:
    with open("vlist.txt", "w") as vf:
        for i, vfile in enumerate(voice_files):
            padded = f"vp{i}.mp3"
            subprocess.run(["ffmpeg", "-y", "-i", vfile, "-af", f"apad=whole_dur={seg_durations[i]}", "-c:a", "libmp3lame", padded], check=True)
            vf.write(f"file '{padded}'\n")
    subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", "vlist.txt", "-c", "copy", "voice.mp3"], check=True)

t_end1 = seg_durations[0]
t_end2 = seg_durations[0] + seg_durations[1]
duration = seg_durations[0] + seg_durations[1] + seg_durations[2]
fps = 20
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
font_logo_lg = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 34)
font_logo_sm = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 24)
font_logo_xs = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 16)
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

# Pre-render static white base & ticker strip once for 50x faster rendering!
base_template = Image.new("RGB", (1080, 1080), color=(255, 255, 255))
b_draw = ImageDraw.Draw(base_template)
b_draw.rectangle([30, 14, 165, 54], fill=(230, 0, 35))
b_draw.text((97, 34), "NEWS", font=font_en_news, fill="white", anchor="mm")
b_draw.text((97, 76), "UPDATE", font=font_en_upd, fill=(100, 110, 125), anchor="lm")
b_draw.rounded_rectangle([740, 14, 1050, 94], radius=10, fill=(20, 20, 25))
b_draw.rectangle([975, 14, 1050, 94], fill=(230, 0, 35))
b_draw.text((857, 38), "NEWS PAPER", font=font_logo_sm, fill="white", anchor="mm")
b_draw.text((857, 68), "TAMIL LIVE", font=font_logo_xs, fill=(255, 215, 0), anchor="mm")
b_draw.text((1012, 54), "360", font=font_logo_lg, fill="white", anchor="mm")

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

# Direct Pipe to FFmpeg (No slow PNG saving!)
ffmpeg_proc = subprocess.Popen([
    "ffmpeg", "-y", "-f", "rawvideo", "-vcodec", "rawvideo", "-s", "1080x1080",
    "-pix_fmt", "rgb24", "-r", str(fps), "-i", "-",
    "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", "video_only.mp4"
], stdin=subprocess.PIPE)

for f in range(total_frames):
    t = f / fps
    pulse = 0.5 + 0.5 * math.sin(t * 7.0)

    if t < t_end1:
        scene, local_t, seg_dur = 0, t, seg_durations[0]
        active_para, para_accent = p1_text, (0, 235, 255)
        zoom = 1.0 + 0.12 * (local_t / seg_dur)
    elif t < t_end2:
        scene, local_t, seg_dur = 1, t - t_end1, seg_durations[1]
        active_para, para_accent = p2_text, (255, 210, 60)
        zoom = 1.12 - 0.12 * (local_t / seg_dur)
    else:
        scene, local_t, seg_dur = 2, t - t_end2, seg_durations[2]
        active_para, para_accent = p3_text, (120, 255, 165)
        zoom = 1.0 + 0.12 * (local_t / seg_dur)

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
os.system(f"ffmpeg -y -i video_only.mp4 {'-i voice.mp3' if has_all_voices else ''} -f lavfi -i 'aevalsrc=0.15*sin(2*PI*65.41*t)*exp(-4*mod(t,0.5))+0.07*(sin(2*PI*261.63*t)+sin(2*PI*329.63*t)+sin(2*PI*392.00*t))*(0.6+0.4*sin(2*PI*2*t)):s=44100:d={duration}' {'-filter_complex \"[1:a]volume=1.6[v];[2:a]volume=0.30[m];[v][m]amix=inputs=2:duration=longest[aout]\" -map 0:v -map \"[aout]\"' if has_all_voices else ''} -c:v copy -c:a aac -b:a 192k -t {duration} output.mp4")


