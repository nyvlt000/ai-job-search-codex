# /job-search - Search Job Portals for New Postings (alias of /scrape)

`/job-search` is an alias for `/scrape`. The arguments are provided as `$ARGUMENTS` (optional: a focus area such as `contact center`, or `broad` to run every query category).

Read `.claude/skills/job-scraper/SKILL.md` and follow it exactly, passing `$ARGUMENTS` through as the scrape arguments. That skill is the single source of truth: it loads state, discovers every portal CLI under `.agents/skills/*-search/SKILL.md`, runs the searches, deduplicates against `job_scraper/seen_jobs.json` and `job_search_tracker.csv`, and reports new matches.

To search one portal only, use its own skill instead (for example `/linkedin-search`, `/jobs-ch-search`, `/jobscout24-search`, `/freehire-search`).
