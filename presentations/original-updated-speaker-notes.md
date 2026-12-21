# IUST Orbit — Updated original deck: presenter notes

Nine slides. The original presentation is retained, with an intro cover, a separate homepage slide and an estimated Gantt chart.

The activity days are estimates requested by the team. The exact start/pitch date and individual time logs were not supplied.

## Slide 1 — IUST Orbit

Suggested time: 25–35 seconds

SAY
Good morning. We are Mohammad Haadi, roll number 23; Asawira, roll number 14; and Mohammad Dawar, roll number 20. Our department is DYOD and our mentor is Ms. Anam Iqball.

Our project is IUST Orbit. It brings campus skills, student portfolios and café menus and prices into one website.

VISUAL CUE
Introduce the project and team. The actual homepage is shown on the next slide.

FACT / SCOPE CHECK
The official seal is unchanged. This is an independent student project, not an official university service or endorsement.

## Slide 2 — IUST Orbit homepage

Suggested time: 20–30 seconds

SAY
This is the homepage of our actual local website. A visitor can search the campus directory, explore cafés, or create a profile. The navigation brings these parts together.

We will now explain why we built the project, how it works, and the main screens.

VISUAL CUE
Point to the search box and navigation. Keep this as a short overview.

FACT / SCOPE CHECK
This is the original anonymous local screenshot captured on 16 November 2026. The image bytes and colours are unchanged; it is not a new capture or a mockup.

## Slide 3 — Why we built it

Suggested time: 60–75 seconds

SAY
The main problem we are targeting is that useful campus information is scattered. If we need someone who can code, design, take photographs or offer another student service, we often have to ask around. Student projects and skills can also remain unnoticed outside someone's own class. Food menus and prices are another everyday example: it should be easier to check our options before deciding where to eat.

Our response is one searchable platform for these needs. The working application uses React, Vite, CSS, Framer Motion and Supabase with PostgreSQL.

We also used AI assistance during development. Our team's list includes GPT 6.1, Astra, 5.6, Cursor AI models, Grok 4.6, Claude Sonnet and a free GPT model. The free labels refer to the access our team used. These are development tools, not chatbots or AI services integrated into the finished website.

VISUAL CUE
Explain the three campus problems before reading the technology sidebar.

FACT / SCOPE CHECK
The problems describe the project's intended use cases, not a measured survey. Model names and free-tier labels are team-reported; the exact provider/version of 'Astra' and '5.6' was not supplied. Do not invent a model identity or benchmark.

## Slide 4 — How the website works

Suggested time: 90–110 seconds

SAY
We can understand the application in three parts.

First is the frontend, which runs in the browser. JavaScript is our main programming language. React is a JavaScript library, not a separate language. We use it to build reusable components such as search bars, profile cards and forms. JSX is the HTML-like syntax inside those components. HTML provides the page structure, while Tailwind CSS and custom CSS control the layout and appearance. Framer Motion and CSS animations provide transitions and the orbit effects. Vite runs the development server and builds the frontend for deployment.

Second is the backend. Supabase gives us authentication, APIs, storage and Edge Functions. Authentication checks the user's session. SQL and PL/pgSQL database functions perform queries and validation. Our JavaScript Edge Functions run with Deno and handle uploaded-image processing and permission-checked image access.

Third is PostgreSQL, the actual database inside our Supabase setup. A database is an organised collection of stored information, like related tables. Profiles, skills, café listings and prices are connected by IDs and remain saved after we close a page. Access rules protect private records.

For example, searching for Programming sends an API request. The database finds matching profiles that the visitor may view, returns the result, and React updates the cards without reloading the whole page. A profile is saved as a draft; public publication follows eligibility, content-review and consent rules.

VISUAL CUE
Trace the three columns left to right, then walk through the search-example strip.

FACT / SCOPE CHECK
Supabase is the backend platform; PostgreSQL is the database. Node.js/npm run tooling and scripts; the Edge runtime is Deno. Public reads can be anonymous, while owner/admin actions have backend permissions. No separate Express, PHP, MongoDB or Python application backend is claimed.

## Slide 5 — Discover the people around you

Suggested time: 55–70 seconds

SAY
This is the Discover section of our website. Instead of searching only by a name, we can also search for a skill or category. For example, we could look for someone interested in programming, photography, sports or cooking.

The filters let us narrow the results by category, skill, department, programme, student or graduate status, and academic stage. Results are loaded from Supabase and displayed as profile cards, with pagination for larger result sets.

Opening a profile shows the information its owner is allowed to share, including skills, portfolio entries and optional contact links. Registered users can save their own drafts, upload photographs and portfolio images, and choose visibility settings. Eligibility and content are reviewed separately before public discovery. The current local demo uses clearly labelled sample profiles; these are not verified university identities.

