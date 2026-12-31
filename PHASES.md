# SermonBrief: Build Phases

One phase per session. If a phase is using too much context, finish the current function, update this file, and continue in a new session.

Status: ⬜ not started · 🟡 in progress · ✅ done

---

## Phase 1: Project setup
**Status:** ✅

What we'll do:
- Create the Python project with `uv` and add FastAPI
- Write the Dockerfile for the backend
- Write `docker-compose.yml` with two containers: backend and PostgreSQL
- Add a Docker volume so database data survives restarts
- Fill in `.env.example` (setting names only) and `.env` (real values, never committed)
- Add `.gitignore` and `.dockerignore`
- Make a simple `/health` endpoint
- Create the GitHub repo and push

**Done when:** `docker compose up` starts both containers and `/health` responds.

---

## Phase 2: YouTube
**Status:** ✅

What we'll do:
- Find today's NSPPD livestream on the channel
- Get the video's exact title, date and link
- Check whether the live has ended
- Check whether captions are available yet
- Download the captions with timestamps
- Test whether caption downloads work from a cloud server (the biggest risk)

**Done when:** given a video link, we get back the exact title and the timestamped captions.

---

## Phase 3: AI extraction
**Status:** ✅

What we'll do:
- Define the shape of the result: prayer points (with start and end timestamps), scriptures, 7 declarations, announcements (each with timestamps and the caption excerpt it came from)
- Trim the first 30 minutes of captions in Python code (skips pre-show and previous livestream replays)
- Write the prompt that tells the AI what to extract and what to ignore
- Connect to DeepSeek, behind a common interface so another provider can replace it
- Add a fallback provider (Gemini) — deferred to Phase 7 when we introduce fallbacks
- Future enhancement: slice out the short declarations section in Python and run Groq (or another AI model) specifically on that small slice

> **Study later:** Python `Protocol` vs inheritance (composition over inheritance) — used in `app/extraction/base.py` so DeepSeek and Gemini share one `extract()` interface even though their APIs work differently.

**Done when:** we pass in captions and get back the 4 categories as structured data.

---

## Phase 4: Validation and KJV check
**Status:** ✅

What we'll do:
- Download the KJV Bible and store it locally
- Check each scripture against the KJV: correct, partial, paraphrased, wrong, or not found
- Check that each excerpt the AI quoted really exists in the captions (catches made-up items)
- Mark each item as verified or flagged, never silently fix it

**Done when:** every extracted item has a verified or flagged status with a reason.

---

## Phase 5: Database
**Status:** ⬜

⚠️ **Before writing any code:** explain the database part in depth first (tables, plain SQL migration files, how `migrate.py` runs them, why old migrations are never edited, how the same files work on Supabase). The user doesn't fully understand it yet.

What we'll do:
- Design the tables: videos, runs, steps, extracted items, deliveries, errors
- Track extraction attempts (`attempt_number`, before-and-after items, and a count of made-up/flagged claims on prior attempts)
- Write plain SQL migration files (`001_create_tables.sql`, ...), no ORM
- Write `migrate.py` to run new migrations in order, so the same schema works locally and on Supabase
- Write functions to save and read runs and results

**Done when:** a full run and its results can be saved and read back.

---

## Phase 6: Telegram
**Status:** ⬜

