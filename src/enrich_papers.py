"""Enrich ACU Pharmaceutics papers with verified abstracts and metadata.

Sources queried in order:
  1. OpenAlex Works API (DOI lookup, with title fallback when DOI is absent)
  2. Crossref REST API (DOI lookup, JATS XML abstract cleanup)
  3. NCBI PubMed E-utilities (DOI or PMID lookup, XML abstract extraction)

Results are cached in data/enriched_papers.json keyed by Post_ID.
"""

from __future__ import annotations

import argparse
import html
import json
import os
import re
import time
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from typing import Any

import requests

from config import (
    ENRICHED_PAPERS_PATH,
    canonical_paper_url,
    ensure_dirs,
    extract_pmid,
    get_logger,
    load_queue,
    normalize_doi,
    parse_researchers_and_degrees,
)

logger = get_logger("enrich_papers")

REQUEST_TIMEOUT = 15
MAILTO = os.getenv("CROSSREF_MAILTO", "pharmaceutics@acu.edu.eg")
PUBMED_EMAIL = os.getenv("PUBMED_EMAIL", MAILTO)
USER_AGENT = f"ACU-PharmaceutX-Hub/1.0 (mailto:{MAILTO})"


def _session() -> requests.Session:
    s = requests.Session()
    s.headers.update({"User-Agent": USER_AGENT, "Accept": "application/json"})
    return s


def reconstruct_openalex_abstract(inverted_index: dict[str, list[int]] | None) -> str:
    """Reconstruct readable abstract text from OpenAlex abstract_inverted_index."""
    if not inverted_index or not isinstance(inverted_index, dict):
        return ""
    pos_map: dict[int, str] = {}
    for token, positions in inverted_index.items():
        if not isinstance(positions, list):
            continue
        for pos in positions:
            pos_map[int(pos)] = token
    if not pos_map:
        return ""
    words = [pos_map[i] for i in sorted(pos_map.keys())]
    text = " ".join(words)
    return clean_abstract_text(text)


def clean_abstract_text(raw: str) -> str:
    """Strip JATS/HTML tags, decode entities, and normalize whitespace."""
    if not raw:
        return ""
    text = re.sub(r"<[^>]+>", " ", raw)
    text = html.unescape(text)
    text = re.sub(r"^\s*(Abstract|Summary|Background\s*:?\s*)\b", lambda m: m.group(0) if m.group(1).lower().startswith("background") else "", text, flags=re.IGNORECASE)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def fetch_openalex(sess: requests.Session, doi: str, title: str) -> dict[str, Any]:
    """Fetch metadata and abstract from OpenAlex by DOI (or title search if no DOI)."""
    try:
        work: dict[str, Any] | None = None
        if doi:
            url = f"https://api.openalex.org/works/https://doi.org/{doi}"
            resp = sess.get(url, params={"mailto": MAILTO}, timeout=REQUEST_TIMEOUT)
            if resp.status_code == 200:
                work = resp.json()
        elif title:
            url = "https://api.openalex.org/works"
            resp = sess.get(
                url,
                params={"search": title, "per-page": 3, "mailto": MAILTO},
                timeout=REQUEST_TIMEOUT,
            )
            if resp.status_code == 200:
                results = resp.json().get("results", [])
                target_norm = re.sub(r"[^a-z0-9]+", " ", title.lower()).strip()
                for cand in results:
                    cand_title = re.sub(
                        r"[^a-z0-9]+", " ", (cand.get("title") or "").lower()
                    ).strip()
                    if cand_title and (
                        cand_title == target_norm
                        or target_norm[:60] in cand_title
                        or cand_title[:60] in target_norm
                    ):
                        work = cand
                        break

        if not work:
            return {}

        abstract = reconstruct_openalex_abstract(work.get("abstract_inverted_index"))
        authors = [
            a.get("author", {}).get("display_name", "")
            for a in work.get("authorships", [])
            if a.get("author", {}).get("display_name")
        ]
        concepts = [
            c.get("display_name", "")
            for c in work.get("concepts", [])[:8]
            if c.get("display_name")
        ]
        topics = [
            t.get("display_name", "")
            for t in work.get("topics", [])[:5]
            if t.get("display_name")
        ]
        primary_loc = work.get("primary_location") or {}
        source_info = primary_loc.get("source") or {}
        oa_info = work.get("open_access") or {}

        return {
            "source": "openalex",
            "openalex_id": work.get("id", ""),
            "doi": normalize_doi(work.get("doi") or doi),
            "title": work.get("title") or "",
            "publication_date": work.get("publication_date") or "",
            "publication_year": work.get("publication_year"),
            "type": work.get("type") or "",
            "journal": source_info.get("display_name") or "",
            "cited_by_count": work.get("cited_by_count"),
            "is_oa": bool(oa_info.get("is_oa")),
            "oa_url": oa_info.get("oa_url") or primary_loc.get("landing_page_url") or "",
            "authors": authors,
            "keywords": topics or concepts,
            "abstract": abstract,
            "pmid": extract_pmid((work.get("ids") or {}).get("pmid", "")),
        }
    except Exception as exc:
        logger.warning("OpenAlex lookup failed for doi=%s: %s", doi or "(none)", exc)
        return {}


