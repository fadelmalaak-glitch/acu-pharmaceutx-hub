"""Shared configuration, Facebook-only schema, faculty directory lookup, and safe logging."""

from __future__ import annotations

import json
import logging
import os
import re
from datetime import datetime
from pathlib import Path
from typing import Any, Iterable
from zoneinfo import ZoneInfo

import pandas as pd
from dotenv import load_dotenv

# Workspace root and key paths
ROOT_DIR = Path(__file__).resolve().parent.parent
QUEUE_CSV_PATH = ROOT_DIR / "acu_pharmaceutics_queue.csv"
QUEUE_XLSX_PATH = ROOT_DIR / "acu_pharmaceutics_queue.xlsx"
WEEKLY_QUEUE_CSV_PATH = ROOT_DIR / "weekly_editorial_queue.csv"
STYLE_GUIDE_PATH = ROOT_DIR / "STYLE_GUIDE.md"
HUMAN_VOICE_RULES_PATH = ROOT_DIR / ".antigravity" / "rules" / "human-voice.md"
BRAND_DIR = ROOT_DIR / "brand"
DATA_DIR = ROOT_DIR / "data"
OUTPUT_DIR = ROOT_DIR / "output"
IMAGES_DIR = OUTPUT_DIR / "images"
WEEKLY_IMAGES_DIR = OUTPUT_DIR / "weekly_images"

FACULTY_DIRECTORY_PATH = DATA_DIR / "faculty_directory.json"
ENRICHED_PAPERS_PATH = DATA_DIR / "enriched_papers.json"
PUBLISH_HISTORY_PATH = DATA_DIR / "publish_history.json"
CLOUD_PROCESSED_COMMENTS_PATH = DATA_DIR / "processed_comments.json"
REVIEW_PREVIEW_PATH = OUTPUT_DIR / "review_preview.html"
WEEKLY_PREVIEW_PATH = OUTPUT_DIR / "weekly_calendar_preview.html"
FACULTY_REVIEW_QUEUE_PATH = OUTPUT_DIR / "faculty_review_queue.md"
PUBLISH_AUDIT_LOG_PATH = OUTPUT_DIR / "publish_audit.jsonl"
COMMENT_AUDIT_LOG_PATH = OUTPUT_DIR / "comment_audit.jsonl"
PROCESSED_COMMENTS_PATH = CLOUD_PROCESSED_COMMENTS_PATH

BRAND_LOGO_PATH = BRAND_DIR / "logo_pharmaceutx_hub.png"
BRAND_BANNER_PATH = BRAND_DIR / "banner_pharmaceutx_hub.png"
BRAND_CONCEPT_LOGO_PATH = BRAND_DIR / "doc_embedded_asset.png"
BRAND_ACU_UNI_FULL_PATH = BRAND_DIR / "acu_university_logo_full.png"
BRAND_ACU_UNI_WHITE_PATH = BRAND_DIR / "acu_university_logo_white.png"
BRAND_ACU_CREST_PATH = BRAND_DIR / "acu_university_crest.png"
BRAND_FACULTY_SEAL_PATH = BRAND_DIR / "acu_faculty_pharmacy_seal.png"

# Load local .env if present (never override explicit environment variables)
load_dotenv(ROOT_DIR / ".env", override=False)

# Facebook-only platform configuration
FACEBOOK_PAGE_URL = os.getenv(
    "FACEBOOK_PAGE_URL", "https://www.facebook.com/acu.pharmaceutx.hub.2026/"
).strip()
FACEBOOK_PAGE_HANDLE = os.getenv("FACEBOOK_PAGE_HANDLE", "acu.pharmaceutx.hub.2026").strip()

# Operational settings
TIMEZONE_NAME = os.getenv("TIMEZONE", "Africa/Cairo")
ALLOWED_PUBLISH_WEEKDAYS = [
    d.strip()[:3].title()
    for d in os.getenv("ALLOWED_PUBLISH_WEEKDAYS", "Mon,Thu").split(",")
    if d.strip()
]
MAX_POSTS_PER_WEEK = int(os.getenv("MAX_POSTS_PER_WEEK", "2"))
MAX_POSTS_PER_PLATFORM_PER_RUN = int(os.getenv("MAX_POSTS_PER_PLATFORM_PER_RUN", "1"))
JITTER_MIN_MINUTES = int(os.getenv("JITTER_MIN_MINUTES", "7"))
JITTER_MAX_MINUTES = int(os.getenv("JITTER_MAX_MINUTES", "38"))
COMMENT_DELAY_MIN_MINUTES = int(os.getenv("COMMENT_DELAY_MIN_MINUTES", "15"))
COMMENT_DELAY_MAX_MINUTES = int(os.getenv("COMMENT_DELAY_MAX_MINUTES", "45"))

