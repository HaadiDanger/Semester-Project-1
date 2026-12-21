"""Build the simpler classroom revision without overwriting the team's old deck.

Slides use native editable text, diagrams and Gantt bars. Website screenshots
and the official university seal are reused without recolouring or stretching.
Work estimates are explicitly distinguished from recorded project history.
The original warm-paper, charcoal-green and copper identity is retained.
"""

from datetime import date, datetime, timedelta, timezone
from pathlib import Path
import hashlib
import json
import sys

sys.path.insert(0, r"C:\Users\azeem\AppData\Local\Temp\opencode\iust-presentation-deps")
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
OUTPUT = ROOT / "IUST-Orbit-Class-Presentation-Revised.pptx"
DATA = json.loads((ROOT / "revision-data.json").read_text(encoding="utf-8"))
SOURCES = json.loads((ASSETS / "sources.json").read_text(encoding="utf-8"))
W, H = 13.333333, 7.5
# Match the original deck's editorial palette and typography.
PAPER = "F4F1E9"
INK = "1D2927"
BODY = "43534B"
RULE = "CBD2C3"
SAGE = "BBCBB8"
COPPER = "A45E43"
COPPER_LIGHT = "DFA58B"
WHITE = "FFFFFF"
SERIF, SANS = "Georgia", "Arial"
PALETTE = {"paper": PAPER, "ink": INK, "body": BODY, "rule": RULE,
           "sage": SAGE, "copper": COPPER, "copper_light": COPPER_LIGHT}

SLIDE_TITLES = [
    "IUST Orbit",
    "WHY WE BUILT IT",
    "HOW WE BUILT IT",
    "HOW THE WEBSITE WORKS (METHODOLOGY)",
    "SEARCH WORKFLOW",
    "CAMPUS DIRECTORY: SEARCH, FILTER, EXPLORE",
    "CAMPUS CAFÉ MENU",
    "CAFÉ PRICE COMPARISON",
    "PROBLEMS FACED",
    "PROJECT TIMELINE (GANTT CHART)",
    "REFERENCES",
    "Thank you",
]
SLIDE_COUNT = len(SLIDE_TITLES)

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(W), Inches(H)
props = prs.core_properties
props.title = "IUST Orbit"
props.subject = "Simplified classroom presentation — twelve slides"
props.author = "; ".join(member["name"] for member in DATA["team"])
props.keywords = "IUST, DYOD, React, Supabase, PostgreSQL, campus directory, café comparison"
props.comments = f"Mentor: {DATA['mentor']}. Simplified layout with original colours and typography; activity days are estimates."
props.created = datetime(2026, 11, 16, tzinfo=timezone.utc)
props.modified = datetime(2026, 11, 16, tzinfo=timezone.utc)


def rgb(value):
    return RGBColor.from_string(value)


def rect(s, x, y, w, h, fill=PAPER, outline=None, name=None):
    shape = s.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    shape.name = name or f"Rectangle {len(s.shapes)}"
    shape.fill.solid()
    shape.fill.fore_color.rgb = rgb(fill)
    if outline:
        shape.line.color.rgb = rgb(outline)
        shape.line.width = Pt(0.75)
    else:
        shape.line.fill.background()
    return shape


def line(s, x1, y1, x2, y2, colour=RULE, width=0.75):
    shape = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    shape.line.color.rgb = rgb(colour)
    shape.line.width = Pt(width)
    return shape


def text(s, value, x, y, w, h, size=22, colour=INK, font=SANS,
         bold=False, align=PP_ALIGN.LEFT, leading=None, link=None, name=None):
    shape = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    shape.name = name or f"Text {len(s.shapes)}"
    frame = shape.text_frame
    frame.clear()
    frame.margin_left = frame.margin_right = frame.margin_top = frame.margin_bottom = 0
    frame.word_wrap = True
    frame.auto_size = MSO_AUTO_SIZE.NONE
    frame.vertical_anchor = MSO_ANCHOR.TOP
    for index, content in enumerate(value.split("\n")):
        paragraph = frame.paragraphs[0] if index == 0 else frame.add_paragraph()
        paragraph.alignment = align
        paragraph.space_before = paragraph.space_after = Pt(0)
        paragraph.line_spacing = Pt(leading or size * 1.24)
        run = paragraph.add_run()
        run.text = content
        run.font.name = font
        run.font.size = Pt(size)
        run.font.bold = bold
        run.font.color.rgb = rgb(colour)
        if link:
            run.hyperlink.address = link
            run.font.underline = False
    return shape


def new_slide(background=PAPER):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = rgb(background)
    transition = OxmlElement("p:transition")
    transition.set("spd", "med")
    transition.set("advClick", "1")
    transition.append(OxmlElement("p:fade"))
    s._element.append(transition)
    return s


