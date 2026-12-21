"""Update a copy of the original deck, preserving its other slides and styling.

Make the cover an introduction, relocate its existing home screenshot to a new
slide, and add a native editable Gantt chart using the team's labelled estimates.
Neither the renamed original nor the separate twelve-slide revision is changed.
"""

from copy import deepcopy
from datetime import date, datetime, timedelta, timezone
from io import BytesIO
from pathlib import Path
import hashlib
import json
import re
import sys

sys.path.insert(0, r"C:\Users\azeem\AppData\Local\Temp\opencode\iust-presentation-deps")
from lxml import etree
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_AUTO_SHAPE_TYPE, MSO_CONNECTOR
from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE, PP_ALIGN
from pptx.oxml.xmlchemy import OxmlElement
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parent
INPUT = ROOT / "IUST-Orbit-Class-Presentation-haadi.pptx"
OUTPUT = ROOT / "IUST-Orbit-Class-Presentation-Original-Updated.pptx"
SOURCE_REPORT = ROOT / "original-updated-sources.json"
DATA = json.loads((ROOT / "revision-data.json").read_text(encoding="utf-8"))
SOURCES = json.loads((ROOT / "assets" / "sources.json").read_text(encoding="utf-8"))
SOURCE_HASH = hashlib.sha256(INPUT.read_bytes()).hexdigest()
if SOURCE_HASH != SOURCES["deliverable"]["sha256"]:
    raise RuntimeError("The original deck has changed. Review its edits before rebuilding this copy.")
if OUTPUT.exists():
    if not SOURCE_REPORT.exists():
        raise RuntimeError("An existing updated deck has no generation record; do not overwrite it.")
    previous = json.loads(SOURCE_REPORT.read_text(encoding="utf-8"))
    if hashlib.sha256(OUTPUT.read_bytes()).hexdigest() != previous["deliverable"]["sha256"]:
        raise RuntimeError("The updated deck contains later edits; do not overwrite them.")

# These are the original deck's exact colours and fonts.
PAPER, INK, BODY = "F4F1E9", "1D2927", "43534B"
RULE, SAGE = "CBD2C3", "BBCBB8"
COPPER, COPPER_LIGHT = "A45E43", "DFA58B"
SERIF, SANS = "Georgia", "Arial"
SLIDE_COUNT = 9
prs = Presentation(INPUT)
assert len(prs.slides) == 7
W, H = prs.slide_width / 914400, prs.slide_height / 914400
original_slides = list(prs.slides)
original_ids = list(prs.slides._sldIdLst)


def normalized_slide_xml(slide):
    """Ignore only the page counter when comparing preserved original slides."""
    element = deepcopy(slide._element)
    for node in element.findall(".//{http://schemas.openxmlformats.org/drawingml/2006/main}t"):
        if re.fullmatch(r"\d+ / \d+", node.text or ""):
            node.text = "PAGE_COUNTER"
    return etree.tostring(element, method="c14n")


original_xml = {index: normalized_slide_xml(slide) for index, slide in enumerate(original_slides) if index}
original_image_hashes = {
    hashlib.sha256(shape.image.blob).hexdigest()
    for slide in original_slides for shape in slide.shapes if shape.shape_type == 13
}
cover = original_slides[0]
home_source = next(shape for shape in cover.shapes if shape.name == "home.png")
seal_source = next(shape for shape in cover.shapes if shape.name == "Official IUST university seal")
home_blob, home_size = home_source.image.blob, home_source.image.size
seal_blob, seal_size = seal_source.image.blob, seal_source.image.size


def rgb(value):
    return RGBColor.from_string(value)


def rect(slide, x, y, width, height, colour, name=None):
    shape = slide.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.RECTANGLE, Inches(x), Inches(y), Inches(width), Inches(height))
    shape.name = name or f"Rectangle {len(slide.shapes)}"
    shape.fill.solid()
    shape.fill.fore_color.rgb = rgb(colour)
    shape.line.fill.background()
    return shape


def line(slide, x1, y1, x2, y2, colour=RULE, width=0.75):
    shape = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    shape.line.color.rgb = rgb(colour)
    shape.line.width = Pt(width)
    return shape


def text(slide, value, x, y, width, height, size=20, colour=INK, font=SANS,
         bold=False, align=PP_ALIGN.LEFT, leading=None, name=None):
    shape = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(width), Inches(height))
    shape.name = name or f"Text {len(slide.shapes)}"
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
    return shape