def fetch_crossref(sess: requests.Session, doi: str) -> dict[str, Any]:
    """Fetch metadata and JATS abstract from Crossref by DOI."""
    if not doi:
        return {}
    try:
        url = f"https://api.crossref.org/works/{doi}"
        resp = sess.get(url, params={"mailto": MAILTO}, timeout=REQUEST_TIMEOUT)
        if resp.status_code != 200:
            return {}
        msg = resp.json().get("message", {})
        titles = msg.get("title") or []
        containers = msg.get("container-title") or []
        raw_abstract = msg.get("abstract") or ""
        authors = []
        for a in msg.get("author", []):
            full = " ".join(p for p in [a.get("given", ""), a.get("family", "")] if p).strip()
            if full:
                authors.append(full)
        return {
            "source": "crossref",
            "doi": normalize_doi(msg.get("DOI") or doi),
            "title": titles[0] if titles else "",
            "journal": containers[0] if containers else "",
            "publisher": msg.get("publisher") or "",
            "type": msg.get("type") or "",
            "authors": authors,
            "subjects": msg.get("subject") or [],
            "abstract": clean_abstract_text(raw_abstract),
            "url": msg.get("URL") or "",
        }
    except Exception as exc:
        logger.warning("Crossref lookup failed for doi=%s: %s", doi, exc)
        return {}