def header(s, index, size=32, width=W - 1.3):
    text(s, SLIDE_TITLES[index - 1], 0.65, 0.53, width, 0.78,
         size=size, font=SERIF, leading=size * 1.15, name="Slide heading")


def page_number(s, index, dark=False):
    text(s, f"{index} / {SLIDE_COUNT}", 12.03, 7.18, 0.65, 0.23,
         size=10.5, colour=SAGE if dark else BODY, align=PP_ALIGN.RIGHT, leading=12)


def arrow(s, x, y):
    shape = s.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.RIGHT_ARROW, Inches(x), Inches(y), Inches(0.25), Inches(0.21))
    shape.fill.solid()
    shape.fill.fore_color.rgb = rgb(COPPER)
    shape.line.fill.background()
    return shape


def picture(s, filename, x, y, width, alt):
    path = ASSETS / filename
    with Image.open(path) as image:
        height = width * image.height / image.width
    shape = s.shapes.add_picture(str(path), Inches(x), Inches(y), width=Inches(width), height=Inches(height))
    shape.name = filename
    shape.line.color.rgb = rgb(INK)
    shape.line.width = Pt(0.75)
    c_nv_pr = shape._element.find(".//{http://schemas.openxmlformats.org/drawingml/2006/picture}cNvPr")
    if c_nv_pr is not None:
        c_nv_pr.set("descr", alt)
    return shape


