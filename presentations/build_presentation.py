"""Create an editable, seven-slide classroom deck from real IUST Orbit captures.

Only presentation artifacts are written. The application and database are unchanged.
Install python-pptx into the approved temporary dependency directory before running.
"""

from datetime import datetime, timezone
from pathlib import Path
import hashlib
import json
import sys

DEPS = Path(r"C:\Users\azeem\AppData\Local\Temp\opencode\iust-presentation-deps")
sys.path.insert(0, str(DEPS))

from PIL import Image
from lxml import etree
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_AUTO_SHAPE_TYPE, MSO_CONNECTOR
from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE, PP_ALIGN
from pptx.oxml.xmlchemy import OxmlElement
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "assets"
OUTPUT = ROOT / "IUST-Orbit-Class-Presentation.pptx"
W, H = 13.333333, 7.5
SLIDE_COUNT = 7

# A restrained editorial palette taken from the project's own identity.
PAPER = "F4F1E9"
INK = "1D2927"
BODY = "43534B"
RULE = "CBD2C3"
SAGE = "BBCBB8"
COPPER = "A45E43"
COPPER_LIGHT = "DFA58B"
WHITE = "FFFFFF"
SERIF = "Georgia"
SANS = "Arial"

prs = Presentation()
prs.slide_width = Inches(W)
prs.slide_height = Inches(H)
props = prs.core_properties
props.title = "IUST Orbit — Campus skills, portfolios and café prices"
props.subject = "Seven-slide classroom web-project presentation"
props.author = "Mohammad Haadi; Asawira; Mohammad Dawar"
props.keywords = "IUST, React, Supabase, PostgreSQL, campus directory, portfolios, café comparison"
props.comments = "Mentor: Anam Iqball. Real local application screenshots captured 16 November 2026."
props.created = datetime(2026, 11, 16, 0, 0, tzinfo=timezone.utc)
props.modified = datetime(2026, 11, 16, 0, 0, tzinfo=timezone.utc)


def rgb(value):
    return RGBColor.from_string(value)


def rect(slide, x, y, w, h, fill, line=None, line_width=0.75, name=None):
    shape = slide.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    if name:
        shape.name = name
    shape.fill.solid()
    shape.fill.fore_color.rgb = rgb(fill)
    if line:
        shape.line.color.rgb = rgb(line)
        shape.line.width = Pt(line_width)
    else:
        shape.line.fill.background()
    return shape


def line(slide, x1, y1, x2, y2, color=RULE, width=0.75):
    shape = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    shape.line.color.rgb = rgb(color)
    shape.line.width = Pt(width)
    return shape


def text(slide, value, x, y, w, h, size=20, color=INK, font=SANS,
         bold=False, italic=False, align=PP_ALIGN.LEFT, leading=None,
         link=None, name=None):
    shape = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    shape.name = name or f"Text {len(slide.shapes)}"
    tf = shape.text_frame
    tf.clear()
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.word_wrap = True
    tf.auto_size = MSO_AUTO_SIZE.NONE
    tf.vertical_anchor = MSO_ANCHOR.TOP
    for index, content in enumerate(value.split("\n")):
        paragraph = tf.paragraphs[0] if index == 0 else tf.add_paragraph()
        paragraph.alignment = align
        paragraph.space_before = paragraph.space_after = Pt(0)
        paragraph.line_spacing = Pt(leading or size * 1.24)
        run = paragraph.add_run()
        run.text = content
        run.font.name = font
        run.font.size = Pt(size)
        run.font.bold = bold
        run.font.italic = italic
        run.font.color.rgb = rgb(color)
        if link:
            run.hyperlink.address = link
            run.font.underline = False
    return shape


def label(slide, value, x, y, w=5, color=COPPER, size=11):
    return text(slide, value.upper(), x, y, w, 0.25, size=size, color=color, bold=True, leading=size * 1.2)


def title(slide, value, dark=False, width=12.02, size=35):
    return text(slide, value, 0.65, 0.59, width, 0.75, size=size, color=PAPER if dark else INK, font=SERIF, leading=size * 1.1, name="Slide title")