# Clean Facebook-only queue schema
QUEUE_COLUMNS = [
    "Post_ID",
    "Researchers",
    "Department_Authors_Count",
    "Joint_Paper",
    "Degrees",
    "Title",
    "IF",
    "Quartile",
    "Journal",
    "Pub_Date",
    "Year",
    "DOI",
    "Link",
    "Planned_Publish_Date",
    "Approval_Status",
    "Facebook_Caption",
    "Image_Path",
    "FB_Post_ID",
]

WEEKLY_QUEUE_COLUMNS = [
    "Schedule_ID",
    "Week",
    "Day",
    "Planned_Publish_Date",
    "Pathway_Code",
    "Pathway_Name",
    "Template_Code",
    "Source_Post_ID",
    "Series_Label",
    "Topic",
    "Approval_Status",
    "Facebook_Caption",
    "Image_Path",
    "FB_Post_ID",
    "Permalink_URL",
    "Published_At_UTC",
]

SECRET_ENV_KEYS = (
    "GEMINI_API_KEY",
    "COMPOSIO_API_KEY",
    "META_PAGE_ACCESS_TOKEN",
    "SMTP_PASS",
)


class SecretRedactingFilter(logging.Filter):
    """Ensure secret values from environment variables can never leak into logs."""

    def filter(self, record: logging.LogRecord) -> bool:
        msg = record.getMessage()
        secrets = [os.getenv(k, "") for k in SECRET_ENV_KEYS if os.getenv(k, "")]
        redacted = msg
        for sec in secrets:
            if len(sec) >= 6 and sec in redacted:
                redacted = redacted.replace(sec, "[REDACTED]")
        if redacted != msg:
            record.msg = redacted
            record.args = ()
        return True


def get_logger(name: str) -> logging.Logger:
    logger = logging.getLogger(name)
    if not logger.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(
            logging.Formatter("%(asctime)s | %(levelname)-7s | %(name)s | %(message)s")
        )
        handler.addFilter(SecretRedactingFilter())
        logger.addHandler(handler)
    logger.setLevel(logging.INFO)
    return logger


def ensure_dirs() -> None:
    for d in (DATA_DIR, OUTPUT_DIR, IMAGES_DIR, WEEKLY_IMAGES_DIR, BRAND_DIR):
        d.mkdir(parents=True, exist_ok=True)


def cairo_now() -> datetime:
    return datetime.now(ZoneInfo(TIMEZONE_NAME))


def load_faculty_directory() -> dict[str, dict[str, Any]]:
    """Load data/faculty_directory.json indexed by lowercase canonical name and aliases."""
    if not FACULTY_DIRECTORY_PATH.exists():
        return {}
    try:
        raw = json.loads(FACULTY_DIRECTORY_PATH.read_text(encoding="utf-8"))
        lookup: dict[str, dict[str, Any]] = {}
        for m in raw.get("members", []):
            canonical = m.get("canonical_name", "").strip()
            if canonical:
                lookup[canonical.lower()] = m
            for alias in m.get("aliases", []):
                if alias.strip():
                    lookup[alias.strip().lower()] = m
        return lookup
    except Exception:
        return {}


def load_queue(csv_path: Path = QUEUE_CSV_PATH) -> pd.DataFrame:
    """Load the ACU pharmaceutics queue CSV preserving Facebook-only columns safely."""
    df = pd.read_csv(csv_path, dtype=str, keep_default_na=False)
    for col in QUEUE_COLUMNS:
        if col not in df.columns:
            df[col] = ""
    return df[QUEUE_COLUMNS].copy()


def save_queue(df: pd.DataFrame, csv_path: Path = QUEUE_CSV_PATH) -> None:
    """Write the Facebook-only queue CSV back cleanly using UTF-8 encoding."""
    cols = [c for c in QUEUE_COLUMNS if c in df.columns]
    try:
        df[cols].to_csv(csv_path, index=False, encoding="utf-8")
    except PermissionError:
        alt_path = csv_path.with_name(csv_path.stem + "_updated.csv")
        df[cols].to_csv(alt_path, index=False, encoding="utf-8")
        get_logger("config").warning(
            "Could not overwrite %s (locked by another app like Excel). Saved updated queue to %s — close Excel and replace it.",
            csv_path.name,
            alt_path.name,
        )


def load_weekly_queue(csv_path: Path = WEEKLY_QUEUE_CSV_PATH) -> pd.DataFrame:
    """Load the unified 6-pathway weekly editorial schedule CSV safely."""
    df = pd.read_csv(csv_path, dtype=str, keep_default_na=False)
    for col in WEEKLY_QUEUE_COLUMNS:
        if col not in df.columns:
            df[col] = ""
    return df[WEEKLY_QUEUE_COLUMNS].copy()