NOTES = [
    {
        "time": "25–35 seconds",
        "say": (
            "Good morning. Our project is IUST Orbit. Our team members are Mohammad Haadi, "
            "roll number 23; Asawira, roll number 14; and Mohammad Dawar, roll number 20. "
            "Our department is DYOD and our mentor is Ms. Anam Iqball.\n\n"
            "Orbit is a campus website for discovering skills and student work, and checking café menus and prices."
        ),
        "cue": "Introduce the team; do not read out a long project description.",
        "accuracy": "DYOD is reproduced exactly as supplied. The logo is from IUST's official website; the project is not an official university endorsement.",
    },
    {
        "time": "40–50 seconds",
        "say": (
            "We chose three everyday campus needs. If we need someone with a particular skill, "
            "we usually have to ask around. Student work can also be difficult to discover "
            "outside our own class. For food, it is useful to check menus and compare prices "
            "before deciding where to eat.\n\n"
            "Orbit brings these needs into one searchable platform. These are the problems "
            "we are trying to address, not results from a formal survey."
        ),
        "cue": "Explain the three points in your own words.",
        "accuracy": "No survey, measured time saving or campus adoption is claimed.",
    },
    {
        "time": "45–60 seconds",
        "say": (
            "The website uses React and Vite for the interface and build tools. Tailwind CSS, "
            "custom CSS and Framer Motion handle the layout and animation. Supabase provides "
            "the backend platform, with PostgreSQL as its database.\n\n"
            "We also used AI assistance to help write, explain and debug code. The names on "
            "this slide are the tools our team reported using. We supplied the requirements "
            "and revised the result through feedback. These AI models are development "
            "assistance, not services running inside the website."
        ),
        "cue": "Name the website tools first, then briefly acknowledge AI assistance.",
        "accuracy": "Model names and free-tier descriptions are team-reported. Astra and 5.6 are not expanded into guessed provider/version names.",
    },
    {
        "time": "60–80 seconds",
        "say": (
            "The methodology has three parts.\n\n"
            "The frontend runs in the browser. JavaScript is the programming language; React "
            "is a library. JSX is the HTML-like syntax used in React components. HTML and CSS "
            "provide structure and styling. React updates the screen when the state changes.\n\n"
            "Supabase is the backend platform. It provides authentication, APIs, storage and "
            "Edge Functions. Our JavaScript Edge Functions use Deno for uploaded-image "
            "processing and permission-checked image access.\n\n"
            "PostgreSQL is the database. A database is organised, persistent storage. Related "
            "tables hold profiles, skills, cafés, menu items and prices. SQL and PL/pgSQL "
            "functions query and validate the records. Access rules protect private data. "
            "The next slide follows one search request through these parts."
        ),
        "cue": "Trace the diagram from frontend to backend to database.",
        "accuracy": "Supabase is not a separate programming language or the name of the database. PostgreSQL is the database; Node/npm run tooling, while the Edge runtime is Deno.",
    },
    {
        "time": "30–40 seconds",
        "say": (
            "For example, a visitor searches for Programming. The browser sends a request "
            "through the Supabase API. A SQL function finds matching profiles that the visitor "
            "is allowed to see. The results return to React, which updates the profile cards "
            "without reloading the whole page.\n\n"
            "This is a dynamic website because the results come from saved database records. "
            "Creating a profile is a separate flow: sign in, save a draft, complete eligibility "
            "and content review, and publish with consent."
        ),
        "cue": "Follow the four steps; avoid explaining every technical term again.",
        "accuracy": "Public discovery reads can be anonymous. Owner/admin actions still require backend authorization.",
    },
    {
        "time": "35–45 seconds",
        "say": (
            "This is the Discover page. A visitor can search for a person, skill or category, "
            "then filter by department, programme, member type and academic stage. Opening "
            "a profile shows the information its owner is allowed to share, including skills, "
            "portfolio entries and optional contact links.\n\n"
            "The screenshot is from our real local application. The current public dataset "
            "contains 45 labelled development samples, not verified university identities."
        ),
        "cue": "Point to the search box, filters and one profile card.",
        "accuracy": "Real anonymous local capture from 16 November 2026, with no mocked backend or database writes. Contact links exist; built-in messaging does not.",
    },
    {
        "time": "30–40 seconds",
        "say": (
            "This is the NESCAFÉ IUST menu. Users can search for an item, choose a category, "
            "sort the menu or set a budget. The local application has 30 NESCAFÉ entries and "
            "29 BREW AND BRINK entries, based on the supplied menus.\n\n"
            "The item names and listed prices are stored in PostgreSQL. Food photographs "
            "are credited illustrations, not photographs of the cafés' actual servings."
        ),
        "cue": "Show a category control, the budget field and one listed item price.",
        "accuracy": "This is menu browsing, not ordering or payment. Confirm current availability at the café.",
    },
    {
        "time": "35–45 seconds",
        "say": (
            "Here we compare matching published items from BREW AND BRINK and NESCAFÉ IUST. "
            "The page highlights the lower listed price and shows the difference.\n\n"
            "Cheese Fries are listed at 150 rupees at Brew and Brink and 90 rupees at NESCAFÉ: "
            "a difference of 60 rupees. Cold Coffee has a 40-rupee difference, and Chicken "
            "Popcorn has a 10-rupee difference.\n\n"
            "The match uses item name and size label. Serving quantities were not supplied, "
            "so a lower price does not prove an equal or better portion."
        ),
        "cue": "Point to the Cheese Fries comparison, then the listed-price difference.",
        "accuracy": "Three real local matches were captured on 16 November. No live inventory, ordering or payment is implemented.",
    },
    {
        "time": "25–35 seconds",
        "say": (
            "We started the project in October. It was first worked on in Cursor AI, "
            "then continued in Claude, and then brought into OpenCode with this GPT 6.1 assistant.\n\n"
            "The handovers meant the existing project had to be understood and reviewed "
            "before continuing. The architecture audit and later fixes are part of that "
            "review work. This diagram shows our development journey, not technologies "
            "running inside the website."
        ),
        "cue": "Trace the handover sequence and describe the real difficulties you remember.",
        "accuracy": "The October start and Cursor-to-Claude-to-this-assistant sequence were supplied by the team. Do not invent precise handover dates, platform outages or specific reasons for changing tools.",
    },
    {
        "time": "35–50 seconds",
        "say": (
            "This is our estimated work breakdown from mid-October to 15 November. "
            "The chart assumes 15 October as the start, giving a 32-calendar-day window. "
            "We know the project began in October, but the exact start and pitch dates were not supplied.\n\n"
            "The day counts are estimates requested for this presentation, not a recorded "
            "timesheet. Some activities overlap. They cover learning the tools, defining "
            "skills, AI-assisted frontend work, backend and database setup, café data, "
            "testing, responsive fixes and presentation planning.\n\n"
            "A Gantt chart shows activity placement over time. We have not assigned these "
            "activities to individual team members without confirmed information."
        ),
        "cue": "Explain the table and bars, and say explicitly that the day counts are approximate.",
        "accuracy": DATA["timeline"]["basis"] + " Git milestones are evidence of project changes, not evidence of personal study hours or individual contributions.",
    },
    {
        "time": "15–25 seconds",
        "say": "These are the learning videos and websites referenced for the project. The links are clickable. The full video titles and source details are included in the notes.",
        "cue": "Do not read every URL aloud.",
        "accuracy": "The four videos were supplied by the team; titles/authors were verified with YouTube oEmbed. Kinfolk and Studio Freight are recorded in the project's implementation report as inspiration principles, not copied templates.",
    },
    {
        "time": "5–10 seconds",
        "say": "Thank you.",
        "cue": "Pause and finish.",
        "accuracy": "Only ‘Thank you’ appears on the closing slide.",
    },
]

for filename in ["iust-official-seal.png", "discover.png", "cafe.png", "comparison.png"]:
    if not (ASSETS / filename).is_file():
        raise FileNotFoundError(f"Missing existing presentation asset: {filename}")

# 1 — only project identification, the logo, team, mentor and department.
s = new_slide()
rect(s, 0, 3.28, W, H - 3.28, INK, name="Team and mentor panel")
seal = s.shapes.add_picture(str(ASSETS / "iust-official-seal.png"), Inches((W - 1.152) / 2), Inches(0.47), height=Inches(1.30))
seal.name = "Official IUST seal"
wordmark = text(s, "IUST Orbit", 0.65, 2.02, W - 1.30, 1.09, size=60, font=SERIF,
                align=PP_ALIGN.CENTER, leading=66, name="Project title")