def footer(slide, number, dark=False, short=False, hint=None):
    color = SAGE if dark else BODY
    end = 8.45 if short else 12.69
    line(slide, 0.65, 7.08, end, 7.08, "526453" if dark else RULE)
    text(slide, hint or "IUST Orbit  /  Web project", 0.65, 7.19, 10.5, 0.20, size=10.2, color=color, leading=11.5)
    text(slide, f"{number} / {SLIDE_COUNT}", 12.14, 7.16, 0.55, 0.26, size=11, color=SAGE if (dark or short) else BODY, align=PP_ALIGN.RIGHT, leading=13)


def picture(slide, filename, x, y, w, h=None, alt=None):
    path = ASSETS / filename
    with Image.open(path) as image:
        iw, ih = image.size
    h = h or w * ih / iw
    # Screenshots are never stretched or recoloured. Use a precise aspect ratio.
    if abs(w / h - iw / ih) > 0.01:
        raise ValueError(f"Image aspect ratio would be distorted: {filename}")
    shape = slide.shapes.add_picture(str(path), Inches(x), Inches(y), width=Inches(w), height=Inches(h))
    shape.name = filename
    shape.line.color.rgb = rgb("526453")
    shape.line.width = Pt(0.65)
    c_nv_pr = shape._element.find(".//{http://schemas.openxmlformats.org/drawingml/2006/picture}cNvPr")
    if c_nv_pr is not None:
        c_nv_pr.set("descr", alt or filename)
    return shape


def arrow(slide, x, y):
    shape = slide.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.RIGHT_ARROW, Inches(x), Inches(y), Inches(0.30), Inches(0.22))
    shape.fill.solid()
    shape.fill.fore_color.rgb = rgb(COPPER)
    shape.line.fill.background()
    return shape


def slide(bg=PAPER):
    value = prs.slides.add_slide(prs.slide_layouts[6])
    value.background.fill.solid()
    value.background.fill.fore_color.rgb = rgb(bg)
    # One restrained fade, advanced by the presenter, with no timed auto-advance.
    transition = OxmlElement("p:transition")
    transition.set("spd", "med")
    transition.set("advClick", "1")
    transition.append(OxmlElement("p:fade"))
    value._element.append(transition)
    return value


