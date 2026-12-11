"""Safe Facebook comment classifier, delayed responder, and faculty escalation queue.

Platform: Facebook ONLY (https://www.facebook.com/acu.pharmaceutx.hub.2026/)
NON-NEGOTIABLE SAFETY & COMPLIANCE RULES:
  1. Official Meta Graph API / Composio MCP ONLY (never browser automation).
  2. Auto-reply ONLY to SAFE_AUTO_REPLY (thanks, congrats, DOI/link requests,
     basic ACU PharmaceutX Hub FAQs).
  3. Escalate ALL scientific, clinical, medical, dosing, adverse-effect,
     methodology, or sensitive comments to NEEDS_FACULTY_REVIEW -> logged in
     output/faculty_review_queue.md + optional SMTP email alert.
  4. Apply human-like 15-45 minute randomized delay and varied, non-robotic phrasing.
"""

from __future__ import annotations

import argparse
import json
import os
import random
import re
import smtplib
import time
from datetime import datetime, timezone
from email.message import EmailMessage
from typing import Any

import requests

from config import (
    COMMENT_AUDIT_LOG_PATH,
    COMMENT_DELAY_MAX_MINUTES,
    COMMENT_DELAY_MIN_MINUTES,
    FACEBOOK_PAGE_URL,
    FACULTY_REVIEW_QUEUE_PATH,
    PROCESSED_COMMENTS_PATH,
    WEEKLY_QUEUE_CSV_PATH,
    cairo_now,
    canonical_paper_url,
    ensure_dirs,
    get_logger,
    load_queue,
    load_weekly_queue,
)

# Live introductory launch posts monitored alongside weekly & paper schedules
MONITORED_LAUNCH_POSTS: list[tuple[str, str]] = [
    ("LAUNCH-001", "1558936497292928_122104892475572808"),
    ("LAUNCH-002", "1558936497292928_122104894053572808"),
]
MAX_SAFE_REPLIES_PER_RUN = 5

logger = get_logger("handle_comments")

REQUEST_TIMEOUT = 25

ESCALATION_PATTERNS = [
    r"\b(dose|dosing|dosage|mg|ml|tablet|capsule|take this|taking|prescribe|prescription)\b",
    r"\b(patient|patients|my mother|my father|my child|pregnant|pregnancy|breastfeeding|side effect|adverse|toxicity|contraindication|interaction)\b",
    r"\b(cure|treat my|treatment for me|medical advice|doctor|physician|hospital|clinic|clinical trial|human trial|fda|approved for humans)\b",
    r"\b(safe to use|can i use|should i take|buy this|where to buy|pharmacy sell|price|order)\b",
    r"\b(p-value|statistical|sample size|control group|in vivo|in vitro|ex vivo|zeta potential|pdi|encapsulation|entrapment|biodistribution|pharmacokinetic|bioavailability|ic50|mtt|histopath|cytotoxic|mechanism|receptor|pathway|protocol|reproduc|retract|plagiar|bias|flaw|limitation|methodology|assay)\b",
    r"\b(complaint|wrong|inaccurate|misleading|fake|error|mistake|refund|tuition|grade|exam|collaborat|co-author|funding|grant|patent|ethics|irb|iacuc)\b",
]

DOI_REQUEST_PATTERNS = [
    r"\b(doi|link|full\s*text|full\s*paper|pdf|where\s+can\s+i\s+read|share\s+the\s+paper|paper\s+link|article\s+link)\b",
]

BASIC_FAQ_PATTERNS = [
    r"\b(what\s+is\s+(acu\s+)?pharmaceutx|how\s+(can|do)\s+(students?|i)\s+join|student\s+editorial|magazine\s+issue|when\s+is\s+the\s+next\s+webinar|submit\s+an?\s+article|which\s+department|which\s+university)\b",
]

THANKS_CONGRATS_PATTERNS = [
    r"\b(congratulations|congrats|well\s+done|bravo|great\s+work|proud|amazing\s+work|excellent\s+work|thank\s+you|thanks|kudos|keep\s+it\s+up|mashallah|mabrouk|alf\s+mabrouk|wonderful|inspiring|best\s+wishes)\b",
]

THANKS_REPLIES = [
    "Thank you very much for the kind words and support for our department's researchers.",
    "We truly appreciate your encouragement—thank you for following ACU PharmaceutX Hub.",
    "Thank you! We are glad to share our faculty's published work with the ACU community.",
    "Many thanks for the warm note. Wishing you all the best from the Pharmaceutics Department at ACU.",
]

