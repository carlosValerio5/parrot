# parrot

Checks your school portal's calendar for pending homework and emails you a
digest — new assignments immediately, and anything due soon as a repeated
nag until it's done or past due.

Two ways to fetch the calendar are supported, chosen with `FETCH_METHOD` in
`.env`:

- **`api`** (`src/api_client.py`) — a plain HTTP client hitting the
  portal's internal calendar endpoint (or an ICS feed) directly. Lighter,
  faster, and far more stable than DOM scraping. This is a template until
  you fill in the real endpoint — use `scripts/find_api.py` to find it.
- **`playwright`** (`src/scraper.py`, the default) — logs in and scrapes
  the rendered calendar DOM using CSS selectors you configure. Works
  regardless of whether the portal has an API, but is slower and more
  brittle to redesigns.

**Check for an API first** — it's worth a few minutes before relying on
the DOM scraper long-term.

## Setup

1. **Install dependencies**

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   playwright install chromium
   ```

2. **Configure credentials**

   ```bash
   cp .env.example .env
   ```

   Fill in your portal login URL, calendar URL, username/password, and SMTP
   details for sending the email digest (for Gmail, use an
   [App Password](https://myaccount.google.com/apppasswords), not your real
   password). `.env` is gitignored — never commit it.

3. **Fill in just the login selectors**

   ```bash
   cp config/selectors.example.yaml config/selectors.yaml
   ./scripts/find_selectors.sh https://portal.example-school.edu/login
   ```

   This opens a real browser and Playwright's recorder. Log in as you
   normally would — the recorder prints the selectors it sees. Copy the
   `username_field`/`password_field`/`submit_button` ones into the
   `login:` section of `config/selectors.yaml`. You need these regardless
   of which fetch method you end up using, so do this part either way.
   `config/selectors.yaml` is gitignored so this public repo never carries
   your school's specific markup.

4. **Check whether there's an API before scraping the DOM**

   ```bash
   HEADLESS=false python -m scripts.find_api
   ```

   This logs in, loads the calendar, and reports:
   - any `.ics`/`webcal://` calendar feed link on the page (best case — a
     single authenticated `GET` replaces the scraper entirely), and
   - any JSON XHR/fetch responses seen while the calendar loads, written
     in full to `api_discovery.json` (gitignored) for you to inspect.

   If you find a usable JSON endpoint or ICS feed, implement
   `src/api_client.py` against it and set `FETCH_METHOD=api` in `.env` —
   skip straight to step 6. Otherwise, fall back to the DOM scraper below.

5. **Fill in the rest of the DOM selectors (fallback path)**

   Re-run `./scripts/find_selectors.sh` and click through into the
   calendar this time, then fill in the `calendar:` section of
   `config/selectors.yaml` (see comments in
   `config/selectors.example.yaml` for what each key means).

6. **Test it**

   ```bash
   HEADLESS=false python -m src.main
   ```

   Run with `HEADLESS=false` the first few times so you can watch it
   navigate and confirm the selectors (or API call) actually work.

## Scheduling

This runs as a plain script on your own machine — no GitHub Actions, no
cloud credentials involved. Run it daily with cron:

```bash
crontab -e
# Add (adjust paths), e.g. every morning at 7am:
0 7 * * * cd /path/to/parrot && .venv/bin/python -m src.main >> run.log 2>&1
```

Or a systemd user timer if you prefer.

## How reminders work

- **New assignment** appears on the calendar → notified immediately.
- **Pending assignment due within `REMINDER_DAYS_AHEAD` days** (default 3)
  → notified once per day until it's due or falls off the calendar.
- State (what's been seen/notified) is tracked in `state.json`, gitignored.

## Security notes

This repo is public. `.env`, `config/selectors.yaml`, and `state.json` are
all gitignored — double check `git status` before committing if you ever
touch those files, since they're the only places credentials or
school-specific details would end up.
