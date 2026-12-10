"""Draft human-voiced Facebook posts grounded in verified paper metadata and faculty titles.

Platform: Facebook ONLY (https://www.facebook.com/acu.pharmaceutx.hub.2026/)
Features:
  - Reads STYLE_GUIDE.md, data/faculty_directory.json, and data/enriched_papers.json.
  - Enforces a strict automated AI-cliché & editorial voice linter.
  - Uses Google Gemini (google-genai) when GEMINI_API_KEY is set, with automatic
    lint-and-rewrite loop (up to 3 passes).
  - Provides clean, linter-passing offline editorial fallback drafts when GEMINI_API_KEY
    is not yet configured.
  - Always writes drafted rows with Approval_Status = PENDING_APPROVAL (Human Approval Gate)
    and keeps acu_pharmaceutics_queue.xlsx synced.
"""

from __future__ import annotations

import argparse
import json
import os
import re
from typing import Any

from config import (
    ENRICHED_PAPERS_PATH,
    FACEBOOK_PAGE_URL,
    STYLE_GUIDE_PATH,
    canonical_paper_url,
    format_authors_natural,
    get_logger,
    load_queue,
    parse_researchers_and_degrees,
    save_queue,
)

logger = get_logger("draft_posts")

BANNED_CLICHES = [
    "delve",
    "delving",
    "tapestry",
    "testament",
    "game-changer",
    "game changer",
    "groundbreaking",
    "ever-evolving landscape",
    "unlocking the potential",
    "unlock the potential",
    "paving the way",
    "revolutionizing",
    "revolutionize",
    "harnessing the power",
    "harness the power",
    "at the forefront",
    "dive into",
    "diving into",
    "let's explore",
    "let us explore",
    "exciting news",
    "thrilled to announce",
    "delighted to announce",
    "paradigm shift",
    "transformative",
]

EMOJI_PATTERN = re.compile(
    "["
    "\U0001F300-\U0001F9FF"
    "\U0001FA00-\U0001FAFF"
    "\u2600-\u26FF"
    "\u2700-\u27BF"
    "]+",
    flags=re.UNICODE,
)

ROBOTIC_BULLET_LINE_RE = re.compile(
    r"^\s*(?:[\U0001F300-\U0001FAFF\u2600-\u27BF]|[-•*]\s*[\U0001F300-\U0001FAFF\u2600-\u27BF])",
    flags=re.UNICODE,
)


def lint_caption(
    text: str,
    paper_title: str = "",
    acu_authors: list[dict[str, str]] | None = None,
) -> list[str]:
    """Return a list of Facebook style/compliance violations. Empty list means PASS."""
    violations: list[str] = []
    if not text or not text.strip():
        return ["Caption is empty."]

    prose_to_check = text
    if paper_title and paper_title.lower() in prose_to_check.lower():
        prose_to_check = re.sub(re.escape(paper_title), " ", prose_to_check, flags=re.IGNORECASE)

    lower_prose = prose_to_check.lower()
    for phrase in BANNED_CLICHES:
        pattern = r"\b" + re.escape(phrase) + r"\b"
        if re.search(pattern, lower_prose):
            violations.append(f"Banned AI cliché detected: '{phrase}'")

    if re.search(
        r"pharmaceutx\s+hub[^\n.]{0,40}\bjournal\b|\bpeer-reviewed journal\b",
        lower_prose,
    ):
        violations.append("Positioning violation: do not call ACU PharmaceutX Hub a 'Journal'.")

    if any(ROBOTIC_BULLET_LINE_RE.match(line) for line in text.splitlines()):
        violations.append("Robotic emoji-bullet formatting detected.")

    emojis = EMOJI_PATTERN.findall(text)
    if len(emojis) > 1:
        violations.append(f"Facebook captions allow at most 1 restrained emoji (found {len(emojis)}).")

    hashtags = re.findall(r"#[A-Za-z0-9_]+", text)
    if len(hashtags) < 2:
        violations.append(f"Too few hashtags ({len(hashtags)}); include 3-4 relevant academic/ACU hashtags.")
    if len(hashtags) > 4:
        violations.append(f"Too many hashtags ({len(hashtags)} > 4).")

    if acu_authors:
        for au in acu_authors:
            titled = au.get("titled_name", "")
            surname = au.get("surname", "")
            if titled and titled.lower() not in text.lower():
                violations.append(
                    f"Use exact verified author title & name '{titled}' verbatim (do not substitute Dr. or abbreviate)."
                )
            elif surname and surname.lower() not in text.lower():
                violations.append(f"Missing ACU author credit for '{titled or surname}'.")

    word_count = len(re.findall(r"\S+", text))
    if word_count < 60 or word_count > 210:
        violations.append(f"Facebook word count out of range ({word_count}; target 90-165 words).")

    return violations