def fetch_pubmed(sess: requests.Session, doi: str, pmid_hint: str = "") -> dict[str, Any]:
    """Fetch verified biomedical abstract & MeSH keywords from NCBI PubMed E-utilities."""
    try:
        pmid = pmid_hint
        if not pmid and doi:
            esearch_url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
            r = sess.get(
                esearch_url,
                params={
                    "db": "pubmed",
                    "term": f"{doi}[DOI]",
                    "retmode": "json",
                    "email": PUBMED_EMAIL,
                },
                timeout=REQUEST_TIMEOUT,
            )
            if r.status_code == 200:
                id_list = r.json().get("esearchresult", {}).get("idlist", [])
                if id_list:
                    pmid = id_list[0]

        if not pmid:
            return {}

        efetch_url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"
        r = sess.get(
            efetch_url,
            params={
                "db": "pubmed",
                "id": pmid,
                "retmode": "xml",
                "email": PUBMED_EMAIL,
            },
            timeout=REQUEST_TIMEOUT,
        )
        if r.status_code != 200:
            return {}

        root = ET.fromstring(r.content)
        article = root.find(".//PubmedArticle/MedlineCitation/Article")
        if article is None:
            return {}

        title_el = article.find("ArticleTitle")
        title_text = "".join(title_el.itertext()).strip() if title_el is not None else ""

        abstract_parts: list[str] = []
        for ab_el in article.findall(".//Abstract/AbstractText"):
            label = ab_el.attrib.get("Label", "").strip()
            body = "".join(ab_el.itertext()).strip()
            if body:
                abstract_parts.append(f"{label}: {body}" if label else body)
        abstract = clean_abstract_text(" ".join(abstract_parts))

        journal_el = article.find("Journal/Title")
        journal = journal_el.text.strip() if journal_el is not None and journal_el.text else ""

        keywords = [
            "".join(kw.itertext()).strip()
            for kw in root.findall(".//KeywordList/Keyword")
            if "".join(kw.itertext()).strip()
        ]
        mesh = [
            "".join(m.itertext()).strip()
            for m in root.findall(".//MeshHeadingList/MeshHeading/DescriptorName")
            if "".join(m.itertext()).strip()
        ]

        authors = []
        for au in article.findall(".//AuthorList/Author"):
            fore = (au.findtext("ForeName") or "").strip()
            last = (au.findtext("LastName") or "").strip()
            full = f"{fore} {last}".strip()
            if full:
                authors.append(full)

        return {
            "source": "pubmed",
            "pmid": pmid,
            "pubmed_url": f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/",
            "title": title_text,
            "journal": journal,
            "authors": authors,
            "keywords": keywords or mesh[:8],
            "abstract": abstract,
        }
    except Exception as exc:
        logger.warning("PubMed lookup failed for doi=%s pmid=%s: %s", doi, pmid_hint, exc)
        return {}


def infer_article_category(title: str, abstract: str, oa_type: str, cr_type: str) -> str:
    """Classify whether the publication is a Review or Original Research."""
    combined = f"{title} {abstract}".lower()
    if "review" in (oa_type or "").lower() or "review" in (cr_type or "").lower():
        return "Review Article"
    if any(
        cue in combined
        for cue in (
            "meta-analysis",
            "systematic review",
            "this review",
            "review summarizes",
            "review discusses",
            "recent advances in",
            "next-generation",
            "new era in",
            "assessing the efficacy and safety of novel",
        )
    ):
        return "Review / Perspectives"
    return "Original Research"


def enrich_row(sess: requests.Session, row: dict[str, Any]) -> dict[str, Any]:
    post_id = str(row["Post_ID"]).strip()
    raw_doi = str(row.get("DOI", "")).strip()
    link = str(row.get("Link", "")).strip()
    title = str(row.get("Title", "")).strip()
    doi = normalize_doi(raw_doi) or normalize_doi(link)
    pmid_hint = extract_pmid(link)

    logger.info("Enriching %s | DOI=%s", post_id, doi or "(none)")

    oa = fetch_openalex(sess, doi, title)
    if not doi and oa.get("doi"):
        doi = oa["doi"]

    cr = fetch_crossref(sess, doi) if doi else {}
    pm = fetch_pubmed(sess, doi, pmid_hint or oa.get("pmid", ""))

    sources_used = [s["source"] for s in (oa, cr, pm) if s]

    # Pick the richest verified abstract (prefer PubMed structured -> OpenAlex -> Crossref)
    abstract_candidates = [
        ("pubmed", pm.get("abstract", "")),
        ("openalex", oa.get("abstract", "")),
        ("crossref", cr.get("abstract", "")),
    ]
    abstract_source = ""
    verified_abstract = ""
    for src_name, candidate_text in abstract_candidates:
        if candidate_text and len(candidate_text) > len(verified_abstract):
            # Prefer PubMed if reasonably complete (>200 chars), else longest verified abstract
            if src_name == "pubmed" and len(candidate_text) >= 200:
                verified_abstract = candidate_text
                abstract_source = src_name
                break
            verified_abstract = candidate_text
            abstract_source = src_name

    # If PubMed had a strong abstract and we picked a longer one only slightly longer, still fine;
    # both are official scholarly metadata records.

    all_authors = pm.get("authors") or oa.get("authors") or cr.get("authors") or []
    keywords: list[str] = []
    for kw in (pm.get("keywords") or []) + (oa.get("keywords") or []) + (cr.get("subjects") or []):
        if kw and kw not in keywords:
            keywords.append(kw)

    acu_authors = parse_researchers_and_degrees(row.get("Researchers", ""), row.get("Degrees", ""))
    article_category = infer_article_category(
        title, verified_abstract, oa.get("type", ""), cr.get("type", "")
    )

    return {
        "post_id": post_id,
        "title": title,
        "verified_title": pm.get("title") or oa.get("title") or cr.get("title") or title,
        "journal": str(row.get("Journal", "")).strip()
        or oa.get("journal")
        or cr.get("journal")
        or pm.get("journal")
        or "",
        "year": str(row.get("Year", "")).strip(),
        "pub_date": str(row.get("Pub_Date", "")).strip(),
        "impact_factor": str(row.get("IF", "")).strip(),
        "quartile": str(row.get("Quartile", "")).strip(),
        "doi": doi,
        "canonical_url": canonical_paper_url(doi, link) or pm.get("pubmed_url", ""),
        "pmid": pm.get("pmid") or pmid_hint or oa.get("pmid") or "",
        "joint_paper": str(row.get("Joint_Paper", "")).strip().lower() == "yes",
        "department_authors_count": int(row.get("Department_Authors_Count") or len(acu_authors) or 1),
        "acu_authors": acu_authors,
        "all_authors": all_authors,
        "article_category": article_category,
        "keywords": keywords[:10],
        "verified_abstract": verified_abstract,
        "abstract_source": abstract_source or "metadata_only",
        "abstract_verified": bool(verified_abstract),
        "cited_by_count": oa.get("cited_by_count"),
        "is_open_access": oa.get("is_oa", False),
        "open_access_url": oa.get("oa_url", ""),
        "publisher": cr.get("publisher", ""),
        "sources_used": sources_used,
        "fetched_at": datetime.now(timezone.utc).isoformat(),
    }


