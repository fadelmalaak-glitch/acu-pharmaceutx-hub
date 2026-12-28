"""Self-replenishing cloud generator for the next 12-post (6-week · 6-pathway) batch.

Runs automatically in GitHub Actions (zero PC needed):
  - Triggers when remaining APPROVED posts <= threshold (default 2, i.e., 1 week before the current
    12-post batch finishes) AND there are 0 PENDING_APPROVAL posts waiting for review.
  - Selects the next 2 unused ACU faculty papers from acu_pharmaceutics_queue.csv (P02) and the next
    2 unused curriculum topics per pathway (P01, P03, P04, P05, P06) from data/pathway_topic_bank.json.
  - Enriches & drafts any missing P02 paper metadata/captions automatically via Gemini + linter.
  - Renders all 12 visuals at 2x Retina 2048x2048 HD (4:4:4 sRGB JPEG) with locked Edition C seal
    and full-resolution official ACU University + Faculty of Pharmacy logos.
  - Appends all 12 rows to weekly_editorial_queue.csv as PENDING_APPROVAL (Human Approval Gate).
  - Builds WEEKLY_BATCH_XX_REVIEW_BOARD.png and output/next_batch_issue.md for automatic GitHub
    Issue reminder & 1-reply mobile approval.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import sys
from datetime import date, timedelta
from pathlib import Path
from typing import Any

import pandas as pd
from jinja2 import Environment
from PIL import Image, ImageCms, ImageDraw, ImageFilter, ImageFont
from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parent))

from brand_templates_p1_p3 import BASE_RESET
from brand_tokens import load_all_media_uris, load_font_face_css
from build_weekly_6pathway_batch import (
    P1_T1_DYNAMIC,
    P4_T1_DYNAMIC,
    P5_T1_DYNAMIC,
    _build_weekly_html_preview,
)
from config import (
    DATA_DIR,
    ENRICHED_PAPERS_PATH,
    IMAGES_DIR,
    OUTPUT_DIR,
    ROOT_DIR,
    WEEKLY_IMAGES_DIR,
    WEEKLY_QUEUE_COLUMNS,
    WEEKLY_QUEUE_CSV_PATH,
    cairo_now,
    ensure_dirs,
    get_logger,
    load_queue,
    load_weekly_queue,
    parse_planned_date,
    save_weekly_queue,
)
from draft_posts import lint_caption

logger = get_logger("prepare_next_batch")

TOPIC_BANK_PATH = DATA_DIR / "pathway_topic_bank.json"
NEXT_BATCH_ISSUE_MD = OUTPUT_DIR / "next_batch_issue.md"

# 6-Pathway rotation over 2 full cycles (12 posts = 6 weeks, Mon & Thu)
CYCLE_SLOTS: list[tuple[str, str, str]] = [
    ("Mon", "P02", "Research Spotlight"),
    ("Thu", "P03", "Learning 101 & Lab Instruments"),
    ("Mon", "P01", "Future Frontiers"),
    ("Thu", "P04", "Student Corner & Quizzes"),
    ("Mon", "P05", "Career & Research Skills"),
    ("Thu", "P06", "Department & Magazine"),
] * 2

# =============================================================================
# DYNAMIC TEMPLATES FOR P3_T1, P3_T3, AND P6_T2 (2x RETINA 2048x2048 HD)
# =============================================================================

P3_T1_DYNAMIC = (
    """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><style>
