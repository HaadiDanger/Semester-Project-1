"""Download the official IUST logo; leave application files and data untouched."""

from pathlib import Path
import hashlib
import json
import sys
import urllib.request

DEPS = Path(r"C:\Users\azeem\AppData\Local\Temp\opencode\iust-presentation-deps")
sys.path.insert(0, str(DEPS))
from PIL import Image

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "assets"
ASSETS.mkdir(parents=True, exist_ok=True)

url = "https://www.iust.ac.in/images/iustlogo.png"
request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
with urllib.request.urlopen(request, timeout=30) as response:
    data = response.read()
logo = ASSETS / "iust-official-logo.png"
logo.write_bytes(data)
with Image.open(logo) as image:
    dimensions = list(image.size)
    image.verify()

record = {
    "logo": {
        "file": logo.name,
        "source": url,
        "website": "https://www.iust.ac.in/",
        "retrieved_on": "2026-11-16",
        "sha256": hashlib.sha256(data).hexdigest(),
        "dimensions": dimensions,
        "use": "University identification on a classroom project cover; not an endorsement claim.",
    },
    "learning_videos": [
        {"title": "JavaScript VARIABLES are easy!", "author": "Bro Code", "url": "https://youtu.be/nbX0MIV7-Ek"},
        {"title": "Supabase Tutorial for Beginners 2026: How to Use Supabase", "author": "Mikey Vibe Coding", "url": "https://youtu.be/hVrSGKGU24g"},
        {"title": "Static vs. Dynamic Website", "author": "Verpex", "url": "https://youtu.be/qSz7SDCR9e4"},
        {"title": "Introduction to React Js + Installation | Complete React Course in Hindi #1", "author": "CodeWithHarry", "url": "https://youtu.be/-mJFZp84TIY"},
    ],
    "video_verification": "Titles and authors verified with YouTube oEmbed on 2026-11-16; videos were supplied by the team.",
    "design_references": [
        {"name": "Kinfolk", "url": "https://www.kinfolk.com/", "principle": "Editorial hierarchy, spacing and restrained layout."},
        {"name": "Studio Freight", "url": "https://studiofreight.com/", "principle": "Purposeful motion and distinctive visual direction."},
    ],
    "design_reference_evidence": "docs/implementation-report.md, Editorial refinement / Direction and references. Principles only; no copied templates or proprietary code.",
    "ai_tools": {
        "source": "Names and free-tier descriptions supplied by the project team; not independently verified.",
        "names": ["GPT 6.1", "Astra", "5.6", "Cursor AI models", "Grok 4.6 (free)", "Claude Sonnet (free)", "GPT (free)"],
        "role": "Development assistance, not runtime integrations in the website.",
    },
    "presentation_design_reference": {
        "name": "Dr. Echo Rivera — Slide Design Service Case Study: Dr. Laura Portwood-Stacer",
        "url": "https://www.echorivera.com/blog/slide-design-service-case-study-dr-laura-portwood-stacer",
        "principles": "Large type, short text, contrast, visual evidence and varied custom layouts; no copied slide artwork.",
    },
}
(ASSETS / "sources.json").write_text(json.dumps(record, indent=2, ensure_ascii=False), encoding="utf-8")
print(json.dumps({"logo": str(logo), "dimensions": dimensions}, indent=2))