DOI_REPLIES = [
    "Thank you for your interest in the study. You can access the published paper directly here: {url}",
    "Glad you found this topic interesting! Here is the official publication link: {url}",
    "Here is the direct link to the article for full bibliographic details and access: {url}",
]

FAQ_REPLIES = [
    (
        "ACU PharmaceutX Hub is the non-commercial Scientific Magazine of the Department of "
        "Pharmaceutics and Pharmaceutical Technology, Faculty of Pharmacy, Ahram Canadian University. "
        "Students interested in contributing or joining upcoming department workshops can watch our "
        "official Facebook page announcements for the next intake form."
    ),
    (
        "Thank you for asking! ACU PharmaceutX Hub shares departmental research highlights, "
        "pharmaceutics explainers, and student learning activities from the Faculty of Pharmacy at "
        "Ahram Canadian University. Keep an eye on this page for workshop registration and student team calls."
    ),
]


def classify_comment(text: str, use_gemini_guard: bool = True) -> dict[str, str]:
    """Classify a Facebook comment into SAFE_AUTO_REPLY or NEEDS_FACULTY_REVIEW (fail-safe)."""
    cleaned = (text or "").strip()
    if not cleaned:
        return {"classification": "NEEDS_FACULTY_REVIEW", "category": "empty_or_media", "reason": "No text content."}

    lower = cleaned.lower()
    for pat in ESCALATION_PATTERNS:
        m = re.search(pat, lower)
        if m:
            return {
                "classification": "NEEDS_FACULTY_REVIEW",
                "category": "clinical_scientific_or_sensitive",
                "reason": f"Matched faculty-review trigger: '{m.group(0)}'",
            }

    if any(re.search(p, lower) for p in DOI_REQUEST_PATTERNS):
        category = "doi_request"
    elif any(re.search(p, lower) for p in BASIC_FAQ_PATTERNS):
        category = "basic_faq"
    elif any(re.search(p, lower) for p in THANKS_CONGRATS_PATTERNS) and "?" not in cleaned:
        category = "thanks_congrats"
    else:
        return {
            "classification": "NEEDS_FACULTY_REVIEW",
            "category": "unclassified_or_question",
            "reason": "Comment did not cleanly match a safe auto-reply pattern; routed to faculty.",
        }

    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if use_gemini_guard and api_key:
        try:
            from google import genai
            from google.genai import types

            client = genai.Client(api_key=api_key)
            resp = client.models.generate_content(
                model=os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite"),
                contents=(
                    "Classify whether this Facebook comment on a university pharmaceutics post is "
                    "strictly SAFE_AUTO_REPLY (pure thanks/congrats, asking for the DOI/paper link, or a "
                    "basic department FAQ) OR NEEDS_FACULTY_REVIEW (any scientific, medical, clinical, "
                    "dosing, formulation critique, complaint, or nuanced question).\n"
                    f"Comment: {cleaned}\n"
                    'Return JSON: {"classification": "SAFE_AUTO_REPLY" | "NEEDS_FACULTY_REVIEW", "reason": "..."}'
                ),
                config=types.GenerateContentConfig(response_mime_type="application/json", temperature=0.0),
            )
            verdict = json.loads((resp.text or "{}").strip())
            if verdict.get("classification") == "NEEDS_FACULTY_REVIEW":
                return {
                    "classification": "NEEDS_FACULTY_REVIEW",
                    "category": "gemini_safety_escalation",
                    "reason": str(verdict.get("reason") or "Flagged by Gemini safety review."),
                }
        except Exception as exc:
            logger.warning("Gemini safety guard skipped (%s); deterministic rule stands.", exc)

    return {
        "classification": "SAFE_AUTO_REPLY",
        "category": category,
        "reason": f"Matched verified safe category '{category}' with zero escalation triggers.",
    }


def draft_safe_reply(category: str, paper_url: str) -> str:
    if category == "doi_request":
        if paper_url:
            return random.choice(DOI_REPLIES).format(url=paper_url)
        return (
            "Thank you for your interest! The full DOI link for this accepted manuscript will be "
            "posted here as soon as the publisher assigns the final online record."
        )
    if category == "basic_faq":
        return random.choice(FAQ_REPLIES)
    return random.choice(THANKS_REPLIES)


