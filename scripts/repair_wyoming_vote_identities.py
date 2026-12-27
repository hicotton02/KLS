"""Reattach stored roll calls to a verified Wyoming session roster."""

from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
import sys

from app.db import connect, iso_now, refresh_legislator_vote_summaries
from app.settings import get_settings
from app.voting import _resolve_legislator, _roster_indexes
from app.wyoming_api import WyomingApiClient


def repair_plan(rows, rosters, protected_keys=()):
    indexes = _roster_indexes(rosters)
    identities = {}
    proposals = []
    totals = Counter()
    occupied = set()

    def roll_call(row, key):
        return (row["special_session_key"], row["bill_num"], row["roll_call_key"], key)

    for row in rows:
        if row["source_legislator_id"] is not None:
            occupied.add(roll_call(row, row["member_key"]))
            continue
        if row["member_key"] in protected_keys:
            totals["linked_explanation"] += 1
            continue
        label = row["vote_label"]
        lookup = (row["chamber"], label)
        if label and lookup not in identities:
            identities[lookup] = _resolve_legislator(label, row["chamber"], indexes)
        identity = identities.get(lookup)
        if not identity or not identity["source_legislator_id"]:
            totals["unmatched"] += 1
            continue
        proposals.append((roll_call(row, identity["member_key"]), row, identity))

    counts = Counter(slot for slot, _, _ in proposals)
    planned = []
    for slot, row, identity in proposals:
        if slot in occupied or counts[slot] != 1:
            totals["conflicting_roll_call"] += 1
            continue
        planned.append({
            **{k: identity[k] for k in ("member_key", "source_legislator_id", "legislator_name", "party", "district")},
            "id": row["id"], "old_key": row["member_key"], "old_updated_at": row["updated_at"],
        })
    return planned, dict(totals)


def run(year: int, apply_plan: str | None):
    client = WyomingApiClient(get_settings())
    try:
        rosters = {chamber: client.fetch_legislators(year, chamber) for chamber in ("H", "S")}
    finally:
        client.close()
    for chamber, minimum in (("H", 62), ("S", 31)):
        ids = {str(row["legID"]) for row in rosters[chamber] if row.get("legID")}
        if len(ids) < minimum:
            raise RuntimeError(f"Incomplete official {year} {chamber} roster: {len(ids)} IDs")

    with connect() as connection:
        if apply_plan:
            connection.execute("SET LOCAL lock_timeout TO '5s'")
            connection.execute("SET LOCAL statement_timeout TO '45s'")
            connection.execute("SELECT pg_advisory_xact_lock(hashtext(?))", ("legislator-vote-summary:wy",))
        status = connection.execute("SELECT is_running FROM sync_status WHERE state = 'wy'").fetchone()
        if status and status["is_running"]:
            raise RuntimeError("Wyoming source sync is active")
        protected = {
            row["member_key"] for row in connection.execute(
                "SELECT DISTINCT member_key FROM bill_vote_explanations WHERE state = 'wy' AND year = ?", (year,),
            ).fetchall()
        }
        rows = connection.execute(
            """
            SELECT id, chamber, bill_num, special_session_key, roll_call_key, member_key,
                   source_legislator_id, vote_label, updated_at
            FROM bill_roll_call_votes
            WHERE state = 'wy' AND year = ?
            ORDER BY id
            """,
            (year,),
        ).fetchall()
        planned, skipped = repair_plan(rows, rosters, protected)
        payload = json.dumps(planned, sort_keys=True)
        fingerprint = hashlib.sha256(payload.encode()).hexdigest()
        members = Counter(item["member_key"] for item in planned)
        print(json.dumps({"year": year, "rows": len(rows), "planned": len(planned), "members": len(members),
                          "scott_smith": members["wy-2093"], "skipped": skipped, "plan": fingerprint}), flush=True)
        if not apply_plan:
            return
        if apply_plan != fingerprint or not planned:
            raise RuntimeError("The plan changed or is empty; rerun the dry run")
        result = connection.execute(
            """
            UPDATE bill_roll_call_votes AS vote
            SET member_key = plan.member_key, source_legislator_id = plan.source_legislator_id,
                legislator_name = plan.legislator_name, party = plan.party, district = plan.district, updated_at = ?
            FROM jsonb_to_recordset(?::jsonb) AS plan(
                id BIGINT, member_key TEXT, source_legislator_id TEXT, legislator_name TEXT,
                party TEXT, district TEXT, old_key TEXT, old_updated_at TEXT
            )
            WHERE vote.id = plan.id AND vote.state = 'wy' AND vote.year = ?
              AND vote.member_key = plan.old_key AND vote.updated_at = plan.old_updated_at
              AND vote.source_legislator_id IS NULL
            """,
            (iso_now(), payload, year),
        )
        if result.rowcount != len(planned):
            raise RuntimeError("Vote rows changed during the repair")
        connection.commit()
    refresh_legislator_vote_summaries("wy")
    print(json.dumps({"updated": result.rowcount, "summary_cache_refreshed": True}), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--year", type=int, required=True)
    parser.add_argument("--apply-plan", help="Apply only a reviewed dry-run fingerprint after taking a backup")
    args = parser.parse_args(sys.argv[1:])
    run(args.year, args.apply_plan)
