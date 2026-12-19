# Weekly Health Check - December 19, 2026

## Public Site and Workloads

- All 120 opening checks passed across 52 jurisdictions, including the
  homepage, health and readiness, one Eric Barlow result, and the 2020
  SF0139 bill page and API. The Arizona API was a slow outlier at 5.9 seconds.
  All 120 checks passed again after deployment. Arizona was not slow on
  repeat; only the sitemap crossed 3 seconds, at 3.05.
- The frontend and API each had two desired, updated, and ready replicas.
  All three PostgreSQL instances were ready. No pod restarts, blocked
  queries, or waiting locks were found. Services and accepted Gateway
  routes had ready backends. The site uses Gateway routes, not Ingress.
- All eight schedules stayed enabled and pinned. The combined nightly
  state job still shows a last full success on November 12 because
  individual feeds continue to fail. Individual results were checked
  separately. Three warning events belonged to the early New Hampshire
  diagnostic checks. The replacement canary and recovery both passed.
- Bounded API logs had no errors. PostgreSQL logged four brief probe
  timeouts but remained ready. The frontend had intermittent analytics
  delivery errors with reported drops, plus interrupted requests.
  Analytics was still saving events; the latest ten-minute sample
  included 480. No public failures were tied to these entries. The
  final ten-minute frontend and API log check had no errors.

## State Feeds

All 52 scan rows were present, with none stuck. At close, four reported
feed failures and unknown source totals. No measured total exceeded the
stored count. Alabama and California were more than a week out of date.
A zero, unknown, or partial source response was not counted as proof of
complete coverage.

| Feed | Live result |
| --- | --- |
| Wyoming | The official sources recovered. The nightly scan covered 335 of 335 bills, and media discovery completed. The 2026 audio index returned 22 session days. |
| Minnesota, Missouri, Kansas | The nightly scans checked 3,639, 3,145, and 1,336 records, respectively, without errors. |
| Hawaii | The nightly scan checked 6,132 records without errors. |
| New Hampshire | The official 2026 inventory still reports 1,387 bills. It changed from rows to cards. The new parser matched all stored IDs and titles and found official text links for all 1,387. |
| South Carolina | The current introductions moved to 2027. The worker now flags the empty 2026 result. A backed-up check confirmed all 1,847 saved records and amendments were unchanged. |
| Delaware | The feed now returns 15 records, but 1,964 are on file. That is a partial source, not a completed archive check. |
| Massachusetts | The 194th General Court search returns HTTP 200 but no General Court selector or result rows. The 12,164 stored records were kept. |
| California | The daily archive is for the next session. The dated 2025-26 archive remains older than the stored final actions. No older data replaced the 5,065 saved records. |
| Alabama | The GraphQL source still returns HTTP 403. No access workaround was used. |

New Hampshire was repaired. The other five source gaps remain open.
No alternate unofficial feeds were added.

The two worker images were tested privately against production data and
deployed by digest. Only the nightly worker image changed; the schedule,
parallelism, and public deployments were unchanged. Ten focused tests
passed, and the full checkout suite passed 549 with three skipped.

South Carolina now reports a source failure in the public API evidence
instead of a successful zero-bill scan. Its backup and result are under
`/archive/backups/feed-repair-20261219-sc/`. New Hampshire's private
canary also checked six actual official bill texts across both chambers.
Before refresh, none of the 1,387 records had a validated summary,
stored full text, or a version link. The bounded refresh used the
verified roster after backing up the rows to
`/archive/backups/feed-repair-20261219-nh/nh-before.json`.
It completed in about three minutes with zero failures. All original
IDs, titles, and creation dates were preserved, and 1,387 official
text links were saved. The public listing reported 1,387 of 1,387, and
the HB1087 page and API were verified live. The completion receipt is
`/archive/backups/feed-repair-20261219-nh/nh-result.json`.

## Federal

- Full official pagination for Congress 119 found 20,994 distinct bill
  IDs, 26 ahead of storage at opening. The bounded recovery saved all
  missing IDs. A second full check matched all 20,994 official, inventory,
  and stored IDs. That check used 92 requests and hit no rate limits.
- The normal catch-up job then finished the remaining older updates.
  A database check confirmed zero missing bills, zero updates waiting,
  and zero failed updates.
- At opening, 20,672 summaries were validated, up 212 from last week.
  The shared worker had saved 442 history entries, including revisions.
  All 296 remaining records were held for missing official text or a
  reserved bill number, not failed AI requests.
- The 6:10 AM Mountain worker saved two summaries during this check,
  bringing the weekly history count to 444. The worker had 20,671
  validated summaries out of 20,994 bills after new records and source
  revisions. Two requests were waiting for the shared queue under their
  normal cooldown, and 321 were on source hold: 310 without enough
  official text and 11 reserved bill numbers. No expired leases or
  summary quality or review holds were found.

## Wyoming Reasons

All 8,721 summaries were validated. All 2,645 usable recordings completed
reason extraction, and all 101 duplicate links had valid parents. No
transcription or reasoning work was stuck. Fifteen recordings remain
on speech quality hold and 17 are confirmed unavailable or private.
Three broken Senate links still return HTML rather than sound. The
returned 2007 and 2013 indexes match the original dates and chambers
but offer no verified replacement for the bad links.

The bill reason scans remain 6,584 complete, 569 partial, 25 without a
source, and two requiring review (2006 SF0053 and SF0089). Four curated
news reasons are still published. Two topic polls still lack usable
article evidence. No saved transcripts, published reasons, or quality
checks were changed.

No owner action is needed now. The weekly schedule is unchanged.
