# parrot

Checks your school portal's calendar for pending homework and emails you a
digest — new assignments immediately, and anything due soon as a repeated
nag until it's done or past due.

Built as a fallback-first Playwright scraper: it logs into the portal and
scrapes the calendar DOM using selectors you configure yourself, since the
portal is a custom system with no known public API. If you ever find that
the portal calls an internal JSON API or offers an ICS/"subscribe to
calendar" feed, prefer that instead — it'll be far more reliable than DOM
scraping. This scaffold is deliberately structured so `src/scraper.py` is
the only file you'd need to swap out for a lighter HTTP-based fetcher later.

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

3. **Find your portal's CSS selectors**

   Since this is a custom portal, you need to tell the scraper where the
   login form fields and calendar assignment entries live in the DOM:

   ```bash
   cp config/selectors.example.yaml config/selectors.yaml
   ./scripts/find_selectors.sh https://portal.example-school.edu/login
   ```

   This opens a real browser and Playwright's recorder. Log in and click
   into the calendar as you normally would — the recorder prints the
   selectors it sees. Copy the relevant ones into `config/selectors.yaml`
   (see comments in `config/selectors.example.yaml` for what each key
   means). `config/selectors.yaml` is also gitignored so this public repo
   never carries your school's specific markup.

4. **Test it**

   ```bash
   HEADLESS=false python -m src.main
   ```

   Run with `HEADLESS=false` the first few times so you can watch it
   navigate and confirm the selectors actually match.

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