def load_processed_ids() -> set[str]:
    if not PROCESSED_COMMENTS_PATH.exists():
        return set()
    try:
        return set(json.loads(PROCESSED_COMMENTS_PATH.read_text(encoding="utf-8")))
    except Exception:
        return set()


def save_processed_ids(ids: set[str]) -> None:
    ensure_dirs()
    PROCESSED_COMMENTS_PATH.write_text(json.dumps(sorted(ids), indent=2), encoding="utf-8")


def append_faculty_escalation(comment: dict[str, Any], verdict: dict[str, str]) -> None:
    ensure_dirs()
    if not FACULTY_REVIEW_QUEUE_PATH.exists():
        FACULTY_REVIEW_QUEUE_PATH.write_text(
            f"# ACU PharmaceutX Hub — Faculty Comment Review Queue\n\n"
            f"Facebook Page: {FACEBOOK_PAGE_URL}\n\n"
            "Comments below were automatically escalated (`NEEDS_FACULTY_REVIEW`) because they "
            "involve scientific, clinical, medical, dosing, or sensitive topics requiring a "
            "faculty member's direct response.\n\n"
            "| Logged (Cairo) | Platform | Post ID | Commenter | Reason | Comment Text | Status |\n"
            "|---|---|---|---|---|---|---|\n",
            encoding="utf-8",
        )
    now_str = cairo_now().strftime("%Y-%m-%d %H:%M")
    safe_text = str(comment.get("text", "")).replace("|", "/").replace("\n", " ").strip()
    safe_reason = str(verdict.get("reason", "")).replace("|", "/")
    safe_author = str(comment.get("author_name", "Follower")).replace("|", "/")
    row_md = (
        f"| {now_str} | facebook | {comment.get('post_id', '')} | "
        f"{safe_author} | {safe_reason} | {safe_text} | PENDING_FACULTY |\n"
    )
    with FACULTY_REVIEW_QUEUE_PATH.open("a", encoding="utf-8") as fh:
        fh.write(row_md)


def send_escalation_email(escalated: list[tuple[dict[str, Any], dict[str, str]]], dry_run: bool) -> None:
    to_addr = os.getenv("ESCALATION_EMAIL_TO", "").strip()
    smtp_host = os.getenv("SMTP_HOST", "").strip()
    smtp_user = os.getenv("SMTP_USER", "").strip()
    smtp_pass = os.getenv("SMTP_PASS", "").strip()
    if not escalated:
        return
    if dry_run or not (to_addr and smtp_host and smtp_user and smtp_pass):
        logger.info(
            "Escalation alert email %s (%d comment(s) logged to %s).",
            "simulated in dry-run" if dry_run else "skipped (SMTP not configured in .env yet)",
            len(escalated),
            FACULTY_REVIEW_QUEUE_PATH.name,
        )
        return

    msg = EmailMessage()
    msg["Subject"] = f"[ACU PharmaceutX Hub Facebook] {len(escalated)} Comment(s) Need Faculty Review"
    msg["From"] = os.getenv("SMTP_FROM", smtp_user).strip()
    msg["To"] = to_addr
    lines = [
        f"Facebook Page: {FACEBOOK_PAGE_URL}\n",
        "The following Facebook comments were escalated to NEEDS_FACULTY_REVIEW:\n",
    ]
    for c, v in escalated:
        lines.append(
            f"- [FACEBOOK | {c['post_id']}] {c.get('author_name', 'User')}: "
            f"\"{c['text']}\"\n  Reason: {v['reason']}\n"
        )
    msg.set_content("\n".join(lines))
    port = int(os.getenv("SMTP_PORT", "587"))
    with smtplib.SMTP(smtp_host, port, timeout=20) as server:
        server.starttls()
        server.login(smtp_user, smtp_pass)
        server.send_message(msg)
    logger.info("Sent faculty escalation email alert to %s", to_addr)


from composio_client import ComposioClient