wordmark.text_frame.paragraphs[0].runs[0].text = "IUST "
orbit_run = wordmark.text_frame.paragraphs[0].add_run()
orbit_run.text = "Orbit"
orbit_run.font.name = SERIF
orbit_run.font.size = Pt(60)
orbit_run.font.italic = True
orbit_run.font.color.rgb = rgb(COPPER)
for index, member in enumerate(DATA["team"]):
    text(s, f"{member['name']}  |  Roll No. {member['roll_number']}", 1.3, 3.54 + index * 0.54, W - 2.60, 0.38,
         size=20, colour=PAPER, align=PP_ALIGN.CENTER, leading=24)
text(s, f"Mentor: {DATA['mentor']}", 1.30, 5.58, W - 2.60, 0.39, size=18, colour=PAPER, align=PP_ALIGN.CENTER, leading=22)
text(s, f"Department: {DATA['department']}", 1.30, 6.09, W - 2.60, 0.37, size=17, colour=SAGE, align=PP_ALIGN.CENTER, leading=21)
if DATA.get("cover_year"):
    text(s, DATA["cover_year"], 0.65, 7.05, W - 1.30, 0.23, size=12, colour=SAGE, align=PP_ALIGN.CENTER, leading=14)

# 2 — three short problems, no tools sidebar or long descriptions.
s = new_slide()
header(s, 2)
for y, value in [
    (2.19, "Finding skilled students relies on asking around."),
    (3.65, "Student portfolios are scattered."),
    (5.11, "Café prices are difficult to compare in one place."),
]:
    dot = s.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.OVAL, Inches(0.96), Inches(y + 0.17), Inches(0.10), Inches(0.10))
    dot.fill.solid()
    dot.fill.fore_color.rgb = rgb(COPPER)
    dot.line.fill.background()
    text(s, value, 1.33, y, 10.70, 0.87, size=25, leading=31)
page_number(s, 2)

# 3 — tools and development assistance get their own slide.
s = new_slide()
rect(s, 6.52, 0, W - 6.52, H, INK, name="AI assistance panel")
header(s, 3, width=5.60)
text(s, "WEBSITE TOOLS", 0.90, 1.92, 5.30, 0.35, size=16, colour=COPPER, bold=True, leading=19)
text(s, "AI ASSISTANCE", 7.08, 1.92, 5.30, 0.35, size=16, colour=COPPER_LIGHT, bold=True, leading=19)
for y, value in [(2.69, "React + Vite"), (3.76, "Tailwind CSS + Framer Motion"), (4.83, "Supabase + PostgreSQL")]:
    text(s, value, 0.90, y, 5.33, 0.66, size=23, leading=28)
for index, value in enumerate(["GPT 6.1 · Astra · 5.6", "Cursor AI models", "Grok 4.6 (free)", "Claude Sonnet (free)", "GPT (free)"]):
    text(s, value, 7.08, 2.56 + index * 0.66, 5.33, 0.44, size=20, colour=PAPER, leading=24)
page_number(s, 3, dark=True)

# 4 — methodology is a small diagram, not three paragraphs.
s = new_slide()
header(s, 4, size=29)
for x, role, technology, languages in [
    (0.65, "FRONTEND", "React", "JavaScript + JSX\nHTML + CSS"),
    (4.83, "BACKEND", "Supabase", "APIs + Edge Functions\nJavaScript / Deno"),
    (9.01, "DATABASE", "PostgreSQL", "SQL / PL/pgSQL"),
]:
    rect(s, x, 2.32, 3.67, 3.02, PAPER, RULE, name=role)
    text(s, role, x + 0.23, 2.67, 3.21, 0.36, size=17, colour=COPPER, bold=True, align=PP_ALIGN.CENTER, leading=20)
    text(s, technology, x + 0.23, 3.31, 3.21, 0.55, size=25, font=SERIF, align=PP_ALIGN.CENTER, leading=29)
    text(s, languages, x + 0.23, 4.11, 3.21, 0.82, size=19.5, align=PP_ALIGN.CENTER, leading=27)
arrow(s, 4.46, 3.71)
arrow(s, 8.64, 3.71)
page_number(s, 4)