NOTES = [
    {
        "title": "IUST Orbit",
        "time": "35–45 seconds",
        "say": (
            "Good morning everyone. We are Mohammad Haadi, Asawira and Mohammad Dawar, "
            "and our mentor is Anam Iqball. Our project is called IUST Orbit.\n\n"
            "We wanted to build something useful for our campus, not just a static website. "
            "Orbit brings three things together: finding people by their skills, showing student "
            "work through portfolios, and browsing campus café menus and prices.\n\n"
            "The screenshot is our actual home interface. From here, a user can search the campus "
            "directory, explore cafés, or create a profile. In this presentation, we will explain "
            "the problem, the technology behind it and the main screens."
        ),
        "pointer": "Point to the home-page search box, then to the navigation links.",
        "accuracy": "The IUST emblem is extracted from the official website's logo. This is an independent student project, not an official university service or endorsement.",
    },
    {
        "title": "Why we built it",
        "time": "60–75 seconds",
        "say": (
            "The main problem we are targeting is that useful campus information is scattered. "
            "If we need someone who can code, design, take photographs or offer another student "
            "service, we often have to ask around. Student projects and skills can also remain "
            "unnoticed outside someone's own class. Food menus and prices are another everyday "
            "example: it should be easier to check our options before deciding where to eat.\n\n"
            "Our response is one searchable platform for these needs. The working application "
            "uses React, Vite, CSS, Framer Motion and Supabase with PostgreSQL.\n\n"
            "We also used AI assistance during development. Our team's list includes GPT 6.1, "
            "Astra, 5.6, Cursor AI models, Grok 4.6, Claude Sonnet and a free GPT model. The free "
            "labels refer to the access our team used. These are development tools, not chatbots "
            "or AI services integrated into the finished website."
        ),
        "pointer": "Explain the three campus problems before reading the technology sidebar.",
        "accuracy": "The problems describe the project's intended use cases, not a measured survey. Model names and free-tier labels are team-reported; the exact provider/version of 'Astra' and '5.6' was not supplied. Do not invent a model identity or benchmark.",
    },
    {
        "title": "How the website works",
        "time": "90–110 seconds",
        "say": (
            "We can understand the application in three parts.\n\n"
            "First is the frontend, which runs in the browser. JavaScript is our main programming "
            "language. React is a JavaScript library, not a separate language. We use it to build "
            "reusable components such as search bars, profile cards and forms. JSX is the "
            "HTML-like syntax inside those components. HTML provides the page structure, while "
            "Tailwind CSS and custom CSS control the layout and appearance. Framer Motion and "
            "CSS animations provide transitions and the orbit effects. Vite runs the development "
            "server and builds the frontend for deployment.\n\n"
            "Second is the backend. Supabase gives us authentication, APIs, storage and Edge "
            "Functions. Authentication checks the user's session. SQL and PL/pgSQL database "
            "functions perform queries and validation. Our JavaScript Edge Functions run with "
            "Deno and handle uploaded-image processing and permission-checked image access.\n\n"
            "Third is PostgreSQL, the actual database inside our Supabase setup. A database is "
            "an organised collection of stored information, like related tables. Profiles, "
            "skills, café listings and prices are connected by IDs and remain saved after we "
            "close a page. Access rules protect private records.\n\n"
            "For example, searching for Programming sends an API request. The database finds "
            "matching profiles that the visitor may view, returns the result, and React updates "
            "the cards without reloading the whole page. A profile is saved as a draft; public "
            "publication follows eligibility, content-review and consent rules."
        ),
        "pointer": "Trace the three columns left to right, then walk through the search-example strip.",
        "accuracy": "Supabase is the backend platform; PostgreSQL is the database. Node.js/npm run tooling and scripts; the Edge runtime is Deno. Public reads can be anonymous, while owner/admin actions have backend permissions. No separate Express, PHP, MongoDB or Python application backend is claimed.",
    },
    {
        "title": "Discover the people around you",
        "time": "55–70 seconds",
        "say": (
            "This is the Discover section of our website. Instead of searching only by a name, "
            "we can also search for a skill or category. For example, we could look for someone "
            "interested in programming, photography, sports or cooking.\n\n"
            "The filters let us narrow the results by category, skill, department, programme, "
            "student or graduate status, and academic stage. Results are loaded from Supabase "
            "and displayed as profile cards, with pagination for larger result sets.\n\n"
            "Opening a profile shows the information its owner is allowed to share, including "
            "skills, portfolio entries and optional contact links. Registered users can save "
            "their own drafts, upload photographs and portfolio images, and choose visibility "
            "settings. Eligibility and content are reviewed separately before public discovery. "
            "The current local demo uses clearly labelled sample profiles; these are not "
            "verified university identities."
        ),
        "pointer": "Point to the search box, the filters and one profile card. Do not read every filter aloud.",
        "accuracy": "The screenshot was captured from the retained local database on 16 November 2026: 45 public sample profiles. Contact links are implemented; built-in messaging is not.",
    },
    {
        "title": "Browse the menu. Compare the price.",
        "time": "60–75 seconds",
        "say": (
            "The second main part is the campus café section. Our local application includes "
            "BREW AND BRINK and NESCAFÉ IUST. Users can browse categories, search for an item, "
            "sort by price and set a budget. The listed menus contain 29 Brew and Brink entries "
            "and 30 NESCAFÉ entries. The item names and amounts come from the supplied menus "
            "and are stored in the database.\n\n"
            "On the right is the actual price-comparison screen. We choose two cafés and the "
            "application compares matching published items by name and size label. It highlights "
            "the lower listed price and shows the difference.\n\n"
            "For example, Cheese Fries are listed at 150 rupees at Brew and Brink and 90 rupees "
            "at NESCAFÉ IUST: a difference of 60 rupees. Cold Coffee shows a 40-rupee difference, "
            "and Chicken Popcorn a 10-rupee difference. This helps someone compare options, "
            "but we should still confirm serving size and availability at the counter. Food "
            "photographs are credited illustrations, not photographs of the cafés' actual servings."
        ),
        "pointer": "Show the budget control on the left, then the Cheese Fries card on the right.",
        "accuracy": "Three live matches were captured on 16 November 2026. Compare listed prices, not equal quantities: serving quantities were not supplied. Food ordering, payments and live inventory are not implemented.",
    },
    {
        "title": "Learning, inspiration & next steps",
        "time": "50–65 seconds",
        "say": (
            "We learned the basic concepts from tutorials and documentation, then applied them "
            "in this project. Bro Code helped with JavaScript variables, CodeWithHarry with React "
            "and installation, Mikey Vibe Coding with Supabase, and Verpex with the difference "
            "between static and dynamic websites. All four video links are on this slide.\n\n"
            "For the visual direction, our project notes record Kinfolk as a reference for "
            "typography and spacing, and Studio Freight for purposeful motion. We used those "
            "principles rather than copying their pages or code.\n\n"
            "A useful lesson was understanding how the screen, backend and database work "
            "together. We also learned why validation, privacy settings and testing matter, "
            "not just the look of a page.\n\n"
            "Our next steps are to add genuine campus reference data and eligibility decisions, "
            "activate external email delivery, plan public hosting, and add more cafés from "
            "supplied menus. The application currently runs locally."
        ),
        "pointer": "Name the learning topics briefly. Use the clickable references only if the class asks.",
        "accuracy": "The README documents automated Node tests and Playwright browser tests; no new full test-suite execution is claimed by this presentation task. External mail and public hosting remain setup work.",
    },
    {
        "title": "Thank you",
        "time": "5–10 seconds",
        "say": "Thank you.",
        "pointer": "Pause briefly and finish the presentation.",
        "accuracy": "This standalone closing slide contains only ‘Thank you’ in the deck's existing colour and typography scheme.",
    },
]

