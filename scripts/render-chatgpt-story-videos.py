"""Render five original, silent, captioned vertical training videos.

Requires Pillow and ffmpeg. Run from the repository root.
"""
from pathlib import Path
import subprocess
import tempfile

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "chatgpt-story-lab"
OUT.mkdir(parents=True, exist_ok=True)
W, H = 1080, 1920
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

EPISODES = [
    ("THE CONFIDENT MISTAKE", [
        ("ChatGPT sounds certain.\nBut is it right?", "Maya needs to brief her manager about a security alert."),
        ("12 failed sign-ins", "An AI draft says: ‘The account was breached.’\nThe evidence does not say that."),
        ("Give it the facts.", "Audience: a nontechnical manager.\nFormat: three short bullets.\nRule: label missing facts unknown."),
        ("No access confirmed", "Ask for what happened, what we know, and what we still need to check."),
        ("You own the final claim.", "Try Chapter 1 at ChatGPT Story Lab."),
    ]),
    ("SAME FACTS, CLEARER MESSAGE", [
        ("Your manager has\n30 seconds.", "Maya's draft is accurate, but much too long."),
        ("Keep the evidence", "12 failed sign-ins. No successful sign-in confirmed."),
        ("Change the format", "Ask for no more than 60 words, plain language, and one next action."),
        ("Keep the uncertainty", "‘Not yet confirmed’ must survive the rewrite."),
        ("Short and accurate.", "Copy the prompt in Chapter 2."),
    ]),
    ("AN UPLOAD IS NOT PROOF", [
        ("A document can\nbe wrong too.", "Maya receives a fictional incident summary."),
        ("Ask for sources", "Turn the memo into an action table with a source section for each row."),
        ("Leave gaps visible", "Missing owner? Mark ‘not stated.’ Missing deadline? Mark ‘not stated.’"),
        ("Check the document", "Read each cited section and flag claims needing independent verification."),
        ("Verify before sharing.", "Practice in Chapter 3."),
    ]),
    ("REUSABLE WEEKLY UPDATE", [
        ("Stop starting\nfrom scratch.", "Maya needs this same briefing every week."),
        ("Make a template", "Confirmed facts · unknowns · actions · owners · sources"),
        ("Ask what is missing", "Tell ChatGPT to ask for inputs before writing a completed briefing."),
        ("Test with fake data", "Blank fields should stay blank instead of filling themselves with guesses."),
        ("Repeat with care.", "Copy the template in Chapter 4."),
    ]),
    ("WOULD YOU SEND THIS?", [
        ("Would you send this?", "‘The attacker accessed the account.’"),
        ("What do we know?", "12 failed sign-ins on a test account. No successful sign-in confirmed."),
        ("The claim goes too far", "Failed attempts do not prove account access."),
        ("Say what is supported", "‘Failed attempts were observed; account access is not confirmed.’"),
        ("Your turn.", "Take the decision quiz in Chapter 5."),
    ]),
]


def font(size, bold=False):
    return ImageFont.truetype(BOLD if bold else FONT, size)


def lines(draw, text, face, width):
    result = []
    for paragraph in text.split("\n"):
        words, row = paragraph.split(), ""
        for word in words:
            proposed = (row + " " + word).strip()
            if draw.textlength(proposed, font=face) > width and row:
                result.append(row)
                row = word
            else:
                row = proposed
        result.append(row)
    return result


def frame(ep, idx, title, headline, detail):
    im = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(im)
    for y in range(H):
        t = y / H
        base = (int(9 + 19*t), int(13 + 11*t), int(19 + 15*t))
        d.line((0, y, W, y), fill=base)
    d.ellipse((710, -170, 1510, 630), outline="#912b40", width=8)
    d.ellipse((790, -90, 1430, 550), outline="#60333c", width=4)
    d.rounded_rectangle((70, 165, 1010, 1800), radius=50, fill="#171b23", outline="#41444d", width=3)
    d.rounded_rectangle((120, 220, 355, 282), radius=28, fill="#cb2a3f")
    d.text((149, 230), "JP  /  AI LAB", font=font(26, True), fill="white")
    d.text((125, 335), f"EPISODE {ep:02d}     •     {title}", font=font(23, True), fill="#ffcf67")
    d.line((125, 415, 955, 415), fill="#474b56", width=2)
    y = 500
    size = 76 if len(headline) < 49 else 66
    heading = font(size, True)
    for line in lines(d, headline, heading, 800):
        d.text((125, y), line, font=heading, fill="#ffffff", stroke_width=0)
        y += size + 26
    y += 72
    d.rounded_rectangle((120, y, 960, min(y+520, 1510)), radius=28, fill="#262c37", outline="#606671", width=2)
    d.rounded_rectangle((150, y+35, 270, y+85), radius=22, fill="#7b2434")
    d.text((168, y+43), "NOTE", font=font(23, True), fill="#ffe6e7")
    yy = y + 130
    body = font(41)
    for line in lines(d, detail, body, 745):
        d.text((158, yy), line, font=body, fill="#e8e9ed")
        yy += 62
    d.text((125, 1615), "CHATGPT STORY LAB  •  JON PERRY", font=font(29, True), fill="#ffcf67")
    d.text((125, 1664), "Original lesson · fictional examples", font=font(27), fill="#adb5bf")
    for j in range(5):
        x = 125 + j*171
        d.rounded_rectangle((x, 1740, x+152, 1751), radius=5, fill="#e63a50" if j <= idx else "#535861")
    return im


for episode_number, (title, scenes) in enumerate(EPISODES, 1):
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        manifest = []
        for i, (headline, detail) in enumerate(scenes):
            image = tmp / f"scene-{i}.png"
            frame(episode_number, i, title, headline, detail).save(image, optimize=True)
            manifest.append(f"file '{image}'\nduration 4\n")
        manifest.append(f"file '{image}'\n")
        playlist = tmp / "slides.txt"
        playlist.write_text("".join(manifest))
        output = OUT / f"episode-{episode_number:02d}.mp4"
        subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(playlist), "-vf", "fps=24,format=yuv420p", "-frames:v", "480", "-c:v", "libx264", "-preset", "fast", "-crf", "27", "-movflags", "+faststart", str(output)], check=True)
        print(output, output.stat().st_size)