# 5 — the search example is separate and easy to follow.
s = new_slide()
header(s, 5)
text(s, "Example: Programming", 0.65, 1.58, W - 1.30, 0.42, size=21, colour=BODY, leading=25)
for index, (x, step, role) in enumerate([
    (0.70, "Enter a skill", "Browser"),
    (3.73, "API request", "Supabase"),
    (6.76, "Find matches", "PostgreSQL"),
    (9.79, "Show profiles", "React"),
], 1):
    rect(s, x, 2.84, 2.67, 2.13, INK, name=f"Search step {index}")
    text(s, str(index), x + 0.20, 3.08, 2.27, 0.36, size=21, colour=COPPER_LIGHT, align=PP_ALIGN.CENTER, leading=25)
    text(s, step, x + 0.16, 3.71, 2.35, 0.52, size=21, colour=PAPER, bold=True, align=PP_ALIGN.CENTER, leading=25)
    text(s, role, x + 0.16, 4.47, 2.35, 0.32, size=16, colour=SAGE, align=PP_ALIGN.CENTER, leading=19)
for x in [3.41, 6.44, 9.47]:
    arrow(s, x, 3.79)
page_number(s, 5)

# 6–8 — warm-paper backgrounds contrast with the dark, unaltered website captures.
s = new_slide(PAPER)
header(s, 6, size=28)
picture(s, "discover.png", (W - 9.0) / 2, 1.42, 9.0, "Real Discover page with search, filters and labelled sample profiles.")
text(s, "Figure 1: Screenshot of the Discover page.", 0.80, 6.83, W - 1.60, 0.31, size=14, colour=BODY, align=PP_ALIGN.CENTER, leading=17, name="Figure 1 caption")
page_number(s, 6)

s = new_slide(PAPER)
header(s, 7)
picture(s, "cafe.png", (W - 10.1) / 2, 1.30, 10.1, "Real NESCAFÉ IUST café menu, including search, budget controls, food illustrations and listed prices.")
text(s, "Figure 2: Café Menu, NESCAFÉ IUST.", 0.80, 6.83, W - 1.60, 0.31, size=14, colour=BODY, align=PP_ALIGN.CENTER, leading=17, name="Figure 2 caption")
page_number(s, 7)

s = new_slide(PAPER)
header(s, 8)
picture(s, "comparison.png", (W - 10.1) / 2, 1.30, 10.1, "Real price comparison between BREW AND BRINK and NESCAFÉ IUST, showing three matching items.")
text(s, "Figure 3: Price Comparison, Two Cafés.", 0.80, 6.83, W - 1.60, 0.31, size=14, colour=BODY, align=PP_ALIGN.CENTER, leading=17, name="Figure 3 caption")
page_number(s, 8)

# 9 — the team's October start and reported handover between AI coding tools.
s = new_slide()
header(s, 9)
text(s, "Started in October", 0.65, 1.58, W - 1.30, 0.42, size=21, colour=BODY, leading=25)
for x, tool, detail in [(0.65, "CURSOR AI", "Initial development"),
                        (4.83, "CLAUDE", "Continued development"),
                        (9.01, "OPENCODE", "GPT 6.1")]:
    rect(s, x, 2.53, 3.67, 1.80, SAGE, RULE, name=f"Development handover: {tool}")
    text(s, tool, x + 0.20, 2.94, 3.27, 0.50, size=23, bold=True, align=PP_ALIGN.CENTER, leading=27)
    text(s, detail, x + 0.20, 3.65, 3.27, 0.35, size=16, colour=BODY, align=PP_ALIGN.CENTER, leading=19)
arrow(s, 4.46, 3.36)
arrow(s, 8.64, 3.36)
text(s, "Project handover across tools", 0.90, 5.03, 11.50, 0.45, size=22, leading=27)
text(s, "Reviewing earlier code before continuing", 0.90, 5.72, 11.50, 0.45, size=22, leading=27)
page_number(s, 9)

# 10 — a two-column activity/day table with a genuine editable Gantt plot.
s = new_slide()
header(s, 10, size=30)
timeline = DATA["timeline"]
start, end = date.fromisoformat(timeline["start"]), date.fromisoformat(timeline["end"])
calendar_days = (end - start).days + 1
assert calendar_days > 0
date_span = f"{start.day} {start.strftime('%B')}–{end.day} {end.strftime('%B')} {end.year}"
text(s, f"Estimated activity days · {date_span} · {calendar_days} calendar days", 0.65, 1.48, W - 1.30, 0.40, size=17.5, colour=BODY, leading=21)
task_x, day_x, grid_x, grid_w = 0.80, 5.16, 6.13, 6.55
row_top, row_h = 2.65, 0.43
text(s, "ACTIVITY", task_x, 2.03, 4.17, 0.31, size=15.5, bold=True, leading=19)
text(s, "DAYS", day_x, 2.03, 0.62, 0.31, size=15.5, bold=True, align=PP_ALIGN.CENTER, leading=19)
cell_w = grid_w / calendar_days
plot_end = row_top + len(timeline["activities"]) * row_h
month_start = 0
for offset in range(1, calendar_days + 1):
    if offset == calendar_days or (start + timedelta(days=offset)).month != (start + timedelta(days=month_start)).month:
        month_name = (start + timedelta(days=month_start)).strftime("%B").upper()
        text(s, month_name, grid_x + month_start * cell_w, 1.99, (offset - month_start) * cell_w, 0.28,
             size=13, colour=BODY, align=PP_ALIGN.CENTER, leading=16)
        month_start = offset
