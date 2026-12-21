# IUST Orbit — Presenter notes

Seven slides • approximately 6–7 minutes • Mentor: Anam Iqball

Use these as prompts, not as a script you must read word for word. All slide text, captions, diagrams, hyperlinks and notes are editable in PowerPoint.

## Slide 1 — IUST Orbit

**Time:** 35–45 seconds

Good morning everyone. We are Mohammad Haadi, Asawira and Mohammad Dawar, and our mentor is Anam Iqball. Our project is called IUST Orbit.

We wanted to build something useful for our campus, not just a static website. Orbit brings three things together: finding people by their skills, showing student work through portfolios, and browsing campus café menus and prices.

The screenshot is our actual home interface. From here, a user can search the campus directory, explore cafés, or create a profile. In this presentation, we will explain the problem, the technology behind it and the main screens.

**Point to:** Point to the home-page search box, then to the navigation links.

**Keep accurate:** The IUST emblem is extracted from the official website's logo. This is an independent student project, not an official university service or endorsement.

## Slide 2 — Why we built it

**Time:** 60–75 seconds

The main problem we are targeting is that useful campus information is scattered. If we need someone who can code, design, take photographs or offer another student service, we often have to ask around. Student projects and skills can also remain unnoticed outside someone's own class. Food menus and prices are another everyday example: it should be easier to check our options before deciding where to eat.

Our response is one searchable platform for these needs. The working application uses React, Vite, CSS, Framer Motion and Supabase with PostgreSQL.

We also used AI assistance during development. Our team's list includes GPT 6.1, Astra, 5.6, Cursor AI models, Grok 4.6, Claude Sonnet and a free GPT model. The free labels refer to the access our team used. These are development tools, not chatbots or AI services integrated into the finished website.

**Point to:** Explain the three campus problems before reading the technology sidebar.

**Keep accurate:** The problems describe the project's intended use cases, not a measured survey. Model names and free-tier labels are team-reported; the exact provider/version of 'Astra' and '5.6' was not supplied. Do not invent a model identity or benchmark.

## Slide 3 — How the website works

**Time:** 90–110 seconds

We can understand the application in three parts.

First is the frontend, which runs in the browser. JavaScript is our main programming language. React is a JavaScript library, not a separate language. We use it to build reusable components such as search bars, profile cards and forms. JSX is the HTML-like syntax inside those components. HTML provides the page structure, while Tailwind CSS and custom CSS control the layout and appearance. Framer Motion and CSS animations provide transitions and the orbit effects. Vite runs the development server and builds the frontend for deployment.

Second is the backend. Supabase gives us authentication, APIs, storage and Edge Functions. Authentication checks the user's session. SQL and PL/pgSQL database functions perform queries and validation. Our JavaScript Edge Functions run with Deno and handle uploaded-image processing and permission-checked image access.

Third is PostgreSQL, the actual database inside our Supabase setup. A database is an organised collection of stored information, like related tables. Profiles, skills, café listings and prices are connected by IDs and remain saved after we close a page. Access rules protect private records.

For example, searching for Programming sends an API request. The database finds matching profiles that the visitor may view, returns the result, and React updates the cards without reloading the whole page. A profile is saved as a draft; public publication follows eligibility, content-review and consent rules.

**Point to:** Trace the three columns left to right, then walk through the search-example strip.

**Keep accurate:** Supabase is the backend platform; PostgreSQL is the database. Node.js/npm run tooling and scripts; the Edge runtime is Deno. Public reads can be anonymous, while owner/admin actions have backend permissions. No separate Express, PHP, MongoDB or Python application backend is claimed.

## Slide 4 — Discover the people around you

**Time:** 55–70 seconds

This is the Discover section of our website. Instead of searching only by a name, we can also search for a skill or category. For example, we could look for someone interested in programming, photography, sports or cooking.

The filters let us narrow the results by category, skill, department, programme, student or graduate status, and academic stage. Results are loaded from Supabase and displayed as profile cards, with pagination for larger result sets.

Opening a profile shows the information its owner is allowed to share, including skills, portfolio entries and optional contact links. Registered users can save their own drafts, upload photographs and portfolio images, and choose visibility settings. Eligibility and content are reviewed separately before public discovery. The current local demo uses clearly labelled sample profiles; these are not verified university identities.

**Point to:** Point to the search box, the filters and one profile card. Do not read every filter aloud.

