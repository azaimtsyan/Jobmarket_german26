GERMAN JOB MARKET MONITOR — PROJECT ARCHIVE
============================================
Owner: Avetik Zaimtsyan (Munich) | Archived: see folder name for date

WHAT THIS IS
A dashboard rating ~1,019 German companies (that hire English speakers) as
GREEN / YELLOW / RED for job-safety, with live stock prices, layoff/funding
news, open-position counts, and a personal IT-job match section.

FILES
- index.html ............ THE DASHBOARD. Open in any browser. Fully self-contained.
- build.py .............. Generator script. Rebuilds index.html from the data.
                          Run: python3 build.py  (needs template.html + source CSV;
                          fetches live job counts — set FETCH_JOBS=0 to reuse the cache).
- fetch_jobs.py ........ Live job-count fetcher. Queries each employer's own ATS
                          (Greenhouse/Ashby/Lever/Recruitee/SmartRecruiters/Personio/
                          Workable/join.com) and counts open positions IN GERMANY only.
- template.html ........ HTML/JS shell that build.py injects data into.
- companies.json ....... The full rated dataset (all 1,019 companies).
- jobs_cache.json ...... Last fetched live job counts (per ATS board URL).
- source-companies.csv . Original input list.
- it_jobs_avetik.html .. Earlier standalone job-match page (superseded by index.html).

RATINGS
  GREEN  = safe: market leaders, strong financials, funded unicorns
  YELLOW = stable mid-tier, incl. automotive OEMs
  RED    = risky: crashed stocks, layoffs, insolvencies, unknown early startups

DATA AS OF ARCHIVE DATE
- Stock prices: finanzen.net close, 20-21 Jul 2026
- Open-position counts are pulled LIVE from each employer's own ATS and filtered
  to Germany only (exact numbers, never estimates). ~143 companies are covered —
  those on Greenhouse/Ashby/Lever/Recruitee/SmartRecruiters/Personio/Workable/
  join.com. Examples: Helsing 96, SumUp 88, Flixbus 83, Wolt 57, GetYourGuide 42.
- Companies on custom career sites with no public API (SAP, Airbus, Rheinmetall,
  Roche, etc.) show "—": there is no queryable endpoint to get an exact count, so
  we deliberately show nothing rather than a guess.

TO GO FULLY 24/7 (independent of the Claude app)
  Rent a small always-on server (e.g. Hetzner VPS ~EUR4/mo), install Python +
  JobSpy (scrapes Indeed/LinkedIn/Google Jobs) + an optional StepStone scraper,
  and a cron job that refreshes index.html on a schedule. Ask Claude to generate
  that script if you want it.

NOTE
Orientation only — not financial or career advice. Verify Kununu/Glassdoor and
latest news before applying or relocating.