def title(slide, value, size=35):
    return text(slide, value, 0.65, 0.59, W - 1.30, 0.75,
                size=size, font=SERIF, leading=size * 1.1, name="Slide title")


def footer(slide, number):
    line(slide, 0.65, 7.08, 12.69, 7.08)
    text(slide, "IUST Orbit  /  Web project", 0.65, 7.19, 10.50, 0.20,
         size=10.2, colour=BODY, leading=11.5)
    text(slide, f"{number} / {SLIDE_COUNT}", 12.14, 7.16, 0.55, 0.26,
         size=11, colour=BODY, align=PP_ALIGN.RIGHT, leading=13)


def new_slide():
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = rgb(PAPER)
    transition = OxmlElement("p:transition")
    transition.set("spd", "med")
    transition.set("advClick", "1")
    transition.append(OxmlElement("p:fade"))
    slide._element.append(transition)
    return slide


def notes(slide, heading, timing, say, cue, accuracy):
    slide.notes_slide.notes_text_frame.text = "\n".join([
        f"SLIDE 0: {heading}", f"Suggested time: {timing}", "", "SAY", say,
        "", "VISUAL CUE", cue, "", "FACT / SCOPE CHECK", accuracy,
    ])


# Introductory cover: retain the original wordmark and compact dark team strip.
for shape in list(cover.shapes):
    cover.shapes._spTree.remove(shape._element)
seal_height = 1.30
seal_width = seal_height * seal_size[0] / seal_size[1]
seal = cover.shapes.add_picture(BytesIO(seal_blob), Inches((W - seal_width) / 2), Inches(0.50), height=Inches(seal_height))
seal.name = "Official IUST university seal"
wordmark = text(cover, "IUST Orbit", 0.65, 2.33, W - 1.30, 1.09,
                size=60, font=SERIF, align=PP_ALIGN.CENTER, leading=66, name="Project heading")
wordmark.text_frame.paragraphs[0].runs[0].text = "IUST "
orbit_run = wordmark.text_frame.paragraphs[0].add_run()
orbit_run.text = "Orbit"
orbit_run.font.name = SERIF
orbit_run.font.size = Pt(60)
orbit_run.font.italic = True
orbit_run.font.color.rgb = rgb(COPPER)
text(cover, f"Department: {DATA['department']}", 0.65, 4.45, W - 1.30, 0.40,
     size=20, colour=BODY, align=PP_ALIGN.CENTER, leading=24)
rect(cover, 0, 5.96, W, H - 5.96, INK, name="Team and mentor strip")
text(cover, "PROJECT TEAM", 0.65, 6.18, 8.40, 0.25, size=11, colour=SAGE, bold=True, leading=13.2)
for member, x, width in zip(DATA["team"], [0.65, 4.05, 6.04], [3.15, 1.65, 3.10]):
    text(cover, member["name"], x, 6.63, width, 0.36, size=18, colour=PAPER, leading=22)
    text(cover, f"Roll No. {member['roll_number']}", x, 7.04, width, 0.25,
         size=12.5, colour=SAGE, leading=15)
line(cover, 9.54, 6.21, 9.54, 7.15, "526453")
text(cover, "MENTOR", 9.94, 6.18, 2.60, 0.25, size=11, colour=SAGE, bold=True, leading=13.2)
text(cover, DATA["mentor"], 9.94, 6.63, 2.63, 0.36, size=18, colour=PAPER, leading=22)
text(cover, DATA["cover_year"], 12.14, 7.20, 0.55, 0.23,
     size=10.5, colour=SAGE, align=PP_ALIGN.RIGHT, leading=12)
notes(cover, "IUST Orbit", "25–35 seconds",
      "Good morning. We are Mohammad Haadi, roll number 23; Asawira, roll number 14; "
      "and Mohammad Dawar, roll number 20. Our department is DYOD and our mentor is Ms. Anam Iqball.\n\n"
      "Our project is IUST Orbit. It brings campus skills, student portfolios and café menus and prices into one website.",
      "Introduce the project and team. The actual homepage is shown on the next slide.",
      "The official seal is unchanged. This is an independent student project, not an official university service or endorsement.")