sources = json.loads((ASSETS / "sources.json").read_text(encoding="utf-8"))
required = ["home.png", "discover.png", "cafe.png", "comparison.png", "iust-official-logo.png"]
for name in required:
    if not (ASSETS / name).is_file():
        raise FileNotFoundError(f"Missing presentation asset: {name}. Run prepare_assets.py and capture_website.mjs.")

# Extract the official seal from the university's horizontal lockup, without recolouring.
seal_path = ASSETS / "iust-official-seal.png"
with Image.open(ASSETS / "iust-official-logo.png") as logo:
    logo.crop((0, 0, 654, 738)).save(seal_path)
sources["logo"]["seal_extraction"] = {"file": seal_path.name, "crop_pixels": [0, 0, 654, 738], "change": "Crop only; official artwork and colours unchanged."}

# 1 — university identification, project, people, and a genuine interface.
s = slide()
seal = s.shapes.add_picture(str(seal_path), Inches(0.65), Inches(0.56), height=Inches(1.19))
seal.name = "Official IUST university seal"
text(s, "Islamic University of\nScience & Technology", 1.88, 0.71, 6.55, 0.66, size=17.5, bold=True, leading=22)
text(s, "Awantipora, Jammu & Kashmir", 1.88, 1.40, 6.4, 0.29, size=13.5, color=BODY, leading=16)
label(s, "Web project presentation", 9.62, 0.76, 3.05, size=10.5)
text(s, "2026", 9.62, 1.10, 3.0, 0.29, size=14, color=BODY)
line(s, 0.65, 1.86, 12.69, 1.86)

wordmark = text(s, "IUST Orbit", 0.65, 2.33, 5.45, 1.09, size=60, font=SERIF, leading=66, name="Project heading")
wordmark.text_frame.paragraphs[0].runs[0].text = "IUST "
orbit_run = wordmark.text_frame.paragraphs[0].add_run()
orbit_run.text = "Orbit"
orbit_run.font.name = SERIF
orbit_run.font.size = Pt(60)
orbit_run.font.italic = True
orbit_run.font.color.rgb = rgb(COPPER)
text(s, "A student-built campus directory\nwith portfolios and café prices.", 0.68, 3.76, 5.15, 0.95, size=22, color=BODY, leading=28)
text(s, "Find skills. Share work. Compare menus.", 0.68, 5.03, 5.10, 0.34, size=15.3, color=INK, leading=18.5)
picture(s, "home.png", 6.32, 2.16, 6.37, alt="Actual IUST Orbit home interface: navigation, campus search and orbit profile collage.")
text(s, "Home interface  •  Local demo", 6.32, 5.59, 6.20, 0.21, size=10.5, color=BODY, leading=12)

rect(s, 0, 5.96, W, 1.54, INK, name="Team and mentor strip")
label(s, "Project team", 0.65, 6.18, 8.4, color=SAGE, size=11)
text(s, "Mohammad Haadi", 0.65, 6.63, 3.15, 0.46, size=18, color=PAPER, leading=22)
text(s, "Asawira", 4.05, 6.63, 1.65, 0.46, size=18, color=PAPER, leading=22)
text(s, "Mohammad Dawar", 6.04, 6.63, 3.10, 0.46, size=18, color=PAPER, leading=22)
line(s, 9.54, 6.21, 9.54, 7.15, "526453")
label(s, "Mentor", 9.94, 6.18, 2.60, color=SAGE, size=11)
text(s, "Anam Iqball", 9.94, 6.63, 2.63, 0.46, size=18, color=PAPER, leading=22)
text(s, f"1 / {SLIDE_COUNT}", 12.14, 7.20, 0.55, 0.20, size=10.5, color=SAGE, align=PP_ALIGN.RIGHT, leading=12)