What we'll do:
- Create the bot with BotFather and get Mum's chat ID
- Format the message: title as heading, then the 4 sections
- Send it, and handle long messages (Telegram's length limit)
- Put delivery behind a common interface so WhatsApp can be added later

**Done when:** a formatted message arrives on Telegram.

---

## Phase 7: Pipeline
**Status:** ⬜

What we'll do:
- Join Phases 2–6 into one flow
- Wait and re-check every 10 minutes until captions are ready, then stop at a cut-off time
- Save each step's result so a failed step can be retried without starting over
- Prevent duplicate runs and duplicate messages
- Retry failed calls with waiting time between attempts
- Retry extraction once if validation catches made-up claims, keeping both before and after attempts in the database (capped at 1 retry to protect budget)
- Alert you (not Mum) when something fails
- Add logging

**Done when:** one command processes a whole day from start to finish.

---

## Phase 8: API
**Status:** ⬜

What we'll do:
- Endpoints for runs, run details, extracted results, logs and delivery status
- A retry endpoint for failed runs
- Login so only you can see the data
- Allow the dashboard's address to call the API (CORS)

**Done when:** all the dashboard's data is available from the API, behind a login.

---

## Phase 9: Dashboard
**Status:** ⬜

What we'll do:
- Login page
- Overview page: today's status, recent runs
- Run detail page: title, prayer points, scriptures, declarations, announcements, flags
- Logs and failed runs, with a retry button
- Plain HTML, CSS and JS calling the API

**Done when:** you can view and retry runs from the browser.

---

## Phase 10: Deploy and schedule
**Status:** ⬜

What we'll do:
- Decide where the pipeline runs (cloud or home), based on the Phase 2 test
- Set up the Monday–Friday schedule
- Move the database to Supabase
- Deploy the API to Render and the dashboard to Vercel
- Set secrets in each platform (never in code)

**Done when:** it runs by itself every weekday morning.

---

## Phase 11: V2 audio clips
**Status:** ⬜

What we'll do:
- Download the livestream audio
- Cut one clip per prayer point using the saved timestamps (ffmpeg)
- Send the clips on Telegram with the text message

**Done when:** Mum receives audio clips of the prayer points.

---

## Phase 12: V3 WhatsApp
**Status:** ⬜

What we'll do:
- Set up the WhatsApp Cloud API
- Add WhatsApp as a second delivery channel, keeping Telegram

**Done when:** the message arrives on both Telegram and WhatsApp.

---

## Phase 13: Declarations check
**Status:** ⬜ (moved here from Phase 4)

What we'll do:
- Check there are exactly 7 declarations
- Find the declarations section in code before calling the AI (`find_declarations_section` in `app/extraction/transcript.py`):
  - Find where "declaration" and "WhatsApp" are said close together, and take about the 4 minutes before it
  - Put START/END markers around that section in the transcript, and tell the AI to take declarations only from inside it
  - Flag any declaration whose time is outside the section
  - If the WhatsApp line isn't found, send the transcript without markers and log a warning
  - Test on 4 videos: `gMZ6zPk_jKI`, `cBLMMYyEao8`, `qHr9uQnAXVg`, `0b_XH6GFXSc` (declarations started 1 min 45 s to 3 min 20 s before the line)

**Done when:** declarations only come from the declarations section, and a count other than 7 is flagged.

---

## Session notes
<!-- At the end of each session, add 1–3 lines: what was finished, what's next, any open problem. -->
- **2026-12-16 (Phase 1):** uv project, Dockerfile, docker-compose (api + postgres:17 with volume), .env/.env.example, ignore files and /health are done and tested. Pushed to https://github.com/O-M-Destiny/SermonBrief. Next: Phase 2 (YouTube).
- **2026-12-21 (Phase 2 - in progress):** Built `app/youtube/` (`models.py`, `captions.py`, `video.py` using YouTube Data API v3 + `youtube-transcript-api`), `app/core/logging.py` (`@log_call`), and `app/core/settings.py` (`pydantic-settings`). Tested all functions in Docker against `@pastorjerryeze` (`gMZ6zPk_jKI`). Tested caption downloads on GitHub Actions (`test-captions.yml`): YouTube returned `403 Forbidden` to the cloud IP. Next: explore cloud-friendly caption providers (e.g., Supadata free tier) and test `find_todays_livestream` during a live broadcast to finish Phase 2.
- **2026-12-22 (Phase 2 - done):** Tested `find_todays_livestream` during today's live (`has_ended=False`, `has_captions=False`, no crash). Switched `has_captions` to YouTube Data API v3 (`captions.list`, 0 Supadata credits) and `fetch_captions` to Supadata (`mode=native`, 1 credit/video, with language and empty-content guards), and removed `youtube-transcript-api`. Verified green on GitHub Actions cloud runner (`has_captions` 0.29s, `fetch_captions` 1.62s, 2,104 segments). Optional fix for later: a same-day normal upload with "NSPPD" in the title could be picked; add an `is_livestream` check to `VideoInfo`. Next: Phase 3 (AI extraction).
- **2026-12-28 (Phase 3 - done):** Built `app/extraction/` (`models.py`, `transcript.py`, `prompts/system.txt`, `prompt.py`, `base.py`, `llms/deepseek.py`, `run.py`). DeepSeek extraction works end to end and was tested on 4 livestreams. Kept `thinking` enabled with `reasoning_effort="low"` (turning it off used fewer tokens but hurt scripture accuracy and declaration grouping). Open notes: prayer points vary slightly between runs, a count of 7 does not prove the declarations are right, and Supadata rejects concurrent requests (429), so fetch one video at a time. Deferred Gemini fallback to Phase 7, and noted a future option to slice out the declarations block in Python and run Groq (or another model) specifically on that small slice. Next: Phase 4 (Validation and KJV check).
- **2026-12-31 (Phase 4 - done):** Built `app/validation/` (`kjv.py`, `text.py`, `scriptures.py`, `excerpts.py`, `models.py`, `validator.py`). `validate_extraction()` marks every item verified or flagged with reasons, and `run_extraction()` now also returns the captions so they aren't fetched twice (not yet run on a live video since that change). Tested on `gMZ6zPk_jKI` and `toHnMjqiqGk`: all prayer points, declarations and announcements verified, scriptures 46 of 52 (the 6 flagged look like right verses with very different wording). Decisions: show Mum the KJV text, KJV only for now, and moved the declarations count and section finder to Phase 13. Open notes: 4,306 KJV verses have a stray space before punctuation (clean before Phase 6), announcement text isn't checked, very short scripture quotes or whole-chapter references can pass, and prayer end times aren't checked (matters for Phase 11). Next: Phase 5 (Database), explain in depth before any code.