ticks = list(range(0, calendar_days, 7))
if ticks[-1] != calendar_days - 1:
    ticks.append(calendar_days - 1)
for offset in ticks:
    value = (start + timedelta(days=offset)).strftime("%d %b").lstrip("0")
    text(s, value, grid_x + (offset + 0.5) * cell_w - 0.35, 2.30, 0.70, 0.23,
         size=10.8, colour=BODY, align=PP_ALIGN.CENTER, leading=13)
for offset in range(calendar_days):
    x = grid_x + offset * cell_w
    line(s, x, 2.59, x, plot_end, colour=RULE, width=0.5)
line(s, grid_x + grid_w, 2.59, grid_x + grid_w, plot_end, colour=RULE, width=0.5)
line(s, task_x, 2.53, 5.89, 2.53)
line(s, grid_x, 2.59, grid_x + grid_w, 2.59)
for index, activity in enumerate(timeline["activities"]):
    y = row_top + index * row_h
    activity_start = date.fromisoformat(activity["start"])
    days = activity["days"]
    assert isinstance(days, int) and days > 0
    offset = (activity_start - start).days
    assert offset >= 0 and offset + days <= calendar_days
    text(s, activity["name"], task_x, y + 0.06, 4.18, 0.34, size=17, leading=20)
    text(s, str(days), day_x, y + 0.06, 0.62, 0.34, size=17, align=PP_ALIGN.CENTER, leading=20)
    line(s, task_x, y + row_h, 5.89, y + row_h, width=0.5)
    line(s, grid_x, y + row_h, grid_x + grid_w, y + row_h, colour=RULE, width=0.5)
    rect(s, grid_x + offset * cell_w + 0.045, y + 0.11, days * cell_w - 0.09, 0.25,
         INK if index in [4, 5] else COPPER, name=f"Estimated Gantt bar: {activity['name']}")
text(s, "Estimated, overlapping activities; 15 October is an assumed start—not a verified pitch date.", 0.80, 6.82, 11.60, 0.27, size=11.5, colour=BODY, leading=14)
page_number(s, 10)

# 11 — numbered sites and links, with no explanations or future-work sidebar.
s = new_slide()
header(s, 11)
references = [
    ("YouTube — Bro Code", "https://youtu.be/nbX0MIV7-Ek"),
    ("YouTube — Mikey Vibe Coding", "https://youtu.be/hVrSGKGU24g"),
    ("YouTube — Verpex", "https://youtu.be/qSz7SDCR9e4"),
    ("YouTube — CodeWithHarry", "https://youtu.be/-mJFZp84TIY"),
    ("Kinfolk", "https://www.kinfolk.com/"),
    ("Studio Freight", "https://studiofreight.com/"),
]
for index, (name, url) in enumerate(references, 1):
    y = 1.97 + (index - 1) * 0.75
    text(s, f"{index}.", 0.80, y, 0.41, 0.37, size=19, colour=COPPER, leading=23)
    text(s, name, 1.34, y, 4.92, 0.38, size=19, leading=23)
    text(s, url, 6.38, y + 0.02, 6.20, 0.35, size=17.5, leading=21, link=url)
page_number(s, 11)

# 12 — retain the standalone closing requested by the team.
s = new_slide(INK)
closing = text(s, "Thank you", 0.65, 3.00, W - 1.30, 1.50, size=56, colour=PAPER,
               font=SERIF, align=PP_ALIGN.CENTER, leading=67, name="Thank you")
closing.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE

assert len(prs.slides) == len(NOTES) == SLIDE_COUNT
for index, (s, note) in enumerate(zip(prs.slides, NOTES), 1):
    lines = [f"SLIDE {index}: {SLIDE_TITLES[index - 1]}", f"Suggested time: {note['time']}",
             "", "SAY", note["say"], "", "VISUAL CUE", note["cue"], "", "SCOPE / ACCURACY", note["accuracy"]]
    if index == 11:
        lines += ["", "FULL REFERENCES"]
        lines += [f"{v['author']}: {v['title']} — {v['url']}" for v in SOURCES["learning_videos"]]
        lines += ["Kinfolk: https://www.kinfolk.com/", "Studio Freight: https://studiofreight.com/",
                  "React Learn: https://react.dev/learn", "Supabase documentation: https://supabase.com/docs",
                  "Design provenance: docs/implementation-report.md, Editorial refinement / Direction and references."]
    s.notes_slide.notes_text_frame.text = "\n".join(lines)

# Keep native diagrams and chart gridlines flat instead of inheriting theme shadows.
for s in prs.slides:
    for shape in s.shapes:
        for effect in shape._element.findall(".//{http://schemas.openxmlformats.org/drawingml/2006/main}effectRef"):
            effect.set("idx", "0")

