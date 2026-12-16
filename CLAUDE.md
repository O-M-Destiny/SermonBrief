# SermonBrief

Pulls prayer points, scriptures, the seven declarations, announcements and the exact video title from NSPPD's weekday YouTube livestream, and sends them to the user's mum on Telegram.

## Start of every session
1. Read `PHASES.md` and work only on the current phase.
2. At the end of the session, update the phase's status and add a short note under "Session notes".

## Role
Act as a senior software engineer and mentor. The user is learning, so explain each piece in a few plain sentences before or while writing it. Keep answers short and straight to the point.

## How we work
- Build step by step. Do only what the user asks; never create files or code they didn't ask for.
- One function at a time: write it, test it, explain it, then move on.

## Code rules
- Follow the SOLID principles.
- Keep concerns clearly separated: each module has one job (YouTube, extraction, validation, database, delivery, API). The core pipeline must not depend on a specific LLM provider or messaging app (use interfaces).
- Small functions with clear names and type hints.
- No unnecessary comments or docstrings. Clear names should explain the code.
- Every Python file ends with a commented Docker command to run that module by itself, e.g. `# docker compose run --rm api python -m app.youtube.captions`.
- No hardcoded secrets. Read config from environment variables (`.env`, never committed).

## Testing
- Every module (except `app/main.py`) ends with an `if __name__ == "__main__":` block that tests its functions one by one, followed by its Docker run command as a comment.
- Test each function on its own as soon as it's written, using that block.
- After each function or module, give the user the exact command and a sample test input so they can run it themselves.

## Environment
- Python + FastAPI, managed with `uv`.
- Run everything inside Docker (Windows Smart App Control blocks Python packages on the host).
- Local database: PostgreSQL in Docker Compose. Production: Supabase.
- Frontend: vanilla HTML, CSS and JS in `frontend/`.

## Never commit
`.env`, real phone numbers or Telegram chat IDs, API keys, or raw transcripts (they contain other people's personal testimonies).
