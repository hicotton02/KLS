# Weekly Health Check - December 26, 2026

## Site

All 118 valid public routes passed, including all 52 area pages and
their APIs, Wyoming's directory and single Eric Barlow result, and
the 2020 SF0139 bill and summary. An invalid area returned 404 as
expected. The sitemap took 4.0 seconds on the first check and 3.2
on repeat. The homepage took 2.4 seconds once and 1.2 on repeat.

The frontend and API stayed at two ready replicas each. All three
PostgreSQL instances were ready, with no waiting locks. The December 21
primary change caused one restart. One recent readiness probe timed
out; repeat public checks and fresh logs were clear. Services and both
Gateway routes were ready. No stalled jobs or orphan batch pods were
found. The eight scheduled workers stayed enabled and pinned.

## State Sources

All 52 scan rows were present. None was stuck. The nightly combined
job still fails because Alabama's official API returns HTTP 403.
All 1,046 Alabama bills stayed on file; the last successful scan was
December 1. The site now redirects to Alabama's new host, which
returned the same refusal on a direct request. No approved replacement
feed was verified. The next step is to ask
[Alabama Legislature web support](https://alaleg.gov/support) for a
supported feed. No email was sent.

Massachusetts is refreshing again. Its current official search listed
12,055 records, and the nightly worker checked all 12,055. KLS retained
12,200 records. California checked 304 current bills and kept its 5,065
historical bills. Delaware checked 15 current records and kept its
1,964 prior-session records. South Carolina checked all 1,861 and
Wyoming checked all 335 from the latest session. None of the known
source totals exceeded what was stored.

## Federal Coverage

Congress 119 is the only configured term. The latest completed official
page scan listed 21,059 unique bills. The database matched every ID in
that catalog, with none extra. A separate live count also returned
21,059. No bill updates were waiting or failed after the deployed worker
ran. The independent repeat of the full page scan hit its time limit
twice. The last reported page requests succeeded without throttling,
but the repeat did not establish a second complete inventory. No source
records were replaced based on that partial repeat.

## Federal Summaries

There are 20,882 validated summaries, up 211 since the prior check.
The shared worker saved 399 summaries or revisions, and a newly saved
one was verified on the live API. There were no waiting AI requests,
expired leases, active AI failures, or review holds. Another 166 bills
lack enough official text and 11 numbers are reserved. Those are
source gaps, not AI errors.

The worker was repeatedly rechecking unchanged missing text every six
hours. It now stops optional rechecks after 24 source checks. New
official versions still take the normal update path. The production
canary found 132 holds already past the cap and 34 eligible for later
checks. No attempt counts or saved summaries were changed. The worker
image was deployed by digest with its schedule unchanged, and the next
normal production job completed without errors. The clean focused
suite passed 23 tests with one skipped; the full suite passed 536 with
three skipped.

## Wyoming Reasons

All 8,721 bill summaries are ready. All 2,645 usable recordings were
processed, and all 101 duplicates had a valid parent. No transcription
or reasoning work was stuck. Fifteen recordings remain on quality hold,
17 are confirmed unavailable or private, and three old Senate links
return a web page rather than audio. The official indexes still list
the bad links for the matching dates and chamber. No replacement was
verified and no held item was blindly retried.

Bill reasoning scans remain 6,584 complete, 569 partial, 25 without a
usable source, and two awaiting review: 2006 SF0053 and SF0089.