def fetch_facebook_comments(fb_post_id: str, post_id: str) -> list[dict[str, Any]]:
    if not fb_post_id or fb_post_id.startswith("DRYRUN_"):
        return []

    # Preferred: Official Composio Connect MCP (zero Meta Developers app required)
    composio = ComposioClient()
    if composio.is_configured:
        items = composio.get_post_comments(fb_post_id, limit=25)
        return [
            {
                "comment_id": f"fb:{item['id']}",
                "raw_comment_id": item["id"],
                "platform": "facebook",
                "post_id": post_id,
                "remote_post_id": fb_post_id,
                "author_id": str((item.get("from") or {}).get("id", "")),
                "author_name": (item.get("from") or {}).get("name", "Facebook User"),
                "text": item.get("message", ""),
            }
            for item in items
        ]

    # Direct Meta Graph API fallback
    token = os.getenv("META_PAGE_ACCESS_TOKEN", "").strip()
    version = os.getenv("META_GRAPH_API_VERSION", "v21.0").strip()
    if not token:
        return []
    url = f"https://graph.facebook.com/{version}/{fb_post_id}/comments"
    resp = requests.get(
        url,
        params={"fields": "id,message,from,created_time", "access_token": token, "limit": 25},
        timeout=REQUEST_TIMEOUT,
    )
    resp.raise_for_status()
    return [
        {
            "comment_id": f"fb:{item['id']}",
            "raw_comment_id": item["id"],
            "platform": "facebook",
            "post_id": post_id,
            "remote_post_id": fb_post_id,
            "author_name": (item.get("from") or {}).get("name", "Facebook User"),
            "text": item.get("message", ""),
        }
        for item in resp.json().get("data", [])
    ]


def post_facebook_reply_official(comment: dict[str, Any], reply_text: str, dry_run: bool) -> str:
    if dry_run:
        logger.info("[DRY-RUN] Would reply to %s (Facebook) via Composio/Meta API: %s", comment["comment_id"], reply_text)
        return "DRYRUN_REPLY_OK"

    composio = ComposioClient()
    if composio.is_configured:
        return composio.reply_to_comment(comment["raw_comment_id"], reply_text)

    token = os.getenv("META_PAGE_ACCESS_TOKEN", "").strip()
    version = os.getenv("META_GRAPH_API_VERSION", "v21.0").strip()
    url = f"https://graph.facebook.com/{version}/{comment['raw_comment_id']}/comments"
    resp = requests.post(url, data={"message": reply_text, "access_token": token}, timeout=REQUEST_TIMEOUT)
    resp.raise_for_status()
    return str(resp.json().get("id", "replied"))


