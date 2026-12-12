# Weekly Health Check - December 12, 2026

## Public Site

- All 120 checks passed across 52 jurisdictions. Health, readiness, the
  Wyoming directory, one Eric Barlow result, and the 2020 SF0139 bill
  page and API passed. The home page took 1.2 seconds; the sitemap was
  the slowest route at 2.95 seconds. No route took over 3 seconds.
  After deployment, all 120 checks passed again. The sitemap took
  3.1 seconds; all other checks stayed below 3 seconds.
- The frontend and API each had 2 of 2 replicas ready on the current
  rollout. All three PostgreSQL instances were ready. No current pod
  restarts, waiting database locks, blocked queries, or orphan batch pods
  were found. Services and Gateway routes had ready backends.
- All eight scheduled workers were enabled with pinned images. Older
  summary workers failed while PostgreSQL was starting; later scheduled
  jobs passed. A previous federal job stopped when the source changed
  during pagination. Neither problem is an active processing stall.
  Frontend and API logs had no errors in the bounded opening sample.
  The nightly job's combined success time is still November 12 because
  failures in individual state feeds keep the combined run from passing.

## State Feeds

All 52 scan rows were present. At opening, none was stuck and no stored
shortfall was known. Three source totals were unknown and three were zero
despite saved records. Alabama and California were outside the weekly
freshness window. A recent timestamp or a zero total is not proof of coverage.

| Feed | Result |
| --- | --- |
| Missouri | Last week's receipt confirms all 3,145 bills checked, no failures, and all original summaries preserved. Today's normal scan also checked all 3,145. |
| Kansas | The existing source is working. It checked all 1,336 bills today. All 1,313 validated summaries remain. No source switch was made. |
| Hawaii, New Mexico, West Virginia | The normal scans checked 6,132, 812, and 2,777 records, respectively. |
| Minnesota | The default index now returns no 2026 bills. The official 94th Legislature archive has exactly the 3,639 stored IDs. |
| Alabama | The official GraphQL feed still returns HTTP 403. No access workaround was used. |
| California | The daily extract is for 2027-28, not the requested 2025-26 session. The older dated archive still predates the November 30 actions. No stale data replaced the 5,065 saved records. |
| Delaware and South Carolina | The old listings still returned zero against 1,964 and 1,847 stored records. A complete archive match was not verified, so existing records were kept. |
| Wyoming | Both the regular source and the documented LSO API host returned HTTP 500 on 2026 bill inventory and recording indexes. Existing records remain available. |

## Minnesota Repair

The worker now selects the official Legislature for the requested year
and rejects an empty result instead of calling it a good scan. Fourteen
focused tests passed, and the full checkout suite passed 545 with 3
skipped. A private read-only check matched the full identity set and six
House and Senate bill details with no source hash changes.

Only the nightly worker image changed; its schedule, parallelism and all
other live settings stayed the same. No public deployment was needed.
The backed-up full recovery checked all 3,639 bills in about nine minutes.
All were unchanged, zero failed, and all original summaries were
preserved. The saved result is
`/archive/backups/feed-repair-20261212-mn/mn-result.json`.
The public Minnesota page worked, and its API reported 3,639 of 3,639
with the new scan time (6:08 AM Mountain). All 52 feed rows remained
present, none was stuck, and there was no known storage deficit. Three
failed feeds still have unknown totals, and two still report suspect zeros.

## Federal

- The official scan for Congress 119 read all pages, found 20,654 unique
  records, and showed 22 new records absent from storage. It used 83
  requests, with no rate-limit replies. The bounded catch-up saved the
  missing records, and S5928 was verified on the public API. A second
  full pagination check matched all 20,654 identities in the official
  catalog, work inventory, and stored bills, with no missing or extra IDs.
  No rate limit was hit; 19,587 requests remained.
  The normal worker cleared the last 25 updates; no source work was
  pending, failed, or missing from storage at readback.
- At opening, there were 20,462 validated summaries, up 174 from the last
  report's close, and 383 newly saved history entries, including revisions.
  All 170 holds were source gaps (159 without usable official text, 11
  reserved bill numbers). No AI attempt had been made on these holds.
- After source recovery and the next summary worker run, 20,460 summaries
  were validated and 385 history entries had been saved since last week,
  two during this check. Three items were waiting on the shared AI queue
  with a scheduled retry. Of the 191 source holds, 180 lacked usable
  official text and 11 were reserved numbers; all had zero AI attempts.
  No processing leases had expired, and no review or quality holds or
  failed retries were found.

## Wyoming

All 8,721 summaries were validated. The 2,645 usable recordings finished
reason extraction and all 101 duplicates had valid parents. There was
no stuck transcription or reason-extraction work. Fifteen recordings
remain on speech quality hold, and 17 are confirmed unavailable or
private. Three broken Senate links still return HTML instead of audio.
The official indexes for the affected dates also returned HTTP 500.
The State Library lists a public archive, but replacements for the
same dates and chamber could not be verified. No links, transcripts,
published reasons, or quality checks were changed.

The bill reason scans remain 6,584 complete, 569 partial, 25 with no source,
and 2 needing usable speech for review (2006 SF0053 and SF0089). Four
curated news reasons are still published; two topic polls lack usable
article evidence. These are source and quality gaps, not stuck workers.
