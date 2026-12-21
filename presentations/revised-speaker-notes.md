# IUST Orbit — Revised presenter notes

12 slides • approximately 6–8 minutes • DYOD • Mentor: Ms. Anam Iqball

Use these as speaking prompts. The screen text is deliberately brief; explanations and scope checks stay here.

**Timeline:** activity days and placement are estimates requested by the team. The October start is team-reported; 15 October is an assumed mid-month date, not a confirmed start or pitch date. No individual task ownership has been invented.

## Slide 1 — IUST Orbit

**Time:** 25–35 seconds

Good morning. Our project is IUST Orbit. Our team members are Mohammad Haadi, roll number 23; Asawira, roll number 14; and Mohammad Dawar, roll number 20. Our department is DYOD and our mentor is Ms. Anam Iqball.

Orbit is a campus website for discovering skills and student work, and checking café menus and prices.

**Point to:** Introduce the team; do not read out a long project description.

**Keep accurate:** DYOD is reproduced exactly as supplied. The logo is from IUST's official website; the project is not an official university endorsement.

## Slide 2 — WHY WE BUILT IT

**Time:** 40–50 seconds

We chose three everyday campus needs. If we need someone with a particular skill, we usually have to ask around. Student work can also be difficult to discover outside our own class. For food, it is useful to check menus and compare prices before deciding where to eat.

Orbit brings these needs into one searchable platform. These are the problems we are trying to address, not results from a formal survey.

**Point to:** Explain the three points in your own words.

**Keep accurate:** No survey, measured time saving or campus adoption is claimed.

## Slide 3 — HOW WE BUILT IT

**Time:** 45–60 seconds

The website uses React and Vite for the interface and build tools. Tailwind CSS, custom CSS and Framer Motion handle the layout and animation. Supabase provides the backend platform, with PostgreSQL as its database.

We also used AI assistance to help write, explain and debug code. The names on this slide are the tools our team reported using. We supplied the requirements and revised the result through feedback. These AI models are development assistance, not services running inside the website.

**Point to:** Name the website tools first, then briefly acknowledge AI assistance.

**Keep accurate:** Model names and free-tier descriptions are team-reported. Astra and 5.6 are not expanded into guessed provider/version names.

## Slide 4 — HOW THE WEBSITE WORKS (METHODOLOGY)

**Time:** 60–80 seconds

The methodology has three parts.

The frontend runs in the browser. JavaScript is the programming language; React is a library. JSX is the HTML-like syntax used in React components. HTML and CSS provide structure and styling. React updates the screen when the state changes.

Supabase is the backend platform. It provides authentication, APIs, storage and Edge Functions. Our JavaScript Edge Functions use Deno for uploaded-image processing and permission-checked image access.

PostgreSQL is the database. A database is organised, persistent storage. Related tables hold profiles, skills, cafés, menu items and prices. SQL and PL/pgSQL functions query and validate the records. Access rules protect private data. The next slide follows one search request through these parts.

**Point to:** Trace the diagram from frontend to backend to database.

**Keep accurate:** Supabase is not a separate programming language or the name of the database. PostgreSQL is the database; Node/npm run tooling, while the Edge runtime is Deno.

## Slide 5 — SEARCH WORKFLOW

**Time:** 30–40 seconds

For example, a visitor searches for Programming. The browser sends a request through the Supabase API. A SQL function finds matching profiles that the visitor is allowed to see. The results return to React, which updates the profile cards without reloading the whole page.

This is a dynamic website because the results come from saved database records. Creating a profile is a separate flow: sign in, save a draft, complete eligibility and content review, and publish with consent.

**Point to:** Follow the four steps; avoid explaining every technical term again.

**Keep accurate:** Public discovery reads can be anonymous. Owner/admin actions still require backend authorization.

## Slide 6 — CAMPUS DIRECTORY: SEARCH, FILTER, EXPLORE

**Time:** 35–45 seconds

This is the Discover page. A visitor can search for a person, skill or category, then filter by department, programme, member type and academic stage. Opening a profile shows the information its owner is allowed to share, including skills, portfolio entries and optional contact links.

The screenshot is from our real local application. The current public dataset contains 45 labelled development samples, not verified university identities.

**Point to:** Point to the search box, filters and one profile card.

**Keep accurate:** Real anonymous local capture from 16 November 2026, with no mocked backend or database writes. Contact links exist; built-in messaging does not.

## Slide 7 — CAMPUS CAFÉ MENU

**Time:** 30–40 seconds

This is the NESCAFÉ IUST menu. Users can search for an item, choose a category, sort the menu or set a budget. The local application has 30 NESCAFÉ entries and 29 BREW AND BRINK entries, based on the supplied menus.

The item names and listed prices are stored in PostgreSQL. Food photographs are credited illustrations, not photographs of the cafés' actual servings.