def _extract_verified_sentences(abstract: str, max_sentences: int = 3) -> list[str]:
    if not abstract:
        return []
    raw_sentences = re.split(r"(?<=[.!?])\s+(?=[A-Z])", abstract.strip())
    cleaned = []
    for s in raw_sentences:
        s_clean = s.strip()
        if len(s_clean) >= 35:
            cleaned.append(s_clean)
        if len(cleaned) >= max_sentences:
            break
    return cleaned


def _sanitize_for_cliches(text: str) -> str:
    replacements = {
        "paving the way": "establishing a path",
        "game-changer": "notable advance",
        "game changer": "notable advance",
        "groundbreaking": "notable",
        "revolutionizing": "reshaping",
        "revolutionize": "reshape",
        "transformative": "meaningful",
        "at the forefront": "actively contributing",
        "unlocking the potential": "realizing the promise",
        "harnessing the power": "applying",
        "delve": "examine",
        "delving": "examining",
        "tapestry": "range",
        "testament": "reflection",
        "paradigm shift": "notable shift",
    }
    out = text
    for bad, good in replacements.items():
        out = re.sub(r"\b" + re.escape(bad) + r"\b", good, out, flags=re.IGNORECASE)
    return out


def _pick_topic_hashtags(title: str, journal: str, keywords: list[str]) -> list[str]:
    combined = f"{title} {journal} {' '.join(keywords)}".lower()
    tags = ["#ACUPharmaceutXHub", "#ACUPharmacy", "#Pharmaceutics"]
    topic_map = [
        (("nano", "liposom", "chitosom", "niosom", "proniosom", "bilosom", "invasom", "micell"), "#Nanomedicine"),
        (("pulmonary", "inhal", "breath", "lung", "etoposide"), "#PulmonaryDelivery"),
        (("colon", "itraconazole", "coated capsules", "antifungal"), "#TargetedDrugDelivery"),
        (("alzheimer", "brain", "neuro", "parkinson", "intranasal"), "#Neuropharmacology"),
        (("cancer", "tumor", "oncolog", "anticancer", "a549"), "#CancerResearch"),
        (("ai", "artificial intelligence", "green", "circular"), "#GreenPharmaceutics"),
        (("drug delivery", "delivery", "formulation", "carrier"), "#DrugDelivery"),
    ]
    for cues, tag in topic_map:
        if any(c in combined for c in cues) and tag not in tags:
            tags.append(tag)
        if len(tags) >= 4:
            break
    if len(tags) < 4 and "#DrugDelivery" not in tags:
        tags.append("#DrugDelivery")
    return tags[:4]


def build_fallback_facebook_draft(row: dict[str, Any], enriched: dict[str, Any]) -> str:
    """Generate a clean, verified-source human-voice Facebook draft without an LLM key."""
    title = str(row.get("Title", "")).strip()
    journal = str(row.get("Journal", "")).strip()
    year = str(row.get("Year", "")).strip()
    quartile = str(row.get("Quartile", "")).strip()
    impact_factor = str(row.get("IF", "")).strip()
    url = enriched.get("canonical_url") or canonical_paper_url(row.get("DOI", ""), row.get("Link", ""))
    acu_authors = parse_researchers_and_degrees(row.get("Researchers", ""), row.get("Degrees", ""))
    authors_text = format_authors_natural(acu_authors)
    is_joint = len(acu_authors) >= 2 or str(row.get("Joint_Paper", "")).lower() == "yes"
    abstract = enriched.get("verified_abstract", "")
    keywords = enriched.get("keywords", [])

    journal_meta = f"{journal} ({year})"
    if quartile and quartile.lower() != "unranked":
        journal_meta = f"{journal} ({quartile}, {year})" if not impact_factor else f"{journal} ({quartile}, IF {impact_factor}, {year})"

    sentences = [_sanitize_for_cliches(s) for s in _extract_verified_sentences(abstract, 3)]

    if is_joint:
        fb_open = (
            f"From our labs at ACU Faculty of Pharmacy: {authors_text} from the Department of "
            f"Pharmaceutics and Pharmaceutical Technology have published a joint study in {journal_meta}."
        )
    else:
        fb_open = (
            f"Paper Spotlight from our department: {authors_text} (Department of Pharmaceutics and "
            f"Pharmaceutical Technology, Faculty of Pharmacy, ACU) has published new research in {journal_meta}."
        )

    if sentences:
        takeaway = sentences[0]
        if len(sentences) >= 2 and len((takeaway + " " + sentences[1]).split()) <= 70:
            takeaway = f"{takeaway} {sentences[1]}"
        if len(takeaway.split()) > 68:
            takeaway = " ".join(takeaway.split()[:62]).rstrip(",;:") + "."
        fb_body = (
            f'In "{title}", the research connects core pharmaceutics concepts directly to real '
            f"formulation design. {takeaway}"
        )
    else:
        fb_body = (
            f'In "{title}", the publication highlights how careful formulation design and carrier '
            f"engineering help medicines reach their target sites more effectively—a practical "
            f"example for our pharmacy students and colleagues studying drug delivery."
        )

    fb_close = (
        f"Curious to read how the formulation strategy comes together? Explore the published paper here: {url}"
        if url
        else "Follow ACU PharmaceutX Hub for more departmental research stories and pharmaceutics learning notes."
    )
    fb_tags = " ".join(_pick_topic_hashtags(title, journal, keywords))
    return f"{fb_open}\n\n{fb_body}\n\n{fb_close}\n\n{fb_tags}".strip()