# Relocate the exact embedded homepage image rather than replace or recapture it.
home = new_slide()
title(home, "IUST Orbit homepage")
home_width = min(W - 1.30, 5.00 * home_size[0] / home_size[1])
home_height = home_width * home_size[1] / home_size[0]
image = home.shapes.add_picture(BytesIO(home_blob), Inches((W - home_width) / 2), Inches(1.58),
                               width=Inches(home_width), height=Inches(home_height))
image.name = "home.png"
image.line.color.rgb = rgb("526453")
image.line.width = Pt(0.65)
image._element.find(".//{http://schemas.openxmlformats.org/presentationml/2006/main}cNvPr").set(
    "descr", "Original IUST Orbit homepage capture with campus search, navigation and profile collage.")
text(home, "Home interface  •  Local demo", 0.65, 6.78, W - 1.30, 0.25,
     size=12.5, colour=BODY, align=PP_ALIGN.CENTER, leading=15)
footer(home, 2)
notes(home, "IUST Orbit homepage", "20–30 seconds",
      "This is the homepage of our actual local website. A visitor can search the campus directory, "
      "explore cafés, or create a profile. The navigation brings these parts together.\n\n"
      "We will now explain why we built the project, how it works, and the main screens.",
      "Point to the search box and navigation. Keep this as a short overview.",
      "This is the original anonymous local screenshot captured on 16 November 2026. "
      "The image bytes and colours are unchanged; it is not a new capture or a mockup.")
home_id = prs.slides._sldIdLst[-1]

# Native activity/day table and Gantt bars, styled to match the original deck.
gantt = new_slide()
title(gantt, "Project timeline", size=34)
timeline = DATA["timeline"]
start, end = date.fromisoformat(timeline["start"]), date.fromisoformat(timeline["end"])
calendar_days = (end - start).days + 1
assert calendar_days > 0 and timeline["estimated"] and timeline["start_date_assumed"]
date_span = f"{start.day} {start.strftime('%B')}–{end.day} {end.strftime('%B')} {end.year}"
text(gantt, f"Estimated activity days · {date_span} · {calendar_days} calendar days", 0.65, 1.48, W - 1.30, 0.40,
     size=17.5, colour=BODY, leading=21)
task_x, day_x, grid_x, grid_w = 0.80, 5.16, 6.13, 6.55
row_top, row_h = 2.65, 0.43
text(gantt, "ACTIVITY", task_x, 2.03, 4.17, 0.31, size=15.5, bold=True, leading=19)
text(gantt, "DAYS", day_x, 2.03, 0.62, 0.31, size=15.5, bold=True, align=PP_ALIGN.CENTER, leading=19)
cell_w = grid_w / calendar_days
plot_end = row_top + len(timeline["activities"]) * row_h
month_start = 0
for offset in range(1, calendar_days + 1):
    if offset == calendar_days or (start + timedelta(days=offset)).month != (start + timedelta(days=month_start)).month:
        month_name = (start + timedelta(days=month_start)).strftime("%B").upper()
        text(gantt, month_name, grid_x + month_start * cell_w, 1.99, (offset - month_start) * cell_w, 0.28,
             size=13, colour=BODY, align=PP_ALIGN.CENTER, leading=16)
        month_start = offset
ticks = list(range(0, calendar_days, 7))
if ticks[-1] != calendar_days - 1:
    ticks.append(calendar_days - 1)
for offset in ticks:
    value = (start + timedelta(days=offset)).strftime("%d %b").lstrip("0")
    text(gantt, value, grid_x + (offset + 0.5) * cell_w - 0.35, 2.30, 0.70, 0.23,
         size=10.8, colour=BODY, align=PP_ALIGN.CENTER, leading=13)
for offset in range(calendar_days + 1):
    x = grid_x + offset * cell_w
    line(gantt, x, 2.59, x, plot_end, width=0.5)
