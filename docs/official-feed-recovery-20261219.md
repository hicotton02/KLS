# Official Feed Recovery - December 19, 2026

Only official legislative sources were used. The public app and database
stayed online. No saved bill or summary was deleted.

## South Carolina

The live introductions moved to the next session. The state's final
2025-26 digest listed 1,861 measures introduced in either chamber in 2026,
including 14 bills missing from KLS. The private check matched every old
bill and checked all 14 new detail pages. The backed-up refresh kept the
1,847 original record IDs and finished with zero errors. The public API
now shows all 1,861.

## California

The daily archive has moved to 2027-28. It held 303 bills and resolutions,
all now visible. The 2025-26 archive matched all 5,065 historical bill
IDs, but it was older than 1,534 final actions saved on November 30.
The recovery left every historical row unchanged. Future scans switch
to the new session in December of even-numbered years and reject bulk
data that would roll a saved action backward. The same biennium stays
selected on January 1 of its second year.

## Delaware

The official All Legislation search exposed all 1,964 records for the
153rd General Assembly. The older alerts feed had put 15 new Assembly
bills under the old year. Comparing permanent state record IDs found
the 15 displaced older bills. It also showed that amendment notes on
296 display labels were not part of the bill number.

The backed-up recovery restored those 15 records in place, left the
other 1,949 historical rows unchanged, and loaded all 15 bills for the
154th General Assembly into its own listing. Both sets matched the
state's record IDs. Future nightly scans use the current Assembly.

## Still Blocked

- Alabama: The official ALISON API timed out from production. The
  earlier HTTP 403 did not prove the state permanently shut it down.
  No complete official alternate feed was verified. All 1,046 stored
  records were kept.
- Massachusetts: The official 194th General Court is still online,
  but its full bill search timed out from production. No complete
  inventory was verified. All 12,164 stored records were kept.

## Verification

The nightly worker was pinned by digest. Its schedule and the public
deployments did not change. Backups and receipts are under
`/archive/backups/feed-repair-20261219-closed/`.
The clean repair passed 29 focused tests and 535 full-suite tests,
with three full-suite skips.
