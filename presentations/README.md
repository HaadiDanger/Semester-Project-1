# IUST Orbit — classroom presentation

**Latest requested file:** `IUST-Orbit-Class-Presentation-Original-Updated.pptx`

The renamed seven-slide copy, `IUST-Orbit-Class-Presentation-haadi.pptx`, is preserved unchanged.

## Updated original deck

- Based on the first seven-slide PowerPoint, not the separate twelve-slide revision.
- Nine slides: Intro → Homepage → Why We Built It / Tools → How the Website Works → Discover → Cafés / Comparison → Estimated Gantt Chart → Learning / References → Thank you.
- The first slide is now an introduction with the official seal, original copper italic **Orbit** title, **DYOD**, team names and roll numbers, **Ms. Anam Iqball**, and the year at the bottom.
- The exact homepage screenshot removed from the cover is now on **slide 2**, without recolouring or stretching.
- A native editable activity/day table and estimated Gantt chart are added on **slide 7**, using the same labelled October–November assumptions as the earlier revision.
- The other six original slides retain their exact slide XML, apart from updated page counters. Original colours, Georgia/Arial typography, combined sections, screenshot layouts, references, and closing are preserved.
- Notes are included on all nine slides. The renamed original and the separate twelve-slide revision remain unchanged.

Rebuild and render this updated copy:

```powershell
python presentations/update_original_presentation.py
& "presentations/export_slides.ps1" -Deck "presentations/IUST-Orbit-Class-Presentation-Original-Updated.pptx" -OutputDirectory "presentations/original-updated-preview" -LayoutCheckPath "presentations/original-updated-powerpoint-layout-check.json"
python presentations/make_preview.py --check original-updated-structural-check.json --renders original-updated-preview --output-prefix original-updated-presentation-preview
```

Source hashes and timeline caveats are in `original-updated-sources.json`. Checks are in `original-updated-structural-check.json` and `original-updated-powerpoint-layout-check.json`; the rehearsal copy is `original-updated-speaker-notes.md`.

## Separate simpler revision

`IUST-Orbit-Class-Presentation-Revised.pptx` remains available as the earlier twelve-slide alternative.

- Twelve slides: Cover → Why We Built It → How We Built It → Methodology → Search Workflow → Discover → Café Menu → Price Comparison → Problems Faced → Estimated Gantt Timeline → References → Thank you.
- Original visual identity restored: warm paper, charcoal-green panels, sage and copper accents; **Georgia** headings and **Arial** body text, including the copper italic **Orbit** title.
- Minimal cover: official seal, project title, members with roll numbers **23, 14, 20**, **Ms. Anam Iqball**, **DYOD**, and the year at the bottom. No subtitle, homepage screenshot or repeated university name.
- Short uppercase headings and brief slide copy. Fuller explanations remain in editable speaker notes.
- Discover, café menu and comparison have separate light warm-paper slides and numbered figure captions, keeping clear contrast with the dark website screenshots.
- References are a numbered list of sites and clickable links, without an inspiration/next-steps sidebar.
- The Gantt chart is a native editable activity/day table and date-axis bar plot—not a mislabeled pie chart.
- Problems Faced records the team's **October start** and **Cursor AI → Claude → OpenCode (GPT 6.1)** handover, without inventing exact transfer dates or platform failures.
- Activity days and placement are **estimates requested by the team**. The **15 October–15 November 2026** window spans **32 calendar days**; **15 October is an assumed mid-month start, not a confirmed start or pitch date**. Activities overlap; no individual ownership has been invented. The first recorded repository commit remains 3 November.

`revision-data.json` holds editable cover details and chart estimates. `revised-speaker-notes.md` is the rehearsal copy; `revised-presentation-preview.png` and `.pdf` show actual PowerPoint renders. Source provenance and checks are in `revised-sources.json`, `revised-structural-check.json` and `revised-powerpoint-layout-check.json`.

Rebuild only the revision, without running or changing the website:

```powershell
python presentations/build_revised_presentation.py
& "presentations/export_slides.ps1" -Deck "presentations/IUST-Orbit-Class-Presentation-Revised.pptx" -OutputDirectory "presentations/revised-preview" -LayoutCheckPath "presentations/revised-powerpoint-layout-check.json"
python presentations/make_preview.py --check revised-structural-check.json --renders revised-preview --output-prefix revised-presentation-preview
```

## Original seven-slide version

- Seven editable, widescreen PowerPoint slides, including a standalone “Thank you” closing slide.
- Project team: **Mohammad Haadi, Asawira, Mohammad Dawar**.
- Mentor: **Anam Iqball**.
- Official IUST emblem, extracted without recolouring from the university website's horizontal logo.
- Four real screenshots: Home, Discover, NESCAFÉ menu and two-café price comparison.
- Presenter notes on every slide; `speaker-notes.md` is a separate rehearsal copy with short classroom Q&A.
- Clickable links to all four team-supplied tutorials and two documented design references.
- AI tools are named as supplied by the team and explicitly distinguished from application runtime technologies.

## Presenting

Open the `.pptx` in Microsoft PowerPoint and press **F5** to start. Use **Presenter View** to see the speaker notes. Slides advance on click and have a restrained fade transition; there is no automatic timed advance. Text, captions, diagram elements, hyperlinks and notes can be edited directly.

`presentation-preview.png` is a seven-slide overview. `presentation-preview.pdf` contains rendered slide images for review; use the `.pptx` for editable content and clickable references.

## Scope and accuracy

Screenshots were freshly captured on **16 November 2026** from the real local frontend and existing Supabase instance, with anonymous reads only: no mock backend, account creation, new fixtures, migrations or database edits. The current directory contains labelled development samples, not verified university identities. Menu prices are listed prices from supplied menus; matching item names and size labels do not guarantee equal portions. Food photos are illustrative. The application runs locally; public hosting and external mail activation remain setup work.

`assets/sources.json` records source URLs, screenshot provenance and hashes. `structural-check.json` and `powerpoint-layout-check.json` record the deck's structural and rendered text-bound checks.

## Rebuilding

Dependencies are installed outside the application in the approved temporary directory `C:\Users\azeem\AppData\Local\Temp\opencode\iust-presentation-deps`. The application's package manifest and source files were not modified.

With local Vite and Supabase running:

```powershell
python presentations/prepare_assets.py
node presentations/capture_website.mjs
python presentations/build_presentation.py
powershell -File presentations/export_slides.ps1
python presentations/make_preview.py
```

`export_slides.ps1` renders only this deck and does not close or modify the user's existing PowerPoint presentations.