**Point to:** Show a category control, the budget field and one listed item price.

**Keep accurate:** This is menu browsing, not ordering or payment. Confirm current availability at the café.

## Slide 8 — CAFÉ PRICE COMPARISON

**Time:** 35–45 seconds

Here we compare matching published items from BREW AND BRINK and NESCAFÉ IUST. The page highlights the lower listed price and shows the difference.

Cheese Fries are listed at 150 rupees at Brew and Brink and 90 rupees at NESCAFÉ: a difference of 60 rupees. Cold Coffee has a 40-rupee difference, and Chicken Popcorn has a 10-rupee difference.

The match uses item name and size label. Serving quantities were not supplied, so a lower price does not prove an equal or better portion.

**Point to:** Point to the Cheese Fries comparison, then the listed-price difference.

**Keep accurate:** Three real local matches were captured on 16 November. No live inventory, ordering or payment is implemented.

## Slide 9 — PROBLEMS FACED

**Time:** 25–35 seconds

We started the project in October. It was first worked on in Cursor AI, then continued in Claude, and then brought into OpenCode with this GPT 6.1 assistant.

The handovers meant the existing project had to be understood and reviewed before continuing. The architecture audit and later fixes are part of that review work. This diagram shows our development journey, not technologies running inside the website.

**Point to:** Trace the handover sequence and describe the real difficulties you remember.

**Keep accurate:** The October start and Cursor-to-Claude-to-this-assistant sequence were supplied by the team. Do not invent precise handover dates, platform outages or specific reasons for changing tools.

## Slide 10 — PROJECT TIMELINE (GANTT CHART)

**Time:** 35–50 seconds

This is our estimated work breakdown from mid-October to 15 November. The chart assumes 15 October as the start, giving a 32-calendar-day window. We know the project began in October, but the exact start and pitch dates were not supplied.

The day counts are estimates requested for this presentation, not a recorded timesheet. Some activities overlap. They cover learning the tools, defining skills, AI-assisted frontend work, backend and database setup, café data, testing, responsive fixes and presentation planning.

A Gantt chart shows activity placement over time. We have not assigned these activities to individual team members without confirmed information.

**Point to:** Explain the table and bars, and say explicitly that the day counts are approximate.

**Keep accurate:** The team stated that work began in October. An assumed mid-October start, 15 October 2026, is used only for this estimated chart. First repository commit is dated 3 November 2026. End is yesterday relative to the 16 November request. The team requested guessed activity days; durations and placement are estimates, not a timesheet or a verified pitch-to-completion history. Activities overlap and no individual ownership is inferred. Git milestones are evidence of project changes, not evidence of personal study hours or individual contributions.

## Slide 11 — REFERENCES

**Time:** 15–25 seconds

These are the learning videos and websites referenced for the project. The links are clickable. The full video titles and source details are included in the notes.

**Point to:** Do not read every URL aloud.

**Keep accurate:** The four videos were supplied by the team; titles/authors were verified with YouTube oEmbed. Kinfolk and Studio Freight are recorded in the project's implementation report as inspiration principles, not copied templates.

## Slide 12 — Thank you

**Time:** 5–10 seconds

Thank you.

**Point to:** Pause and finish.

**Keep accurate:** Only ‘Thank you’ appears on the closing slide.

## Full learning references

1. [JavaScript VARIABLES are easy! — Bro Code](https://youtu.be/nbX0MIV7-Ek)
2. [Supabase Tutorial for Beginners 2026: How to Use Supabase — Mikey Vibe Coding](https://youtu.be/hVrSGKGU24g)
3. [Static vs. Dynamic Website — Verpex](https://youtu.be/qSz7SDCR9e4)
4. [Introduction to React Js + Installation | Complete React Course in Hindi #1 — CodeWithHarry](https://youtu.be/-mJFZp84TIY)
5. [Kinfolk](https://www.kinfolk.com/)
6. [Studio Freight](https://studiofreight.com/)

## Short classroom answers

- **What is React?** A JavaScript library for reusable interface components.
- **What is JSX?** HTML-like syntax used inside JavaScript for React interfaces.
- **What is a database?** Organised, persistent storage; this project uses related PostgreSQL tables.
- **What is Supabase?** The backend platform providing APIs, Auth, Storage and Edge Functions; PostgreSQL is its database.
- **Is AI built into the website?** No. The named AI tools assisted development.
- **Are the profiles real university identities?** The current public local dataset is labelled development samples.
- **Can users order food or chat?** No. Menu browsing, comparison and optional contact links exist; ordering, payments and built-in messaging do not.
- **Is it publicly hosted?** It currently runs locally. Public hosting, external email activation and genuine campus eligibility/reference data remain setup work.
- **Are the chart days exact?** No. They are approximate activity days; the pitch date and per-member time logs were not supplied.
