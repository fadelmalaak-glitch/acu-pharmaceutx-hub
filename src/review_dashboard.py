"""Build a clean local Facebook-only HTML review dashboard (output/review_preview.html).

Shows realistic Facebook Page post mockups for ACU PharmaceutX Hub
(https://www.facebook.com/acu.pharmaceutx.hub.2026/), voice-linter badges,
verified paper metadata, and the verified 15-member ACU Faculty Title Directory.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from jinja2 import Environment

from config import (
    BRAND_BANNER_PATH,
    BRAND_LOGO_PATH,
    ENRICHED_PAPERS_PATH,
    FACEBOOK_PAGE_URL,
    FACULTY_DIRECTORY_PATH,
    OUTPUT_DIR,
    REVIEW_PREVIEW_PATH,
    ROOT_DIR,
    cairo_now,
    canonical_paper_url,
    ensure_dirs,
    get_logger,
    load_queue,
    parse_researchers_and_degrees,
)
from draft_posts import lint_caption

logger = get_logger("review_dashboard")

DASHBOARD_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ACU PharmaceutX Hub — Facebook Editorial Review Dashboard</title>
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  :root {
    --emerald: #0A3B2D;
    --emerald-deep: #06281E;
    --gold: #C59B43;
    --gold-tint: #F6F0E1;
    --bg: #F0F2F5;
    --card: #FFFFFF;
    --ink: #182420;
    --muted: #566862;
    --border: #DCE2DF;
    --fb-blue: #1877F2;
  }
  body {
    font-family: "Segoe UI", -apple-system, BlinkMacSystemFont, Roboto, Arial, sans-serif;
    background: var(--bg);
    color: var(--ink);
    line-height: 1.5;
  }
  .top-hero {
    background: linear-gradient(135deg, var(--emerald-deep) 0%, var(--emerald) 100%);
    color: #fff;
    border-bottom: 4px solid var(--gold);
  }
  .hero-inner {
    max-width: 1320px;
    margin: 0 auto;
    padding: 24px 28px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 24px;
    flex-wrap: wrap;
  }
  .brand-lockup { display: flex; align-items: center; gap: 16px; }
  .brand-lockup img {
    width: 64px; height: 64px; border-radius: 12px; background: #FAF9F5;
    padding: 4px; object-fit: contain; border: 1.5px solid var(--gold);
  }
  .brand-lockup h1 { font-family: Georgia, serif; font-size: 25px; font-weight: 700; }
  .brand-lockup p { font-size: 13px; color: #DFC077; margin-top: 3px; }
  .brand-lockup a { color: #FFFFFF; text-decoration: underline; }
  .stats-row { display: flex; gap: 12px; flex-wrap: wrap; }
  .kpi {
    background: rgba(255,255,255,0.09); border: 1px solid rgba(197,155,67,0.45);
    border-radius: 10px; padding: 10px 16px; min-width: 112px;
  }
  .kpi .num { font-size: 22px; font-weight: 700; color: #fff; line-height: 1.1; }
  .kpi .lbl { font-size: 11px; text-transform: uppercase; letter-spacing: 0.1em; color: #DFC077; margin-top: 3px; }
  .banner-strip { max-width: 1320px; margin: 18px auto 0; padding: 0 28px; }
  .banner-strip img {
    width: 100%; max-height: 200px; object-fit: cover; border-radius: 14px;
    border: 1px solid var(--border); box-shadow: 0 6px 20px rgba(10,59,45,0.08);
  }
  .toolbar {
    max-width: 1320px; margin: 18px auto 0; padding: 0 28px;
    display: flex; align-items: center; justify-content: space-between; gap: 14px; flex-wrap: wrap;
  }
  .filters { display: flex; gap: 8px; flex-wrap: wrap; }
  .filter-btn {
    border: 1px solid var(--border); background: #fff; color: var(--ink);
    padding: 8px 15px; border-radius: 999px; font-size: 13px; font-weight: 600; cursor: pointer;
  }
  .filter-btn.active { background: var(--emerald); color: #fff; border-color: var(--emerald); }
  .note-box {
    font-size: 13px; color: var(--muted); background: var(--gold-tint);
    border: 1px solid rgba(197,155,67,0.45); padding: 8px 14px; border-radius: 8px;
  }
  .feed-grid {
    max-width: 1320px;
    margin: 22px auto 36px;
    padding: 0 28px;
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 26px;
    align-items: start;
  }
  @media (max-width: 980px) { .feed-grid { grid-template-columns: 1fr; } }
  .fb-card {
    background: #fff;
    border: 1px solid #DADDE1;
    border-radius: 14px;
    overflow: hidden;
    box-shadow: 0 6px 20px rgba(10,59,45,0.06);
  }
  .platform-bar {
    padding: 10px 16px;
    background: #EDF3FE;
    color: var(--fb-blue);
    border-bottom: 1px solid #D4E2FA;
    font-size: 12px;
    font-weight: 800;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 8px;
    flex-wrap: wrap;
  }
  .pill {
    font-size: 11.5px; font-weight: 700; padding: 3px 9px; border-radius: 999px;
    border: 1px solid var(--border); background: #fff; color: var(--emerald);
    text-transform: none; letter-spacing: 0;
  }
  .status-PENDING_APPROVAL { background: #FFF4DC; border-color: #E3B652; color: #7C5407; }
  .status-APPROVED { background: #E3F6EC; border-color: #34A86B; color: #0B5D32; }
  .status-PUBLISHED { background: #E4EFFB; border-color: #4D90E8; color: #124A8F; }
  .lint-pass { background: #E3F6EC; border-color: #34A86B; color: #0B5D32; }
  .lint-warn { background: #FDECEB; border-color: #E06B64; color: #9C241D; }
  .social-header { padding: 14px 16px 10px; display: flex; align-items: center; gap: 12px; }
  .avatar {
    width: 46px; height: 46px; border-radius: 50%; border: 1.5px solid var(--gold);
    background: #FAF9F5; padding: 3px; object-fit: contain;
  }
  .acct-name { font-size: 15px; font-weight: 700; color: #050505; }
  .acct-sub { font-size: 12.5px; color: #65676B; }
  .caption {
    padding: 6px 16px 14px;
    font-size: 14.5px;
    color: #050505;
    white-space: pre-wrap;
    word-break: break-word;
  }
  .media-wrap {
    background: #ECEEEB;
    border-top: 1px solid #E4E6EB;
    border-bottom: 1px solid #E4E6EB;
  }
  .media-wrap img { width: 100%; height: auto; display: block; }
  .social-actions {
    padding: 10px 16px;
    display: flex;
    justify-content: space-around;
    font-size: 13.5px;
    font-weight: 600;
    color: #65676B;
  }
  .source-details {
    padding: 12px 16px 15px;
    border-top: 1px solid #E4E6EB;
    background: #FAFBF9;
    font-size: 13px;
    color: var(--muted);
  }
  .source-details summary { cursor: pointer; font-weight: 700; color: var(--emerald); }
  .faculty-section {
    max-width: 1320px;
    margin: 0 auto 60px;
    padding: 0 28px;
  }
  .faculty-card {
    background: #fff;
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 20px 24px;
  }
  .faculty-card h2 { font-family: Georgia, serif; font-size: 20px; color: var(--emerald); margin-bottom: 12px; }
  table { width: 100%; border-collapse: collapse; font-size: 13.5px; }
  th { background: var(--emerald); color: #fff; text-align: left; padding: 10px 12px; }
  td { border-bottom: 1px solid var(--border); padding: 9px 12px; vertical-align: top; }
  tr:nth-child(even) td { background: #FAFBF9; }
  .confirm-badge { background: #FFF4DC; color: #7C5407; font-weight: 700; padding: 2px 7px; border-radius: 6px; font-size: 11.5px; }
  a { color: var(--emerald); }
</style>
</head>
<body>
  <header class="top-hero">
    <div class="hero-inner">
      <div class="brand-lockup">
        {% if logo_rel %}<img src="{{ logo_rel }}" alt="ACU PharmaceutX Hub">{% endif %}
        <div>
          <h1>ACU PharmaceutX Hub — Facebook Editorial Review</h1>
          <p>Facebook Page: <a href="{{ facebook_page_url }}" target="_blank" rel="noopener">{{ facebook_page_url }}</a> &bull; Pharmaceutics Dept., ACU</p>
        </div>
      </div>
      <div class="stats-row">
        <div class="kpi"><div class="num">{{ stats.total_queue }}</div><div class="lbl">Queue Papers</div></div>
        <div class="kpi"><div class="num">{{ stats.shown_count }}</div><div class="lbl">In Preview</div></div>
        <div class="kpi"><div class="num">{{ stats.pending_approval }}</div><div class="lbl">Pending Review</div></div>
        <div class="kpi"><div class="num">{{ stats.approved }}</div><div class="lbl">Approved</div></div>
        <div class="kpi"><div class="num">{{ stats.lint_pass_pct }}%</div><div class="lbl">Voice Lint Pass</div></div>
      </div>
    </div>
  </header>

  {% if banner_rel %}
  <div class="banner-strip"><img src="{{ banner_rel }}" alt="ACU PharmaceutX Hub Banner"></div>
  {% endif %}

  <div class="toolbar">
    <div class="filters">
      <button class="filter-btn active" onclick="filterPosts('ALL', this)">All Previewed ({{ items|length }})</button>
      <button class="filter-btn" onclick="filterPosts('PENDING_APPROVAL', this)">Pending Approval</button>
      <button class="filter-btn" onclick="filterPosts('APPROVED', this)">Approved</button>
      <button class="filter-btn" onclick="filterPosts('PUBLISHED', this)">Published</button>
    </div>
    <div class="note-box">
      <strong>Human Approval Gate:</strong> Set <code>Approval_Status = APPROVED</code> in <code>acu_pharmaceutics_queue.csv</code> to authorize Facebook publishing. Generated {{ generated_at }}.
    </div>
  </div>

  <main class="feed-grid">
    {% for item in items %}
    <article class="fb-card" data-status="{{ item.status }}">
      <div class="platform-bar">
        <span>Facebook Post &bull; {{ item.post_id }} &bull; {{ item.fb_words }} words</span>
        <div style="display:flex;gap:6px;align-items:center;">
          <span class="pill status-{{ item.status }}">{{ item.status }}</span>
          {% if item.lint_ok %}
          <span class="pill lint-pass">Voice Lint: PASS</span>
          {% else %}
          <span class="pill lint-warn">Lint: {{ item.lint_notes|length }} note(s)</span>
          {% endif %}
        </div>
      </div>

      <div class="social-header">
        {% if logo_rel %}<img class="avatar" src="{{ logo_rel }}" alt="ACU">{% endif %}
        <div>
          <div class="acct-name">ACU PharmaceutX Hub</div>
          <div class="acct-sub">Planned {{ item.planned_date or 'TBD' }} &bull; {{ item.journal }} ({{ item.year }}{% if item.quartile and item.quartile != 'Unranked' %}, {{ item.quartile }}{% endif %}) {% if item.joint_paper %}&bull; Joint Paper{% endif %}</div>
        </div>
      </div>

      <div class="caption">{{ item.fb_caption or '(Not drafted yet — run src/draft_posts.py)' }}</div>

      {% if item.fb_image_rel %}
      <div class="media-wrap"><img src="{{ item.fb_image_rel }}" alt="{{ item.post_id }} Facebook 1080x1080 card"></div>
      {% endif %}

      <div class="social-actions">
        <span>Like</span><span>Comment</span><span>Share</span>
      </div>

      <details class="source-details">
        <summary>Verified Metadata &amp; Abstract ({{ item.abstract_source }})</summary>
        <p style="margin-top:8px;"><strong>ACU Author(s):</strong> {{ item.authors_titled }}</p>
        <p style="margin-top:4px;"><strong>DOI / Link:</strong> {% if item.canonical_url %}<a href="{{ item.canonical_url }}" target="_blank" rel="noopener">{{ item.canonical_url }}</a>{% else %}Pending{% endif %}</p>
        {% if item.lint_notes %}
        <p style="color:#9C241D;margin-top:6px;"><strong>Lint Notes:</strong> {{ item.lint_notes|join(' | ') }}</p>
        {% endif %}
        <p style="margin-top:6px;"><strong>Verified Abstract:</strong> {{ item.verified_abstract or 'Not enriched yet.' }}</p>
      </details>
    </article>
    {% endfor %}
  </main>

  {% if faculty_members %}
  <section class="faculty-section">
    <div class="faculty-card">
      <h2>Verified ACU Pharmaceutics Faculty Titles Directory ({{ faculty_members|length }} Members)</h2>
      <table>
        <thead>
          <tr><th>Name</th><th>Post Prefix</th><th>Verified Academic Title</th><th>ORCID / Email</th><th>Research Focus</th></tr>
        </thead>
        <tbody>
          {% for m in faculty_members %}
          <tr>
            <td><strong>{{ m.canonical_name }}</strong> {% if m.needs_rank_confirmation %}<span class="confirm-badge">Confirm Rank</span>{% endif %}</td>
            <td><strong>{{ m.prefix }}</strong></td>
            <td>{{ m.academic_title }}</td>
            <td>{{ m.orcid or m.email or 'ACU / ResearchGate' }}</td>
            <td>{{ m.research_focus }}</td>
          </tr>
          {% endfor %}
        </tbody>
      </table>
    </div>
  </section>
  {% endif %}

<script>
  function filterPosts(status, btn) {
    document.querySelectorAll('.filter-btn').forEach(b => b.classList.remove('active'));
    btn.classList.add('active');
    document.querySelectorAll('.fb-card').forEach(el => {
      el.style.display = (status === 'ALL' || el.dataset.status === status) ? '' : 'none';
    });
  }
</script>
</body>
</html>
"""


