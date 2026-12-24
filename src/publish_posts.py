"""Official Facebook API / Composio MCP publisher with strict human approval & anti-bot controls.

Platform: Facebook ONLY (https://www.facebook.com/acu.pharmaceutx.hub.2026/)
Supports BOTH:
  - Unified 6-Pathway Master Weekly Schedule: weekly_editorial_queue.csv (default when present)
  - Research Paper Catalog Fallback:          acu_pharmaceutics_queue.csv

NON-NEGOTIABLE SAFETY GATES:
  1. Official Meta Graph API / verified Composio MCP ONLY (never browser automation).
  2. HUMAN APPROVAL GATE: Only publishes rows where Approval_Status == 'APPROVED'.
  3. Cairo-time schedule enforcement (Africa/Cairo, Mon & Thu) + randomized 7-38 min jitter.
  4. Hard caps: max 1 Facebook post per run, max 2 automated posts per rolling 7-day week
     (persisted across stateless GitHub Actions runs in data/publish_history.json).
  5. Writes FB_Post_ID & Permalink_URL back to weekly_editorial_queue.csv, mirrors Pathway 02
     paper IDs back into acu_pharmaceutics_queue.csv + acu_pharmaceutics_queue.xlsx, and appends
     secret-free audit records to data/publish_history.json & output/publish_audit.jsonl.
"""

from __future__ import annotations

import argparse
import json
import os
import random
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

import requests

from composio_client import ComposioClient
from config import (
    ALLOWED_PUBLISH_WEEKDAYS,
    FACEBOOK_PAGE_URL,
    IMAGES_DIR,
    JITTER_MAX_MINUTES,
    JITTER_MIN_MINUTES,
    MAX_POSTS_PER_PLATFORM_PER_RUN,
    MAX_POSTS_PER_WEEK,
    PUBLISH_AUDIT_LOG_PATH,
    PUBLISH_HISTORY_PATH,
    ROOT_DIR,
    WEEKLY_QUEUE_CSV_PATH,
    cairo_now,
    ensure_dirs,
    get_logger,
    load_queue,
    load_weekly_queue,
    parse_planned_date,
    save_queue,
    save_weekly_queue,
)

logger = get_logger("publish_posts")

REQUEST_TIMEOUT = 45


def load_publish_history() -> list[dict[str, Any]]:
    if not PUBLISH_HISTORY_PATH.exists():
        return []
    try:
        data = json.loads(PUBLISH_HISTORY_PATH.read_text(encoding="utf-8"))
        return data if isinstance(data, list) else []
    except Exception:
        return []