# Keep future edits in the original palette and Georgia/Arial type family too.
for part in prs.part.package.iter_parts():
    if str(part.partname).startswith("/ppt/theme/") and str(part.partname).endswith(".xml"):
        theme = etree.fromstring(part.blob)
        ns = {"a": "http://schemas.openxmlformats.org/drawingml/2006/main"}
        for name, colour in [("dk1", INK), ("lt1", PAPER), ("dk2", BODY), ("lt2", WHITE),
                             ("accent1", COPPER), ("accent2", SAGE), ("accent3", BODY),
                             ("accent4", COPPER_LIGHT), ("accent5", RULE), ("accent6", INK),
                             ("hlink", INK), ("folHlink", COPPER)]:
            node = theme.find(f".//a:clrScheme/a:{name}", ns)
            if node is not None:
                for child in list(node):
                    node.remove(child)
                etree.SubElement(node, f"{{{ns['a']}}}srgbClr").set("val", colour)
        for family, font in [("majorFont", SERIF), ("minorFont", SANS)]:
            node = theme.find(f".//a:fontScheme/a:{family}/a:latin", ns)
            if node is not None:
                node.set("typeface", font)
        part._blob = etree.tostring(theme, encoding="UTF-8", xml_declaration=True, standalone=True)
prs.save(OUTPUT)

check = Presentation(OUTPUT)
assert len(check.slides) == SLIDE_COUNT
assert all(s.notes_slide.notes_text_frame.text.strip() for s in check.slides)
slide_texts = ["\n".join(shape.text for shape in s.shapes if shape.has_text_frame) for s in check.slides]
all_text = "\n".join(slide_texts)
for member in DATA["team"]:
    assert member["name"] in slide_texts[0]
    assert f"Roll No. {member['roll_number']}" in slide_texts[0]
assert DATA["mentor"] in slide_texts[0] and DATA["department"] in slide_texts[0]
assert "WEB PROJECT PRESENTATION" not in slide_texts[0]
assert "Science & Technology" not in slide_texts[0]
assert "A student-built" not in slide_texts[0]
assert sum(shape.shape_type == 13 for shape in check.slides[0].shapes) == 1
assert "Search example" not in slide_texts[3]
assert "Components build" not in slide_texts[3]
for index, caption in [(5, "Figure 1:"), (6, "Figure 2:"), (7, "Figure 3:")]:
    assert caption in slide_texts[index]
    assert check.slides[index].background.fill.fore_color.rgb == rgb(PAPER)
assert all(s.background.fill.fore_color.rgb == rgb(PAPER) for s in list(check.slides)[:-1])
assert check.slides[-1].background.fill.fore_color.rgb == rgb(INK)
project_title = next(shape for shape in check.slides[0].shapes if shape.name == "Project title")
title_runs = project_title.text_frame.paragraphs[0].runs
assert project_title.text == "IUST Orbit" and len(title_runs) == 2
assert all(run.font.name == SERIF for run in title_runs)
assert title_runs[1].font.italic and title_runs[1].font.color.rgb == rgb(COPPER)
assert all(title == title.upper() for title in SLIDE_TITLES[1:-1])
for s in check.slides:
    for shape in s.shapes:
        if shape.has_text_frame:
            assert all(run.font.name in {SERIF, SANS} for p in shape.text_frame.paragraphs for run in p.runs)
assert all(value in all_text for value in SOURCES["ai_tools"]["names"])
assert "Cursor" in NOTES[8]["say"] and "Started in October" in slide_texts[8]
assert all(value in slide_texts[8] for value in ["CURSOR AI", "CLAUDE", "OPENCODE"])
assert "WHAT WE LEARNED FROM" not in slide_texts[10]
assert "NEXT STEPS" not in slide_texts[10]
reference_links = {run.hyperlink.address for shape in check.slides[10].shapes if shape.has_text_frame
                   for p in shape.text_frame.paragraphs for run in p.runs if run.hyperlink.address}
assert reference_links == {url for _, url in references}
assert "Estimated" in slide_texts[9] and not timeline["pitch_date_confirmed"]
assert "assumed start" in slide_texts[9]
assert len(check.slides[-1].shapes) == 1 and check.slides[-1].shapes[0].text == "Thank you"
assert "Any questions?" not in all_text
image_count = sum(shape.shape_type == 13 for s in check.slides for shape in s.shapes)
assert image_count == 4

outside = []
for index, s in enumerate(check.slides, 1):
    for shape in s.shapes:
        if shape.left < -2 or shape.top < -2 or shape.left + shape.width > check.slide_width + 4 or shape.top + shape.height > check.slide_height + 4:
            outside.append({"slide": index, "shape": shape.name})