def save_weekly_queue(df: pd.DataFrame, csv_path: Path = WEEKLY_QUEUE_CSV_PATH) -> None:
    """Write the unified 6-pathway weekly editorial schedule CSV cleanly."""
    cols = [c for c in WEEKLY_QUEUE_COLUMNS if c in df.columns]
    df[cols].to_csv(csv_path, index=False, encoding="utf-8")


def normalize_doi(raw_doi: str) -> str:
    """Extract clean bare DOI (e.g. '10.1016/j.ijpharm.2026.127490') or return empty string."""
    if not raw_doi:
        return ""
    val = str(raw_doi).strip()
    if not val or val.lower().startswith("pending"):
        return ""
    val = re.sub(r"^https?://(dx\.)?doi\.org/", "", val, flags=re.IGNORECASE).strip()
    val = re.sub(r"^doi:\s*", "", val, flags=re.IGNORECASE).strip()
    if re.match(r"^10\.\d{4,9}/\S+$", val):
        return val
    return ""


def canonical_paper_url(doi: str, link: str) -> str:
    clean_doi = normalize_doi(doi)
    if clean_doi:
        return f"https://doi.org/{clean_doi}"
    cleaned_link = str(link or "").strip()
    if cleaned_link.startswith("http"):
        return cleaned_link
    return ""


def extract_pmid(link: str) -> str:
    if not link:
        return ""
    m = re.search(r"pubmed\.ncbi\.nlm\.nih\.gov/(\d+)", str(link))
    return m.group(1) if m else ""


def parse_researchers_and_degrees(researchers_str: str, degrees_str: str) -> list[dict[str, str]]:
    """Pair each ACU researcher with their verified title from faculty_directory.json (with CSV fallback)."""
    directory = load_faculty_directory()
    names = [n.strip() for n in str(researchers_str or "").split(";") if n.strip()]
    raw_degrees = [d.strip() for d in str(degrees_str or "").split(";") if d.strip()]

    entries: list[dict[str, str]] = []
    for idx, name in enumerate(names):
        member = directory.get(name.lower())
        if member:
            canonical = member["canonical_name"]
            prefix = member["prefix"]
            role = member["academic_title"]
            deg = member["degree_label"]
            orcid = member.get("orcid", "")
            photo = member.get("photo", "")
        else:
            canonical = name
            photo = ""
            if idx < len(raw_degrees):
                deg = raw_degrees[idx]
            elif len(raw_degrees) == 1:
                deg = raw_degrees[0]
            else:
                deg = "Ph.D."

            deg_lower = deg.lower()
            if "associate professor" in deg_lower:
                prefix = "Assoc. Prof."
                role = "Associate Professor of Pharmaceutics"
            elif "assistant lecturer" in deg_lower:
                prefix = "Asst. Lect."
                role = "Assistant Lecturer of Pharmaceutics"
            elif "ass. prof" in deg_lower or "assistant professor" in deg_lower or "lecturer" in deg_lower:
                prefix = "Ass. Prof."
                role = "Assistant Professor of Pharmaceutics"
            elif "professor" in deg_lower:
                prefix = "Prof."
                role = "Professor of Pharmaceutics"
            else:
                prefix = "Ass. Prof."
                role = deg or "Assistant Professor of Pharmaceutics"
            orcid = ""

        name_parts = [p for p in canonical.split() if p]
        initials = (
            (name_parts[0][0] + name_parts[-1][0]).upper()
            if len(name_parts) >= 2
            else canonical[:2].upper()
        )

        entries.append(
            {
                "name": canonical,
                "degree": deg,
                "prefix": prefix,
                "role": role,
                "titled_name": f"{prefix} {canonical}",
                "surname": name_parts[-1] if name_parts else canonical,
                "initials": initials,
                "orcid": orcid,
                "photo": photo,
            }
        )
    return entries


def format_authors_natural(entries: Iterable[dict[str, str]]) -> str:
    titled = [e["titled_name"] for e in entries]
    if not titled:
        return "ACU Pharmaceutics Faculty"
    if len(titled) == 1:
        return titled[0]
    if len(titled) == 2:
        return f"{titled[0]} and {titled[1]}"
    return ", ".join(titled[:-1]) + f", and {titled[-1]}"


def parse_planned_date(date_str: str) -> datetime | None:
    """Parse M/D/YYYY or YYYY-MM-DD dates from the queue CSV."""
    raw = str(date_str or "").strip()
    if not raw:
        return None
    for fmt in ("%m/%d/%Y", "%Y-%m-%d", "%d/%m/%Y"):
        try:
            return datetime.strptime(raw, fmt)
        except ValueError:
            continue
    return None


_MONTH_ABBR_MAP = {
    "jan": 1, "feb": 2, "mar": 3, "apr": 4, "may": 5, "jun": 6,
    "jul": 7, "aug": 8, "sep": 9, "oct": 10, "nov": 11, "dec": 12,
}


