import os
import subprocess
import textwrap

hook_text = os.environ.get("HOOK_TEXT", "").strip()
if not hook_text:
    hook_text = "BREAKING NEWS UPDATE"

mood_color = os.environ.get("MOOD_COLOR", "").strip()
if not mood_color or not mood_color.startswith("#"):
    mood_color = "#D90429"

wrapped_text = "\n".join(textwrap.wrap(hook_text.upper(), width=22))
with open("hook.txt", "w", encoding="utf-8") as f:
    f.write(wrapped_text)

# Scene 1: 2 Seconds "BREAKING NEWS" (Red Background)
cmd1 = [
    "ffmpeg", "-y", "-f", "lavfi", "-i", "color=c=#B80000:s=1080x1920:d=2",
    "-vf", "drawtext=text='BREAKING NEWS':fontcolor=white:fontsize=95:x=(w-text_w)/2:y=(h-text_h)/2:fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "-c:v", "libx264", "-pix_fmt", "yuv420p", "part1.mp4"
]

# Scene 2: 6 Seconds Hook Text (Dynamic Mood Color Background)
cmd2 = [
    "ffmpeg", "-y", "-f", "lavfi", "-i", f"color=c={mood_color}:s=1080x1920:d=6",
    "-vf", "drawtext=textfile=hook.txt:fontcolor=white:fontsize=75:line_spacing=20:x=(w-text_w)/2:y=(h-text_h)/2:fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "-c:v", "libx264", "-pix_fmt", "yuv420p", "part2.mp4"
]

subprocess.run(cmd1, check=True)
subprocess.run(cmd2, check=True)

with open("list.txt", "w") as f:
    f.write("file 'part1.mp4'\nfile 'part2.mp4'\n")

# Combine both scenes into final output.mp4
subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", "list.txt", "-c", "copy", "output.mp4"], check=True)