assert not outside, outside
word_counts = [len(value.split()) for value in slide_texts]
checks = {
    "slides": SLIDE_COUNT,
    "slide_titles": SLIDE_TITLES,
    "slides_with_notes": SLIDE_COUNT,
    "images": image_count,
    "out_of_bounds_shapes": outside,
    "required_content_present": True,
    "minimal_cover": True,
    "roll_numbers_present": True,
    "department": DATA["department"],
    "headings_uppercase": True,
    "original_colour_and_typography_restored": True,
    "palette": PALETTE,
    "fonts": {"headings": SERIF, "body": SANS},
    "cover_title_style": "IUST Orbit; copper italic Orbit",
    "screenshot_background": PAPER,
    "screenshot_captions": 3,
    "references": len(references),
    "timeline_estimated": True,
    "timeline_calendar_days": calendar_days,
    "timeline_start_basis": timeline["start_basis"],
    "reported_october_start_and_tool_handover": True,
    "word_counts_in_editable_slide_text": word_counts,
    "closing_slide_text": "Thank you",
}
(ROOT / "revised-structural-check.json").write_text(json.dumps(checks, indent=2, ensure_ascii=False), encoding="utf-8")

notes_md = ["# IUST Orbit — Revised presenter notes", "", "12 slides • approximately 6–8 minutes • DYOD • Mentor: Ms. Anam Iqball", "",
            "Use these as speaking prompts. The screen text is deliberately brief; explanations and scope checks stay here.", "",
            "**Timeline:** activity days and placement are estimates requested by the team. The October start is team-reported; 15 October is an assumed mid-month date, not a confirmed start or pitch date. No individual task ownership has been invented."]
for index, note in enumerate(NOTES, 1):
    notes_md += ["", f"## Slide {index} — {SLIDE_TITLES[index - 1]}", "", f"**Time:** {note['time']}", "", note["say"], "", f"**Point to:** {note['cue']}", "", f"**Keep accurate:** {note['accuracy']}"]
notes_md += ["", "## Full learning references", ""]
notes_md += [f"{i}. [{v['title']} — {v['author']}]({v['url']})" for i, v in enumerate(SOURCES["learning_videos"], 1)]
notes_md += ["5. [Kinfolk](https://www.kinfolk.com/)", "6. [Studio Freight](https://studiofreight.com/)", "", "## Short classroom answers", "",
             "- **What is React?** A JavaScript library for reusable interface components.",
             "- **What is JSX?** HTML-like syntax used inside JavaScript for React interfaces.",
             "- **What is a database?** Organised, persistent storage; this project uses related PostgreSQL tables.",
             "- **What is Supabase?** The backend platform providing APIs, Auth, Storage and Edge Functions; PostgreSQL is its database.",
             "- **Is AI built into the website?** No. The named AI tools assisted development.",
             "- **Are the profiles real university identities?** The current public local dataset is labelled development samples.",
             "- **Can users order food or chat?** No. Menu browsing, comparison and optional contact links exist; ordering, payments and built-in messaging do not.",
             "- **Is it publicly hosted?** It currently runs locally. Public hosting, external email activation and genuine campus eligibility/reference data remain setup work.",
             "- **Are the chart days exact?** No. They are approximate activity days; the pitch date and per-member time logs were not supplied."]
(ROOT / "revised-speaker-notes.md").write_text("\n".join(notes_md) + "\n", encoding="utf-8")

SOURCES["revision"] = DATA
SOURCES["deliverable"] = {"file": OUTPUT.name, "slides": SLIDE_COUNT,
    "format": "Editable 16:9 PowerPoint; short slide copy, notes, native diagrams and estimated Gantt bars",
    "sha256": hashlib.sha256(OUTPUT.read_bytes()).hexdigest()}
SOURCES["revision"]["preserved_old_deck"] = "IUST-Orbit-Class-Presentation-haadi.pptx"
SOURCES["revision"]["screenshot_use"] = "Home screenshot removed from the cover. Discover, café menu and comparison each have a separate, captioned slide on light warm paper, contrasting with the dark website captures. Original captures remain in assets and in the preserved old deck."
SOURCES["revision"]["style"] = {"basis": "Original seven-slide deck's colours and typography, with all simplified content changes retained.",
                               "palette": PALETTE, "fonts": {"headings": SERIF, "body": SANS},
                               "cover_title": "IUST Orbit; copper italic Orbit", "screenshot_background": PAPER}
(ROOT / "revised-sources.json").write_text(json.dumps(SOURCES, indent=2, ensure_ascii=False), encoding="utf-8")
print(json.dumps({"presentation": str(OUTPUT), "slides": SLIDE_COUNT, "notes": str(ROOT / "revised-speaker-notes.md"),
                  "estimated_calendar_window": calendar_days, "editable_text_word_counts": word_counts,
                  "size_bytes": OUTPUT.stat().st_size}, indent=2))
