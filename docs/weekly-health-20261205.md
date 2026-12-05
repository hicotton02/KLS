# Weekly Health Check - December 5, 2026

## Public Site

- All 120 opening checks passed across 52 areas. That includes health and
  readiness, one Eric Barlow result, and the SF0139 bill page and API. Its
  plain-English summary is still present. The home page took 1.5 seconds and
  the sitemap took 2.7 seconds; nothing exceeded 3 seconds in this pass.
  After promotion, all 120 checks passed again with no routes over 3 seconds.
- The frontend and API each had two ready replicas and zero restarts. All
  three PostgreSQL instances were ready, today's backup passed, and no
  database queries or locks were waiting. The Gateway routes and Service
  backends were healthy. No orphan batch pods were found.
- No API errors were found in bounded logs. Two earlier analytics deliveries
  queued retries with no dropped events. A single PostgreSQL peer probe
  timed out yesterday; all current checks passed.
- All eight scheduled workers were enabled and used digest pins. No
  schedule, frontend, API, or Sites privacy settings changed.

## Sources

All 52 scan rows exist. At opening, none was stuck or older than a week and
there were no known storage deficits. Four failed feeds had unknown totals.
Two more reported zero even though bills were on file; their fresh
timestamps are not proof of coverage.

| Feed | Result |
| --- | --- |
| Hawaii | The approved mirror recovered. The nightly job checked all 6,132, and HB1 now opens on the official mirror and KLS. No API credentials are needed for the current feed. |
| New Mexico and West Virginia | Both recovered and passed the nightly scan. |
| Missouri | The nightly House lookup used the new session by default. Now it asks for the exact year and regular session. The private check matched all 3,145 identities and tested four details. |
| California | The newest daily file has no bill table. The dated archive still predates the November 30 actions. The 5,065 saved bills were kept. |
| Kansas | The website feed returns 403. The official API matches all 1,336 stored identities, but changing sources would mark 22 validated summaries stale even though the document links match. The switch was held. |
| Alabama | The official GraphQL source still returns 403. No shutdown date or complete alternative was verified. |
| Delaware | The old feed returned zero for the 153rd Assembly. The official site moved to the 154th. No full archive list was verified. All 1,964 existing records were kept. |
| South Carolina | The introduction pages moved to 2027. The archived search returned results, but a full match for the 1,847 stored records was not verified. |

Missouri's December 2 backed-up full scan finished with no failures or lost
summaries. It had not been released to the nightly job. Today's isolated
worker changes only the Missouri adapter on top of the last live digest.
Seven focused tests passed; the full checkout suite passed 544 with three
skipped. The private canary also checked the prior recovery receipt.

The live CronJob image changed to the digest in the manifest. A guarded
readback confirmed that the rest of its spec did not change. The public
Missouri listing, HB1607 page and both APIs passed after promotion.
Follow-up Job `kls-mo-scope1-20261205-recovery` is scanning the full
scope with a 2-hour limit. Its backup is
`/archive/backups/feed-repair-20261205-mo/mo-before.json`. At the last
readback, 400 of 3,145 were checked, all unchanged, with zero failures.
Carry its
completion receipt into the next check; starting it did not clear the gap.

## Federal and Wyoming

- Congress.gov listed 20,377 distinct bills in Congress 119, up 15 from
  storage at opening. The full list took 82 requests with no rate limits.
  The bounded worker saved all 15. It also caught up 25 changed records
  with no failures. Eight more updates were left for the normal worker.
  A second full check matched all 20,377 identities across the official
  catalog, work inventory, and stored bills, with no extra or missing IDs.
  It took 82 requests, with no rate limits and 19,591 requests left.
  The next scheduled worker cleared all eight updates: no pending, failed,
  or cooling-down source items remained. New bill HR11235 was verified on
  the public API.
- At opening, federal had 20,290 validated summaries, up 130 since last
  week, and 269 newly saved history entries. Of 72 holds, 61 lacked official
  text and 11 were reserved numbers. After the source refresh, 20,288 were
  validated, 15 were waiting for the shared AI queue, and 74 were held
  (63 missing text and 11 reserved numbers). New HR11237 and HR11240 lack
  official text. HR1493 and HR2001 are waiting on refreshed summaries;
  both kept two prior versions. No quality or review holds, retries, or
  expired leases were found. Wyoming had all 8,721 summaries validated,
  unchanged.
- Wyoming has no stuck recording or vote-reasoning work. All 2,645 available
  recordings finished extraction. All 101 duplicate links point to a valid
  parent. Fifteen speech quality holds and 17 confirmed unavailable or private
  sources remain. Three old Senate audio links returned HTML again, including
  the plausible corrected 2013 link. Same-date, same-chamber indexes did not
  verify replacements, so nothing was swapped or requeued. The two bill scans
  needing review are 2006 SF0053 and SF0089; 569 remain partial and 25 lack sources.
  The four curated news reasons remain published. Two topic polls lack a
  usable article body or date and stay on source hold.