def parse_pub_date_num(raw_date: str, year_val: int) -> tuple[int, int]:
    """Parse publication date into (YYYYMMDD, specificity).

    Specificity: 3=day, 2=month, 1=year, 0=none.
    Handles ISO YYYY-MM-DD, YYYY-MM, day-first D/M/YYYY, YY-Mon (e.g. '26-Jan', '25-Oct'),
    embedded D/M/YYYY (e.g. 'Accepted 25/11/2026'), and bare YYYY fallback.
    """
    s = (raw_date or "").strip()
    if s:
        # 1. ISO YYYY-MM-DD
        m = re.match(r"^(\d{4})-(\d{1,2})-(\d{1,2})", s)
        if m:
            y, mo, d = int(m.group(1)), int(m.group(2)), int(m.group(3))
            if 1 <= mo <= 12 and 1 <= d <= 31:
                return (y * 10000 + mo * 100 + d, 3)
        # 2. ISO YYYY-MM
        m = re.match(r"^(\d{4})-(\d{1,2})$", s)
        if m:
            y, mo = int(m.group(1)), int(m.group(2))
            if 1 <= mo <= 12:
                return (y * 10000 + mo * 100 + 1, 2)
        # 3. D/M/YYYY (explicit day-first; e.g. 1/10/2026 = 1 Oct 2026, 13/10/2026)
        m = re.match(r"^(\d{1,2})/(\d{1,2})/(\d{4})$", s)
        if m:
            d, mo, y = int(m.group(1)), int(m.group(2)), int(m.group(3))
            if 1 <= mo <= 12 and 1 <= d <= 31:
                return (y * 10000 + mo * 100 + d, 3)
        # 4. YY-Mon (e.g. '26-Jan', '25-Oct' where left digits match year_val % 100) or DD-Mon
        m = re.match(r"^(\d{1,2})-([A-Za-z]{3,9})$", s)
        if m and year_val > 0:
            num, mon_txt = int(m.group(1)), m.group(2).lower()[:3]
            mo = _MONTH_ABBR_MAP.get(mon_txt, 0)
            if mo:
                if num == (year_val % 100):
                    return (year_val * 10000 + mo * 100 + 1, 2)
                if 1 <= num <= 31:
                    return (year_val * 10000 + mo * 100 + num, 3)
        # 5. Embedded D/M/YYYY (e.g. 'Accepted 25/11/2026')
        m = re.search(r"(\d{1,2})/(\d{1,2})/(\d{4})", s)
        if m:
            d, mo, y = int(m.group(1)), int(m.group(2)), int(m.group(3))
            if 1 <= mo <= 12 and 1 <= d <= 31:
                return (y * 10000 + mo * 100 + d, 3)
    if year_val > 0:
        return (year_val * 10000 + 101, 1)
    return (0, 0)


def sort_papers_newest_first(
    df: pd.DataFrame,
    enriched_map: dict[str, Any] | None = None,
) -> pd.DataFrame:
    """Return a copy of the papers queue sorted strictly newest-to-oldest by publication date.

    Preserves every paper's stable Post_ID. Uses the more specific date between CSV Pub_Date
    and enriched_papers.json publication_date, breaking ties by Year, IF (desc), and Post_ID (desc).
    """
    if enriched_map is None:
        enriched_map = {}
        if ENRICHED_PAPERS_PATH.exists():
            try:
                enriched_map = json.loads(ENRICHED_PAPERS_PATH.read_text(encoding="utf-8"))
            except Exception:
                enriched_map = {}

    sort_keys: list[tuple[int, int, float, int, int]] = []
    for row_idx, (_, r) in enumerate(df.iterrows()):
        pid = str(r.get("Post_ID", "")).strip().upper()
        year_raw = str(r.get("Year", "")).strip()
        year_val = int(year_raw[:4]) if year_raw[:4].isdigit() else 0
        csv_date_num, csv_spec = parse_pub_date_num(str(r.get("Pub_Date", "")), year_val)
        enr = enriched_map.get(pid) or {}
        enr_date_num, enr_spec = parse_pub_date_num(
            str(enr.get("publication_date", "") or enr.get("pub_date", "")), year_val
        )
        if enr_spec > csv_spec or (enr_spec == csv_spec and enr_date_num > csv_date_num):
            pub_date_num = enr_date_num
        else:
            pub_date_num = csv_date_num

        if_raw = str(r.get("IF", "")).strip()
        try:
            if_val = float(if_raw)
        except ValueError:
            if_val = -1.0

        pid_num = int(pid.split("-")[1]) if "-" in pid and pid.split("-")[1].isdigit() else 0
        sort_keys.append((-pub_date_num, -year_val, -if_val, -pid_num, row_idx))

    out = df.copy()
    order = [idx for *_, idx in sorted(sort_keys)]
    return out.iloc[order].reset_index(drop=True)
