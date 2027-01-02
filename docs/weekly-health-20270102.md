# Weekly Health Check - January 2, 2027

## Site and servers

All 119 valid public requests passed before and after the rollout. This
included the homepage, health and readiness, all 52 area pages and area
APIs, the Wyoming directory and Eric Barlow result, Scott Smith's 2026
profile, and the 2020 SF0139 page and API with its summary. An invalid area
returned the expected 404.

The sitemap had opened one database connection per area. It now reads
all refresh dates in one query. The private canary returned the same 53
entries, with identical XML, in 0.43-0.48 seconds versus 2.93-3.05 seconds.
Two repeat public requests took 0.25-0.26 seconds after release. The
homepage took up to 2.6 seconds and the Scott Smith profile varied from
1.4 to 4.8 seconds. Neither route failed.

The site and API each had two ready replicas. Both public Gateway routes
and all service endpoints were ready. The PostgreSQL primary accepted
connections, with two streaming replicas and no waiting locks. No
application pods were restarting. Three earlier worker failures had been
followed by successful scheduled runs. Their failed pods were no longer
available for logs. No stuck jobs or orphan batch pods were found.
The eight scheduled jobs are pinned by digest; no schedule changed.

Four focused sitemap tests and 572 backend tests passed; three tests
were skipped. The API changed by image digest, with at least two ready
replicas during the rollout. The existing live sync evidence fields were
kept.

## Coverage

All 52 scan rows are present. None was stuck, and no known source count
exceeded what was stored. Alabama was the only failed and stale scan.
Its official feed returned HTTP 403. KLS kept its 1,046 bills, last
fetched successfully on December 1. The official site still offers a
public search, but no supported full replacement feed was verified.
This also keeps the combined nightly job from reporting a full success.
[Alabama Legislature support](https://alaleg.gov/support) is the next
step; no email was sent.

Wyoming's nightly scan had been checking only 2026. This run matched
all 335 bills from that session and imported all 118 official 2027 bills
in a source-only job. Every official bill ID matched the database, with
no extras or per-bill failures. The nightly scan now includes both
sessions. The public site and API returned 2027 HB0002.

The independent 119th Congress check paged through all eight official
bill types. All 90 requests returned 200, without throttling. The
official total stayed at 21,089, and all IDs matched the database.
There were zero pending versions, failed bill checks, or stale federal
worker leases. The 120th Congress was added without removing the 119th.
The official API and the next normal worker both confirmed zero 120th
Congress records at check time.

## Summaries

Federal has 20,983 summaries ready for the public. There are 20,988
marked validated, up from the 20,882 reported last week. Five still have
a saved validation but no current usable official text. The shared worker
saved 189 new summaries or revisions since the prior check, including
HR11624, which was verified on the public API. No federal AI work was
waiting, stuck, failed, or held for review. The 106 source holds include
11 reserved numbers. No source hold had usable official text.

The 8,721 Wyoming summaries through 2026 are still ready. The 2027 import
added 118 new summary tasks. All 118 were submitted to the shared
background queue. A bounded readback of 12 returned waiting, with zero
new Wyoming summaries or history rows saved by the end of the check.
No attempts were reset. There were no expired leases or Wyoming summary
errors. The shared inference queue was working through its load: its
reported depth dropped from 98 to 84 during the checks.

## Wyoming vote reasons and media

All 2,645 usable recordings are processed. All 101 duplicate records
still point to a valid parent. There are 15 quality holds and 17 videos
reported private or unavailable, not active processing failures. The
official archives still list the three broken Senate links (IDs 1979,
2512 and 2515) for the matching dates. The base and www hosts and the
plausible corrected 2013 path returned HTML, not audio. No unsafe link
swap or retry was made.

The 2027 media discovery job found no files for its first published
session date. Earlier bill reason scans remain 6,584 complete, 569
partial, 25 without a usable source, and two awaiting review (2006 SF0053
and SF0089). The 1,632 unresolved 2026 vote labels remain unchanged,
including Senate roll calls stored under House labels. Published reasons
and prior recordings were preserved.

Reviewed news sources still had four curated reasons, three articles
waiting for review, and two source holds. No new source was found by the
last scheduled news check.
