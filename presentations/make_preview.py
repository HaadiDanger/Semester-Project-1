"""Make a contact sheet and a slide preview from PowerPoint's actual renders."""
from pathlib import Path
import argparse
import json
import sys

sys.path.insert(0, r"C:\Users\azeem\AppData\Local\Temp\opencode\iust-presentation-deps")
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
parser = argparse.ArgumentParser()
parser.add_argument("--check", default="structural-check.json")
parser.add_argument("--renders", default="preview")
parser.add_argument("--output-prefix", default="presentation-preview")
args = parser.parse_args()
checks = json.loads((ROOT / args.check).read_text(encoding="utf-8"))
slide_count = checks["slides"]
pages = [Image.open(ROOT / args.renders / f"slide-{i:02}.png").convert("RGB") for i in range(1, slide_count + 1)]
paper = "#e7e8e1"
thumb_w, thumb_h = 960, 540
gap, label_h = 28, 42
rows = (len(pages) + 1) // 2
sheet = Image.new("RGB", (2 * thumb_w + 3 * gap, rows * (thumb_h + label_h) + (rows + 1) * gap), paper)
draw = ImageDraw.Draw(sheet)
font = ImageFont.truetype(r"C:\Windows\Fonts\arial.ttf", 22)
names = ["1  /  Project & team", "2  /  Problem & tools", "3  /  How it works", "4  /  Discover", "5  /  Cafés & comparison", "6  /  Learning & next steps", "7  /  Thank you"]
if checks.get("slide_titles"):
    names = [f"{index}  /  {title}" for index, title in enumerate(checks["slide_titles"], 1)]
assert len(names) == len(pages), "Every rendered slide needs a preview label"
for index, (image, name) in enumerate(zip(pages, names)):
    x = gap + (index % 2) * (thumb_w + gap)
    if len(pages) % 2 and index == len(pages) - 1:
        x = (sheet.width - thumb_w) // 2
    y = gap + (index // 2) * (thumb_h + label_h + gap)
    draw.text((x, y + 6), name, fill="#1d2927", font=font)
    image = image.resize((thumb_w, thumb_h), Image.Resampling.LANCZOS)
    sheet.paste(image, (x, y + label_h))
png_path = ROOT / f"{args.output_prefix}.png"
pdf_path = ROOT / f"{args.output_prefix}.pdf"
sheet.save(png_path, optimize=True)
pages[0].save(pdf_path, save_all=True, append_images=pages[1:], resolution=144.0)
print(f"Preview: {png_path}")
print(f"{len(pages)}-page rendered preview: {pdf_path}")