# 2 — problems first; assistance tools separated from the running application.
s = slide()
rect(s, 8.93, 0, W - 8.93, H, INK, name="Technology sidebar")
title(s, "Why we built it", width=7.95)
label(s, "Problem statement", 0.65, 1.63)
text(s, "Useful campus information\nshould be easier to find.", 0.65, 2.02, 7.74, 1.02, size=28, font=SERIF, leading=34)
problems = [
    ("01", "Finding skills & student services", "Word of mouth makes it hard to find the right person."),
    ("02", "Making student work visible", "Projects, interests and portfolios need a place beyond the classroom."),
    ("03", "Choosing food on a budget", "Menus and prices should be in one searchable place."),
]
for index, (number, heading, description) in enumerate(problems):
    y = 3.28 + index * 1.03
    text(s, number, 0.65, y, 0.46, 0.36, size=18, color=COPPER, leading=21)
    text(s, heading, 1.31, y - 0.02, 7.02, 0.43, size=21, bold=True, leading=25)
    text(s, description, 1.31, y + 0.44, 6.98, 0.55, size=16.3, color=BODY, leading=20)
text(s, "Our response: one searchable campus platform.", 0.65, 6.58, 7.74, 0.35, size=17, bold=True, leading=20.5)

label(s, "Build tools", 9.27, 0.68, 3.50, color=SAGE)
text(s, "How we built it", 9.27, 1.08, 3.68, 0.52, size=25, color=PAPER, font=SERIF, leading=28)
text(s, "React + Vite\nTailwind CSS + Framer Motion\nSupabase + PostgreSQL", 9.27, 1.81, 3.55, 1.04, size=16.5, color=PAPER, leading=24)
line(s, 9.27, 3.04, 12.70, 3.04, "526453")
label(s, "AI support (team-reported)", 9.27, 3.26, 3.55, color=COPPER_LIGHT, size=10.5)
text(s, "GPT 6.1  ·  Astra  ·  5.6\nCursor AI models\nGrok 4.6 (free)\nClaude Sonnet (free)\nGPT (free)", 9.27, 3.68, 3.48, 1.95, size=16.1, color=PAPER, leading=25)
text(s, "Used to assist development,\nnot integrated into the running app.", 9.27, 5.86, 3.50, 0.61, size=12.5, color=SAGE, leading=17)
footer(s, 2, short=True)

# 3 — language roles and execution, with an example rather than jargon alone.
s = slide()
title(s, "How the website works")
text(s, "A click becomes a request, a database query, and an updated screen.", 0.65, 1.46, 12.02, 0.45, size=19.5, color=BODY, leading=24)
columns = [
    (0.65, "01 / Frontend", "React in the browser", "JavaScript + JSX\nHTML + CSS",
     "Components build the page.\nState updates the interface.\nCSS and Motion handle styling\nand animations."),
    (4.87, "02 / Backend", "Supabase backend", "APIs + SQL functions\nJavaScript / Deno functions",
     "Auth checks who you are.\nSQL functions filter and validate.\nStorage holds uploads;\nEdge Functions process images."),
    (9.09, "03 / Database", "PostgreSQL database", "SQL / PL/pgSQL\nPermanent, related tables",
     "A database is organised storage.\nIt keeps profiles, skills, menus\nand prices after a page closes.\nIDs connect related records."),
]
for x, heading, name, languages, description in columns:
    label(s, heading, x, 2.15, 3.55)
    text(s, name, x, 2.57, 3.60, 0.68, size=24.3, font=SERIF, leading=28)
    line(s, x, 3.21, x + 3.50, 3.21)
    text(s, languages, x, 3.44, 3.60, 0.76, size=18, bold=True, leading=25)
    text(s, description, x, 4.34, 3.55, 1.26, size=15.7, color=BODY, leading=21)