def _rel_from_output(path: Path) -> str:
    if not path.exists():
        return ""
    return Path(
        ".." / path.relative_to(ROOT_DIR)
        if OUTPUT_DIR not in path.parents
        else path.relative_to(OUTPUT_DIR)
    ).as_posix()


def build_dashboard(post_ids: list[str] | None = None, include_undrafted: bool = False) -> Path:
    ensure_dirs()
    df = load_queue()
    enriched_map: dict[str, Any] = {}
    if ENRICHED_PAPERS_PATH.exists():
        enriched_map = json.loads(ENRICHED_PAPERS_PATH.read_text(encoding="utf-8"))

    faculty_members: list[dict[str, Any]] = []
    if FACULTY_DIRECTORY_PATH.exists():
        faculty_members = json.loads(FACULTY_DIRECTORY_PATH.read_text(encoding="utf-8")).get("members", [])

    wanted = {i.strip().upper() for i in post_ids} if post_ids else None
    items: list[dict[str, Any]] = []
    lint_passed = 0

    for _, row in df.iterrows():
        post_id = str(row["Post_ID"]).strip()
        if wanted and post_id.upper() not in wanted:
            continue

        fb_cap = str(row.get("Facebook_Caption", "")).strip()
        fb_img = OUTPUT_DIR / "images" / f"{post_id}_facebook.png"

        if not include_undrafted and not wanted and not (fb_cap or fb_img.exists()):
            continue

        enriched = enriched_map.get(post_id, {})
        acu_authors = parse_researchers_and_degrees(row.get("Researchers", ""), row.get("Degrees", ""))
        title = str(row.get("Title", "")).strip()
        lint_notes = lint_caption(fb_cap, title, acu_authors) if fb_cap else []
        lint_ok = bool(fb_cap and not lint_notes)
        if lint_ok:
            lint_passed += 1

        items.append(
            {
                "post_id": post_id,
                "status": str(row.get("Approval_Status", "PENDING_DRAFT")).strip() or "PENDING_DRAFT",
                "planned_date": str(row.get("Planned_Publish_Date", "")).strip(),
                "title": title,
                "authors_titled": ", ".join(f"{a['titled_name']} ({a['role']})" for a in acu_authors),
                "joint_paper": str(row.get("Joint_Paper", "")).strip().lower() == "yes",
                "journal": str(row.get("Journal", "")).strip(),
                "year": str(row.get("Year", "")).strip(),
                "quartile": str(row.get("Quartile", "")).strip(),
                "fb_caption": fb_cap,
                "fb_words": len(fb_cap.split()) if fb_cap else 0,
                "fb_image_rel": _rel_from_output(fb_img),
                "canonical_url": enriched.get("canonical_url")
                or canonical_paper_url(row.get("DOI", ""), row.get("Link", "")),
                "abstract_source": enriched.get("abstract_source", "not enriched"),
                "verified_abstract": enriched.get("verified_abstract", ""),
                "lint_ok": lint_ok,
                "lint_notes": lint_notes,
            }
        )

    statuses = df["Approval_Status"].str.strip().str.upper()
    stats = {
        "total_queue": len(df),
        "shown_count": len(items),
        "pending_approval": int((statuses == "PENDING_APPROVAL").sum()),
        "approved": int((statuses == "APPROVED").sum()),
        "lint_pass_pct": int(round(100 * lint_passed / len(items))) if items else 100,
    }

    final_logo = OUTPUT_DIR / "final_brand_identity" / "facebook_profile_logo_FINAL.png"
    final_banner = OUTPUT_DIR / "final_brand_identity" / "facebook_cover_banner_FINAL.png"
    active_logo = final_logo if final_logo.exists() else BRAND_LOGO_PATH
    active_banner = final_banner if final_banner.exists() else BRAND_BANNER_PATH

    env = Environment(autoescape=True)
    html_out = env.from_string(DASHBOARD_TEMPLATE).render(
        items=items,
        stats=stats,
        faculty_members=faculty_members,
        facebook_page_url=FACEBOOK_PAGE_URL,
        logo_rel=_rel_from_output(active_logo),
        banner_rel=_rel_from_output(active_banner),
        generated_at=cairo_now().strftime("%Y-%m-%d %H:%M %Z"),
    )
    REVIEW_PREVIEW_PATH.write_text(html_out, encoding="utf-8")
    logger.info("Built Facebook review dashboard (%d post(s)) -> %s", len(items), REVIEW_PREVIEW_PATH)
    return REVIEW_PREVIEW_PATH


def main() -> None:
    parser = argparse.ArgumentParser(description="Build local Facebook-only HTML review dashboard.")
    parser.add_argument("--ids", nargs="*", help="Specific Post_IDs to include in the preview.")
    parser.add_argument("--all", action="store_true", help="Include undrafted rows as well.")
    args = parser.parse_args()
    build_dashboard(post_ids=args.ids, include_undrafted=args.all)


if __name__ == "__main__":
    main()
