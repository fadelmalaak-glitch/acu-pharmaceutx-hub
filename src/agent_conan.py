"""Agent Conan — Automated Monthly ACU Pharmaceutics Literature Detective.

Runs automatically on the 1st of every month forever via GitHub Actions (zero PC, $0 cost).
Scans OpenAlex (ORCID + ACU affiliation), Crossref (ACU affiliation), and PubMed E-utilities
for brand-new publications by the 25 active ACU Pharmaceutics members ONLY (departed faculty excluded).

For every verified new publication:
  1. Deduplicates strictly against acu_pharmaceutics_queue.csv by normalized DOI and title similarity.
  2. Tags primary pathway as P02 (Research Spotlight) plus secondary pathway affinity (P01 / P03).
  3. Appends to acu_pharmaceutics_queue.csv with Approval_Status = PENDING_APPROVAL (Human Approval Gate).
  4. Runs enrich_papers.py -> draft_posts.py -> generate_visuals.py (unless --no-render) ->
     sync_schedule.py -> review_dashboard.py for ONLY the newly added Post_IDs.
  5. Persists audit records in data/conan_discoveries.json and writes output/conan_monthly_report.md
     for instant GitHub Issue notification & mobile review.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

import pandas as pd
import requests

from config import (
    DATA_DIR,
    FACULTY_DIRECTORY_PATH,
    OUTPUT_DIR,
    QUEUE_COLUMNS,
    QUEUE_CSV_PATH,
    ROOT_DIR,
    cairo_now,
    ensure_dirs,
    get_logger,
    load_queue,
    normalize_doi,
    save_queue,
)

logger = get_logger("agent_conan")

REQUEST_TIMEOUT = 20
MAILTO = os.getenv("CROSSREF_MAILTO", "pharmaceutics@acu.edu.eg")
PUBMED_EMAIL = os.getenv("PUBMED_EMAIL", MAILTO)
USER_AGENT = f"ACU-PharmaceutX-Conan/1.0 (mailto:{MAILTO})"

CONAN_DISCOVERIES_PATH = DATA_DIR / "conan_discoveries.json"
CONAN_REPORT_PATH = OUTPUT_DIR / "conan_monthly_report.md"

SKIP_WORK_TYPES = {
    "erratum",
    "corrigendum",
    "retraction",
    "paratext",
    "dataset",
    "component",
    "peer-review",
    "editorial-note",
}

ACU_AFFIL_KEYWORDS = ("ahram canadian", "ahram-canadian", "acu.edu.eg")

P01_KEYWORDS = (
    "artificial intelligence",
    "machine learning",
    "deep learning",
    "generative",
    "bayesian",
    "3d print",
    "3d-print",
    "additive manufacturing",
    "microneedle",
    "long-acting injectable",
    "long acting injectable",
    "in silico",
    "personalized medicine",
)

P03_KEYWORDS = (
    "hplc",
    "zetasizer",
    "differential scanning calorimetry",
    "x-ray diffraction",
    "ftir",
    "infrared spectroscopy",
    "validation",
    "analytical method",
    "chromatograph",
    "characterization",
)


def _session() -> requests.Session:
    s = requests.Session()
    s.headers.update({"User-Agent": USER_AGENT, "Accept": "application/json"})
    return s


def _norm_text(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", (s or "").lower()).strip()


def _title_tokens(s: str) -> set[str]:
    stop = {"the", "a", "an", "of", "in", "on", "for", "to", "and", "or", "with", "as", "by", "from", "at", "via"}
    return {t for t in _norm_text(s).split() if len(t) >= 3 and t not in stop}


def _titles_match(a: str, b: str) -> bool:
    na, nb = _norm_text(a), _norm_text(b)
    if not na or not nb:
        return False
    if na == nb:
        return True
    ta, tb = _title_tokens(a), _title_tokens(b)
    if len(ta) >= 6 and len(tb) >= 6:
        inter = len(ta & tb)
        union = len(ta | tb)
        if union and (inter / union) >= 0.85:
            return True
    return False


def _is_acu_affiliation(affil_text: str) -> bool:
    low = (affil_text or "").lower()
    if any(k in low for k in ACU_AFFIL_KEYWORDS):
        return True
    return bool(re.search(r"\bacu\b", low) and "pharmacy" in low)


def _norm_orcid(raw: str) -> str:
    if not raw:
        return ""
    m = re.search(r"(\d{4}-\d{4}-\d{4}-[\dX]{3}[\dX])", raw, flags=re.IGNORECASE)
    return m.group(1).upper() if m else ""


def load_active_roster() -> list[dict[str, Any]]:
    """Load ONLY the 25 active ACU Pharmaceutics members (members + teaching_assistants)."""
    raw = json.loads(FACULTY_DIRECTORY_PATH.read_text(encoding="utf-8"))
    roster: list[dict[str, Any]] = []
    for m in raw.get("members", []):
        roster.append(
            {
                "canonical_name": m["canonical_name"].strip(),
                "degree_label": m.get("degree_label", "Ph.D.").strip(),
                "prefix": m.get("prefix", "").strip(),
                "orcid": _norm_orcid(m.get("orcid", "")),
                "names": [m["canonical_name"].strip()] + [a.strip() for a in m.get("aliases", []) if a.strip()],
            }
        )
    for t in raw.get("teaching_assistants", []):
        cname = t["canonical_name"].strip()
        roster.append(
            {
                "canonical_name": cname,
                "degree_label": t.get("degree_label", "B.Pharm.").strip(),
                "prefix": t.get("prefix", "").strip(),
                "orcid": _norm_orcid(t.get("orcid", "")),
                "names": [cname] + [a.strip() for a in t.get("aliases", []) if a.strip()],
            }
        )
    return roster


def _author_name_matches(cand_name: str, known_name: str) -> bool:
    """Match normalized surname + given-name or matching first initial."""
    c_parts = _norm_text(cand_name).split()
    k_parts = _norm_text(known_name).split()
    if len(c_parts) < 2 or len(k_parts) < 2:
        return False
    # Exact surname or compound hyphen-free tail match (e.g. 'abuelenin' vs 'abu el enin')
    c_tail = c_parts[-1]
    k_tail = k_parts[-1]
    c_tail2 = "".join(c_parts[-2:]) if len(c_parts) >= 3 else c_tail
    k_tail2 = "".join(k_parts[-2:]) if len(k_parts) >= 3 else k_tail
    surname_ok = (c_tail == k_tail) or (len(k_tail) >= 5 and (c_tail2 == k_tail or k_tail2 == c_tail))
    if not surname_ok:
        return False
    c_first, k_first = c_parts[0], k_parts[0]
    if c_first == k_first:
        return True
    if len(c_first) == 1 and k_first.startswith(c_first):
        return True
    if len(k_first) == 1 and c_first.startswith(k_first):
        return True
    # Allow minor transliteration mismatch only if second given name also matches (e.g. Shaymaa / Shaimaa)
    if c_first[:3] == k_first[:3] and len(c_parts) >= 3 and len(k_parts) >= 3:
        if c_parts[1][:3] == k_parts[1][:3]:
            return True
    return False


def match_active_authors(
    authors: list[dict[str, Any]],
    roster: list[dict[str, Any]],
    paper_has_acu_affil: bool,
) -> list[dict[str, Any]]:
    """Return active ACU Pharmaceutics members matched on this candidate paper."""
    matched: list[dict[str, Any]] = []
    seen_canonical: set[str] = set()

    for auth in authors:
        a_orcid = _norm_orcid(auth.get("orcid", ""))
        a_name = auth.get("name", "")
        a_affil = auth.get("affiliation", "")
        affil_ok = paper_has_acu_affil or _is_acu_affiliation(a_affil)

        for member in roster:
            cname = member["canonical_name"]
            if cname in seen_canonical:
                continue
            orcid_affil_ok = (not a_affil) or _is_acu_affiliation(a_affil)
            if a_orcid and member["orcid"] and a_orcid == member["orcid"] and orcid_affil_ok:
                matched.append(member)
                seen_canonical.add(cname)
                break
            if affil_ok and a_name:
                if any(_author_name_matches(a_name, kn) for kn in member["names"]):
                    matched.append(member)
                    seen_canonical.add(cname)
                    break

    return matched


def _parse_openalex_work(w: dict[str, Any], from_acu_query: bool) -> dict[str, Any] | None:
    wtype = (w.get("type") or "").lower()
    if wtype in SKIP_WORK_TYPES:
        return None
    title = (w.get("title") or "").strip()
    if not title or len(title) < 12:
        return None
    doi = normalize_doi(w.get("doi") or "")
    primary_loc = w.get("primary_location") or {}
    source_info = primary_loc.get("source") or {}
    journal = (source_info.get("display_name") or "").strip()
    pub_date = (w.get("publication_date") or "").strip()
    year = str(w.get("publication_year") or (pub_date[:4] if pub_date else "")).strip()
    link = f"https://doi.org/{doi}" if doi else (primary_loc.get("landing_page_url") or w.get("id") or "")

    authors: list[dict[str, Any]] = []
    paper_acu_affil = from_acu_query
    for ash in w.get("authorships", []):
        au = ash.get("author") or {}
        insts = " ".join((i.get("display_name") or "") for i in ash.get("institutions", []))
        raw_affs = " ".join(ash.get("raw_affiliation_strings", []) or [])
        aff_str = f"{insts} {raw_affs}".strip()
        if _is_acu_affiliation(aff_str):
            paper_acu_affil = True
        authors.append(
            {
                "name": au.get("display_name") or "",
                "orcid": au.get("orcid") or "",
                "affiliation": aff_str,
            }
        )

    return {
        "source": "openalex",
        "title": title,
        "doi": doi,
        "journal": journal,
        "pub_date": pub_date,
        "year": year,
        "link": link,
        "type": wtype,
        "authors": authors,
        "paper_has_acu_affil": paper_acu_affil,
    }


def _get_with_retry(
    sess: requests.Session,
    url: str,
    params: dict[str, Any],
    timeout: int = REQUEST_TIMEOUT,
    attempts: int = 2,
) -> requests.Response:
    """HTTP GET with a short backoff retry for transient DNS/network blips."""
    last_exc: Exception | None = None
    for attempt in range(1, attempts + 1):
        try:
            return sess.get(url, params=params, timeout=timeout)
        except requests.RequestException as exc:
            last_exc = exc
            if attempt < attempts:
                time.sleep(1.5)
    assert last_exc is not None
    raise last_exc


def scan_openalex_orcids(sess: requests.Session, roster: list[dict[str, Any]], since: str) -> list[dict[str, Any]]:
    candidates: list[dict[str, Any]] = []
    orcid_members = [m for m in roster if m["orcid"]]
    logger.info("Conan OpenAlex ORCID scan: checking %d active members since %s...", len(orcid_members), since)
    for m in orcid_members:
        try:
            resp = _get_with_retry(
                sess,
                "https://api.openalex.org/works",
                params={
                    "filter": f"author.orcid:https://orcid.org/{m['orcid']},from_publication_date:{since}",
                    "per-page": 25,
                    "mailto": MAILTO,
                },
                timeout=REQUEST_TIMEOUT,
                attempts=2,
            )
            if resp.status_code == 200:
                for w in resp.json().get("results", []):
                    parsed = _parse_openalex_work(w, from_acu_query=False)
                    if parsed:
                        candidates.append(parsed)
            else:
                logger.warning("OpenAlex ORCID %s returned HTTP %s", m["orcid"], resp.status_code)
        except Exception as exc:
            logger.warning("OpenAlex ORCID lookup failed for %s: %s", m["canonical_name"], exc)
        time.sleep(0.25)
    return candidates


def scan_openalex_institution(sess: requests.Session, since: str) -> list[dict[str, Any]]:
    candidates: list[dict[str, Any]] = []
    logger.info("Conan OpenAlex ACU affiliation scan since %s...", since)
    try:
        resp = _get_with_retry(
            sess,
            "https://api.openalex.org/works",
            params={
                "filter": f"raw_affiliation_strings.search:Ahram Canadian University,from_publication_date:{since}",
                "per-page": 50,
                "mailto": MAILTO,
            },
            timeout=REQUEST_TIMEOUT,
            attempts=2,
        )
        if resp.status_code == 200:
            for w in resp.json().get("results", []):
                parsed = _parse_openalex_work(w, from_acu_query=True)
                if parsed:
                    candidates.append(parsed)
        else:
            logger.warning("OpenAlex institution scan returned HTTP %s", resp.status_code)
    except Exception as exc:
        logger.warning("OpenAlex institution scan failed: %s", exc)
    time.sleep(0.3)
    return candidates


def scan_crossref_affiliation(sess: requests.Session, since: str) -> list[dict[str, Any]]:
    candidates: list[dict[str, Any]] = []
    logger.info("Conan Crossref ACU affiliation scan since %s...", since)
    try:
        resp = sess.get(
            "https://api.crossref.org/works",
            params={
                "query.affiliation": "Ahram Canadian University",
                "filter": f"from-pub-date:{since}",
                "rows": 50,
                "mailto": MAILTO,
            },
            timeout=REQUEST_TIMEOUT,
        )
        if resp.status_code != 200:
            logger.warning("Crossref affiliation scan returned HTTP %s", resp.status_code)
            return candidates

        for it in resp.json().get("message", {}).get("items", []):
            wtype = (it.get("type") or "").lower()
            if wtype in SKIP_WORK_TYPES:
                continue
            titles = it.get("title") or []
            title = (titles[0] if titles else "").strip()
            if not title or len(title) < 12:
                continue
            doi = normalize_doi(it.get("DOI") or "")
            containers = it.get("container-title") or []
            journal = (containers[0] if containers else "").strip()
            issued = (it.get("issued") or {}).get("date-parts") or [[]]
            parts = issued[0] if issued else []
            year = str(parts[0]) if parts else ""
            if len(parts) >= 3:
                pub_date = f"{parts[0]:04d}-{parts[1]:02d}-{parts[2]:02d}"
            elif len(parts) == 2:
                pub_date = f"{parts[0]:04d}-{parts[1]:02d}"
            else:
                pub_date = year

            authors: list[dict[str, Any]] = []
            has_acu = False
            for a in it.get("author", []):
                name = f"{a.get('given', '')} {a.get('family', '')}".strip()
                affs = " ".join((af.get("name") or "") for af in (a.get("affiliation") or []))
                if _is_acu_affiliation(affs):
                    has_acu = True
                authors.append({"name": name, "orcid": a.get("ORCID") or "", "affiliation": affs})

            # Keep only papers with explicit ACU affiliation text on at least one author
            if not has_acu:
                continue

            candidates.append(
                {
                    "source": "crossref",
                    "title": title,
                    "doi": doi,
                    "journal": journal,
                    "pub_date": pub_date,
                    "year": year,
                    "link": f"https://doi.org/{doi}" if doi else (it.get("URL") or ""),
                    "type": wtype,
                    "authors": authors,
                    "paper_has_acu_affil": has_acu,
                }
            )
    except Exception as exc:
        logger.warning("Crossref affiliation scan failed: %s", exc)
    time.sleep(0.3)
    return candidates


def scan_pubmed_affiliation(sess: requests.Session, since: str) -> list[dict[str, Any]]:
    candidates: list[dict[str, Any]] = []
    since_pm = since.replace("-", "/")
    logger.info("Conan PubMed ACU affiliation scan since %s...", since_pm)
    try:
        search_resp = sess.get(
            "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi",
            params={
                "db": "pubmed",
                "term": f'("Ahram Canadian University"[Affiliation]) AND ("{since_pm}"[dp] : "3000"[dp])',
                "retmax": 50,
                "retmode": "json",
                "email": PUBMED_EMAIL,
            },
            timeout=REQUEST_TIMEOUT,
        )
        if search_resp.status_code != 200:
            logger.warning("PubMed esearch returned HTTP %s", search_resp.status_code)
            return candidates
        id_list = search_resp.json().get("esearchresult", {}).get("idlist", [])
        if not id_list:
            return candidates
        time.sleep(0.35)
        sum_resp = sess.get(
            "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi",
            params={"db": "pubmed", "id": ",".join(id_list), "retmode": "json", "email": PUBMED_EMAIL},
            timeout=REQUEST_TIMEOUT,
        )
        if sum_resp.status_code != 200:
            logger.warning("PubMed esummary returned HTTP %s", sum_resp.status_code)
            return candidates
        result = sum_resp.json().get("result", {})
        for pmid in id_list:
            rec = result.get(pmid) or {}
            title = (rec.get("title") or "").strip().rstrip(".")
            if not title or len(title) < 12:
                continue
            doi = ""
            for aid in rec.get("articleids", []):
                if aid.get("idtype") == "doi":
                    doi = normalize_doi(aid.get("value") or "")
                    break
            pub_date = (rec.get("sortpubdate") or rec.get("pubdate") or "").split()[0].replace("/", "-")
            year = pub_date[:4] if len(pub_date) >= 4 else ""
            authors = [{"name": a.get("name") or "", "orcid": "", "affiliation": "Ahram Canadian University"} for a in rec.get("authors", [])]
            candidates.append(
                {
                    "source": "pubmed",
                    "title": title,
                    "doi": doi,
                    "journal": (rec.get("fulljournalname") or rec.get("source") or "").strip(),
                    "pub_date": pub_date,
                    "year": year,
                    "link": f"https://doi.org/{doi}" if doi else f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/",
                    "type": "journal-article",
                    "authors": authors,
                    "paper_has_acu_affil": True,
                }
            )
    except Exception as exc:
        logger.warning("PubMed scan failed: %s", exc)
    time.sleep(0.35)
    return candidates


def classify_secondary_pathway(title: str) -> str:
    """Primary pathway is always P02 (Research Spotlight); tag optional secondary editorial affinity."""
    low = (title or "").lower()
    if any(k in low for k in P01_KEYWORDS):
        return "P01 (Future Frontiers)"
    if any(k in low for k in P03_KEYWORDS):
        return "P03 (Learning 101 & Lab Instruments)"
    return "P02 (Research Spotlight)"


def _next_post_id_start(df: pd.DataFrame) -> int:
    max_num = 0
    for val in df["Post_ID"]:
        m = re.match(r"PHX-(\d+)", str(val).strip(), flags=re.IGNORECASE)
        if m:
            max_num = max(max_num, int(m.group(1)))
    return max_num + 1


def _load_discoveries() -> list[dict[str, Any]]:
    if not CONAN_DISCOVERIES_PATH.exists():
        return []
    try:
        data = json.loads(CONAN_DISCOVERIES_PATH.read_text(encoding="utf-8"))
        return data if isinstance(data, list) else []
    except Exception:
        return []


def _write_github_output(kv: dict[str, str]) -> None:
    gh_out = os.getenv("GITHUB_OUTPUT", "").strip()
    if not gh_out:
        return
    with Path(gh_out).open("a", encoding="utf-8") as fh:
        for k, v in kv.items():
            clean_v = str(v).replace("\n", " ").strip()
            fh.write(f"{k}={clean_v}\n")


def _write_report(
    since: str,
    dry_run: bool,
    total_raw: int,
    new_records: list[dict[str, Any]],
    repo_slug: str,
) -> Path:
    now_str = cairo_now().strftime("%Y-%m-%d %H:%M %Z")
    mode_tag = "DRY-RUN" if dry_run else "LIVE MONTHLY SCAN"
    lines = [
        f"## Agent Conan — Monthly ACU Literature Detective ({mode_tag})",
        "",
        f"- **Scan Timestamp:** {now_str}",
        f"- **Publication Window:** Since `{since}`",
        f"- **Sources Scanned:** OpenAlex (12 ORCIDs + ACU affiliation), Crossref (ACU affiliation), PubMed E-utilities (ACU affiliation)",
        f"- **Raw Candidates Inspected:** {total_raw}",
        f"- **New Verified ACU Pharmaceutics Papers:** **{len(new_records)}**",
        "",
    ]

    if not new_records:
        lines.append("No brand-new deduplicated publications from active ACU Pharmaceutics members were found since the previous scan. Your database is 100% up to date.")
    else:
        lines.extend(
            [
                "### Newly Discovered Publications",
                "| Post ID | Year | Title | ACU Authors | Pathway | DOI |",
                "|---|---|---|---|---|---|",
            ]
        )
        for rec in new_records:
            doi_md = f"[DOI](https://doi.org/{rec['doi']})" if rec.get("doi") else "n/a"
            lines.append(
                f"| **{rec['post_id']}** | {rec['year']} | {rec['title']} | {rec['researchers']} | {rec['secondary_pathway']} | {doi_md} |"
            )

        if not dry_run:
            lines.extend(["", "---", "", "### Next Steps", "- All new papers were added to `acu_pharmaceutics_queue.csv` and `acu_pharmaceutics_queue.xlsx` with status **`PENDING_APPROVAL`** (Human Approval Gate enforced).", "- **Pathway 02 (`Research Spotlight`)** in the next automated 12-post weekly batch will prioritize these newest discoveries automatically.", ""])
            for rec in new_records:
                img_url = f"https://github.com/{repo_slug}/blob/main/output/images/{rec['post_id']}_facebook_hd.jpg?raw=true"
                lines.append(f"#### {rec['post_id']} — {rec['title']}")
                lines.append(f"![{rec['post_id']} Preview]({img_url})")
                lines.append("")

    CONAN_REPORT_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")
    logger.info("Wrote Agent Conan report -> %s", CONAN_REPORT_PATH)
    return CONAN_REPORT_PATH


def main() -> None:
    parser = argparse.ArgumentParser(description="Agent Conan — Monthly ACU Pharmaceutics Literature Detective.")
    parser.add_argument("--dry-run", action="store_true", help="Scan & report without modifying CSV/Excel or rendering visuals.")
    parser.add_argument("--since", default="", help="Start publication date YYYY-MM-DD (overrides --lookback-days).")
    parser.add_argument("--lookback-days", type=int, default=180, help="Default rolling lookback days (default: 180 to catch delayed indexing).")
    parser.add_argument("--max-new", type=int, default=10, help="Maximum new papers to ingest in a single monthly run.")
    parser.add_argument("--no-render", action="store_true", help="Skip Playwright HD card rendering (for Stage-1 cloud step).")
    args = parser.parse_args()

    ensure_dirs()
    since = args.since.strip() or (datetime.now(timezone.utc) - timedelta(days=args.lookback_days)).strftime("%Y-%m-%d")

    roster = load_active_roster()
    df = load_queue()
    existing_dois = {normalize_doi(d) for d in df["DOI"] if normalize_doi(d)}
    existing_titles = [str(t).strip() for t in df["Title"] if str(t).strip()]

    sess = _session()
    raw_candidates: list[dict[str, Any]] = []
    raw_candidates.extend(scan_openalex_orcids(sess, roster, since))
    raw_candidates.extend(scan_openalex_institution(sess, since))
    raw_candidates.extend(scan_crossref_affiliation(sess, since))
    raw_candidates.extend(scan_pubmed_affiliation(sess, since))
    logger.info("Conan collected %d raw candidate records across 4 scholarly feeds.", len(raw_candidates))

    # Deduplicate across feeds & filter to active ACU Pharmaceutics members only
    seen_dois: set[str] = set()
    seen_titles: list[str] = []
    discoveries: list[dict[str, Any]] = []

    # Sort newest first so freshest publications take priority if capped by --max-new
    raw_candidates.sort(key=lambda c: (c.get("year") or "0000", c.get("pub_date") or ""), reverse=True)

    for cand in raw_candidates:
        doi = cand.get("doi") or ""
        title = cand.get("title") or ""
        if doi and doi in existing_dois:
            continue
        if any(_titles_match(title, et) for et in existing_titles):
            continue
        if doi and doi in seen_dois:
            continue
        if any(_titles_match(title, st) for st in seen_titles):
            continue

        matched_members = match_active_authors(cand.get("authors", []), roster, cand.get("paper_has_acu_affil", False))
        if not matched_members:
            continue

        if doi:
            seen_dois.add(doi)
        seen_titles.append(title)

        researchers_str = "; ".join(m["canonical_name"] for m in matched_members)
        degrees_str = "; ".join(m["degree_label"] for m in matched_members)
        secondary_pathway = classify_secondary_pathway(title)

        discoveries.append(
            {
                "source": cand["source"],
                "title": title,
                "doi": doi,
                "journal": cand.get("journal", ""),
                "pub_date": cand.get("pub_date", ""),
                "year": cand.get("year", ""),
                "link": cand.get("link", ""),
                "researchers": researchers_str,
                "dept_count": len(matched_members),
                "joint_paper": "Yes" if len(matched_members) >= 2 else "No",
                "degrees": degrees_str,
                "primary_pathway": "P02",
                "secondary_pathway": secondary_pathway,
            }
        )
        if len(discoveries) >= args.max_new:
            break

    logger.info("Conan verified %d brand-new ACU Pharmaceutics publication(s).", len(discoveries))
    next_num = _next_post_id_start(df)
    for idx, d in enumerate(discoveries):
        d["post_id"] = f"PHX-{next_num + idx:03d}" if not args.dry_run else f"NEW-{idx + 1:02d}"
        logger.info("  [%s] %s | %s | %s | %s", d["post_id"], d["year"], d["secondary_pathway"], d["researchers"], d["title"][:90])

    repo_slug = os.getenv("GITHUB_REPOSITORY", "fadelmalaak-glitch/acu-pharmaceutx-hub").strip()

    if args.dry_run or not discoveries:
        _write_report(since, args.dry_run, len(raw_candidates), discoveries, repo_slug)
        _write_github_output(
            {
                "new_count": str(len(discoveries)) if not args.dry_run else "0",
                "new_ids": "",
                "issue_title": "",
            }
        )
        return

    # Append verified new papers to acu_pharmaceutics_queue.csv (strict PENDING_APPROVAL gate)
    new_rows = []
    for d in discoveries:
        new_rows.append(
            {
                "Post_ID": d["post_id"],
                "Researchers": d["researchers"],
                "Department_Authors_Count": str(d["dept_count"]),
                "Joint_Paper": d["joint_paper"],
                "Degrees": d["degrees"],
                "Title": d["title"],
                "IF": "",
                "Quartile": "",
                "Journal": d["journal"],
                "Pub_Date": d["pub_date"],
                "Year": d["year"],
                "DOI": d["doi"],
                "Link": d["link"],
                "Planned_Publish_Date": "",
                "Approval_Status": "PENDING_APPROVAL",
                "Facebook_Caption": "",
                "Image_Path": "",
                "FB_Post_ID": "",
            }
        )

    df_updated = pd.concat([df, pd.DataFrame(new_rows, columns=QUEUE_COLUMNS)], ignore_index=True)
    save_queue(df_updated)
    new_ids = [d["post_id"] for d in discoveries]
    logger.info("Appended %d new row(s) to %s: %s", len(new_ids), QUEUE_CSV_PATH.name, ", ".join(new_ids))

    # Persist discovery history
    history = _load_discoveries()
    ts_utc = datetime.now(timezone.utc).isoformat()
    for d in discoveries:
        rec = dict(d)
        rec["discovered_at_utc"] = ts_utc
        history.append(rec)
    CONAN_DISCOVERIES_PATH.write_text(json.dumps(history, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # Run existing pipeline modules for newly discovered IDs ONLY
    src_dir = ROOT_DIR / "src"
    steps = [
        [sys.executable, str(src_dir / "enrich_papers.py"), "--ids", *new_ids],
        [sys.executable, str(src_dir / "draft_posts.py"), "--ids", *new_ids],
    ]
    if not args.no_render:
        steps.append([sys.executable, str(src_dir / "generate_visuals.py"), "--ids", *new_ids, "--force"])
    steps.extend(
        [
            [sys.executable, str(src_dir / "sync_schedule.py")],
            [sys.executable, str(src_dir / "review_dashboard.py")],
        ]
    )
    for cmd in steps:
        logger.info("Running pipeline step: %s", " ".join(Path(c).name if i < 2 else c for i, c in enumerate(cmd)))
        subprocess.run(cmd, check=True)

    _write_report(since, False, len(raw_candidates), discoveries, repo_slug)
    month_tag = cairo_now().strftime("%Y-%m")
    issue_title = f"[Agent Conan] Discovered {len(new_ids)} New ACU Pharmaceutics Paper(s) ({month_tag})"
    _write_github_output(
        {
            "new_count": str(len(new_ids)),
            "new_ids": " ".join(new_ids),
            "issue_title": issue_title,
        }
    )


if __name__ == "__main__":
    main()
