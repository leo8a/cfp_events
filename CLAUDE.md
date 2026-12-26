# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

A small scraper (self-described as "very simple and fragile") that builds a subscribable iCalendar of conference CFP deadlines. `assets/cfp_calendar.ics` is the published artifact; users subscribe to its raw GitHub URL, so the path and filename must not change.

## Commands

```bash
pip install -r requirements.txt
python main.py                      # scrape + write assets/cfp_calendar.ics, prints parsed events
.github/icalendar_clean.sh          # post-process the .ics (CI always runs this after main.py)
```

There are no tests, linters, or build steps.

## Pipeline

The nightly GitHub Action (`.github/workflows/nightly.yml`, runs on push to `main` and daily at 00:01 UTC):

1. `main.py` fetches the Linux Foundation calendar page (`LF_UPCOMING_EVENTS`) and parses `<article class="cell medium-6 large-4 callout large-margin-bottom">` cards with BeautifulSoup. Each card's text is split on tabs. The scraper reads name, date, and location by index, and takes the CFP status from the last field. Cards whose status is `Closed`, `No Call for Proposals`, or `Details Coming Soon` are skipped. If the request fails or no events are scraped, the script exits non-zero before writing anything, so CI never publishes an empty calendar.
2. The CFP deadline comes from the last three whitespace-separated tokens of the CFP status string, parsed with `dateutil`. Each event becomes an all-day-ish VEVENT (00:00–23:59:59, Europe/Madrid) on the deadline date. Its UID is `<url-path-slug>-<event year>@cfp_events`. The event year is used, not the deadline, because LF reuses the same URL for every year's edition. If the event date is `TBA`, the deadline year is used instead.
3. Every `extras/*.ics` file is parsed as a full `VCALENDAR` and added as a **nested sub-component** of the main calendar. Manually curated, non-LF events go in `extras/` as standalone `VCALENDAR` files using the same `VERSION`/`PRODID:<CFP Calendar>` headers. Each VEVENT in an extras file needs a hand-written, unique `UID:` line.
4. `.github/icalendar_clean.sh` flattens those nested calendars with `sed`. It keeps only the first `BEGIN:VCALENDAR`, `VERSION:2.0`, and `PRODID:<CFP Calendar>` lines and the last `END:VCALENDAR`, and deletes all the others. If you change the `PRODID`/`VERSION` values in `main.py` or in extras files, update this script too.
5. `.github/icalendar_uid_check.py` fails the build if any VEVENT has a missing or duplicate UID.
6. `.github/icalendar_check.sh` diffs the asset. When it changed, CI commits it as `🤖 Nightly CFP Calendar Build`. That's why most git history is bot commits.

## Gotchas

- Scraping depends on the LF page's exact CSS classes and text layout. If the site changes, all events may vanish, which fails the build, or some fields may come out garbled, which nothing catches.
- Running `main.py` locally overwrites `assets/cfp_calendar.ics` with an un-flattened file. Run the clean script, or don't commit the result.