def draft_facebook_with_gemini(
    row: dict[str, Any],
    enriched: dict[str, Any],
    style_guide: str,
    api_key: str,
    model_name: str,
) -> str:
    """Generate and lint-verify a Facebook caption using Google Gemini."""
    from google import genai
    from google.genai import types

    client = genai.Client(api_key=api_key)
    acu_authors = parse_researchers_and_degrees(row.get("Researchers", ""), row.get("Degrees", ""))
    authors_text = format_authors_natural(acu_authors)
    title = str(row.get("Title", "")).strip()
    url = enriched.get("canonical_url") or canonical_paper_url(row.get("DOI", ""), row.get("Link", ""))

    paper_context = {
        "post_id": row.get("Post_ID"),
        "target_facebook_page": FACEBOOK_PAGE_URL,
        "title": title,
        "acu_department_authors": authors_text,
        "author_details": [
            {"titled_name": a["titled_name"], "academic_title": a["role"]} for a in acu_authors
        ],
        "joint_departmental_paper": len(acu_authors) >= 2,
        "journal": row.get("Journal"),
        "year": row.get("Year"),
        "quartile": row.get("Quartile"),
        "impact_factor": row.get("IF"),
        "article_category": enriched.get("article_category", "Original Research"),
        "doi_url": url,
        "verified_abstract": enriched.get("verified_abstract")
        or "(No external abstract retrieved; stay strictly within verified title and journal metadata—do NOT invent findings.)",
        "keywords": enriched.get("keywords", []),
    }

    system_prompt = (
        "You are the Managing Editor of ACU PharmaceutX Hub, the non-commercial Scientific Magazine "
        "of the Department of Pharmaceutics and Pharmaceutical Technology, Faculty of Pharmacy, "
        f"Ahram Canadian University (ACU), publishing exclusively on Facebook ({FACEBOOK_PAGE_URL}).\n\n"
        "Follow this Style Guide strictly:\n"
        f"{style_guide}\n\n"
        'Return ONLY valid JSON with one key: {"facebook_caption": "..."}.'
    )

    feedback = ""
    last_fb = ""

    for attempt in range(1, 4):
        user_prompt = (
            "Draft one warm, credible, student- and colleague-friendly Facebook post for this verified publication:\n"
            f"{json.dumps(paper_context, indent=2, ensure_ascii=False)}\n\n"
            "Requirements:\n"
            "- Ground EVERY scientific claim strictly in verified_abstract and title.\n"
            "- Credit ALL ACU department authors using their EXACT verbatim titled_name strings from acu_department_authors (preserve 'Ass. Prof.', 'Assoc. Prof.', 'Prof.', and 'Asst. Lect.' exactly — never swap 'Ass. Prof.' to 'Dr.').\n"
            "- 90-165 words, 2-3 clear paragraphs, 0-1 restrained emoji max, 3-4 hashtags, include doi_url.\n"
            "- ZERO banned AI clichés, ZERO emoji-bullet lists, NEVER call ACU PharmaceutX Hub a 'Journal'."
        )
        if feedback:
            user_prompt += f"\n\nPREVIOUS DRAFT FAILED VOICE LINTER. FIX ALL ISSUES BELOW:\n{feedback}"

        response = None
        for retry_i in range(3):
            try:
                response = client.models.generate_content(
                    model=model_name,
                    contents=user_prompt,
                    config=types.GenerateContentConfig(
                        system_instruction=system_prompt,
                        response_mime_type="application/json",
                        temperature=0.55 if attempt == 1 else 0.35,
                    ),
                )
                break
            except Exception as api_exc:
                if "503" in str(api_exc) or "UNAVAILABLE" in str(api_exc):
                    import time as _time
                    _time.sleep(2.5 * (retry_i + 1))
                    if retry_i == 2:
                        raise
                else:
                    raise
        parsed = json.loads((response.text or "{}").strip(), strict=False)
        last_fb = str(parsed.get("facebook_caption", "")).strip()
        for au in acu_authors:
            cname = au.get("name", "")
            titled = au.get("titled_name", "")
            if cname and titled:
                last_fb = re.sub(
                    rf"(?:(?:Assistant|Associate)\s+Professor|Ass\.?\s*Prof\.?|Assoc\.?\s*Prof\.?|Asst\.?\s*Lect\.?|Prof\.?|Dr\.?)\s+{re.escape(cname)}",
                    titled,
                    last_fb,
                    flags=re.IGNORECASE,
                )

        issues = lint_caption(last_fb, title, acu_authors)
        if not issues:
            logger.info("%s passed Facebook voice linter on Gemini attempt %d", row.get("Post_ID"), attempt)
            return last_fb

        feedback = "; ".join(issues)
        logger.warning("%s failed voice linter on attempt %d: %s", row.get("Post_ID"), attempt, feedback)

    return _sanitize_for_cliches(last_fb)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Draft human-voiced Facebook captions with automated AI-cliché linting."
    )
    parser.add_argument("--ids", nargs="*", help="Specific Post_IDs to draft (e.g. PHX-001 PHX-018).")
    parser.add_argument("--limit", type=int, default=None, help="Limit number of rows processed.")
    parser.add_argument("--force", action="store_true", help="Re-draft even if caption already exists.")
    parser.add_argument(
        "--fallback-only",
        action="store_true",
        help="Use offline verified-abstract fallback drafts even if GEMINI_API_KEY is set.",
    )
    args = parser.parse_args()

    df = load_queue()
    enriched_map: dict[str, Any] = {}
    if ENRICHED_PAPERS_PATH.exists():
        enriched_map = json.loads(ENRICHED_PAPERS_PATH.read_text(encoding="utf-8"))

    style_guide = STYLE_GUIDE_PATH.read_text(encoding="utf-8") if STYLE_GUIDE_PATH.exists() else ""
    api_key = "" if args.fallback_only else os.getenv("GEMINI_API_KEY", "").strip()
    model_name = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite").strip()

    if api_key:
        logger.info("Gemini API key detected. Drafting Facebook posts with model=%s.", model_name)
    else:
        logger.info(
            "GEMINI_API_KEY not set in .env — using clean verified-source offline fallback drafts. "
            "Re-run with --force after adding GEMINI_API_KEY for Gemini editorial polish."
        )

    target_indices = list(df.index)
    if args.ids:
        wanted = {i.strip().upper() for i in args.ids}
        target_indices = [idx for idx in df.index if str(df.at[idx, "Post_ID"]).strip().upper() in wanted]
    elif args.limit is not None:
        target_indices = target_indices[: args.limit]

    drafted_count = 0
    for idx in target_indices:
        row = df.loc[idx].to_dict()
        post_id = str(row["Post_ID"]).strip()
        status = str(row.get("Approval_Status", "")).strip().upper()

        if status in ("APPROVED", "PUBLISHED") and not args.force:
            logger.info("Skipping %s (status=%s; protected by approval gate).", post_id, status)
            continue
        if (
            not args.force
            and str(row.get("Facebook_Caption", "")).strip()
            and status == "PENDING_APPROVAL"
        ):
            logger.info("Skipping already drafted %s (use --force to regenerate).", post_id)
            continue

        enriched = enriched_map.get(post_id, {})
        acu_authors = parse_researchers_and_degrees(row.get("Researchers", ""), row.get("Degrees", ""))
        title = str(row.get("Title", "")).strip()

        if api_key:
            try:
                fb_cap = draft_facebook_with_gemini(row, enriched, style_guide, api_key, model_name)
            except Exception as exc:
                logger.warning("Gemini drafting failed for %s (%s); using offline fallback.", post_id, exc)
                fb_cap = build_fallback_facebook_draft(row, enriched)
        else:
            fb_cap = build_fallback_facebook_draft(row, enriched)

        issues = lint_caption(fb_cap, title, acu_authors)
        if issues:
            logger.warning("Remaining lint notes on %s | FB=%s", post_id, issues)
        else:
            logger.info("Voice lint PASSED cleanly for %s (Facebook).", post_id)

        df.at[idx, "Facebook_Caption"] = fb_cap
        df.at[idx, "Approval_Status"] = "PENDING_APPROVAL"
        drafted_count += 1

    save_queue(df)
    try:
        from sync_schedule import export_excel_workbook
        export_excel_workbook()
    except Exception as exc:
        logger.warning("Could not refresh Excel workbook: %s", exc)

    logger.info("Facebook drafting complete. Updated %d row(s) -> status PENDING_APPROVAL.", drafted_count)


if __name__ == "__main__":
    main()