VISUAL CUE
Point to the search box, the filters and one profile card. Do not read every filter aloud.

FACT / SCOPE CHECK
The screenshot was captured from the retained local database on 16 November 2026: 45 public sample profiles. Contact links are implemented; built-in messaging is not.

## Slide 6 — Browse the menu. Compare the price.

Suggested time: 60–75 seconds

SAY
The second main part is the campus café section. Our local application includes BREW AND BRINK and NESCAFÉ IUST. Users can browse categories, search for an item, sort by price and set a budget. The listed menus contain 29 Brew and Brink entries and 30 NESCAFÉ entries. The item names and amounts come from the supplied menus and are stored in the database.

On the right is the actual price-comparison screen. We choose two cafés and the application compares matching published items by name and size label. It highlights the lower listed price and shows the difference.

For example, Cheese Fries are listed at 150 rupees at Brew and Brink and 90 rupees at NESCAFÉ IUST: a difference of 60 rupees. Cold Coffee shows a 40-rupee difference, and Chicken Popcorn a 10-rupee difference. This helps someone compare options, but we should still confirm serving size and availability at the counter. Food photographs are credited illustrations, not photographs of the cafés' actual servings.

VISUAL CUE
Show the budget control on the left, then the Cheese Fries card on the right.

FACT / SCOPE CHECK
Three live matches were captured on 16 November 2026. Compare listed prices, not equal quantities: serving quantities were not supplied. Food ordering, payments and live inventory are not implemented.

## Slide 7 — Project timeline

Suggested time: 35–50 seconds

SAY
This is our estimated activity breakdown. We started in October, but the exact start and pitch dates were not supplied. For this chart we assumed 15 October, with a window ending on 15 November 2026: 32 calendar days.

The day counts are approximate, not a recorded timesheet. Some tasks overlap. The table lists learning React, Supabase and SQL, requirements and skill planning, AI-assisted frontend work, backend and database work, café menus and comparison, testing and presentation planning. The bars show when these estimated activities were placed.

We have not assigned activities to individual members without confirmed information.

VISUAL CUE
Explain the table and date-axis bars, and clearly say that the days are estimates.

FACT / SCOPE CHECK
The team stated that work began in October. An assumed mid-October start, 15 October 2026, is used only for this estimated chart. First repository commit is dated 3 November 2026. End is yesterday relative to the 16 November request. The team requested guessed activity days; durations and placement are estimates, not a timesheet or a verified pitch-to-completion history. Activities overlap and no individual ownership is inferred.

## Slide 8 — Learning, inspiration & next steps

Suggested time: 50–65 seconds

SAY
We learned the basic concepts from tutorials and documentation, then applied them in this project. Bro Code helped with JavaScript variables, CodeWithHarry with React and installation, Mikey Vibe Coding with Supabase, and Verpex with the difference between static and dynamic websites. All four video links are on this slide.

For the visual direction, our project notes record Kinfolk as a reference for typography and spacing, and Studio Freight for purposeful motion. We used those principles rather than copying their pages or code.

A useful lesson was understanding how the screen, backend and database work together. We also learned why validation, privacy settings and testing matter, not just the look of a page.

Our next steps are to add genuine campus reference data and eligibility decisions, activate external email delivery, plan public hosting, and add more cafés from supplied menus. The application currently runs locally.

VISUAL CUE
Name the learning topics briefly. Use the clickable references only if the class asks.

FACT / SCOPE CHECK
The README documents automated Node tests and Playwright browser tests; no new full test-suite execution is claimed by this presentation task. External mail and public hosting remain setup work.

FULL LEARNING REFERENCES
Bro Code: JavaScript VARIABLES are easy! — https://youtu.be/nbX0MIV7-Ek
Mikey Vibe Coding: Supabase Tutorial for Beginners 2026: How to Use Supabase — https://youtu.be/hVrSGKGU24g
Verpex: Static vs. Dynamic Website — https://youtu.be/qSz7SDCR9e4
CodeWithHarry: Introduction to React Js + Installation | Complete React Course in Hindi #1 — https://youtu.be/-mJFZp84TIY

DOCUMENTATION / RECORDED DESIGN REFERENCES
React Learn: https://react.dev/learn
Supabase documentation: https://supabase.com/docs
Kinfolk: https://www.kinfolk.com/
Studio Freight: https://studiofreight.com/
Project design provenance: docs/implementation-report.md, Editorial refinement / Direction and references.

## Slide 9 — Thank you

Suggested time: 5–10 seconds

SAY
Thank you.

VISUAL CUE
Pause briefly and finish the presentation.

FACT / SCOPE CHECK
This standalone closing slide contains only ‘Thank you’ in the deck's existing colour and typography scheme.