def save_publish_history(history: list[dict[str, Any]]) -> None:
    ensure_dirs()
    PUBLISH_HISTORY_PATH.write_text(json.dumps(history, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


MIN_HOURS_BETWEEN_POSTS = 36
GRACE_NEXT_DAY_MAP = {"Mon": "Tue", "Tue": "Wed", "Wed": "Thu", "Thu": "Fri", "Fri": "Sat", "Sat": "Sun", "Sun": "Mon"}
GRACE_CUTOFF_HOUR_CAIRO = 8  # Allows delayed Mon/Thu crons to still publish up to 08:00 AM next morning Cairo time


def count_published_this_cairo_week(now_cairo: datetime) -> int:
    """Count automated posts published in the current Africa/Cairo ISO calendar week (Mon-Sun).

    Avoids the rolling 168-hour lockout trap when a Monday post publishes late in the evening.
    """
    target_iso = now_cairo.isocalendar()[:2]  # (iso_year, iso_week)
    tz = now_cairo.tzinfo
    week_posts: set[str] = set()
    for rec in load_publish_history():
        try:
            if rec.get("dry_run") or rec.get("status") != "PUBLISHED":
                continue
            ts = datetime.fromisoformat(rec["timestamp_utc"]).astimezone(tz)
            if ts.isocalendar()[:2] == target_iso and rec.get("post_id"):
                week_posts.add(str(rec["post_id"]))
        except Exception:
            continue
    return len(week_posts)


def hours_since_last_publish(now_utc: datetime | None = None) -> float | None:
    """Return hours elapsed since the most recent published automated post (or None)."""
    now = now_utc or datetime.now(timezone.utc)
    latest: datetime | None = None
    for rec in load_publish_history():
        try:
            if rec.get("dry_run") or rec.get("status") != "PUBLISHED":
                continue
            ts = datetime.fromisoformat(rec["timestamp_utc"])
            if latest is None or ts > latest:
                latest = ts
        except Exception:
            continue
    if latest is None:
        return None
    return (now - latest).total_seconds() / 3600.0


def is_within_publish_window(now_cairo: datetime) -> tuple[bool, str]:
    """Allow Mon/Thu (any Cairo time) plus early-morning next-day grace window (00:00-07:59 Cairo)
    so GitHub Actions cron delays crossing midnight never silently drop a scheduled post."""
    day = now_cairo.strftime("%a")
    if day in ALLOWED_PUBLISH_WEEKDAYS:
        return True, f"scheduled day ({day})"
    grace_days = {GRACE_NEXT_DAY_MAP[d] for d in ALLOWED_PUBLISH_WEEKDAYS if d in GRACE_NEXT_DAY_MAP}
    if day in grace_days and now_cairo.hour < GRACE_CUTOFF_HOUR_CAIRO:
        return True, f"midnight cron-delay grace window ({day} {now_cairo.strftime('%H:%M')} Cairo)"
    return False, f"outside scheduled days ({','.join(ALLOWED_PUBLISH_WEEKDAYS)})"


def append_audit(record: dict[str, Any]) -> None:
    ensure_dirs()
    with PUBLISH_AUDIT_LOG_PATH.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(record, ensure_ascii=False) + "\n")
    if not record.get("dry_run") and record.get("status") == "PUBLISHED":
        history = load_publish_history()
        history.append(record)
        save_publish_history(history)


def resolve_facebook_image(row: dict[str, Any], post_id: str) -> Path | None:
    raw = str(row.get("Image_Path", "")).strip()
    if raw:
        p = Path(raw)
        if not p.is_absolute():
            p = ROOT_DIR / p
        if p.exists():
            return p
    for candidate in (
        IMAGES_DIR / f"{post_id}_facebook_hd.jpg",
        IMAGES_DIR / f"{post_id}_facebook.png",
    ):
        if candidate.exists():
            return candidate
    return None


def _composio_configured() -> bool:
    return ComposioClient().is_configured


def _fetch_permalink(fb_post_id: str) -> str:
    if not fb_post_id or fb_post_id.startswith("DRYRUN_"):
        return ""
    try:
        client = ComposioClient()
        if client.is_configured:
            pid = client.resolve_page_id()
            tok = client._get_ephemeral_page_token(pid)
            if tok:
                ver = os.getenv("META_GRAPH_API_VERSION", "v21.0").strip()
                r = requests.get(
                    f"https://graph.facebook.com/{ver}/{fb_post_id}",
                    params={"fields": "permalink_url", "access_token": tok},
                    timeout=20,
                )
                if r.ok:
                    return str(r.json().get("permalink_url") or "")
    except Exception:
        pass
    return ""


def publish_facebook_via_composio_mcp(caption: str, image_path: Path | None, post_id: str, link_url: str = "") -> str:
    client = ComposioClient()
    return client.publish_photo_post(caption=caption, image_path=image_path, link_url=link_url)


def publish_facebook_direct(caption: str, image_path: Path | None) -> str:
    page_id = os.getenv("META_PAGE_ID", "").strip()
    token = os.getenv("META_PAGE_ACCESS_TOKEN", "").strip()
    version = os.getenv("META_GRAPH_API_VERSION", "v21.0").strip()
    if not page_id or not token:
        raise RuntimeError(
            "Facebook publishing requires COMPOSIO_MCP_URL+COMPOSIO_API_KEY or META_PAGE_ID+META_PAGE_ACCESS_TOKEN in environment."
        )

    if image_path and image_path.exists():
        mime = "image/jpeg" if image_path.suffix.lower() in (".jpg", ".jpeg") else "image/png"
        url = f"https://graph.facebook.com/{version}/{page_id}/photos"
        with image_path.open("rb") as img_fh:
            resp = requests.post(
                url,
                data={"caption": caption, "published": "true", "access_token": token},
                files={"source": (image_path.name, img_fh, mime)},
                timeout=REQUEST_TIMEOUT,
            )
    else:
        url = f"https://graph.facebook.com/{version}/{page_id}/feed"
        resp = requests.post(
            url,
            data={"message": caption, "access_token": token},
            timeout=REQUEST_TIMEOUT,
        )

    resp.raise_for_status()
    body = resp.json()
    return str(body.get("post_id") or body.get("id") or "")


def publish_to_facebook(caption: str, image_path: Path | None, post_id: str, dry_run: bool) -> tuple[str, str]:
    backend = "composio_mcp" if _composio_configured() else "meta_graph_api"
    if dry_run:
        fake_id = f"DRYRUN_FB_{post_id}"
        logger.info(
            "[DRY-RUN] Would publish %s to Facebook (%s) via %s | caption=%d chars | image=%s -> mock_id=%s",
            post_id,
            FACEBOOK_PAGE_URL,
            backend,
            len(caption),
            image_path.name if image_path else "none",
            fake_id,
        )
        return fake_id, backend

    if _composio_configured():
        try:
            return publish_facebook_via_composio_mcp(caption, image_path, post_id), "composio_mcp"
        except Exception as exc:
            logger.warning("Composio MCP failed (%s); falling back to direct Meta Graph API.", exc)

    return publish_facebook_direct(caption, image_path), "meta_graph_api"


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Publish APPROVED 6-pathway posts to ACU PharmaceutX Hub Facebook Page via official API/MCP."
    )
    parser.add_argument("--dry-run", action="store_true", help="Simulate publishing without API calls or sleep.")
    parser.add_argument("--post-id", help="Optionally restrict to a single specific Schedule_ID / Post_ID.")
    parser.add_argument(
        "--queue",
        choices=["weekly", "papers"],
        default="weekly" if WEEKLY_QUEUE_CSV_PATH.exists() else "papers",
        help="Queue source: 'weekly' (6-pathway master calendar) or 'papers' (legacy paper CSV).",
    )
    parser.add_argument(
        "--ignore-schedule-window",
        action="store_true",
        help="Allow manual run outside Mon/Thu window (NEVER bypasses APPROVED gate or weekly cap).",
    )
    parser.add_argument("--no-jitter", action="store_true", help="Skip live jitter sleep (manual testing only).")
    args = parser.parse_args()

    ensure_dirs()
    now_cairo = cairo_now()
    weekday_short = now_cairo.strftime("%a")
    logger.info(
        "Facebook Publisher started | Queue=%s | Page=%s | Cairo=%s (%s) | dry_run=%s | days=%s",
        args.queue,
        FACEBOOK_PAGE_URL,
        now_cairo.strftime("%Y-%m-%d %H:%M %Z"),
        weekday_short,
        args.dry_run,
        ",".join(ALLOWED_PUBLISH_WEEKDAYS),
    )

    if args.dry_run and _composio_configured():
        try:
            pages = ComposioClient().list_managed_pages(include_token=False)
            logger.info("[DRY-RUN] Verified Composio OAuth connection (%d managed page(s): %s)", len(pages), [p.get("name") for p in pages])
        except Exception as exc:
            logger.warning("[DRY-RUN] Composio OAuth health check warning: %s", exc)

    weekly_count = count_published_this_cairo_week(now_cairo)
    iso_yr, iso_wk = now_cairo.isocalendar()[:2]
    logger.info("ISO Week %d-W%02d (Cairo Mon-Sun) published count: %d / %d max", iso_yr, iso_wk, weekly_count, MAX_POSTS_PER_WEEK)
    if weekly_count >= MAX_POSTS_PER_WEEK:
        logger.info("Weekly cap (%d posts/week) reached for %d-W%02d. Stopping safely.", MAX_POSTS_PER_WEEK, iso_yr, iso_wk)
        return

    elapsed_h = hours_since_last_publish()
    if elapsed_h is not None and elapsed_h < MIN_HOURS_BETWEEN_POSTS and not args.ignore_schedule_window:
        if args.dry_run:
            logger.info("[DRY-RUN] Last automated post was %.1f h ago (< %dh anti-double-post guard). Live run would skip cleanly.", elapsed_h, MIN_HOURS_BETWEEN_POSTS)
        else:
            logger.info("Last automated post was %.1f h ago (< %dh spacing guard — backup cron dedup). Exiting cleanly.", elapsed_h, MIN_HOURS_BETWEEN_POSTS)
            return

    in_window, window_reason = is_within_publish_window(now_cairo)
    if not in_window and not args.ignore_schedule_window:
        if args.dry_run:
            logger.info(
                "[DRY-RUN] Today (%s) is %s. Continuing dry-run inspection.",
                weekday_short,
                window_reason,
            )
        else:
            logger.info("Today (%s) is %s. Exiting cleanly.", weekday_short, window_reason)
            return
    elif in_window:
        logger.info("Publish window verified: %s.", window_reason)

    using_weekly = args.queue == "weekly" and WEEKLY_QUEUE_CSV_PATH.exists()
    df = load_weekly_queue() if using_weekly else load_queue()
    id_col = "Schedule_ID" if using_weekly else "Post_ID"

    candidates: list[int] = []
    for idx, row in df.iterrows():
        post_id = str(row[id_col]).strip()
        status = str(row.get("Approval_Status", "")).strip().upper()
        if args.post_id and post_id.upper() != args.post_id.strip().upper():
            continue
        if status != "APPROVED":
            continue
        if str(row.get("FB_Post_ID", "")).strip():
            continue

        planned = parse_planned_date(row.get("Planned_Publish_Date", ""))
        if planned and planned.date() > now_cairo.date() and not args.ignore_schedule_window:
            logger.info(
                "Skipping %s (%s — APPROVED, but Planned_Publish_Date %s is in the future).",
                post_id,
                row.get("Pathway_Code", "P02"),
                planned.strftime("%Y-%m-%d"),
            )
            continue

        candidates.append(idx)

    if not candidates:
        statuses = df["Approval_Status"].str.strip().str.upper()
        pending_review = int((statuses == "PENDING_APPROVAL").sum())
        approved_future = int((statuses == "APPROVED").sum())
        logger.info(
            "Human Approval Gate verified: 0 APPROVED Facebook posts due right now "
            "(%d PENDING_APPROVAL, %d APPROVED for future dates). Nothing published.",
            pending_review,
            approved_future,
        )
        if args.dry_run:
            jitter_min = round(random.uniform(JITTER_MIN_MINUTES, JITTER_MAX_MINUTES), 1)
            logger.info(
                "[DRY-RUN] Anti-bot jitter check OK (would delay %.1f min within %d-%d min window once APPROVED & due).",
                jitter_min,
                JITTER_MIN_MINUTES,
                JITTER_MAX_MINUTES,
            )
        return

    selected_idx = candidates[0]
    if len(candidates) > MAX_POSTS_PER_PLATFORM_PER_RUN:
        logger.info("Found %d APPROVED due posts; enforcing hard cap of %d post per run.", len(candidates), MAX_POSTS_PER_PLATFORM_PER_RUN)

    row = df.loc[selected_idx].to_dict()
    post_id = str(row[id_col]).strip()
    pathway = str(row.get("Pathway_Code", "P02")).strip()
    topic = str(row.get("Topic") or row.get("Title") or "").strip()
    caption = str(row.get("Facebook_Caption", "")).strip()
    if not caption:
        logger.warning("Cannot publish %s: Facebook_Caption is empty.", post_id)
        return

    jitter_seconds = random.uniform(JITTER_MIN_MINUTES * 60, JITTER_MAX_MINUTES * 60)
    jitter_minutes = jitter_seconds / 60.0
    if args.dry_run or args.no_jitter:
        logger.info("[%s | %s] Computed randomized anti-bot jitter: %.1f min (sleep skipped).", post_id, pathway, jitter_minutes)
    else:
        logger.info("[%s | %s] Applying human-like anti-bot jitter: waiting %.1f min before Facebook API publish...", post_id, pathway, jitter_minutes)
        time.sleep(jitter_seconds)

    img_path = resolve_facebook_image(row, post_id)
    remote_id, backend = publish_to_facebook(caption, img_path, post_id, dry_run=args.dry_run)
    permalink = "" if args.dry_run else _fetch_permalink(remote_id)
    now_utc_iso = datetime.now(timezone.utc).isoformat()

    append_audit(
        {
            "timestamp_utc": now_utc_iso,
            "cairo_time": cairo_now().isoformat(),
            "post_id": post_id,
            "pathway_code": pathway,
            "topic": topic,
            "platform": "facebook",
            "page_url": FACEBOOK_PAGE_URL,
            "backend": backend,
            "remote_post_id": remote_id,
            "permalink_url": permalink,
            "jitter_minutes": round(jitter_minutes, 2),
            "dry_run": args.dry_run,
            "status": "DRY_RUN_OK" if args.dry_run else "PUBLISHED",
        }
    )

    if not args.dry_run and remote_id:
        df.at[selected_idx, "FB_Post_ID"] = remote_id
        df.at[selected_idx, "Approval_Status"] = "PUBLISHED"
        if using_weekly:
            df.at[selected_idx, "Permalink_URL"] = permalink
            df.at[selected_idx, "Published_At_UTC"] = now_utc_iso
            save_weekly_queue(df)

            # Mirror Pathway 02 paper FB_Post_ID back into acu_pharmaceutics_queue.csv
            source_pid = str(row.get("Source_Post_ID", "")).strip()
            if source_pid:
                pdf = load_queue()
                mask = pdf["Post_ID"].str.strip().str.upper() == source_pid.upper()
                if mask.any():
                    pdf.loc[mask, "FB_Post_ID"] = remote_id
                    pdf.loc[mask, "Approval_Status"] = "PUBLISHED"
                    save_queue(pdf)
        else:
            save_queue(df)

        try:
            from sync_schedule import export_excel_workbook
            export_excel_workbook()
        except Exception as exc:
            logger.warning("Could not refresh Excel workbook after publish: %s", exc)

        remaining_approved = int((df["Approval_Status"].str.strip().str.upper() == "APPROVED").sum())
        logger.info(
            "Published %s (%s) to Facebook -> FB_Post_ID=%s | Permalink=%s | Remaining APPROVED=%d",
            post_id,
            pathway,
            remote_id,
            permalink or "n/a",
            remaining_approved,
        )
        if remaining_approved <= 2:
            logger.warning("LOW QUEUE NOTICE: Only %d APPROVED post(s) remain in %s — prepare next 6-week batch!", remaining_approved, WEEKLY_QUEUE_CSV_PATH.name)
    else:
        logger.info("[DRY-RUN] Queue CSV/Excel left untouched. Simulated FB_Post_ID=%s", remote_id)


if __name__ == "__main__":
    main()