arrow(s, 4.33, 2.70)
arrow(s, 8.55, 2.70)
rect(s, 0.65, 5.85, 12.04, 0.72, INK, name="Search request example")
label(s, "Search example", 0.86, 6.08, 1.80, color=SAGE, size=10.4)
text(s, "Enter a skill → API request → SQL finds allowed matches → React shows cards", 2.66, 6.04, 9.80, 0.37, size=16.0, color=PAPER, leading=19)
text(s, "Profile workflow: sign in → save draft → eligibility & content review → publish with consent.", 0.65, 6.74, 12.01, 0.30, size=14.6, color=BODY, leading=17)
footer(s, 3)

# 4 — give one genuine screen enough room to be understood.
s = slide(INK)
title(s, "Discover the people around you", dark=True)
text(s, "A campus directory built around skills, interests and shared work.", 0.65, 1.43, 12.02, 0.43, size=18, color=SAGE, leading=22)
for y, heading, description in [
    (2.30, "Search", "Find a person, skill\nor category."),
    (3.80, "Filter", "Narrow results by department,\nprogramme or member type."),
    (5.30, "Explore", "See skills, shared portfolios\nand optional contact links."),
]:
    text(s, heading, 0.65, y, 3.02, 0.50, size=24, color=PAPER, font=SERIF, leading=28)
    text(s, description, 0.65, y + 0.54, 3.23, 0.66, size=15.6, color=SAGE, leading=21)
picture(s, "discover.png", 4.23, 1.98, 8.46, alt="Actual Discover interface with search, academic/skill filters and a first row of labelled sample profiles.")
text(s, "Local demo: labelled sample profiles.", 0.65, 6.72, 3.48, 0.29, size=10.9, color=COPPER_LIGHT, leading=13)
footer(s, 4, dark=True)

# 5 — compare screenshots, then make one real price difference readable.
s = slide()
title(s, "Browse the menu. Compare the price.", size=34)
text(s, "BREW AND BRINK + NESCAFÉ IUST  •  searchable menus and matching listed prices", 0.65, 1.47, 12.02, 0.44, size=17.1, color=BODY, leading=21)
label(s, "Café menu / NESCAFÉ IUST", 0.65, 2.02, 5.84, size=10.8)
label(s, "Price comparison / Two cafés", 6.82, 2.02, 5.87, size=10.8)
picture(s, "cafe.png", 0.65, 2.40, 5.87, alt="Actual NESCAFÉ menu with food photographs, search, categories, prices and budget controls.")
picture(s, "comparison.png", 6.82, 2.40, 5.87, alt="Actual two-café comparison showing Cold Coffee, Cheese Fries and Chicken Popcorn, with lower prices highlighted.")
text(s, "Search, sort & stay on budget.", 0.65, 5.74, 5.85, 0.52, size=22, font=SERIF, leading=26)
text(s, "Categories, quick budgets and prices in INR.", 0.65, 6.32, 5.85, 0.39, size=16.1, color=BODY, leading=20)
text(s, "Cheese Fries: ₹150 vs ₹90", 6.82, 5.74, 5.85, 0.50, size=22, font=SERIF, leading=26)
text(s, "₹60 listed-price difference", 6.82, 6.30, 5.85, 0.40, size=21.0, color=COPPER, bold=True, leading=25)
text(s, "Matched by name and size; portions and availability may differ. Food photos are illustrative.", 0.65, 6.84, 12.04, 0.24, size=11.3, color=BODY, leading=13)
footer(s, 5)

# 6 — actual user-supplied learning sources and documented design inspiration.
s = slide()
title(s, "Learning, inspiration & next steps", size=34)
label(s, "What we learned from", 0.65, 1.73, 6.02)
videos = [
    ("JavaScript variables — Bro Code", "https://youtu.be/nbX0MIV7-Ek"),
    ("React introduction — CodeWithHarry", "https://youtu.be/-mJFZp84TIY"),
    ("Supabase basics — Mikey Vibe Coding", "https://youtu.be/hVrSGKGU24g"),
    ("Static vs. dynamic websites — Verpex", "https://youtu.be/qSz7SDCR9e4"),
]
for index, (name, url) in enumerate(videos):
    y = 2.18 + index * 0.91
    text(s, name, 0.65, y, 6.00, 0.42, size=18.8, bold=True, leading=23, link=url)
    text(s, url.replace("https://", ""), 0.65, y + 0.47, 6.00, 0.28, size=13, color=BODY, leading=16, link=url)