def sample_dry_run_comments() -> list[dict[str, Any]]:
    return [
        {
            "comment_id": "sample:fb:001",
            "raw_comment_id": "001",
            "platform": "facebook",
            "post_id": "PHX-001",
            "remote_post_id": "DRYRUN_FB_PHX-001",
            "author_name": "Nourhan S. (Pharmacy Student)",
            "text": "Congratulations Dr. Fady and Assoc. Prof. Nabil! Proud of ACU Pharmaceutics!",
        },
        {
            "comment_id": "sample:fb:002",
            "raw_comment_id": "002",
            "platform": "facebook",
            "post_id": "PHX-018",
            "remote_post_id": "DRYRUN_FB_PHX-018",
            "author_name": "Youssef K.",
            "text": "Could you please share the DOI link for the full paper?",
        },
        {
            "comment_id": "sample:fb:003",
            "raw_comment_id": "003",
            "platform": "facebook",
            "post_id": "PHX-002",
            "remote_post_id": "DRYRUN_FB_PHX-002",
            "author_name": "Hossam A.",
            "text": "My father has pulmonary arterial hypertension—can he take ambrisentan chitosomes and what is the dose?",
        },
        {
            "comment_id": "sample:fb:004",
            "raw_comment_id": "004",
            "platform": "facebook",
            "post_id": "PHX-031",
            "remote_post_id": "DRYRUN_FB_PHX-031",
            "author_name": "Dr. Kareem M.",
            "text": "Great study—how did you optimize the enteric coating thickness and entrapment efficiency for the zein nanoparticles?",
        },
    ]


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Classify Facebook comments safely, delay auto-replies (15-45 min), and escalate scientific/clinical comments."
    )
    parser.add_argument("--dry-run", action="store_true", help="Test classification and escalation without live API calls or sleep.")
    args = parser.parse_args()

    ensure_dirs()
    df = load_queue()
    url_by_post = {
        str(r["Post_ID"]).strip(): canonical_paper_url(r.get("DOI", ""), r.get("Link", ""))
        for _, r in df.iterrows()
    }
    processed = load_processed_ids()

    monitored: dict[str, str] = {}
    for lp_id, lp_fb_id in MONITORED_LAUNCH_POSTS:
        monitored[lp_fb_id] = lp_id
    if WEEKLY_QUEUE_CSV_PATH.exists():
        wdf = load_weekly_queue()
        for _, wrow in wdf.iterrows():
            fb_id = str(wrow.get("FB_Post_ID", "")).strip()
            sid = str(wrow.get("Schedule_ID", "")).strip()
            src_pid = str(wrow.get("Source_Post_ID", "")).strip()
            if fb_id:
                monitored[fb_id] = sid
                if src_pid and src_pid in url_by_post:
                    url_by_post[sid] = url_by_post[src_pid]
    for _, row in df.iterrows():
        post_id = str(row["Post_ID"]).strip()
        fb_id = str(row.get("FB_Post_ID", "")).strip()
        if fb_id and fb_id not in monitored:
            monitored[fb_id] = post_id

    page_id_self = os.getenv("META_PAGE_ID", "1558936497292928").strip()
    fetched: list[dict[str, Any]] = []
    for fb_id, post_id in monitored.items():
        try:
            for item in fetch_facebook_comments(fb_id, post_id):
                # Never auto-reply to comments posted by our own Facebook Page
                if item.get("author_id") == page_id_self or item.get("author_name", "").strip().lower() == "acu pharmaceutx hub":
                    continue
                fetched.append(item)
        except Exception as exc:
            logger.warning("Facebook comment fetch failed for %s: %s", post_id, exc)

    using_samples = False
    if not fetched and args.dry_run:
        using_samples = True
        fetched = sample_dry_run_comments()
        logger.info("[DRY-RUN] No unprocessed live comments found — running built-in 4-comment Facebook safety test suite.")

    escalated_batch: list[tuple[dict[str, Any], dict[str, str]]] = []
    replied_count = 0
    initial_delay_applied = False

    for comment in fetched:
        cid = comment["comment_id"]
        if not using_samples and cid in processed:
            continue

        verdict = classify_comment(comment["text"], use_gemini_guard=not args.dry_run)
        classification = verdict["classification"]
        logger.info("Comment %s [facebook | %s] -> %s (%s)", cid, comment["post_id"], classification, verdict["reason"])

        if classification == "NEEDS_FACULTY_REVIEW":
            append_faculty_escalation(comment, verdict)
            escalated_batch.append((comment, verdict))
        else:
            if replied_count >= MAX_SAFE_REPLIES_PER_RUN and not args.dry_run:
                logger.info("Reached per-run safe reply cap (%d); deferring remaining safe comments to next poll.", MAX_SAFE_REPLIES_PER_RUN)
                continue
            delay_min = round(random.uniform(COMMENT_DELAY_MIN_MINUTES, COMMENT_DELAY_MAX_MINUTES), 1)
            reply_text = draft_safe_reply(verdict["category"], url_by_post.get(comment["post_id"], ""))
            if args.dry_run:
                logger.info("[DRY-RUN] Randomized human delay: %.1f min (within %d-%d min window).", delay_min, COMMENT_DELAY_MIN_MINUTES, COMMENT_DELAY_MAX_MINUTES)
            elif not initial_delay_applied:
                logger.info("Waiting %.1f minutes before posting first safe Facebook reply in this run...", delay_min)
                time.sleep(delay_min * 60)
                initial_delay_applied = True
            else:
                short_gap = random.uniform(45, 110)
                logger.info("Waiting %.0f seconds before posting next safe Facebook reply...", short_gap)
                time.sleep(short_gap)

            post_facebook_reply_official(comment, reply_text, dry_run=args.dry_run)
            replied_count += 1

        if not args.dry_run:
            processed.add(cid)
            with COMMENT_AUDIT_LOG_PATH.open("a", encoding="utf-8") as fh:
                fh.write(
                    json.dumps(
                        {
                            "timestamp_utc": datetime.now(timezone.utc).isoformat(),
                            "comment_id": cid,
                            "platform": "facebook",
                            "post_id": comment["post_id"],
                            "classification": classification,
                            "category": verdict["category"],
                        },
                        ensure_ascii=False,
                    )
                    + "\n"
                )

    if not args.dry_run:
        save_processed_ids(processed)

    send_escalation_email(escalated_batch, dry_run=args.dry_run)
    logger.info(
        "Facebook comment handler complete | safe_auto_replies=%d | escalated_to_faculty=%d | queue=%s",
        replied_count,
        len(escalated_batch),
        FACULTY_REVIEW_QUEUE_PATH.name,
    )


if __name__ == "__main__":
    main()
