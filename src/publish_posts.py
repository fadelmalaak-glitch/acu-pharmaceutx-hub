"""Official Facebook API / Composio MCP publisher with strict human approval & anti-bot controls.

Platform: Facebook ONLY (https://www.facebook.com/acu.pharmaceutx.hub.2026/)
NON-NEGOTIABLE SAFETY GATES:
  1. Official Meta Graph API / verified Composio MCP ONLY (never browser automation).
  2. HUMAN APPROVAL GATE: Only publishes rows where Approval_Status == 'APPROVED'.
  3. Cairo-time schedule enforcement (Africa/Cairo) + randomized 7-38 min jitter.
  4. Hard caps: max 1 Facebook post per run, max 2 posts per rolling 7-day week.
  5. Logs FB_Post_ID back to acu_pharmaceutics_queue.csv, refreshes acu_pharmaceutics_queue.xlsx,
     and appends a secret-free audit record to output/publish_audit.jsonl.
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

from config import (
    ALLOWED_PUBLISH_WEEKDAYS,
    FACEBOOK_PAGE_URL,
    IMAGES_DIR,
    JITTER_MAX_MINUTES,
    JITTER_MIN_MINUTES,
    MAX_POSTS_PER_PLATFORM_PER_RUN,
    MAX_POSTS_PER_WEEK,
    PUBLISH_AUDIT_LOG_PATH,
    ROOT_DIR,
    cairo_now,
    ensure_dirs,
    get_logger,
    load_queue,
    parse_planned_date,
    save_queue,
)

logger = get_logger("publish_posts")

REQUEST_TIMEOUT = 30


def count_published_last_7_days() -> int:
    if not PUBLISH_AUDIT_LOG_PATH.exists():
        return 0
    cutoff = datetime.now(timezone.utc) - timedelta(days=7)
    recent_posts: set[str] = set()
    for line in PUBLISH_AUDIT_LOG_PATH.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            rec = json.loads(line)
            if rec.get("dry_run") or rec.get("status") != "PUBLISHED":
                continue
            ts = datetime.fromisoformat(rec["timestamp_utc"])
            if ts >= cutoff and rec.get("post_id"):
                recent_posts.add(str(rec["post_id"]))
        except Exception:
            continue
    return len(recent_posts)


def append_audit(record: dict[str, Any]) -> None:
    ensure_dirs()
    with PUBLISH_AUDIT_LOG_PATH.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(record, ensure_ascii=False) + "\n")


def resolve_facebook_image(row: dict[str, Any]) -> Path | None:
    post_id = str(row["Post_ID"]).strip()
    candidate = IMAGES_DIR / f"{post_id}_facebook.png"
    if candidate.exists():
        return candidate
    raw = str(row.get("Image_Path", "")).strip()
    if raw:
        p = Path(raw)
        if not p.is_absolute():
            p = ROOT_DIR / p
        if p.exists():
            return p
    return None


def _composio_configured() -> bool:
    return bool(os.getenv("COMPOSIO_MCP_URL", "").strip() and os.getenv("COMPOSIO_API_KEY", "").strip())


def publish_facebook_via_composio_mcp(caption: str, image_path: Path | None, post_id: str) -> str:
    mcp_url = os.getenv("COMPOSIO_MCP_URL", "").strip()
    api_key = os.getenv("COMPOSIO_API_KEY", "").strip()
    entity_id = os.getenv("COMPOSIO_ENTITY_ID", "acu-pharmaceutx-hub").strip()

    payload = {
        "jsonrpc": "2.0",
        "id": f"phx-{post_id}-facebook",
        "method": "tools/call",
        "params": {
            "name": "FACEBOOK_CREATE_PAGE_POST",
            "arguments": {
                "entity_id": entity_id,
                "page_id": os.getenv("META_PAGE_ID", "").strip(),
                "page_url": FACEBOOK_PAGE_URL,
                "message": caption,
                "local_image_path": str(image_path) if image_path else "",
                "reference_id": post_id,
            },
        },
    }
    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json",
        "x-consumer-api-key": api_key,
        "x-api-key": api_key,
    }
    resp = requests.post(mcp_url, headers=headers, json=payload, timeout=REQUEST_TIMEOUT)
    resp.raise_for_status()
    data = resp.json()
    if "error" in data:
        raise RuntimeError(f"Composio MCP error: {data['error']}")
    result = data.get("result") or {}
    return str(
        result.get("id")
        or result.get("post_id")
        or (result.get("data") or {}).get("id")
        or f"composio-fb-{post_id}"
    )


def publish_facebook_direct(caption: str, image_path: Path | None) -> str:
    page_id = os.getenv("META_PAGE_ID", "").strip()
    token = os.getenv("META_PAGE_ACCESS_TOKEN", "").strip()
    version = os.getenv("META_GRAPH_API_VERSION", "v21.0").strip()
    if not page_id or not token:
        raise RuntimeError(
            "Facebook publishing requires COMPOSIO_MCP_URL+COMPOSIO_API_KEY or META_PAGE_ID+META_PAGE_ACCESS_TOKEN in .env."
        )

    if image_path and image_path.exists():
        url = f"https://graph.facebook.com/{version}/{page_id}/photos"
        with image_path.open("rb") as img_fh:
            resp = requests.post(
                url,
                data={"caption": caption, "published": "true", "access_token": token},
                files={"source": (image_path.name, img_fh, "image/png")},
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
            logger.warning("Composio MCP failed (%s); falling back to official Meta Graph API.", exc)

    return publish_facebook_direct(caption, image_path), "meta_graph_api"


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Publish APPROVED posts to ACU PharmaceutX Hub Facebook Page via official API/MCP."
    )
    parser.add_argument("--dry-run", action="store_true", help="Simulate publishing without API calls or sleep.")
    parser.add_argument("--post-id", help="Optionally restrict to a single specific Post_ID.")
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
        "Facebook Publisher started | Page=%s | Cairo=%s (%s) | dry_run=%s | days=%s",
        FACEBOOK_PAGE_URL,
        now_cairo.strftime("%Y-%m-%d %H:%M %Z"),
        weekday_short,
        args.dry_run,
        ",".join(ALLOWED_PUBLISH_WEEKDAYS),
    )

    weekly_count = count_published_last_7_days()
    logger.info("Rolling 7-day published count: %d / %d max", weekly_count, MAX_POSTS_PER_WEEK)
    if weekly_count >= MAX_POSTS_PER_WEEK:
        logger.info("Weekly cap (%d posts/week) reached. Stopping safely.", MAX_POSTS_PER_WEEK)
        return

    if weekday_short not in ALLOWED_PUBLISH_WEEKDAYS and not args.ignore_schedule_window:
        if args.dry_run:
            logger.info("[DRY-RUN] Today (%s) is outside configured publish days (%s). Continuing dry-run inspection.", weekday_short, ",".join(ALLOWED_PUBLISH_WEEKDAYS))
        else:
            logger.info("Today (%s) is not a scheduled publishing day (%s). Exiting cleanly.", weekday_short, ",".join(ALLOWED_PUBLISH_WEEKDAYS))
            return

    df = load_queue()
    candidates: list[int] = []
    for idx, row in df.iterrows():
        post_id = str(row["Post_ID"]).strip()
        status = str(row.get("Approval_Status", "")).strip().upper()
        if args.post_id and post_id.upper() != args.post_id.strip().upper():
            continue
        if status != "APPROVED":
            continue
        if str(row.get("FB_Post_ID", "")).strip():
            continue

        planned = parse_planned_date(row.get("Planned_Publish_Date", ""))
        if planned and planned.date() > now_cairo.date() and not args.ignore_schedule_window:
            logger.info("Skipping %s (APPROVED, but Planned_Publish_Date %s is in the future).", post_id, planned.strftime("%Y-%m-%d"))
            continue

        candidates.append(idx)

    if not candidates:
        pending_review = int((df["Approval_Status"].str.strip().str.upper() == "PENDING_APPROVAL").sum())
        logger.info(
            "Human Approval Gate verified: 0 APPROVED Facebook posts due right now (%d post(s) in PENDING_APPROVAL). Nothing published.",
            pending_review,
        )
        if args.dry_run:
            jitter_min = round(random.uniform(JITTER_MIN_MINUTES, JITTER_MAX_MINUTES), 1)
            logger.info(
                "[DRY-RUN] Anti-bot jitter check OK (would delay %.1f min within %d-%d min window once APPROVED).",
                jitter_min,
                JITTER_MIN_MINUTES,
                JITTER_MAX_MINUTES,
            )
        return

    selected_idx = candidates[0]
    if len(candidates) > MAX_POSTS_PER_PLATFORM_PER_RUN:
        logger.info("Found %d APPROVED due posts; enforcing hard cap of %d post per run.", len(candidates), MAX_POSTS_PER_PLATFORM_PER_RUN)

    row = df.loc[selected_idx].to_dict()
    post_id = str(row["Post_ID"]).strip()
    caption = str(row.get("Facebook_Caption", "")).strip()
    if not caption:
        logger.warning("Cannot publish %s: Facebook_Caption is empty.", post_id)
        return

    jitter_seconds = random.uniform(JITTER_MIN_MINUTES * 60, JITTER_MAX_MINUTES * 60)
    jitter_minutes = jitter_seconds / 60.0
    if args.dry_run or args.no_jitter:
        logger.info("[%s] Computed randomized anti-bot jitter: %.1f min (sleep skipped).", post_id, jitter_minutes)
    else:
        logger.info("[%s] Applying human-like anti-bot jitter: waiting %.1f min before Facebook API publish...", post_id, jitter_minutes)
        time.sleep(jitter_seconds)

    img_path = resolve_facebook_image(row)
    remote_id, backend = publish_to_facebook(caption, img_path, post_id, dry_run=args.dry_run)

    append_audit(
        {
            "timestamp_utc": datetime.now(timezone.utc).isoformat(),
            "cairo_time": cairo_now().isoformat(),
            "post_id": post_id,
            "platform": "facebook",
            "page_url": FACEBOOK_PAGE_URL,
            "backend": backend,
            "remote_post_id": remote_id,
            "jitter_minutes": round(jitter_minutes, 2),
            "dry_run": args.dry_run,
            "status": "DRY_RUN_OK" if args.dry_run else "PUBLISHED",
        }
    )

    if not args.dry_run and remote_id:
        df.at[selected_idx, "FB_Post_ID"] = remote_id
        df.at[selected_idx, "Approval_Status"] = "PUBLISHED"
        save_queue(df)
        try:
            from sync_schedule import export_excel_workbook
            export_excel_workbook()
        except Exception as exc:
            logger.warning("Could not refresh Excel workbook after publish: %s", exc)
        logger.info("Published %s to Facebook -> FB_Post_ID=%s", post_id, remote_id)
    else:
        logger.info("[DRY-RUN] Queue CSV/Excel left untouched. Simulated FB_Post_ID=%s", remote_id)


if __name__ == "__main__":
    main()