line(gantt, task_x, 2.53, 5.89, 2.53)
line(gantt, grid_x, 2.59, grid_x + grid_w, 2.59)
for index, activity in enumerate(timeline["activities"]):
    y = row_top + index * row_h
    days = activity["days"]
    offset = (date.fromisoformat(activity["start"]) - start).days
    assert isinstance(days, int) and days > 0 and offset >= 0 and offset + days <= calendar_days
    text(gantt, activity["name"], task_x, y + 0.06, 4.18, 0.34, size=17, leading=20)
    text(gantt, str(days), day_x, y + 0.06, 0.62, 0.34, size=17, align=PP_ALIGN.CENTER, leading=20)
    line(gantt, task_x, y + row_h, 5.89, y + row_h, width=0.5)
    line(gantt, grid_x, y + row_h, grid_x + grid_w, y + row_h, width=0.5)
    rect(gantt, grid_x + offset * cell_w + 0.045, y + 0.11, days * cell_w - 0.09, 0.25,
         INK if index in [4, 5] else COPPER, name=f"Estimated Gantt bar: {activity['name']}")
text(gantt, "Estimated, overlapping activities; 15 October is an assumed start—not a verified pitch date.",
     0.80, 6.78, 11.60, 0.25, size=11.5, colour=BODY, leading=14)
footer(gantt, 7)
notes(gantt, "Project timeline", "35–50 seconds",
      "This is our estimated activity breakdown. We started in October, but the exact start and pitch dates were not supplied. "
      "For this chart we assumed 15 October, with a window ending on 15 November 2026: 32 calendar days.\n\n"
      "The day counts are approximate, not a recorded timesheet. Some tasks overlap. "
      "The table lists learning React, Supabase and SQL, requirements and skill planning, AI-assisted frontend work, "
      "backend and database work, café menus and comparison, testing and presentation planning. "
      "The bars show when these estimated activities were placed.\n\n"
      "We have not assigned activities to individual members without confirmed information.",
      "Explain the table and date-axis bars, and clearly say that the days are estimates.",
      timeline["basis"])
gantt_id = prs.slides._sldIdLst[-1]

# Leave the original six non-cover slides intact, apart from their page counters.
ordered_ids = [original_ids[0], home_id, *original_ids[1:5], gantt_id, original_ids[5], original_ids[6]]
for slide_id in list(prs.slides._sldIdLst):
    prs.slides._sldIdLst.remove(slide_id)
for slide_id in ordered_ids:
    prs.slides._sldIdLst.append(slide_id)
for index, slide in enumerate(prs.slides, 1):
    for shape in slide.shapes:
        if shape.has_text_frame and re.fullmatch(r"\d+ / \d+", shape.text):
            assert len(shape.text_frame.paragraphs[0].runs) == 1
            shape.text_frame.paragraphs[0].runs[0].text = f"{index} / {SLIDE_COUNT}"
    note_frame = slide.notes_slide.notes_text_frame
    note_frame.text = re.sub(r"^SLIDE \d+:", f"SLIDE {index}:", note_frame.text)

# Only newly authored shapes use flat effects; do not restyle the original slides.
for slide in [cover, home, gantt]:
    for shape in slide.shapes:
        for effect in shape._element.findall(".//{http://schemas.openxmlformats.org/drawingml/2006/main}effectRef"):
            effect.set("idx", "0")
prs.core_properties.subject = "Original classroom presentation with an intro cover, relocated homepage and estimated Gantt chart"
prs.core_properties.comments = "Original colours and typography retained. Other original slide layouts preserved. Activity days are labelled estimates."
prs.core_properties.modified = datetime.now(timezone.utc)
prs.save(OUTPUT)

# Verify serialized content, editability, image identity and original-slide fidelity.
check = Presentation(OUTPUT)
assert len(check.slides) == SLIDE_COUNT
assert all(slide.notes_slide.notes_text_frame.text.strip() for slide in check.slides)
original_to_updated = {1: 2, 2: 3, 3: 4, 4: 5, 5: 7, 6: 8}
for old_index, new_index in original_to_updated.items():
    assert normalized_slide_xml(check.slides[new_index]) == original_xml[old_index], f"Original slide {old_index + 1} was restyled"
slide_texts = ["\n".join(shape.text for shape in slide.shapes if shape.has_text_frame) for slide in check.slides]
assert "WEB PROJECT PRESENTATION" not in slide_texts[0] and "A student-built" not in slide_texts[0]
assert DATA["mentor"] in slide_texts[0] and DATA["department"] in slide_texts[0]
for member in DATA["team"]:
    assert member["name"] in slide_texts[0] and f"Roll No. {member['roll_number']}" in slide_texts[0]