**Keep accurate:** The screenshot was captured from the retained local database on 16 November 2026: 45 public sample profiles. Contact links are implemented; built-in messaging is not.

## Slide 5 — Browse the menu. Compare the price.

**Time:** 60–75 seconds

The second main part is the campus café section. Our local application includes BREW AND BRINK and NESCAFÉ IUST. Users can browse categories, search for an item, sort by price and set a budget. The listed menus contain 29 Brew and Brink entries and 30 NESCAFÉ entries. The item names and amounts come from the supplied menus and are stored in the database.

On the right is the actual price-comparison screen. We choose two cafés and the application compares matching published items by name and size label. It highlights the lower listed price and shows the difference.

For example, Cheese Fries are listed at 150 rupees at Brew and Brink and 90 rupees at NESCAFÉ IUST: a difference of 60 rupees. Cold Coffee shows a 40-rupee difference, and Chicken Popcorn a 10-rupee difference. This helps someone compare options, but we should still confirm serving size and availability at the counter. Food photographs are credited illustrations, not photographs of the cafés' actual servings.

**Point to:** Show the budget control on the left, then the Cheese Fries card on the right.

**Keep accurate:** Three live matches were captured on 16 November 2026. Compare listed prices, not equal quantities: serving quantities were not supplied. Food ordering, payments and live inventory are not implemented.

## Slide 6 — Learning, inspiration & next steps

**Time:** 50–65 seconds

We learned the basic concepts from tutorials and documentation, then applied them in this project. Bro Code helped with JavaScript variables, CodeWithHarry with React and installation, Mikey Vibe Coding with Supabase, and Verpex with the difference between static and dynamic websites. All four video links are on this slide.

For the visual direction, our project notes record Kinfolk as a reference for typography and spacing, and Studio Freight for purposeful motion. We used those principles rather than copying their pages or code.

A useful lesson was understanding how the screen, backend and database work together. We also learned why validation, privacy settings and testing matter, not just the look of a page.

Our next steps are to add genuine campus reference data and eligibility decisions, activate external email delivery, plan public hosting, and add more cafés from supplied menus. The application currently runs locally.

**Point to:** Name the learning topics briefly. Use the clickable references only if the class asks.

**Keep accurate:** The README documents automated Node tests and Playwright browser tests; no new full test-suite execution is claimed by this presentation task. External mail and public hosting remain setup work.

## Slide 7 — Thank you

**Time:** 5–10 seconds

Thank you.

**Point to:** Pause briefly and finish the presentation.

**Keep accurate:** This standalone closing slide contains only ‘Thank you’ in the deck's existing colour and typography scheme.

## Short answers if the class asks

- **What is React?** A JavaScript library for reusable, interactive interface components.
- **What is JSX?** HTML-like syntax inside JavaScript that describes React interfaces.
- **What is a database?** Organised, persistent storage, usually structured as related tables in this project.
- **Is Supabase the database?** Supabase is the backend platform; its database is PostgreSQL.
- **What is an API?** The interface through which the browser requests data or actions from the backend.
- **Is the website dynamic?** Yes: saved profiles and menu data are read from PostgreSQL through Supabase.
- **Why these tools?** React reuses UI components; Vite supports development/builds; Supabase supplies Auth, APIs, Storage and Edge Functions.
- **Where is it hosted?** The retained project currently runs locally. GitHub hosts source code, not the running database or application.
- **Are the profiles genuine?** The current public local dataset is labelled development samples, not verified IUST identities.
- **Is AI built into the site?** No. The listed models were development assistance, not runtime integrations.
- **Can users chat or order food?** No. Contact links, browsing and comparison exist; messaging, food orders and payments are not implemented.

## Learning sources

- [JavaScript VARIABLES are easy! — Bro Code](https://youtu.be/nbX0MIV7-Ek)
- [Supabase Tutorial for Beginners 2026: How to Use Supabase — Mikey Vibe Coding](https://youtu.be/hVrSGKGU24g)
- [Static vs. Dynamic Website — Verpex](https://youtu.be/qSz7SDCR9e4)
- [Introduction to React Js + Installation | Complete React Course in Hindi #1 — CodeWithHarry](https://youtu.be/-mJFZp84TIY)

## Design references

- [Kinfolk](https://www.kinfolk.com/) — editorial typography and whitespace.
- [Studio Freight](https://studiofreight.com/) — purposeful motion and visual direction.
- References are recorded in `docs/implementation-report.md`; principles only, not copied designs or code.