line(s, 7.02, 1.74, 7.02, 6.20)
label(s, "Design & motion", 7.47, 1.73, 5.20)
text(s, "Kinfolk", 7.47, 2.17, 5.15, 0.43, size=22, font=SERIF, leading=26, link="https://www.kinfolk.com/")
text(s, "Editorial typography and whitespace.", 7.47, 2.67, 5.15, 0.35, size=16.2, color=BODY, leading=20)
text(s, "kinfolk.com", 7.47, 3.03, 5.15, 0.26, size=12.5, color=BODY, leading=15, link="https://www.kinfolk.com/")
text(s, "Studio Freight", 7.47, 3.49, 5.15, 0.43, size=22, font=SERIF, leading=26, link="https://studiofreight.com/")
text(s, "Purposeful motion and visual direction.", 7.47, 3.98, 5.15, 0.35, size=16.2, color=BODY, leading=20)
text(s, "studiofreight.com", 7.47, 4.34, 5.15, 0.26, size=12.5, color=BODY, leading=15, link="https://studiofreight.com/")
label(s, "Next steps", 7.47, 4.91, 5.15)
text(s, "Genuine campus reference data.\nEmail delivery and public hosting.\nMore cafés from supplied menus.", 7.47, 5.29, 5.15, 0.91, size=15.8, color=BODY, leading=21)
footer(s, 6, hint="IUST Orbit  /  Sources are clickable in PowerPoint")

# 7 — a standalone closing slide with no extra text, footer or decoration.
s = slide(INK)
closing = text(s, "Thank you", 0.65, 3.00, W - 1.30, 1.50, size=56, color=PAPER, font=SERIF, align=PP_ALIGN.CENTER, leading=67, name="Thank you")
closing.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE

# Presenter notes are intentionally more detailed than the slide copy.
for index, (current_slide, note) in enumerate(zip(prs.slides, NOTES), start=1):
    reference_lines = [
        f"SLIDE {index}: {note['title']}",
        f"Suggested time: {note['time']}",
        "", "SAY", note["say"],
        "", "VISUAL CUE", note["pointer"],
        "", "FACT / SCOPE CHECK", note["accuracy"],
    ]
    if index == 6:
        reference_lines += ["", "FULL LEARNING REFERENCES"]
        reference_lines += [f"{v['author']}: {v['title']} — {v['url']}" for v in sources["learning_videos"]]
        reference_lines += [
            "", "DOCUMENTATION / RECORDED DESIGN REFERENCES",
            "React Learn: https://react.dev/learn",
            "Supabase documentation: https://supabase.com/docs",
            "Kinfolk: https://www.kinfolk.com/",
            "Studio Freight: https://studiofreight.com/",
            "Project design provenance: docs/implementation-report.md, Editorial refinement / Direction and references.",
        ]
    current_slide.notes_slide.notes_text_frame.text = "\n".join(reference_lines)

assert len(prs.slides) == SLIDE_COUNT
assert len(NOTES) == SLIDE_COUNT
# Keep hyperlinks in the deck's palette instead of PowerPoint's default bright blue.
for part in prs.part.package.iter_parts():
    if str(part.partname).startswith("/ppt/theme/") and str(part.partname).endswith(".xml"):
        theme = etree.fromstring(part.blob)
        ns = {"a": "http://schemas.openxmlformats.org/drawingml/2006/main"}
        for name, colour in [("hlink", INK), ("folHlink", COPPER)]:
            node = theme.find(f".//a:clrScheme/a:{name}", ns)
            if node is not None:
                for child in list(node):
                    node.remove(child)
                child = etree.SubElement(node, f"{{{ns['a']}}}srgbClr")
                child.set("val", colour)
        part._blob = etree.tostring(theme, encoding="UTF-8", xml_declaration=True, standalone=True)
prs.save(OUTPUT)

# Re-open the deliverable to verify that slides and notes survive serialization.
check = Presentation(OUTPUT)
assert len(check.slides) == SLIDE_COUNT
assert all(s.notes_slide.notes_text_frame.text.strip() for s in check.slides)
all_text = "\n".join(shape.text for s in check.slides for shape in s.shapes if shape.has_text_frame)
assert "Any questions?" not in all_text
assert "Thank you" not in "\n".join(shape.text for shape in check.slides[5].shapes if shape.has_text_frame)
assert len(check.slides[-1].shapes) == 1
assert check.slides[-1].shapes[0].text == "Thank you"
for expected in ["Mohammad Haadi", "Asawira", "Mohammad Dawar", "Anam Iqball", "React", "Supabase", "PostgreSQL", "GPT 6.1", "Astra", "5.6", "Cursor AI models", "Grok 4.6 (free)", "Claude Sonnet (free)", "GPT (free)"]:
    assert expected in all_text, f"Required presentation content missing: {expected}"