assert [shape.name for shape in check.slides[0].shapes if shape.shape_type == 13] == ["Official IUST university seal"]
assert [shape.name for shape in check.slides[1].shapes if shape.shape_type == 13] == ["home.png"]
assert "Estimated" in slide_texts[6] and "assumed start" in slide_texts[6]
assert sum(shape.name.startswith("Estimated Gantt bar:") for shape in check.slides[6].shapes) == len(timeline["activities"])
assert len(check.slides[-1].shapes) == 1 and check.slides[-1].shapes[0].text == "Thank you"
image_shapes = [shape for slide in check.slides for shape in slide.shapes if shape.shape_type == 13]
assert len(image_shapes) == 5
assert {hashlib.sha256(shape.image.blob).hexdigest() for shape in image_shapes} == original_image_hashes
outside = []
for index, slide in enumerate(check.slides, 1):
    for shape in slide.shapes:
        if shape.left < -2 or shape.top < -2 or shape.left + shape.width > check.slide_width + 4 or shape.top + shape.height > check.slide_height + 4:
            outside.append({"slide": index, "shape": shape.name})
assert not outside, outside
assert hashlib.sha256(INPUT.read_bytes()).hexdigest() == SOURCE_HASH
titles = [next(shape.text for shape in slide.shapes if shape.has_text_frame and shape.name in {"Project heading", "Slide title", "Thank you"}) for slide in check.slides]
checks = {
    "slides": SLIDE_COUNT, "slide_titles": titles, "slides_with_notes": SLIDE_COUNT,
    "images": len(image_shapes), "out_of_bounds_shapes": outside,
    "original_source_preserved": True, "original_other_slides_preserved_except_page_numbers": True,
    "original_non_cover_slide_numbers_in_updated_deck": [3, 4, 5, 6, 8, 9],
    "intro_cover_without_homepage": True, "homepage_relocated_to_slide": 2,
    "original_screenshot_bytes_preserved": True, "native_editable_gantt_slide": 7,
    "estimated_gantt_activities": len(timeline["activities"]), "timeline_estimated": True,
    "timeline_calendar_days": calendar_days, "timeline_start_basis": timeline["start_basis"],
    "original_colours_and_typography_preserved": True, "closing_slide_text": "Thank you",
}
(ROOT / "original-updated-structural-check.json").write_text(json.dumps(checks, indent=2, ensure_ascii=False), encoding="utf-8")
notes_md = ["# IUST Orbit — Updated original deck: presenter notes", "", "Nine slides. The original presentation is retained, with an intro cover, a separate homepage slide and an estimated Gantt chart.", "",
            "The activity days are estimates requested by the team. The exact start/pitch date and individual time logs were not supplied."]
for index, slide in enumerate(check.slides, 1):
    note = re.sub(r"^SLIDE \d+:.*\n", "", slide.notes_slide.notes_text_frame.text, count=1)
    notes_md += ["", f"## Slide {index} — {titles[index - 1]}", "", note]
(ROOT / "original-updated-speaker-notes.md").write_text("\n".join(notes_md) + "\n", encoding="utf-8")
SOURCES["original_update"] = {
    "source_file": INPUT.name, "source_sha256": SOURCE_HASH,
    "scope": "Intro cover, relocate the original homepage capture, add estimated native Gantt chart. Other original slide XML is unchanged except page counters.",
    "home_screenshot_slide": 2, "home_screenshot_sha256": hashlib.sha256(home_blob).hexdigest(),
    "gantt_slide": 7, "cover_details": {key: DATA[key] for key in ["team", "mentor", "department", "cover_year"]},
    "timeline": timeline,
}
SOURCES["deliverable"] = {
    "file": OUTPUT.name, "slides": SLIDE_COUNT,
    "format": "Editable 16:9 PowerPoint based on the original deck, with notes, original captures and native estimated Gantt bars",
    "sha256": hashlib.sha256(OUTPUT.read_bytes()).hexdigest(),
}
SOURCE_REPORT.write_text(json.dumps(SOURCES, indent=2, ensure_ascii=False), encoding="utf-8")
print(json.dumps({"presentation": str(OUTPUT), "slides": SLIDE_COUNT,
                  "homepage_slide": 2, "gantt_slide": 7, "original_other_slides_preserved": True,
                  "source_original_unchanged": True, "size_bytes": OUTPUT.stat().st_size}, indent=2))