def load_cache() -> dict[str, Any]:
    if ENRICHED_PAPERS_PATH.exists():
        try:
            return json.loads(ENRICHED_PAPERS_PATH.read_text(encoding="utf-8"))
        except Exception:
            return {}
    return {}


def save_cache(cache: dict[str, Any]) -> None:
    ensure_dirs()
    ENRICHED_PAPERS_PATH.write_text(
        json.dumps(cache, indent=2, ensure_ascii=False), encoding="utf-8"
    )


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Enrich ACU Pharmaceutics queue papers from OpenAlex, Crossref, and PubMed."
    )
    parser.add_argument(
        "--ids",
        nargs="*",
        help="Specific Post_IDs to enrich (e.g. PHX-001 PHX-002).",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=None,
        help="Maximum number of rows to process from the top of the queue.",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Re-fetch metadata even if already cached in data/enriched_papers.json.",
    )
    args = parser.parse_args()

    ensure_dirs()
    df = load_queue()
    cache = load_cache()

    if args.ids:
        target_ids = {i.strip().upper() for i in args.ids}
        subset = df[df["Post_ID"].str.upper().isin(target_ids)]
    else:
        subset = df.head(args.limit) if args.limit else df

    sess = _session()
    processed = 0
    for _, row in subset.iterrows():
        post_id = str(row["Post_ID"]).strip()
        if not args.force and post_id in cache and cache[post_id].get("sources_used"):
            logger.info("Skipping cached %s (use --force to refresh)", post_id)
            continue
        record = enrich_row(sess, row.to_dict())
        cache[post_id] = record
        save_cache(cache)
        processed += 1
        logger.info(
            "Saved %s | sources=%s | abstract_verified=%s (%d chars)",
            post_id,
            ",".join(record["sources_used"]) or "none",
            record["abstract_verified"],
            len(record["verified_abstract"]),
        )
        time.sleep(0.35)  # Polite rate limiting for public scholarly APIs

    logger.info("Enrichment complete. Newly processed: %d | Total cached: %d", processed, len(cache))


if __name__ == "__main__":
    main()