assert sum(1 for s in check.slides for shape in s.shapes if shape.shape_type == 13) == 5  # Four screenshots + university seal.

out_of_bounds = []
for index, current_slide in enumerate(check.slides, 1):
    for shape in current_slide.shapes:
        if shape.left < -2 or shape.top < -2 or shape.left + shape.width > check.slide_width + 4 or shape.top + shape.height > check.slide_height + 4:
            out_of_bounds.append({"slide": index, "shape": shape.name})
assert not out_of_bounds, out_of_bounds

notes_md = ["# IUST Orbit — Presenter notes", "", "Seven slides • approximately 6–7 minutes • Mentor: Anam Iqball", "", "Use these as prompts, not as a script you must read word for word. All slide text, captions, diagrams, hyperlinks and notes are editable in PowerPoint."]
for index, note in enumerate(NOTES, 1):
    notes_md += ["", f"## Slide {index} — {note['title']}", "", f"**Time:** {note['time']}", "", note["say"], "", f"**Point to:** {note['pointer']}", "", f"**Keep accurate:** {note['accuracy']}"]
notes_md += [
    "", "## Short answers if the class asks", "",
    "- **What is React?** A JavaScript library for reusable, interactive interface components.",
    "- **What is JSX?** HTML-like syntax inside JavaScript that describes React interfaces.",
    "- **What is a database?** Organised, persistent storage, usually structured as related tables in this project.",
    "- **Is Supabase the database?** Supabase is the backend platform; its database is PostgreSQL.",
    "- **What is an API?** The interface through which the browser requests data or actions from the backend.",
    "- **Is the website dynamic?** Yes: saved profiles and menu data are read from PostgreSQL through Supabase.",
    "- **Why these tools?** React reuses UI components; Vite supports development/builds; Supabase supplies Auth, APIs, Storage and Edge Functions.",
    "- **Where is it hosted?** The retained project currently runs locally. GitHub hosts source code, not the running database or application.",
    "- **Are the profiles genuine?** The current public local dataset is labelled development samples, not verified IUST identities.",
    "- **Is AI built into the site?** No. The listed models were development assistance, not runtime integrations.",
    "- **Can users chat or order food?** No. Contact links, browsing and comparison exist; messaging, food orders and payments are not implemented.",
    "", "## Learning sources", "",
]
notes_md += [f"- [{v['title']} — {v['author']}]({v['url']})" for v in sources["learning_videos"]]
notes_md += ["", "## Design references", "", "- [Kinfolk](https://www.kinfolk.com/) — editorial typography and whitespace.", "- [Studio Freight](https://studiofreight.com/) — purposeful motion and visual direction.", "- References are recorded in `docs/implementation-report.md`; principles only, not copied designs or code."]
(ROOT / "speaker-notes.md").write_text("\n".join(notes_md) + "\n", encoding="utf-8")

for capture in sources.get("screenshots", {}).get("captures", []):
    data = (ASSETS / capture["filename"]).read_bytes()
    capture["sha256"] = hashlib.sha256(data).hexdigest()
sources["deliverable"] = {"file": OUTPUT.name, "slides": SLIDE_COUNT, "format": "Editable 16:9 PowerPoint with native text/diagrams and presenter notes", "sha256": hashlib.sha256(OUTPUT.read_bytes()).hexdigest()}
(ASSETS / "sources.json").write_text(json.dumps(sources, indent=2, ensure_ascii=False), encoding="utf-8")
(ROOT / "structural-check.json").write_text(json.dumps({"slides": SLIDE_COUNT, "slides_with_notes": SLIDE_COUNT, "images": 5, "out_of_bounds_shapes": out_of_bounds, "required_content_present": True, "closing_slide_text": "Thank you", "old_closing_removed": True}, indent=2), encoding="utf-8")
print(json.dumps({"presentation": str(OUTPUT), "slides": len(check.slides), "notes": str(ROOT / "speaker-notes.md"), "size_bytes": OUTPUT.stat().st_size}, indent=2))
