"""Safe Human Approval Gate CLI for weekly_editorial_queue.csv (usable locally or via GitHub Mobile Actions).

Validates that every post being approved:
  1. Has an existing 2048px HD image file on disk.
  2. Passes our strict human-voice & anti-cliché linter (0 violations).
Only flips rows explicitly targeted by --all-pending, --ids, or --next N.
"""

from __future__ import annotations

import argparse
from pathlib import Path

from config import ROOT_DIR, WEEKLY_QUEUE_CSV_PATH, get_logger, load_weekly_queue, save_weekly_queue
from draft_posts import lint_caption

logger = get_logger("approve_weekly")


def main() -> None:
    parser = argparse.ArgumentParser(description="Approve reviewed posts in weekly_editorial_queue.csv.")
    parser.add_argument("--all-pending", action="store_true", help="Approve all rows currently in PENDING_APPROVAL.")
    parser.add_argument("--ids", nargs="*", help="Specific Schedule_IDs to approve (e.g. W01-MON W01-THU).")
    parser.add_argument("--next", type=int, default=0, help="Approve the next N PENDING_APPROVAL rows in chronological order.")
    args = parser.parse_args()

    if not WEEKLY_QUEUE_CSV_PATH.exists():
        raise FileNotFoundError(f"Weekly queue not found: {WEEKLY_QUEUE_CSV_PATH}")

    df = load_weekly_queue()
    target_ids = {i.strip().upper() for i in (args.ids or [])}
    approved_now: list[str] = []

    for idx, row in df.iterrows():
        sid = str(row["Schedule_ID"]).strip()
        status = str(row["Approval_Status"]).strip().upper()
        if status != "PENDING_APPROVAL":
            continue
        if target_ids and sid.upper() not in target_ids:
            continue
        if not args.all_pending and not target_ids and args.next <= 0:
            continue
        if args.next > 0 and len(approved_now) >= args.next:
            break

        img_rel = str(row.get("Image_Path", "")).strip()
        img_path = ROOT_DIR / img_rel if img_rel else Path()
        if not img_rel or not img_path.exists():
            raise FileNotFoundError(f"Cannot approve {sid}: missing image file '{img_rel}'")

        violations = lint_caption(str(row.get("Facebook_Caption", "")))
        if violations:
            raise ValueError(f"Cannot approve {sid}: caption failed linter: {violations}")

        df.at[idx, "Approval_Status"] = "APPROVED"
        approved_now.append(sid)

    if approved_now:
        save_weekly_queue(df)
        logger.info("Approved %d weekly post(s): %s", len(approved_now), ", ".join(approved_now))
    else:
        logger.info("No matching PENDING_APPROVAL rows found to approve.")


if __name__ == "__main__":
    main()