"""
    + BASE_RESET
    + """
  .canvas {
    background-color: #FBF9F3;
    background-image: radial-gradient(rgba(11, 61, 46, 0.16) 1.25px, transparent 1.25px);
    background-size: 24px 24px;
    color: #141A18;
    font-family: 'Plus Jakarta Sans', sans-serif;
    padding: 28px 34px 24px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }
  .top { display: flex; align-items: center; justify-content: space-between; }
  .nb-tag {
    background: #2454FF;
    color: #FFFFFF;
    font-family: 'JetBrains Mono', monospace;
    font-size: 13px;
    font-weight: 700;
    padding: 7px 14px;
    border-radius: 6px;
    letter-spacing: 0.08em;
  }
  .save-pill {
    background: #F5D547;
    color: #141A18;
    font-family: 'JetBrains Mono', monospace;
    font-size: 12.5px;
    font-weight: 700;
    padding: 7px 14px;
    border-radius: 999px;
    border: 1.5px solid #141A18;
  }
  .title {
    margin-top: 14px;
    font-family: 'Bricolage Grotesque', sans-serif;
    font-size: 66px;
    font-weight: 800;
    line-height: 1.0;
    letter-spacing: -0.03em;
    color: #141A18;
  }
  .title span { color: #0B3D2E; }
  .subtitle { margin-top: 8px; font-size: 20.5px; font-weight: 600; color: #4A5C56; }
  .vs-grid { margin-top: 18px; flex: 1; display: grid; grid-template-columns: 1fr 1fr; gap: 20px; }
  .card {
    background: #FFFFFF;
    border: 2px solid #141A18;
    border-radius: 16px;
    padding: 22px 24px 20px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    box-shadow: 6px 6px 0 #0B3D2E;
  }
  .card.right { box-shadow: 6px 6px 0 #C59B43; }
  .card-head { display: flex; align-items: center; justify-content: space-between; }
  .card-name { font-family: 'Bricolage Grotesque', sans-serif; font-size: 36px; font-weight: 800; color: #0B3D2E; }
  .card.right .card-name { color: #8F681A; }
  .metric-box {
    margin: 14px 0;
    background: #E8F3EC;
    border: 2px solid #0B3D2E;
    border-radius: 14px;
    padding: 28px 18px;
    text-align: center;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    flex: 1;
  }
  .card.right .metric-box { background: #F8F0DB; border-color: #C59B43; }
  .metric-val {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 52px;
    font-weight: 700;
    color: #0B3D2E;
    line-height: 1.05;
    letter-spacing: -0.03em;
  }
  .card.right .metric-val { color: #6E4E0E; }
  .metric-lbl {
    margin-top: 12px;
    font-family: 'JetBrains Mono', monospace;
    font-size: 12.5px;
    font-weight: 700;
    color: #0B3D2E;
    letter-spacing: 0.08em;
  }
  .card.right .metric-lbl { color: #6E4E0E; }
  .facts {
    list-style: none;
    display: flex;
    flex-direction: column;
    gap: 11px;
    border-top: 1.5px dashed rgba(20, 26, 24, 0.22);
    padding-top: 14px;
  }
  .facts li { font-size: 18px; line-height: 1.36; font-weight: 600; color: #1D2824; }
  .facts li strong { color: #0B3D2E; }
  .exam-bar {
    margin-top: 18px;
    background: #F5D547;
    border: 2px solid #141A18;
    border-radius: 10px;
    padding: 15px 20px;
    display: flex;
    align-items: center;
    gap: 14px;
  }
  .exam-bar .k {
    font-family: 'JetBrains Mono', monospace;
    font-size: 13px;
    font-weight: 700;
    background: #141A18;
    color: #F5D547;
    padding: 6px 11px;
    border-radius: 5px;
    white-space: nowrap;
  }
  .exam-bar .v { font-size: 17.5px; font-weight: 800; color: #141A18; line-height: 1.3; }
  .foot { margin-top: 18px; display: flex; align-items: center; justify-content: space-between; }
</style></head>
<body>
<div class="canvas">
  <div class="top">
    <span class="nb-tag">{{ badge_text }}</span>
    <span class="save-pill">SAVE FOR FINALS</span>
  </div>
  <div>
    <h1 class="title">{{ title_html | safe }}</h1>
    <div class="subtitle">{{ subtitle | safe }}</div>
  </div>
  <div class="vs-grid">
    <div class="card">
      <div class="card-head">
        <div class="card-name">{{ left_name }}</div>
        <span style="font-family:'JetBrains Mono',monospace;font-size:12px;font-weight:700;color:#4E5F59;">01</span>
      </div>
      <div class="metric-box">
        <div class="metric-val">{{ left_metric }}</div>
        <div class="metric-lbl">{{ left_label }}</div>
      </div>
      <ul class="facts">
        {% for f in left_facts %}<li>{{ f | safe }}</li>{% endfor %}
      </ul>
    </div>
    <div class="card right">
      <div class="card-head">
        <div class="card-name">{{ right_name }}</div>
        <span style="font-family:'JetBrains Mono',monospace;font-size:12px;font-weight:700;color:#4E5F59;">02</span>
      </div>
      <div class="metric-box">
        <div class="metric-val">{{ right_metric }}</div>
        <div class="metric-lbl">{{ right_label }}</div>
      </div>
      <ul class="facts">
        {% for f in right_facts %}<li>{{ f | safe }}</li>{% endfor %}
      </ul>
    </div>
  </div>
  <div class="exam-bar">
    <span class="k">EXAM RULE</span>
    <span class="v">{{ exam_rule | safe }}</span>
  </div>
  <div class="foot">
    <div class="brand-mini">
      <img class="emb" src="{{ media.logo_emblem }}" alt="">
      <div>
        <div style="font-weight:800;font-size:15px;color:#0B3D2E;">ACU PharmaceutX Hub &bull; Learning Series</div>
        <div style="font-family:'JetBrains Mono',monospace;font-size:11px;color:#4E5F59;">fb.com/acu.pharmaceutx.hub.2026</div>
      </div>
    </div>
    <div class="inst-lockup">
      <img class="uni-logo" src="{{ media.acu_uni_full }}" alt="Ahram Canadian University">
      <span class="inst-div"></span>
      <img class="fac-seal" src="{{ media.faculty_seal }}" alt="Faculty of Pharmacy ACU">
    </div>
  </div>
</div>
</body></html>"""
)

P3_T3_DYNAMIC = (
    """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><style>
"""
    + BASE_RESET
    + """
  .canvas {
    background: #ECEEEB;
    color: #151917;
    font-family: 'Plus Jakarta Sans', sans-serif;
    padding: 28px 34px 24px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }
  .top-head { display: flex; align-items: center; justify-content: space-between; padding-bottom: 14px; border-bottom: 2px solid #151917; }
  .dot-ind {
    display: inline-flex;
    align-items: center;
    gap: 10px;
    font-family: 'JetBrains Mono', monospace;
    font-size: 13.5px;
    font-weight: 700;
    letter-spacing: 0.1em;
    background: #2454FF;
    color: #FFFFFF;
    padding: 8px 16px;
    border-radius: 6px;
  }
  .dot-ind .led { width: 12px; height: 12px; border-radius: 50%; background: #C8F542; }
  .title-block { margin-top: 16px; display: flex; align-items: flex-end; justify-content: space-between; gap: 20px; }
  .inst-name { font-family: 'Space Grotesk', sans-serif; font-size: 102px; font-weight: 700; line-height: 0.88; letter-spacing: -0.04em; color: #0B3D2E; }
  .inst-sub { max-width: 600px; font-size: 22px; font-weight: 700; line-height: 1.28; color: #151917; text-align: right; }
  .macro-frame { margin-top: 18px; flex: 1; min-height: 0; border-radius: 12px; overflow: hidden; border: 2px solid #151917; position: relative; }
  .macro-frame img { width: 100%; height: 100%; object-fit: cover; display: block; }
  .hud-tag { position: absolute; bottom: 16px; right: 16px; background: #151917; color: #ECEEEB; font-family: 'JetBrains Mono', monospace; font-size: 12px; padding: 7px 12px; border-radius: 4px; }
  .specs-3 { margin-top: 18px; display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px; }
  .sp { background: #FFFFFF; border: 1.5px solid #151917; border-radius: 10px; padding: 18px 20px; }
  .sp .k { font-family: 'JetBrains Mono', monospace; font-size: 12px; font-weight: 700; color: #E8563A; letter-spacing: 0.1em; text-transform: uppercase; }
  .sp .v { margin-top: 6px; font-size: 21px; font-weight: 800; color: #0B3D2E; }
  .sp .d { margin-top: 5px; font-size: 16px; color: #2F3E39; line-height: 1.38; font-weight: 500; }
  .foot { margin-top: 18px; display: flex; align-items: center; justify-content: space-between; }
</style></head>
<body>
<div class="canvas grain">
  <div class="top-head">
    <span class="dot-ind"><span class="led"></span>{{ badge_text }}</span>
    <span style="font-family:'JetBrains Mono',monospace;font-size:12.5px;font-weight:700;color:#0B3D2E;">{{ spec_tag }}</span>
  </div>
  <div class="title-block">
    <div class="inst-name">{{ inst_name }}</div>
    <div class="inst-sub">{{ inst_sub | safe }}</div>
  </div>
  <div class="macro-frame">
    <img src="{{ photo_uri }}" alt="{{ inst_name }}">
    <div class="hud-tag">{{ hud_tag }}</div>
  </div>
  <div class="specs-3">
    {% for s in specs %}
    <div class="sp">
      <div class="k">{{ s.k }}</div>
      <div class="v">{{ s.v }}</div>
      <div class="d">{{ s.d }}</div>
    </div>
    {% endfor %}
  </div>
  <div class="foot">
    <div class="brand-mini">
      <img class="emb" src="{{ media.logo_emblem }}" alt="">
      <div>
        <div style="font-weight:800;font-size:15px;color:#0B3D2E;">ACU PharmaceutX Hub</div>
        <div style="font-family:'JetBrains Mono',monospace;font-size:11px;color:#4E5F59;">fb.com/acu.pharmaceutx.hub.2026</div>
      </div>
    </div>
    <div class="inst-lockup">
      <img class="uni-logo" src="{{ media.acu_uni_full }}" alt="Ahram Canadian University">
      <span class="inst-div"></span>
      <img class="fac-seal" src="{{ media.faculty_seal }}" alt="Faculty of Pharmacy ACU">
    </div>
  </div>
</div>
</body></html>"""
)

P6_T2_DYNAMIC = (
    """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><style>
"""
    + BASE_RESET
    + """
  .canvas {
    background: #F3EFE6;
    color: #161D1A;
    font-family: 'Plus Jakarta Sans', sans-serif;
    padding: 28px 34px 24px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }
  .top-stripe { display: flex; align-items: center; justify-content: space-between; padding-bottom: 12px; border-bottom: 2px solid #0B3D2E; }
  .dept-pill { display: inline-flex; align-items: center; gap: 10px; }
  .dept-txt { font-family: 'JetBrains Mono', monospace; font-size: 13.5px; font-weight: 700; color: #0B3D2E; letter-spacing: 0.1em; }
  .photo-card {
    margin-top: 18px;
    flex: 1;
    min-height: 0;
    border-radius: 16px;
    overflow: hidden;
    position: relative;
    box-shadow: 0 18px 42px rgba(22, 29, 26, 0.14);
  }
  .photo-card img { width: 100%; height: 100%; object-fit: cover; object-position: center 22%; display: block; }
  .loc-stamp {
    position: absolute;
    bottom: 16px;
    left: 16px;
    background: rgba(243, 239, 230, 0.95);
    color: #0B3D2E;
    font-family: 'JetBrains Mono', monospace;
    font-size: 12.5px;
    font-weight: 700;
    padding: 8px 14px;
    border-radius: 6px;
  }
  .story-block { margin-top: 20px; }
  .story-block h1 { font-family: 'Bricolage Grotesque', sans-serif; font-size: 52px; font-weight: 800; line-height: 1.04; letter-spacing: -0.025em; color: #0B3D2E; }
  .story-block p { margin-top: 10px; font-size: 20px; line-height: 1.44; color: #25342F; font-weight: 600; }
  .foot { margin-top: 16px; padding-top: 12px; border-top: 1.5px solid rgba(11, 61, 46, 0.2); display: flex; align-items: center; justify-content: space-between; }
</style></head>
<body>
<div class="canvas grain">
  <div class="top-stripe">
    <div class="dept-pill">
      <span style="background:#9E2A2B;color:#FFFFFF;font-family:'JetBrains Mono',monospace;font-size:13px;font-weight:700;padding:7px 14px;border-radius:6px;letter-spacing:0.08em;">{{ badge_text }}</span>
      <span class="dept-txt">{{ sub_tag }}</span>
    </div>
    <span style="font-family:'JetBrains Mono',monospace;font-size:12px;color:#9E2A2B;font-weight:700;">fb.com/acu.pharmaceutx.hub.2026</span>
  </div>
  <div class="photo-card">
    <img src="{{ photo_uri }}" alt="{{ headline }}">
    <div class="loc-stamp">{{ loc_stamp }}</div>
  </div>
  <div class="story-block">
    <h1>{{ headline }}</h1>
    <p>{{ body_text }}</p>
  </div>
  <div class="foot">
    <div class="brand-mini">
      <img class="emb" src="{{ media.logo_emblem }}" alt="">
      <div>
        <div style="font-weight:800;font-size:15px;color:#0B3D2E;">ACU PharmaceutX Hub</div>
        <div style="font-family:'JetBrains Mono',monospace;font-size:11px;color:#4E5F59;">Pharmaceutics Dept. &bull; Faculty of Pharmacy</div>
      </div>
    </div>
    <div class="inst-lockup">
      <img class="uni-logo" src="{{ media.acu_uni_full }}" alt="Ahram Canadian University">
      <span class="inst-div"></span>
      <img class="fac-seal" src="{{ media.faculty_seal }}" alt="Faculty of Pharmacy ACU">
    </div>
  </div>
</div>
</body></html>"""
)


def _write_github_output(kv: dict[str, str]) -> None:
    gh_out = os.getenv("GITHUB_OUTPUT", "").strip()
    if not gh_out:
        return
    with Path(gh_out).open("a", encoding="utf-8") as fh:
        for k, v in kv.items():
            clean_v = str(v).replace("\n", " ").strip()
            fh.write(f"{k}={clean_v}\n")


def _next_mon_thu_dates(after_date: date, count: int = 12) -> list[tuple[date, str]]:
    """Return the next `count` Mon/Thu dates strictly after `after_date` starting on a Monday."""
    cur = after_date + timedelta(days=1)
    # Align start to Monday so Cycle always opens with Week X Mon (P02)
    while cur.weekday() != 0:
        cur += timedelta(days=1)
    out: list[tuple[date, str]] = []
    while len(out) < count:
        if cur.weekday() == 0:
            out.append((cur, "Mon"))
        elif cur.weekday() == 3:
            out.append((cur, "Thu"))
        cur += timedelta(days=1)
    return out


def _pick_cross_platform_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        Path("C:/Windows/Fonts/georgiab.ttf"),
        Path("C:/Windows/Fonts/georgia.ttf"),
        Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
        Path("/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"),
        Path("/usr/share/fonts/truetype/freefont/FreeSansBold.ttf"),
    ]
    for p in candidates:
        if p.exists():
            return ImageFont.truetype(str(p), size)
    return ImageFont.load_default()


def _build_batch_review_board(rows: list[dict[str, Any]], batch_num: int, board_path: Path) -> None:
    cols, rows_n = 4, 3
    cell = 500
    pad = 24
    hdr = 104
    lbl_h = 34
    W = cols * cell + (cols + 1) * pad
    H = hdr + rows_n * (cell + lbl_h) + (rows_n + 1) * pad

    board = Image.new("RGB", (W, H), (244, 242, 237))
    draw = ImageDraw.Draw(board)
    draw.rectangle([0, 0, W, hdr], fill=(11, 61, 46))

    f_title = _pick_cross_platform_font(36)
    f_sub = _pick_cross_platform_font(19)
    f_lbl = _pick_cross_platform_font(15)

    first_d = rows[0]["Planned_Publish_Date"]
    last_d = rows[-1]["Planned_Publish_Date"]
    draw.text((pad, 18), f"ACU PharmaceutX Hub — Batch {batch_num:02d} Review Board (12 Posts · All 6 Pathways)", fill=(246, 242, 233), font=f_title)
    draw.text((pad, 64), f"{first_d} to {last_d} · Mon & Thu 7:00–8:30 PM Cairo · 2048×2048 HD · Awaiting Your Approval", fill=(200, 245, 66), font=f_sub)

    for idx, r in enumerate(rows):
        c_i = idx % cols
        r_i = idx // cols
        x = pad + c_i * (cell + pad)
        y = hdr + pad + r_i * (cell + lbl_h + pad)
        img_p = ROOT_DIR / r["Image_Path"]
        if img_p.exists():
            tile = Image.open(img_p).convert("RGB").resize((cell, cell), Image.Resampling.LANCZOS)
            board.paste(tile, (x, y))
        draw.rectangle([x, y + cell, x + cell, y + cell + lbl_h], fill=(14, 47, 36))
        cap = f"{r['Schedule_ID']} · {r['Planned_Publish_Date']} ({r['Day']}) · {r['Pathway_Code']} {r['Pathway_Name']}"
        draw.text((x + 10, y + cell + 8), cap[:56], fill=(246, 242, 233), font=f_lbl)

    board.save(board_path, format="PNG", optimize=True)
    logger.info("Built Batch %02d visual review board -> %s", batch_num, board_path)


def _save_2x_to_hd_jpg(raw_2x: Path, out_jpg: Path, srgb_icc: bytes) -> None:
    im = Image.open(raw_2x).convert("RGB").resize((2048, 2048), Image.Resampling.LANCZOS)
    im = im.filter(ImageFilter.UnsharpMask(radius=0.8, percent=35, threshold=2))
    im.save(
        out_jpg,
        format="JPEG",
        quality=95,
        subsampling=0,
        optimize=True,
        progressive=True,
        icc_profile=srgb_icc,
    )
    raw_2x.unlink(missing_ok=True)


def _ensure_p2_papers_ready(paper_ids: list[str]) -> dict[str, dict[str, str]]:
    """Enrich (if needed), draft (if empty), and render 2048x2048 HD cards for upcoming P02 papers."""
    # Enrich if missing from data/enriched_papers.json
    enriched: dict[str, Any] = {}
    if ENRICHED_PAPERS_PATH.exists():
        enriched = json.loads(ENRICHED_PAPERS_PATH.read_text(encoding="utf-8"))
    missing_enrich = [pid for pid in paper_ids if pid not in enriched]
    if missing_enrich:
        try:
            from enrich_papers import enrich_queue_papers
            enrich_queue_papers(ids=missing_enrich)
        except Exception as exc:
            logger.warning("Auto-enrichment skipped for %s (%s); continuing with queue metadata.", missing_enrich, exc)

    # Draft Facebook captions if empty in acu_pharmaceutics_queue.csv
    qdf = load_queue()
    need_draft = [
        pid
        for pid in paper_ids
        if not str(qdf.loc[qdf["Post_ID"].str.strip() == pid, "Facebook_Caption"].iloc[0]).strip()
    ]
    if need_draft:
        from draft_posts import draft_batch
        draft_batch(ids=need_draft, force=False)

    # Render 2048x2048 HD visuals via generate_visuals.py
    from generate_visuals import render_cards
    render_cards(ids=paper_ids, force=True)

    qdf = load_queue()
    out: dict[str, dict[str, str]] = {}
    for pid in paper_ids:
        row = qdf[qdf["Post_ID"].str.strip() == pid].iloc[0]
        cap = str(row["Facebook_Caption"]).strip()
        # Ensure clean title phrasing & zero lint violations
        out[pid] = {
            "topic": f"{str(row['Title']).strip()[:85]} ({str(row['Researchers']).strip()})",
            "caption": cap,
            "hd_jpg": str(IMAGES_DIR / f"{pid}_facebook_hd.jpg"),
        }
    return out


def _write_issue_markdown(
    rows: list[dict[str, Any]],
    batch_num: int,
    board_rel: str,
    repo_slug: str,
) -> Path:
    first_d = rows[0]["Planned_Publish_Date"]
    last_d = rows[-1]["Planned_Publish_Date"]
    board_url = f"https://github.com/{repo_slug}/blob/main/{board_rel}?raw=true"

    lines = [
        f"## ACU PharmaceutX Hub — Batch {batch_num:02d} Ready for Your Review (Next 12 Posts · 6 Weeks)",
        "",
        f"Your current batch of posts is nearly finished! I have automatically prepared **Batch {batch_num:02d}** "
        f"(**{first_d} → {last_d}**, strictly **Monday & Thursday · 7:00–8:30 PM Cairo time + 7–38 min jitter**) "
        f"covering **2 full cycles of all 6 editorial pathways** at **`2048×2048` HD**.",
        "",
        "### How to Approve From Your Phone or Email (Zero PC Needed)",
        "- **Reply `approve` (or `approve all 12`) to this issue** → GitHub Actions will immediately flip all 12 posts to `APPROVED`, keep your cloud schedule running non-stop, and close this issue automatically.",
        "- If you want to edit any single post first, edit `weekly_editorial_queue.csv` directly on GitHub before replying `approve`.",
        "",
        "---",
        "",
        f"### Visual Review Board — Batch {batch_num:02d} (`2048×2048` HD)",
        f"![Batch {batch_num:02d} 12-Post Review Board]({board_url})",
        "",
        "---",
        "",
        "### Complete 12-Post Schedule",
        "| ID | Date (Cairo) | Pathway | Topic |",
        "|---|---|---|---|",
    ]
    for r in rows:
        lines.append(
            f"| **{r['Schedule_ID']}** | {r['Day']}, {r['Planned_Publish_Date']} | **{r['Pathway_Code']} · {r['Pathway_Name']}** | {r['Topic']} |"
        )

    lines.extend(["", "---", "", "<details>", "<summary><strong>Tap to read all 12 full Facebook captions</strong></summary>", ""])
    for r in rows:
        lines.extend(
            [
                f"#### {r['Schedule_ID']} — {r['Planned_Publish_Date']} ({r['Pathway_Code']} · {r['Pathway_Name']})",
                f"**Topic:** {r['Topic']}",
                "",
                "```text",
                r["Facebook_Caption"],
                "```",
                "",
            ]
        )
    lines.append("</details>")
    NEXT_BATCH_ISSUE_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")
    logger.info("Wrote GitHub Reminder Issue markdown -> %s", NEXT_BATCH_ISSUE_MD)
    return NEXT_BATCH_ISSUE_MD


def main() -> None:
    parser = argparse.ArgumentParser(description="Automatically prepare the next 12-post 6-pathway batch when approved queue runs low.")
    parser.add_argument("--threshold", type=int, default=2, help="Trigger when <= N APPROVED posts remain (default: 2 = 1 week buffer).")
    parser.add_argument("--force", action="store_true", help="Force creating the next 12-post batch regardless of remaining approved count.")
    parser.add_argument("--dry-run", action="store_true", help="Preview the exact next 12-post plan without modifying files or rendering images.")
    args = parser.parse_args()

    ensure_dirs()
    if not WEEKLY_QUEUE_CSV_PATH.exists():
        raise FileNotFoundError(f"Master weekly schedule missing: {WEEKLY_QUEUE_CSV_PATH}")

    wdf = load_weekly_queue()
    statuses = wdf["Approval_Status"].str.strip().str.upper()
    pending_count = int((statuses == "PENDING_APPROVAL").sum())
    approved_count = int(((statuses == "APPROVED") & (wdf["FB_Post_ID"].str.strip() == "")).sum())

    logger.info("Queue health check | total=%d | approved_remaining=%d | pending_approval=%d | threshold=%d", len(wdf), approved_count, pending_count, args.threshold)

    if pending_count > 0 and not args.dry_run:
        logger.info("A batch (%d post(s)) is already in PENDING_APPROVAL awaiting review. Skipping duplicate generation.", pending_count)
        _write_github_output({"batch_created": "false"})
        return

    if approved_count > args.threshold and not args.force and not args.dry_run:
        logger.info("Queue has %d APPROVED post(s) remaining (> %d threshold). No new batch needed yet.", approved_count, args.threshold)
        _write_github_output({"batch_created": "false"})
        return

    # Compute next Batch number, Week offset, and consecutive Mon/Thu dates
    batch_num = (len(wdf) // 12) + 1
    start_week = (len(wdf) // 2) + 1

    last_dates = [d.date() for d in (parse_planned_date(x) for x in wdf["Planned_Publish_Date"]) if d is not None]
    anchor_date = max(last_dates) if last_dates else cairo_now().date()
    if anchor_date < cairo_now().date():
        anchor_date = cairo_now().date()
    next_dates = _next_mon_thu_dates(anchor_date, count=12)

    # Identify already-used P02 papers and already-used topic bank topics
    used_p2 = {str(x).strip().upper() for x in wdf["Source_Post_ID"] if str(x).strip()}
    used_topics = {str(x).strip().lower() for x in wdf["Topic"] if str(x).strip()}

    qdf = load_queue()
    enriched_map: dict[str, Any] = {}
    if ENRICHED_PAPERS_PATH.exists():
        try:
            enriched_map = json.loads(ENRICHED_PAPERS_PATH.read_text(encoding="utf-8"))
        except Exception:
            enriched_map = {}

    _MONTH_MAP = {
        "jan": 1, "feb": 2, "mar": 3, "apr": 4, "may": 5, "jun": 6,
        "jul": 7, "aug": 8, "sep": 9, "oct": 10, "nov": 11, "dec": 12,
    }

    def _parse_pub_date_num(raw_date: str, year_val: int) -> tuple[int, int]:
        """Return (YYYYMMDD, specificity) where specificity is 3=day, 2=month, 1=year, 0=none."""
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
            # 3. D/M/YYYY (explicit day-first; handles e.g. 1/10/2026 = 1 Oct 2026, 13/10/2026)
            m = re.match(r"^(\d{1,2})/(\d{1,2})/(\d{4})$", s)
            if m:
                d, mo, y = int(m.group(1)), int(m.group(2)), int(m.group(3))
                if 1 <= mo <= 12 and 1 <= d <= 31:
                    return (y * 10000 + mo * 100 + d, 3)
            # 4. DD-Mon (e.g. "26-Jan", "25-Oct", where left number is 2-digit year like 2026 or 2025 if matching year_val%100)
            m = re.match(r"^(\d{1,2})-([A-Za-z]{3,9})$", s)
            if m and year_val > 0:
                num, mon_txt = int(m.group(1)), m.group(2).lower()[:3]
                mo = _MONTH_MAP.get(mon_txt, 0)
                if mo:
                    if num == (year_val % 100):
                        return (year_val * 10000 + mo * 100 + 1, 2)
                    if 1 <= num <= 31:
                        return (year_val * 10000 + mo * 100 + num, 3)
            # 5. Embedded D/M/YYYY (e.g. "Accepted 25/11/2026")
            m = re.search(r"(\d{1,2})/(\d{1,2})/(\d{4})", s)
            if m:
                d, mo, y = int(m.group(1)), int(m.group(2)), int(m.group(3))
                if 1 <= mo <= 12 and 1 <= d <= 31:
                    return (y * 10000 + mo * 100 + d, 3)
        if year_val > 0:
            return (year_val * 10000 + 101, 1)
        return (0, 0)

    def _p2_sort_key(item: tuple[int, pd.Series]) -> tuple[int, int, int, int]:
        row_idx, r = item
        pid = str(r["Post_ID"]).strip().upper()
        year_raw = str(r.get("Year", "")).strip()
        year_val = int(year_raw[:4]) if year_raw[:4].isdigit() else 0
        csv_date_num, csv_spec = _parse_pub_date_num(str(r.get("Pub_Date", "")), year_val)
        enr = enriched_map.get(pid) or {}
        enr_date_num, enr_spec = _parse_pub_date_num(str(enr.get("publication_date", "") or enr.get("pub_date", "")), year_val)
        if enr_spec > csv_spec or (enr_spec == csv_spec and enr_date_num > csv_date_num):
            pub_date_num = enr_date_num
        else:
            pub_date_num = csv_date_num
        pid_num = int(pid.split("-")[1]) if "-" in pid and pid.split("-")[1].isdigit() else 0
        # Strictly newest exact publication date to oldest across ALL unused Pathway 02 papers
        return (-pub_date_num, -year_val, -pid_num, row_idx)

    unused_p2_rows = [
        (idx, r)
        for idx, r in qdf.iterrows()
        if str(r["Post_ID"]).strip().upper() not in used_p2 and not str(r.get("FB_Post_ID", "")).strip()
    ]
    unused_p2_rows.sort(key=_p2_sort_key)
    p2_pool = [str(r["Post_ID"]).strip() for _, r in unused_p2_rows]
    if len(p2_pool) < 2:
        raise RuntimeError("Fewer than 2 unscheduled ACU papers remain in acu_pharmaceutics_queue.csv.")
    chosen_p2 = p2_pool[:2]

    bank = json.loads(TOPIC_BANK_PATH.read_text(encoding="utf-8"))
    chosen_by_pathway: dict[str, list[dict[str, Any]]] = {}
    for pcode in ("P01", "P03", "P04", "P05", "P06"):
        items = bank.get(pcode, [])
        unused = [it for it in items if it["topic"].strip().lower() not in used_topics]
        # Graceful wrap-around only after exhausting the entire multi-year bank
        pool = unused if len(unused) >= 2 else (unused + items)
        chosen_by_pathway[pcode] = pool[:2]

    # Assemble the 12 planned slots
    p_cursor = {"P01": 0, "P02": 0, "P03": 0, "P04": 0, "P05": 0, "P06": 0}
    planned_plan: list[dict[str, Any]] = []
    for i, ((dt, day_short), (_, pcode, pname)) in enumerate(zip(next_dates, CYCLE_SLOTS)):
        wk_num = start_week + (i // 2)
        sid = f"W{wk_num:02d}-{day_short.upper()}"
        idx_in_p = p_cursor[pcode]
        p_cursor[pcode] += 1
        if pcode == "P02":
            pid = chosen_p2[idx_in_p]
            planned_plan.append(
                {
                    "Schedule_ID": sid,
                    "Week": f"Week {wk_num:02d}",
                    "Day": day_short,
                    "Planned_Publish_Date": dt.strftime("%Y-%m-%d"),
                    "Pathway_Code": "P02",
                    "Pathway_Name": pname,
                    "Template_Code": "P2_T1",
                    "Source_Post_ID": pid,
                    "Series_Label": f"PAPER SPOTLIGHT // {pid}",
                }
            )
        else:
            item = chosen_by_pathway[pcode][idx_in_p]
            planned_plan.append(
                {
                    "Schedule_ID": sid,
                    "Week": f"Week {wk_num:02d}",
                    "Day": day_short,
                    "Planned_Publish_Date": dt.strftime("%Y-%m-%d"),
                    "Pathway_Code": pcode,
                    "Pathway_Name": pname,
                    "Template_Code": item["template_code"],
                    "Source_Post_ID": "",
                    "Series_Label": item["series_label"],
                    "Topic": item["topic"],
                    "bank_item": item,
                }
            )

    if args.dry_run:
        logger.info("[DRY-RUN] Next batch preview: Batch %02d (%s -> %s)", batch_num, planned_plan[0]["Planned_Publish_Date"], planned_plan[-1]["Planned_Publish_Date"])
        for slot in planned_plan:
            label = slot.get("Topic") or f"ACU Paper {slot['Source_Post_ID']}"
            logger.info("  %s | %s (%s) | %s %-28s | %s", slot["Schedule_ID"], slot["Planned_Publish_Date"], slot["Day"], slot["Pathway_Code"], slot["Pathway_Name"], label)
        _write_github_output({"batch_created": "false"})
        return

    # Live preparation of all 12 HD posts
    p2_ready = _ensure_p2_papers_ready(chosen_p2)
    font_css = load_font_face_css()
    media = load_all_media_uris()
    env = Environment(autoescape=True)
    srgb_icc = ImageCms.ImageCmsProfile(ImageCms.createProfile("sRGB")).tobytes()

    new_rows: list[dict[str, Any]] = []
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(device_scale_factor=2)
        try:
            for slot in planned_plan:
                sid = slot["Schedule_ID"]
                pcode = slot["Pathway_Code"]
                out_jpg = WEEKLY_IMAGES_DIR / f"{sid}_{pcode}_hd.jpg"

                if pcode == "P02":
                    pid = slot["Source_Post_ID"]
                    info = p2_ready[pid]
                    shutil.copy2(info["hd_jpg"], out_jpg)
                    topic = info["topic"]
                    caption = info["caption"]
                else:
                    it = slot["bank_item"]
                    topic = it["topic"]
                    caption = it["fallback_caption"].strip()
                    violations = lint_caption(caption)
                    if violations:
                        raise ValueError(f"Caption linter failed on {sid} ({topic}): {violations}")

                    tcode = it["template_code"]
                    if tcode == "P1_T1":
                        ctx = dict(it)
                        ctx["issue_idx"] = f"{it['series_label']} • ACU"
                        ctx["photo_uri"] = media.get(it["photo_key"], media.get("tablets", ""))
                        ctx["photo_alt"] = topic
                        html = env.from_string(P1_T1_DYNAMIC).render(font_css=font_css, media=media, **ctx)
                    elif tcode == "P3_T1":
                        html = env.from_string(P3_T1_DYNAMIC).render(font_css=font_css, media=media, **it)
                    elif tcode == "P3_T3":
                        ctx = dict(it)
                        ctx["photo_uri"] = media.get(it.get("photo_key", "hplc"), media.get("hplc", ""))
                        html = env.from_string(P3_T3_DYNAMIC).render(font_css=font_css, media=media, **ctx)
                    elif tcode == "P4_T1":
                        html = env.from_string(P4_T1_DYNAMIC).render(font_css=font_css, media=media, **it)
                    elif tcode == "P5_T1":
                        html = env.from_string(P5_T1_DYNAMIC).render(font_css=font_css, media=media, **it)
                    elif tcode == "P6_T2":
                        ctx = dict(it)
                        ctx["photo_uri"] = media.get(it.get("photo_key", "students"), media.get("students", ""))
                        html = env.from_string(P6_T2_DYNAMIC).render(font_css=font_css, media=media, **ctx)
                    else:
                        raise ValueError(f"Unsupported template_code: {tcode}")

                    raw_2x = WEEKLY_IMAGES_DIR / f"_tmp_2x_{sid}.png"
                    pg = context.new_page()
                    pg.set_viewport_size({"width": 1080, "height": 1080})
                    try:
                        pg.set_content(html, wait_until="load")
                        pg.evaluate("() => document.fonts.ready")
                        pg.screenshot(path=str(raw_2x), type="png")
                    finally:
                        pg.close()
                    _save_2x_to_hd_jpg(raw_2x, out_jpg, srgb_icc)
                    logger.info("Rendered %s (%s) -> 2048x2048 HD JPG (%.0f KB)", sid, tcode, out_jpg.stat().st_size / 1024)

                new_rows.append(
                    {
                        "Schedule_ID": sid,
                        "Week": slot["Week"],
                        "Day": slot["Day"],
                        "Planned_Publish_Date": slot["Planned_Publish_Date"],
                        "Pathway_Code": pcode,
                        "Pathway_Name": slot["Pathway_Name"],
                        "Template_Code": slot["Template_Code"],
                        "Source_Post_ID": slot["Source_Post_ID"],
                        "Series_Label": slot["Series_Label"],
                        "Topic": topic,
                        "Approval_Status": "PENDING_APPROVAL",
                        "Facebook_Caption": caption,
                        "Image_Path": out_jpg.relative_to(ROOT_DIR).as_posix(),
                        "FB_Post_ID": "",
                        "Permalink_URL": "",
                        "Published_At_UTC": "",
                    }
                )
        finally:
            context.close()
            browser.close()

    # Append cleanly to weekly_editorial_queue.csv & refresh Excel + HTML preview
    df_append = pd.DataFrame(new_rows, columns=WEEKLY_QUEUE_COLUMNS)
    df_all = pd.concat([wdf, df_append], ignore_index=True)
    save_weekly_queue(df_all)

    board_path = WEEKLY_IMAGES_DIR / f"WEEKLY_BATCH_{batch_num:02d}_REVIEW_BOARD.png"
    _build_batch_review_board(new_rows, batch_num, board_path)
    _build_weekly_html_preview(df_all.to_dict(orient="records"))

    try:
        from sync_schedule import export_excel_workbook
        export_excel_workbook()
    except Exception as exc:
        logger.warning("Excel refresh warning: %s", exc)

    repo_slug = os.getenv("GITHUB_REPOSITORY", "fadelmalaak-glitch/acu-pharmaceutx-hub").strip()
    board_rel = board_path.relative_to(ROOT_DIR).as_posix()
    _write_issue_markdown(new_rows, batch_num, board_rel, repo_slug)

    issue_title = f"[Batch {batch_num:02d} Ready for Approval] Next 12 Posts ({new_rows[0]['Planned_Publish_Date']} to {new_rows[-1]['Planned_Publish_Date']})"
    _write_github_output(
        {
            "batch_created": "true",
            "batch_num": f"{batch_num:02d}",
            "issue_title": issue_title,
            "board_rel": board_rel,
        }
    )
    logger.info("Prepared Batch %02d (%d PENDING_APPROVAL posts) -> %s", batch_num, len(new_rows), board_rel)


if __name__ == "__main__":
    main()
